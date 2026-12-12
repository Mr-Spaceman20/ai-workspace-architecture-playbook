#!/usr/bin/env python3
"""Deterministic workspace hygiene linter for the AI Workspace Architecture Playbook.

Checks:
1. Top-level root-name allowlist (9 allowed directories + allowed root files,
   case-sensitive, hidden entries included).
2. Presence of required OKF frontmatter fields (type, status, sources,
   generated, verified, stale_after) on Wiki/**/*.md content pages,
   explicitly exempting Wiki/index.md and Wiki/log.md.
3. Non-empty sources (rejecting missing, empty, or YAML null/~ values).
4. Valid, non-expired stale_after (scalar YYYY-MM-DD real calendar date on or
   after the check date).

Does NOT do:
- Not a full YAML or OKF schema validator.
- Not a source path or URL/link verifier.
- Does not check Wiki/index.md or Wiki/log.md contents.
- Does not generate or update INDEX.md.

Exit codes:
- 0: clean (no findings)
- 1: one or more hygiene findings detected
- 2: check could not finish (missing or non-directory root, unreadable
     directory or file, non-UTF-8 file, or invalid --today value) and prints
     one ERROR line; argparse CLI usage errors (such as an unknown option)
     also exit 2 with usage text rather than one ERROR line
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date
import fnmatch
import os
from pathlib import Path
import re
import sys
from typing import Iterable

ALLOWED_DIRS: frozenset[str] = frozenset(
    {
        "Projects",
        "Intake",
        "Wiki",
        "CONVERSATION_LOG",
        "Reports",
        "System",
        "_tools",
        "_sessions",
        "To Be Deleted",
    }
)

ALLOWED_FILES: frozenset[str] = frozenset(
    {
        "AGENTS.md",
        "INDEX.md",
        "README.md",
        "README_Main.md",
        "WORKSPACE-IDEAS.md",
    }
)

REQUIRED_WIKI_KEYS: tuple[str, ...] = (
    "type",
    "status",
    "sources",
    "generated",
    "verified",
    "stale_after",
)

EXEMPT_WIKI_RELPATHS: frozenset[str] = frozenset({"index.md", "log.md"})

_KEY_VALUE_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class WorkspaceCheckError(Exception):
    """Raised when the workspace check cannot complete (maps to exit code 2)."""


def _parse_iso_date(value: str) -> date | None:
    """Parse a strict YYYY-MM-DD calendar date, returning None if invalid."""
    if not _ISO_DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


@dataclass(frozen=True)
class Finding:
    code: str
    path: str
    message: str

    def format(self) -> str:
        return f"[{self.code}] {self.path}: {self.message}"


def _strip_inline_comment(value: str) -> str:
    """Remove an unquoted trailing '# ...' comment and surrounding whitespace."""
    in_single = False
    in_double = False
    for idx, ch in enumerate(value):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double:
            if idx == 0 or value[idx - 1].isspace():
                return value[:idx].strip()
    return value.strip()


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1].strip()
    return value


def parse_frontmatter(text: str) -> dict[str, object] | None:
    """Parse minimal YAML frontmatter from a Markdown document.

    Returns None if the document does not start with a valid '---' frontmatter block.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() in ("---", "..."):
            end_idx = idx
            break
    if end_idx is None:
        return None

    data: dict[str, object] = {}
    current_list_key: str | None = None

    for raw_line in lines[1:end_idx]:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if raw_line.startswith((" ", "\t")) and stripped.startswith("-"):
            if current_list_key is not None:
                item = _unquote(_strip_inline_comment(stripped[1:].strip()))
                existing = data.setdefault(current_list_key, [])
                if isinstance(existing, list) and item:
                    existing.append(item)
            continue

        match = _KEY_VALUE_RE.match(raw_line)
        if not match:
            current_list_key = None
            continue

        key, raw_val = match.group(1), _strip_inline_comment(match.group(2))
        if raw_val == "":
            data[key] = []
            current_list_key = key
        elif raw_val.startswith("[") and raw_val.endswith("]"):
            inner = raw_val[1:-1].strip()
            if not inner:
                data[key] = []
            else:
                data[key] = [
                    _unquote(part)
                    for part in inner.split(",")
                    if _unquote(part)
                ]
            current_list_key = None
        else:
            data[key] = _unquote(raw_val)
            current_list_key = None

    return data


_YAML_NULL_LITERALS = {"null", "~"}


def _is_non_empty_source_item(item: object) -> bool:
    if not isinstance(item, str):
        return False
    cleaned = item.strip()
    return bool(cleaned) and cleaned.lower() not in _YAML_NULL_LITERALS


def _has_non_empty_sources(value: object) -> bool:
    if isinstance(value, list):
        return any(_is_non_empty_source_item(item) for item in value)
    if isinstance(value, str):
        return _is_non_empty_source_item(value)
    return False


def _is_present(key: str, data: dict[str, object]) -> bool:
    if key not in data:
        return False
    val = data[key]
    if key == "sources":
        return _has_non_empty_sources(val)
    if isinstance(val, list):
        return len(val) > 0
    if isinstance(val, str):
        return bool(val.strip())
    return val is not None


def check_root_allowlist(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    try:
        entries = sorted(root.iterdir(), key=lambda p: p.name.lower())
    except OSError as exc:
        raise WorkspaceCheckError(f"Cannot read root directory '{root}': {exc}") from exc

    for entry in entries:
        if entry.is_dir():
            if entry.name not in ALLOWED_DIRS:
                findings.append(
                    Finding(
                        code="UNLISTED_ROOT_DIR",
                        path=entry.name + "/",
                        message="Directory is not in the 9-folder root allowlist.",
                    )
                )
        elif entry.name not in ALLOWED_FILES:
            findings.append(
                Finding(
                    code="UNLISTED_ROOT_FILE",
                    path=entry.name,
                    message="File is not in the root file allowlist.",
                )
            )
    return findings


def _iter_wiki_markdown_files(root: Path, wiki_dir: Path) -> list[Path]:
    md_files: list[Path] = []

    def _on_walk_error(exc: OSError) -> None:
        raw_path = getattr(exc, "filename", None)
        if raw_path:
            try:
                rel_path = Path(raw_path).relative_to(root).as_posix()
            except ValueError:
                rel_path = str(raw_path)
        else:
            rel_path = wiki_dir.relative_to(root).as_posix()
        raise WorkspaceCheckError(
            f"Cannot traverse wiki directory '{rel_path}': {exc}"
        ) from exc

    for dirpath, dirnames, filenames in os.walk(wiki_dir, onerror=_on_walk_error):
        dirnames.sort()
        for filename in sorted(filenames):
            # fnmatch follows the platform's case rules, matching the
            # previous Path.rglob("*.md") behavior (e.g. PAGE.MD on Windows).
            if fnmatch.fnmatch(filename, "*.md"):
                md_files.append(Path(dirpath) / filename)

    md_files.sort()
    return md_files


def check_wiki_pages(root: Path, today: date | None = None) -> list[Finding]:
    wiki_dir = root / "Wiki"
    if not wiki_dir.is_dir():
        return []

    check_date = today or date.today()
    findings: list[Finding] = []

    for md_file in _iter_wiki_markdown_files(root, wiki_dir):
        rel_to_wiki = md_file.relative_to(wiki_dir).as_posix()
        if rel_to_wiki in EXEMPT_WIKI_RELPATHS:
            continue

        rel_to_root = md_file.relative_to(root).as_posix()
        try:
            text = md_file.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise WorkspaceCheckError(
                f"Non-UTF-8 wiki page '{rel_to_root}': {exc}"
            ) from exc
        except OSError as exc:
            raise WorkspaceCheckError(
                f"Cannot read wiki page '{rel_to_root}': {exc}"
            ) from exc
        fm = parse_frontmatter(text)
        if fm is None:
            findings.append(
                Finding(
                    code="MISSING_FRONTMATTER",
                    path=rel_to_root,
                    message="Wiki content page is missing YAML frontmatter.",
                )
            )
            continue

        for key in REQUIRED_WIKI_KEYS:
            if not _is_present(key, fm):
                if key == "sources":
                    findings.append(
                        Finding(
                            code="EMPTY_SOURCES" if "sources" in fm else "MISSING_OKF_KEY",
                            path=rel_to_root,
                            message="Required OKF key 'sources' must include at least one source path or URL.",
                        )
                    )
                else:
                    findings.append(
                        Finding(
                            code="MISSING_OKF_KEY",
                            path=rel_to_root,
                            message=f"Missing required OKF frontmatter key '{key}'.",
                        )
                    )

        if "stale_after" in fm:
            stale_raw = fm["stale_after"]
            if isinstance(stale_raw, list):
                if stale_raw:
                    findings.append(
                        Finding(
                            code="INVALID_STALE_AFTER",
                            path=rel_to_root,
                            message="Invalid stale_after value (expected scalar YYYY-MM-DD, got list).",
                        )
                    )
            elif isinstance(stale_raw, str) and stale_raw.strip():
                stale_str = stale_raw.strip()
                stale_date = _parse_iso_date(stale_str)
                if stale_date is None:
                    findings.append(
                        Finding(
                            code="INVALID_STALE_AFTER",
                            path=rel_to_root,
                            message=f"Invalid stale_after date '{stale_raw}' (expected YYYY-MM-DD).",
                        )
                    )
                elif stale_date < check_date:
                    findings.append(
                        Finding(
                            code="EXPIRED_STALE_AFTER",
                            path=rel_to_root,
                            message=(
                                f"Page stale_after date {stale_date.isoformat()} "
                                f"is expired (before {check_date.isoformat()})."
                            ),
                        )
                    )

    return findings


def check_workspace(root: Path, today: date | None = None) -> list[Finding]:
    findings = check_root_allowlist(root)
    findings.extend(check_wiki_pages(root, today=today))
    return findings


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate workspace root allowlist and Wiki OKF frontmatter hygiene."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Workspace root directory to inspect (default: current working directory).",
    )
    parser.add_argument(
        "--today",
        type=str,
        default=None,
        help="Override current date (YYYY-MM-DD) for deterministic stale_after checks.",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.today is not None:
        today = _parse_iso_date(args.today.strip())
        if today is None:
            print(
                f"ERROR: invalid --today date '{args.today}' (expected YYYY-MM-DD).",
                file=sys.stderr,
            )
            return 2
    else:
        today = date.today()

    try:
        root = args.root.resolve()
        if not root.exists():
            raise WorkspaceCheckError(f"root path does not exist: {root}")
        if not root.is_dir():
            raise WorkspaceCheckError(f"root path is not a directory: {root}")
        findings = check_workspace(root, today=today)
    except (WorkspaceCheckError, OSError, RuntimeError) as exc:
        # RuntimeError: Path.resolve() on Python < 3.13 raises it for symlink loops.
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if findings:
        for finding in findings:
            print(finding.format())
        return 1

    print("OK: workspace health check passed (0 findings).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

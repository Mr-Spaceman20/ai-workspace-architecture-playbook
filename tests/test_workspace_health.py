from __future__ import annotations

from datetime import date
from io import StringIO
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "_tools"))

import workspace_health  # noqa: E402


class WorkspaceHealthTests(unittest.TestCase):
    def _run_cli(self, root: Path, today: str = "2026-12-11") -> tuple[int, str]:
        buf = StringIO()
        with patch("sys.stdout", buf):
            exit_code = workspace_health.main(["--root", str(root), "--today", today])
        return exit_code, buf.getvalue()

    def test_clean_root_with_allowed_entries_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for folder in ("Projects", "Intake", "Reports", "_tools"):
                (root / folder).mkdir()
            for filename in ("AGENTS.md", "INDEX.md", "README.md"):
                (root / filename).write_text("# ok\n", encoding="utf-8")

            code, output = self._run_cli(root)
            self.assertEqual(code, 0, output)
            self.assertIn("0 findings", output)

    def test_unexpected_directory_reports_path_and_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Projects").mkdir()
            (root / "RandomScratch").mkdir()

            code, output = self._run_cli(root)
            self.assertEqual(code, 1)
            self.assertIn("UNLISTED_ROOT_DIR", output)
            self.assertIn("RandomScratch/", output)

    def test_unexpected_file_reports_path_and_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("# map\n", encoding="utf-8")
            (root / "stray-notes.txt").write_text("oops\n", encoding="utf-8")

            code, output = self._run_cli(root)
            self.assertEqual(code, 1)
            self.assertIn("UNLISTED_ROOT_FILE", output)
            self.assertIn("stray-notes.txt", output)

    def test_valid_wiki_content_page_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "Wiki" / "concepts" / "workspace-architecture.md"
            page.parent.mkdir(parents=True)
            page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/arXiv-2603.16021v2/ICM__1_.tex\n"
                "generated: 2026-12-11\n"
                "verified: 2026-12-11\n"
                "stale_after: 2027-06-11\n"
                "tags: [architecture]\n"
                "---\n"
                "# Workspace Architecture\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 0, output)

    def test_missing_or_empty_sources_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_page = root / "Wiki" / "sources" / "missing-sources.md"
            missing_page.parent.mkdir(parents=True)
            missing_page.write_text(
                "---\n"
                "type: source\n"
                "status: draft\n"
                "generated: 2026-12-11\n"
                "verified: false\n"
                "stale_after: 2027-06-11\n"
                "---\n"
                "# Missing Sources\n",
                encoding="utf-8",
            )

            empty_page = root / "Wiki" / "sources" / "empty-sources.md"
            empty_page.write_text(
                "---\n"
                "type: source\n"
                "status: draft\n"
                "sources: []\n"
                "generated: 2026-12-11\n"
                "verified: false\n"
                "stale_after: 2027-06-11\n"
                "---\n"
                "# Empty Sources\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("Wiki/sources/missing-sources.md", output)
            self.assertIn("Wiki/sources/empty-sources.md", output)
            self.assertIn("sources", output)

    def test_null_sources_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            null_page = root / "Wiki" / "sources" / "null-sources.md"
            null_page.parent.mkdir(parents=True)
            null_page.write_text(
                "---\n"
                "type: source\n"
                "status: draft\n"
                "sources: null\n"
                "generated: 2026-12-11\n"
                "verified: false\n"
                "stale_after: 2027-06-11\n"
                "---\n"
                "# Null Sources\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("Wiki/sources/null-sources.md", output)
            self.assertIn("sources", output)

    def test_expired_stale_after_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "Wiki" / "concepts" / "old-note.md"
            page.parent.mkdir(parents=True)
            page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - https://example.com/spec\n"
                "generated: 2025-01-01\n"
                "verified: 2025-01-02\n"
                "stale_after: 2026-01-01\n"
                "---\n"
                "# Old Note\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("EXPIRED_STALE_AFTER", output)
            self.assertIn("Wiki/concepts/old-note.md", output)

    def test_wiki_index_and_log_are_exempt_and_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            wiki.mkdir()
            (wiki / "index.md").write_text(
                "# Wiki Index\n\n"
                "- [Workspace Architecture](concepts/workspace-architecture.md) — Core folder & OKF rules.\n",
                encoding="utf-8",
            )
            (wiki / "log.md").write_text(
                "# Wiki Log\n\n"
                "## [2026-12-11] ingest | ICM Paper\n"
                "- Added summary and synthesis.\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 0, output)

    def test_templates_build_valid_workspace_and_pass(self) -> None:
        templates_dir = REPO_ROOT / "templates"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy2(templates_dir / "AGENTS.md", root / "AGENTS.md")

            sample_project = root / "Projects" / "Sample"
            sample_project.mkdir(parents=True)
            shutil.copy2(
                templates_dir / "PROJECT-README.md",
                sample_project / "README.md",
            )

            wiki_concepts = root / "Wiki" / "concepts"
            wiki_concepts.mkdir(parents=True)
            shutil.copy2(
                templates_dir / "WIKI-PAGE.md",
                wiki_concepts / "sample-concept.md",
            )
            shutil.copy2(templates_dir / "WIKI-INDEX.md", root / "Wiki" / "index.md")
            shutil.copy2(templates_dir / "WIKI-LOG.md", root / "Wiki" / "log.md")

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 0, output)
            self.assertIn("0 findings", output)


if __name__ == "__main__":
    unittest.main()

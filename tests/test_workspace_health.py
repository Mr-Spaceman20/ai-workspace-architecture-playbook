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

    def _run_cli_full(
        self, argv: list[str]
    ) -> tuple[int, str, str]:
        out_buf = StringIO()
        err_buf = StringIO()
        with patch("sys.stdout", out_buf), patch("sys.stderr", err_buf):
            exit_code = workspace_health.main(argv)
        return exit_code, out_buf.getvalue(), err_buf.getvalue()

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
                "  - Intake/drop/example-spec.md\n"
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
                "## [2026-12-11] ingest | Example Spec\n"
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
            shutil.copy2(
                templates_dir / "PROJECT-INDEX.md",
                sample_project / "INDEX.md",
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

    def test_project_filing_templates_match_playbook_contract(self) -> None:
        canonical = (REPO_ROOT / "AI-Workspace-Architecture-Playbook-v1.md").read_text(encoding="utf-8")
        project_readme = (REPO_ROOT / "templates" / "PROJECT-README.md").read_text(encoding="utf-8")
        project_index = (REPO_ROOT / "templates" / "PROJECT-INDEX.md").read_text(encoding="utf-8")

        for phrase in (
            "Where New Work Goes",
            "Approved item known to belong to this project",
            "Child Projects",
        ):
            self.assertIn(phrase, canonical)
            self.assertIn(phrase, project_readme)
        self.assertIn("when needed", canonical)
        self.assertIn("when needed", project_readme)
        self.assertIn("example rows to customize", canonical)
        self.assertIn("example rows to customize", project_index)
        self.assertIn("decisions/", project_index)

    def test_stale_after_list_value_emits_invalid_stale_after(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inline_page = root / "Wiki" / "concepts" / "inline-list.md"
            inline_page.parent.mkdir(parents=True)
            inline_page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/example-spec.md\n"
                "generated: 2026-12-11\n"
                "verified: 2026-12-11\n"
                "stale_after: [2027-06-11]\n"
                "---\n"
                "# Inline List\n",
                encoding="utf-8",
            )

            block_page = root / "Wiki" / "concepts" / "block-list.md"
            block_page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/example-spec.md\n"
                "generated: 2026-12-11\n"
                "verified: 2026-12-11\n"
                "stale_after:\n"
                "  - 2027-06-11\n"
                "---\n"
                "# Block List\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("[INVALID_STALE_AFTER] Wiki/concepts/inline-list.md", output)
            self.assertIn("[INVALID_STALE_AFTER] Wiki/concepts/block-list.md", output)

    def test_stale_after_compact_date_emits_invalid_stale_after(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "Wiki" / "concepts" / "compact-date.md"
            page.parent.mkdir(parents=True)
            page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/example-spec.md\n"
                "generated: 2026-12-11\n"
                "verified: 2026-12-11\n"
                "stale_after: 20270611\n"
                "---\n"
                "# Compact Date\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("[INVALID_STALE_AFTER] Wiki/concepts/compact-date.md", output)

    def test_stale_after_impossible_date_emits_invalid_stale_after(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "Wiki" / "concepts" / "impossible-date.md"
            page.parent.mkdir(parents=True)
            page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/example-spec.md\n"
                "generated: 2026-12-11\n"
                "verified: 2026-12-11\n"
                "stale_after: 2027-02-30\n"
                "---\n"
                "# Impossible Date\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 1)
            self.assertIn("[INVALID_STALE_AFTER] Wiki/concepts/impossible-date.md", output)

    def test_stale_after_equal_to_check_date_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = root / "Wiki" / "concepts" / "due-today.md"
            page.parent.mkdir(parents=True)
            page.write_text(
                "---\n"
                "type: concept\n"
                "status: active\n"
                "sources:\n"
                "  - Intake/drop/example-spec.md\n"
                "generated: 2026-06-11\n"
                "verified: 2026-06-11\n"
                "stale_after: 2026-12-11\n"
                "---\n"
                "# Due Today\n",
                encoding="utf-8",
            )

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 0, output)
            self.assertIn("0 findings", output)

    def test_root_without_wiki_folder_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Projects").mkdir()
            (root / "AGENTS.md").write_text("# map\n", encoding="utf-8")
            self.assertFalse((root / "Wiki").exists())

            code, output = self._run_cli(root, today="2026-12-11")
            self.assertEqual(code, 0, output)
            self.assertIn("0 findings", output)

    def test_missing_root_exits_2_with_concise_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist"
            code, stdout, stderr = self._run_cli_full(
                ["--root", str(missing), "--today", "2026-12-11"]
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("does-not-exist", stderr)
            self.assertNotIn("Traceback", stderr)
            self.assertEqual(len(stderr.strip().splitlines()), 1)

    def test_file_as_root_exits_2_with_concise_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "not-a-dir.txt"
            file_path.write_text("hi\n", encoding="utf-8")
            code, stdout, stderr = self._run_cli_full(
                ["--root", str(file_path), "--today", "2026-12-11"]
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("not-a-dir.txt", stderr)
            self.assertNotIn("Traceback", stderr)
            self.assertEqual(len(stderr.strip().splitlines()), 1)

    def test_non_utf8_wiki_page_exits_2_with_concise_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad_page = root / "Wiki" / "concepts" / "bad-encoding.md"
            bad_page.parent.mkdir(parents=True)
            bad_page.write_bytes(b"\xff\xfe\x00\x00invalid utf-8")

            code, stdout, stderr = self._run_cli_full(
                ["--root", str(root), "--today", "2026-12-11"]
            )
            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("Wiki/concepts/bad-encoding.md", stderr)
            self.assertNotIn("Traceback", stderr)
            self.assertEqual(len(stderr.strip().splitlines()), 1)

    def test_invalid_today_exits_2_with_concise_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for bad_today in ("2027-02-30", "20261211", "not-a-date"):
                with self.subTest(today=bad_today):
                    code, stdout, stderr = self._run_cli_full(
                        ["--root", str(root), "--today", bad_today]
                    )
                    self.assertEqual(code, 2)
                    self.assertEqual(stdout, "")
                    self.assertIn(bad_today, stderr)
                    self.assertNotIn("Traceback", stderr)
                    self.assertEqual(len(stderr.strip().splitlines()), 1)

    def test_unreadable_wiki_subdirectory_exits_2_with_concise_error(self) -> None:
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            locked_dir = root / "Wiki" / "restricted"
            locked_dir.mkdir(parents=True)

            def fake_walk(top, onerror=None, **kwargs):
                if onerror is not None:
                    onerror(PermissionError(13, "Permission denied", str(locked_dir)))
                return iter(())

            with mock.patch("os.walk", side_effect=fake_walk):
                code, stdout, stderr = self._run_cli_full(
                    ["--root", str(root), "--today", "2026-12-11"]
                )

            self.assertEqual(code, 2)
            self.assertEqual(stdout, "")
            self.assertIn("ERROR:", stderr)
            self.assertIn("Wiki/restricted", stderr)
            self.assertNotIn("Traceback", stderr)
            self.assertEqual(len(stderr.strip().splitlines()), 1)

    def test_unknown_cli_option_exits_2_with_usage(self) -> None:
        import io
        from contextlib import redirect_stderr, redirect_stdout

        with tempfile.TemporaryDirectory() as tmp:
            buf_out = io.StringIO()
            buf_err = io.StringIO()
            with redirect_stdout(buf_out), redirect_stderr(buf_err):
                with self.assertRaises(SystemExit) as ctx:
                    workspace_health.main(["--root", tmp, "--unknown-option"])
            self.assertEqual(ctx.exception.code, 2)
            self.assertEqual(buf_out.getvalue(), "")
            stderr = buf_err.getvalue()
            self.assertIn("usage:", stderr.lower())
            self.assertNotIn("Traceback", stderr)

    def test_root_symlink_loop_exits_2_with_concise_error(self) -> None:
        # Path.resolve() raises RuntimeError for symlink loops on Python < 3.13.
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(
                Path, "resolve", side_effect=RuntimeError("Symlink loop from 'x'")
            ):
                code, out, err = self._run_cli_full(["--root", tmp])
            self.assertEqual(code, 2)
            self.assertEqual(out, "")
            self.assertIn("ERROR:", err)
            self.assertNotIn("Traceback", err)

    def test_wiki_walker_matches_previous_rglob_selection(self) -> None:
        # The walker must select exactly what Path.rglob("*.md") selected,
        # including platform case rules (PAGE.MD is checked on Windows).
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            wiki = root / "Wiki"
            (wiki / "concepts").mkdir(parents=True)
            for name in ("a.md", "UPPER.MD", "Mixed.Md", "notes.txt"):
                (wiki / "concepts" / name).write_text("x\n", encoding="utf-8")
            (wiki / "index.md").write_text("# Index\n", encoding="utf-8")

            walked = workspace_health._iter_wiki_markdown_files(root, wiki)
            expected = sorted(wiki.rglob("*.md"))
            self.assertEqual(sorted(walked), expected)


if __name__ == "__main__":
    unittest.main()

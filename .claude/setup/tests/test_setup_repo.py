"""Tests for setup_repo.py (stdlib unittest).

Run from the repo root:
    python -m unittest discover -s .claude/setup/tests -v
"""

from __future__ import annotations

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from setup_repo import (  # noqa: E402
    DEFAULT_ROOT,
    SETUP_DIR,
    SetupError,
    check,
    classify,
    is_kit_itself,
    load_labels,
    main,
    matches,
    ships_list,
)

KIT_FILES = SETUP_DIR / "kit-files.json"
KIT_MANIFEST = DEFAULT_ROOT / ".claude" / "workflow-manifest.json"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


class SetupRepoTests(unittest.TestCase):
    def test_matches_prefix_and_exact(self) -> None:
        self.assertTrue(matches(".claude/skills/x/SKILL.md", ".claude/skills/"))
        self.assertTrue(matches("CLAUDE.md", "CLAUDE.md"))
        self.assertFalse(matches("CLAUDE.md.bak", "CLAUDE.md"))
        self.assertFalse(matches(".claude/settings.local.json", ".claude/settings.json"))

    def test_classify_labels(self) -> None:
        labels = load_labels(KIT_FILES)
        self.assertEqual(classify("README.md", labels), "ships")
        self.assertEqual(classify("docs/HANDOFF.md", labels), "history")
        self.assertEqual(classify(".claude/setup/setup_repo.py", labels), "tooling")
        self.assertEqual(classify("src/app.py", labels), "unlabeled")
        both = {"ships": ["a/"], "history": ["a/"], "tooling": []}
        self.assertEqual(classify("a/b", both), "multiple")

    def test_kit_every_tracked_file_labeled(self) -> None:
        self.assertEqual(check(DEFAULT_ROOT, load_labels(KIT_FILES), kit_mode=True), [])

    def test_project_mode_keeps_unlabeled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "init")
            (root / "LICENSE").write_text("x", encoding="utf-8")
            (root / ".claude" / "setup").mkdir(parents=True)
            shutil.copy(KIT_FILES, root / ".claude" / "setup" / "kit-files.json")
            git(root, "add", "LICENSE", ".claude/setup/kit-files.json")
            labels = load_labels(KIT_FILES)
            self.assertEqual(check(root, labels, kit_mode=False), [])
            problems = check(root, labels, kit_mode=True)
            self.assertEqual(len(problems), 1)
            self.assertIn("LICENSE", problems[0])

    def test_load_labels_bad_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".claude" / "setup").mkdir(parents=True)
            bad = root / ".claude" / "setup" / "kit-files.json"
            bad.write_text("{not json", encoding="utf-8")
            with self.assertRaises(SetupError):
                load_labels(bad)
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(main(["check", "--root", str(root)]), 2)

    def test_load_labels_missing_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "kit-files.json"
            path.write_text('{"ships": [], "history": []}', encoding="utf-8")
            with self.assertRaises(SetupError):
                load_labels(path)

    def test_check_kit_end_to_end_unlabeled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "init")
            (root / "LICENSE").write_text("x", encoding="utf-8")
            (root / ".claude" / "setup").mkdir(parents=True)
            shutil.copy(KIT_FILES, root / ".claude" / "setup" / "kit-files.json")
            git(root, "add", "LICENSE", ".claude/setup/kit-files.json")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["check", "--kit", "--root", str(root)])
            self.assertEqual(code, 1)
            self.assertIn("LICENSE: not labeled", out.getvalue())
            self.assertIn("2 files:", out.getvalue())
            self.assertIn("unlabeled 1", out.getvalue())
            self.assertIn("1 problems", out.getvalue())

    def _make_repo(self, parent: Path, name: str, origin: str | None, manifest: bool = True) -> Path:
        root = parent / name
        root.mkdir()
        git(root, "init")
        if manifest:
            (root / ".claude").mkdir()
            shutil.copy(KIT_MANIFEST, root / ".claude" / "workflow-manifest.json")
        if origin:
            git(root, "remote", "add", "origin", origin)
        return root

    def test_is_kit_itself_real_kit(self) -> None:
        self.assertTrue(is_kit_itself(DEFAULT_ROOT))

    def test_is_kit_itself_by_origin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kit = self._make_repo(Path(tmp), "project-x", "https://github.com/cmrn-rhi/agentic-dev-kit")
            self.assertTrue(is_kit_itself(kit))
        with tempfile.TemporaryDirectory() as tmp:
            other = self._make_repo(Path(tmp), "project-x", "https://github.com/someone/project-x.git")
            self.assertFalse(is_kit_itself(other))

    def test_is_kit_itself_no_origin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(is_kit_itself(self._make_repo(Path(tmp), "agentic-dev-kit", None, manifest=False)))
            self.assertFalse(is_kit_itself(self._make_repo(Path(tmp), "project-x", None, manifest=False)))

    def test_list_ships_from_other_cwd(self) -> None:
        old = Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = main(["list", "ships"])
            finally:
                os.chdir(old)
        lines = out.getvalue().splitlines()
        self.assertEqual(code, 0)
        self.assertIn(".claude/commands/resume.md", lines)
        self.assertNotIn("CHANGELOG.md", lines)
        self.assertNotIn(".claude/setup/setup_repo.py", lines)
        self.assertEqual(lines, ships_list(DEFAULT_ROOT, load_labels(KIT_FILES)))


if __name__ == "__main__":
    unittest.main()

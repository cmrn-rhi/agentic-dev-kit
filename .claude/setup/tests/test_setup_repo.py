"""Tests for setup_repo.py (stdlib unittest).

Run from the repo root:
    python -m unittest discover -s .claude/setup/tests -v
"""

from __future__ import annotations

import contextlib
import io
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
    load_labels,
    main,
    matches,
)

KIT_FILES = SETUP_DIR / "kit-files.json"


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


if __name__ == "__main__":
    unittest.main()

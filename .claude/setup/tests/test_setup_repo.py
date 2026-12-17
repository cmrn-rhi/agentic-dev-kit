"""Tests for setup_repo.py (stdlib unittest).

Run from the repo root:
    python -m unittest discover -s .claude/setup/tests -v
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from setup_repo import (  # noqa: E402
    DEFAULT_ROOT,
    SETUP_DIR,
    KIT_HANDOFF_TITLE,
    SetupError,
    check,
    classify,
    finish,
    has_kit_handoff,
    is_kit_itself,
    list_history,
    load_labels,
    main,
    matches,
    remove_history,
    ships_list,
)

KIT_FILES = SETUP_DIR / "kit-files.json"
KIT_MANIFEST = DEFAULT_ROOT / ".claude" / "workflow-manifest.json"


def git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def make_template_copy(tmp: Path, name: str = "project-x") -> Path:
    root = tmp / name
    root.mkdir()
    git(root, "init")
    files = {
        "CHANGELOG.md": "# Changelog\n",
        "docs/decisions.tsv": "id\n",
        "docs/superpowers/specs/a.md": "spec\n",
        "docs/HANDOFF.md": f"<!-- version 1 -->\n{KIT_HANDOFF_TITLE}\n",
        "docs/kit-reports/inbox/README.md": "inbox\n",
        ".github/ISSUE_TEMPLATE/kit-report.yml": "name: x\n",
        "README.md": "readme\n",
        ".claude/commands/setup-repo.md": "cmd\n",
        ".claude/setup/setup_repo.py": "# dummy\n",
    }
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    shutil.copy(KIT_FILES, root / ".claude" / "setup" / "kit-files.json")
    shutil.copy(KIT_MANIFEST, root / ".claude" / "workflow-manifest.json")
    git(root, "add", ".")
    return root


def make_dir_link(link: Path, target: Path) -> bool:
    """Create a directory symlink, or a junction on Windows; False if neither works."""
    try:
        os.symlink(target, link, target_is_directory=True)
        return True
    except (OSError, NotImplementedError):
        pass
    if os.name == "nt":
        proc = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True)
        return proc.returncode == 0 and link.exists()
    return False


def drop_link(link: Path) -> None:
    """Remove a link without touching its target (a junction needs rmdir)."""
    try:
        os.rmdir(link)
    except OSError:
        link.unlink()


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
        self.assertIn(".claude/commands/warm-up.md", lines)
        self.assertNotIn("CHANGELOG.md", lines)
        self.assertNotIn(".claude/setup/setup_repo.py", lines)
        self.assertEqual(lines, ships_list(DEFAULT_ROOT, load_labels(KIT_FILES)))

    def test_is_kit_itself_fork_folder_name(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            fork = self._make_repo(Path(tmp), "agentic-dev-kit", "https://github.com/someone/fork.git")
            self.assertTrue(is_kit_itself(fork))

    def test_has_kit_handoff(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            self.assertTrue(has_kit_handoff(root))
            (root / "docs" / "HANDOFF.md").write_text("# Hand-off: project-x\n", encoding="utf-8")
            self.assertFalse(has_kit_handoff(root))
            (root / "docs" / "HANDOFF.md").unlink()
            self.assertFalse(has_kit_handoff(root))

    def test_remove_history_removes_kit_history(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            removed = remove_history(root, load_labels(KIT_FILES))
            self.assertEqual(removed[-1], "docs/HANDOFF.md")
            self.assertIn("CHANGELOG.md", removed)
            self.assertFalse((root / "CHANGELOG.md").exists())
            self.assertFalse((root / "docs").exists())
            self.assertTrue((root / "README.md").exists())
            self.assertTrue((root / ".claude" / "setup").is_dir())

    def test_remove_history_removes_kit_intake(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            removed = remove_history(root, load_labels(KIT_FILES))
            self.assertIn(".github/ISSUE_TEMPLATE/kit-report.yml", removed)
            self.assertIn("docs/kit-reports/inbox/README.md", removed)
            self.assertFalse((root / ".github").exists())
            self.assertFalse((root / "docs").exists())

    def test_manifest_ships_no_kit_only_paths(self) -> None:
        data = json.loads(KIT_MANIFEST.read_text(encoding="utf-8"))
        for name, comp in data["components"].items():
            for f in comp["files"]:
                self.assertFalse(f.startswith((".github/", "docs/")), f"{name}: {f}")
                self.assertNotIn(f.rstrip("/"), {"docs", ".github"}, f"{name}: {f}")

    def test_remove_history_untracked_docs_file(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            (root / "docs" / "notes.txt").write_text("n", encoding="utf-8")
            remove_history(root, load_labels(KIT_FILES))
            self.assertFalse((root / "docs" / "notes.txt").exists())

    def test_remove_history_keeps_project_handoff(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            (root / "docs" / "HANDOFF.md").write_text("# Hand-off: project-x\n", encoding="utf-8")
            self.assertEqual(remove_history(root, load_labels(KIT_FILES)), [])
            self.assertTrue((root / "docs" / "decisions.tsv").exists())
            self.assertTrue((root / "docs" / "superpowers" / "specs" / "a.md").exists())
            self.assertTrue((root / "CHANGELOG.md").exists())

    def test_remove_history_rerun_after_interruption(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            (root / "CHANGELOG.md").unlink()
            (root / "docs" / "decisions.tsv").unlink()
            labels = load_labels(KIT_FILES)
            self.assertTrue(remove_history(root, labels))
            self.assertFalse((root / "docs").exists())
            self.assertEqual(remove_history(root, labels), [])

    def test_finish_removes_tooling_idempotent(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            labels = load_labels(KIT_FILES)
            removed = finish(root, labels)
            self.assertEqual(removed[-1], ".claude/setup/")
            self.assertFalse((root / ".claude" / "commands" / "setup-repo.md").exists())
            self.assertFalse((root / ".claude" / "setup").exists())
            self.assertTrue((root / "README.md").exists())
            self.assertEqual(finish(root, labels), [])

    def test_main_finish_already_finished(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["finish", "--root", str(root)]), 0)
                self.assertEqual(main(["finish", "--root", str(root)]), 0)
            self.assertIn("already finished", out.getvalue())

    def test_main_removal_commands_run_in_copy(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["remove-history", "--root", str(root)]), 0)
                self.assertEqual(main(["finish", "--root", str(root)]), 0)
            self.assertIn("CHANGELOG.md", out.getvalue())
            self.assertFalse((root / ".claude" / "setup").exists())

    def test_main_refuses_in_kit(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            git(root, "remote", "add", "origin", "https://github.com/cmrn-rhi/agentic-dev-kit")
            for command in ("remove-history", "finish"):
                err = io.StringIO()
                with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main([command, "--root", str(root)]), 2)
                self.assertIn("refused: this looks like agentic-dev-kit itself", err.getvalue())
            for rel in ("CHANGELOG.md", "docs/HANDOFF.md", ".claude/setup/setup_repo.py", ".claude/commands/setup-repo.md"):
                self.assertTrue((root / rel).exists(), rel)

    def test_unsafe_patterns_rejected(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            outside = Path(tmp) / "outside.txt"
            outside.write_text("keep", encoding="utf-8")
            for bad in (str(outside), "../outside.txt", "docs/../../outside.txt"):
                labels = {"ships": [], "history": [bad], "tooling": [bad]}
                with self.assertRaises(SetupError):
                    remove_history(root, labels)
                with self.assertRaises(SetupError):
                    finish(root, labels)
            self.assertTrue(outside.exists())

    def test_symlinked_docs_outside_root_untouched(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            outside = Path(tmp) / "outside"
            outside.mkdir()
            (outside / "keep.txt").write_text("keep", encoding="utf-8")
            shutil.rmtree(root / "docs")
            (root / "docs").mkdir()
            (root / "docs" / "HANDOFF.md").write_text(f"{KIT_HANDOFF_TITLE}\n", encoding="utf-8")
            shutil.copy(root / "docs" / "HANDOFF.md", outside / "HANDOFF.md")
            shutil.rmtree(root / "docs")
            if not make_dir_link(root / "docs", outside):
                self.skipTest("neither symlinks nor junctions available")
            try:
                remove_history(root, load_labels(KIT_FILES))
                self.assertTrue((outside / "keep.txt").exists())
                self.assertTrue((outside / "HANDOFF.md").exists())
            finally:
                drop_link(root / "docs")

    def test_remove_history_nested_junction_outside_untouched(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            outside = Path(tmp) / "outside"
            outside.mkdir()
            (outside / "precious.txt").write_text("keep", encoding="utf-8")
            if not make_dir_link(root / "docs" / "link", outside):
                self.skipTest("neither symlinks nor junctions available")
            try:
                labels = load_labels(KIT_FILES)
                listed = list_history(root, labels)
                removed = remove_history(root, labels)
                self.assertFalse([p for p in removed + listed if p.startswith("docs/link")])
                self.assertTrue((outside / "precious.txt").exists())
                self.assertFalse((root / "docs" / "HANDOFF.md").exists())
                self.assertFalse((root / "docs" / "decisions.tsv").exists())
            finally:
                drop_link(root / "docs" / "link")

    def test_list_history_names_actual_files_and_is_read_only(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            (root / "docs" / "mine.md").write_text("mine\n", encoding="utf-8")
            labels = load_labels(KIT_FILES)
            listed = list_history(root, labels)
            self.assertIn("docs/mine.md", listed)
            self.assertIn("CHANGELOG.md", listed)
            self.assertEqual(listed[-1], "docs/HANDOFF.md")
            self.assertTrue((root / "docs" / "mine.md").exists())
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["list", "history", "--root", str(root)]), 0)
            self.assertEqual(out.getvalue().split(), listed)
            remove_history(root, labels)
            self.assertEqual(list_history(root, labels), [])

    def test_main_delete_failure_exits_2(self) -> None:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            root = make_template_copy(Path(tmp))
            err = io.StringIO()
            with mock.patch.object(Path, "unlink", side_effect=PermissionError("locked")):
                with mock.patch.object(Path, "chmod"):
                    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(main(["remove-history", "--root", str(root)]), 2)
            self.assertIn("run it again", err.getvalue())


# Claude Code's built-in slash commands. A kit command or skill with one of these names
# can be shadowed by the built-in. Extend this set when Claude Code adds commands.
BUILT_IN_COMMANDS = {
    "add-dir", "agents", "bug", "clear", "compact", "config", "context", "cost", "doctor",
    "exit", "export", "feedback", "help", "hooks", "ide", "init", "install-github-app",
    "login", "logout", "mcp", "memory", "model", "permissions", "plugin", "pr-comments",
    "release-notes", "resume", "review", "rewind", "security-review", "status",
    "statusline", "terminal-setup", "todos", "upgrade", "usage", "vim",
}

# Every component key the kit has ever shipped. Adding a component means adding it here;
# removing one means moving it to the manifest's "retired" section.
EVER_SHIPPED = {
    "commands/resume", "commands/warm-up", "commands/wrap-up", "commands/sync-workflow",
    "templates/handoff", "scripts/check-workflow-updates", "skills/evidence-snapshots",
    "skills/decision-log", "skills/kit-report",
}


class KitNamesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = json.loads(KIT_MANIFEST.read_text(encoding="utf-8"))

    def test_no_command_or_skill_uses_built_in_name(self) -> None:
        claude = DEFAULT_ROOT / ".claude"
        names = {f.stem for f in (claude / "commands").glob("*.md")}
        names |= {d.name for d in (claude / "skills").iterdir() if d.is_dir()}
        self.assertEqual(names & BUILT_IN_COMMANDS, set())

    def test_retired_not_current_and_files_gone(self) -> None:
        retired = self.manifest.get("retired", {})
        self.assertIsInstance(retired, dict)
        for name, info in retired.items():
            self.assertNotIn(name, self.manifest["components"])
            self.assertRegex(info["since"], r"^\d{4}-\d{2}-\d{2}$")
            for f in info["files"]:
                self.assertFalse((DEFAULT_ROOT / f).exists(), f"{name}: {f} still exists")

    def test_every_shipped_component_current_or_retired(self) -> None:
        current = set(self.manifest["components"])
        retired = set(self.manifest.get("retired", {}))
        self.assertTrue(current.isdisjoint(retired))
        self.assertEqual(current | retired, EVER_SHIPPED)


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python
# version: 1.0.0 | updated: 2026-12-15
"""Classify the files of the agentic-dev-kit template for /setup-repo.

Usage:
    python .claude/setup/setup_repo.py check [--kit] [--root PATH]
    python .claude/setup/setup_repo.py list ships [--root PATH]
    python .claude/setup/setup_repo.py list history [--root PATH]
    python .claude/setup/setup_repo.py remove-history [--root PATH]
    python .claude/setup/setup_repo.py finish [--root PATH]

Every tracked file is labeled by .claude/setup/kit-files.json as `ships`
(stays in repos made from the template), `history` or `tooling` (kit-only,
removed during setup). Files matching no label are `unlabeled` (the project's
own files in a new repo; a maintainer error with --kit).

Exit codes: 0 no problems, 1 problems found, 2 bad labels file, git failure,
bad arguments, refusal to run inside the kit itself, or a failed delete.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

LABELS: tuple[str, ...] = ("ships", "history", "tooling")
SETUP_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SETUP_DIR.parents[1]
KIT_FOLDER_NAME = "agentic-dev-kit"
KIT_HANDOFF_TITLE = "# Hand-off: agentic-dev-kit"
KIT_HANDOFF_PATH = "docs/HANDOFF.md"

sys.path.insert(0, str(DEFAULT_ROOT / ".claude" / "scripts"))
from check_workflow_updates import normalize_repo_url  # noqa: E402


class SetupError(Exception):
    """A problem the user must fix; reported without a traceback."""


def load_labels(path: Path) -> dict[str, list[str]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SetupError(f"cannot read labels file {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise SetupError(f"{path}: expected a JSON object")
    labels: dict[str, list[str]] = {}
    for key in LABELS:
        value = data.get(key)
        if not isinstance(value, list) or not all(isinstance(p, str) for p in value):
            raise SetupError(f"{path}: missing or invalid key '{key}' (expected a list of strings)")
        labels[key] = value
    return labels


def matches(path: str, pattern: str) -> bool:
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return path == pattern


def classify(path: str, labels: dict[str, list[str]]) -> str:
    found = [name for name in LABELS if any(matches(path, p) for p in labels[name])]
    if not found:
        return "unlabeled"
    return found[0] if len(found) == 1 else "multiple"


def tracked_files(root: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SetupError(f"git ls-files failed in {root}: {exc}") from exc
    return sorted(p for p in result.stdout.split("\0") if p)


def _tally(root: Path, labels: dict[str, list[str]], kit_mode: bool) -> tuple[list[str], dict[str, int], int]:
    counts = {name: 0 for name in (*LABELS, "multiple", "unlabeled")}
    problems: list[str] = []
    files = tracked_files(root)
    for path in files:
        kind = classify(path, labels)
        counts[kind] += 1
        if kind == "multiple":
            problems.append(f"{path}: matches more than one label")
        elif kind == "unlabeled" and kit_mode:
            problems.append(f"{path}: not labeled in kit-files.json")
    return problems, counts, len(files)


def check(root: Path, labels: dict[str, list[str]], kit_mode: bool) -> list[str]:
    return _tally(root, labels, kit_mode)[0]


def _origin_url(root: Path) -> str:
    try:
        proc = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=2,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.strip() if proc.returncode == 0 else ""


def _template_repo(root: Path) -> str:
    try:
        data = json.loads((root / ".claude" / "workflow-manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    value = data.get("template_repo") if isinstance(data, dict) else None
    return value.strip() if isinstance(value, str) else ""


def is_kit_itself(root: Path) -> bool:
    """True when root is the agentic-dev-kit repo, so destructive steps must not run."""
    if root.resolve().name == KIT_FOLDER_NAME:
        return True
    origin = _origin_url(root)
    template = _template_repo(root)
    if origin and template:
        return normalize_repo_url(origin) == normalize_repo_url(template)
    return False


def ships_list(root: Path, labels: dict[str, list[str]]) -> list[str]:
    return [p for p in tracked_files(root) if classify(p, labels) == "ships"]


def has_kit_handoff(root: Path) -> bool:
    """True while docs/HANDOFF.md is still the kit's own (first 5 lines hold the kit title)."""
    try:
        with (root / KIT_HANDOFF_PATH).open(encoding="utf-8") as handle:
            first = [handle.readline() for _ in range(5)]
    except OSError:
        return False
    return any(line.strip() == KIT_HANDOFF_TITLE for line in first)


def _unlink(path: Path) -> None:
    try:
        path.unlink()
    except PermissionError:
        path.chmod(stat.S_IWRITE)
        path.unlink()


def _rmtree_handler(func, path, _exc) -> None:  # noqa: ANN001
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _rmtree(path: Path) -> None:
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_rmtree_handler)
    else:
        shutil.rmtree(path, onerror=_rmtree_handler)


def _safe_target(root: Path, pattern: str) -> Path | None:
    """Return root/pattern, or None if it is a symlink or resolves outside root.

    Raises SetupError for absolute patterns or patterns containing '..'.
    """
    parts = pattern.replace("\\", "/").split("/")
    if Path(pattern).is_absolute() or pattern.startswith("/") or ".." in parts:
        raise SetupError(f"unsafe pattern in labels file: {pattern!r}")
    target = root / pattern.rstrip("/")
    if target.is_symlink():
        return None
    try:
        target.resolve().relative_to(root.resolve())
    except ValueError:
        return None
    return target


def _is_link(path: str | Path) -> bool:
    """True for a symlink or a Windows reparse point (junction), which is_symlink() misses on 3.10."""
    if os.path.islink(path):
        return True
    try:
        attrs = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attrs & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def _history_paths(root: Path, labels: dict[str, list[str]]) -> tuple[list[str], list[Path]]:
    """Files and folders that remove-history would delete (files in delete order, folders deepest first).

    Links (symlinks and junctions) found while walking are never followed and never
    deleted: they are skipped, so nothing outside the repo can be reached through them.
    Only paths that resolve under the repo root are returned.
    """
    if not has_kit_handoff(root):
        return [], []
    root_real = root.resolve()

    def inside(path: Path) -> bool:
        try:
            path.resolve().relative_to(root_real)
        except (ValueError, OSError):
            return False
        return True

    found: set[str] = set()
    folders: list[Path] = []
    for pattern in labels["history"]:
        target = _safe_target(root, pattern)
        if target is None:
            continue
        if pattern.endswith("/"):
            if not target.is_dir() or _is_link(target):
                continue
            folders.append(target)
            for dirpath, dirnames, filenames in os.walk(target):
                dirnames[:] = [d for d in dirnames if not _is_link(os.path.join(dirpath, d))]
                for d in dirnames:
                    sub = Path(dirpath) / d
                    if inside(sub):
                        folders.append(sub)
                for name in filenames:
                    file = Path(dirpath) / name
                    if inside(file) and not _is_link(file):
                        found.add(file.relative_to(root).as_posix())
        elif target.is_file() and not _is_link(target) and inside(target):
            found.add(pattern)
    ordered = sorted(found - {KIT_HANDOFF_PATH})
    if KIT_HANDOFF_PATH in found:
        ordered.append(KIT_HANDOFF_PATH)
    folders = sorted(set(folders), key=lambda p: len(p.parts), reverse=True)
    return ordered, folders


def list_history(root: Path, labels: dict[str, list[str]]) -> list[str]:
    """Read-only: the files remove-history would delete right now."""
    return _history_paths(root, labels)[0]


def remove_history(root: Path, labels: dict[str, list[str]]) -> list[str]:
    """Delete the kit's own history files; safe to rerun. Returns removed paths."""
    ordered, folders = _history_paths(root, labels)
    for rel in ordered:
        _unlink(root / rel)
    for folder in folders:
        try:
            folder.rmdir()
        except OSError:
            pass
    return ordered


def finish(root: Path, labels: dict[str, list[str]]) -> list[str]:
    """Delete the setup tooling, .claude/setup/ last; missing paths are skipped."""
    ordered = sorted(labels["tooling"], key=lambda p: p == ".claude/setup/")
    targets = [(pattern, _safe_target(root, pattern)) for pattern in ordered]
    removed: list[str] = []
    for pattern, target in targets:
        if target is None:
            continue
        if pattern.endswith("/"):
            if target.is_dir():
                _rmtree(target)
                removed.append(pattern)
        elif target.is_file():
            _unlink(target)
            removed.append(pattern)
    return removed


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Classify template files for /setup-repo.")
    sub = parser.add_subparsers(dest="command", required=True)
    p_check = sub.add_parser("check", help="verify every tracked file is labeled")
    p_check.add_argument("--kit", action="store_true", help="kit maintainer mode: unlabeled files are problems")
    p_check.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    p_list = sub.add_parser("list", help="list tracked files by label")
    p_list.add_argument("label", choices=["ships", "history"], help="label to list")
    p_list.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    for name, text in (("remove-history", "delete the kit's own changelog and docs history"),
                       ("finish", "delete the setup tooling, including this script")):
        p_rm = sub.add_parser(name, help=text)
        p_rm.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 2

    try:
        if args.command == "check":
            labels = load_labels(args.root / ".claude" / "setup" / "kit-files.json")
            problems, counts, total = _tally(args.root, labels, args.kit)
            for line in problems:
                print(line)
            print(
                f"{total} files: ships {counts['ships']}, history {counts['history']}, "
                f"tooling {counts['tooling']}, multiple {counts['multiple']}, "
                f"unlabeled {counts['unlabeled']}; "
                f"{len(problems)} problems"
            )
            return 1 if problems else 0
        if args.command == "list":
            labels = load_labels(args.root / ".claude" / "setup" / "kit-files.json")
            paths = ships_list(args.root, labels) if args.label == "ships" else list_history(args.root, labels)
            for path in paths:
                print(path)
            return 0
        if args.command in ("remove-history", "finish"):
            if is_kit_itself(args.root):
                print("refused: this looks like agentic-dev-kit itself", file=sys.stderr)
                return 2
            labels_path = args.root / ".claude" / "setup" / "kit-files.json"
            if args.command == "finish" and not (args.root / ".claude" / "setup").exists():
                print("already finished")
                return 0
            labels = load_labels(labels_path)
            try:
                removed = (remove_history if args.command == "remove-history" else finish)(args.root, labels)
            except OSError as exc:
                raise SetupError(f"{exc}; fix the cause and run it again") from exc
            for path in removed:
                print(f"removed {path}")
            print(f"{len(removed)} removed")
            return 0
    except SetupError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())

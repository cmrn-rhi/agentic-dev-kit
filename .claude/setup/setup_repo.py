#!/usr/bin/env python
# version: 1.0.0 | updated: 2026-12-15
"""Classify the files of the agentic-dev-kit template for /setup-repo.

Usage:
    python .claude/setup/setup_repo.py check [--kit] [--root PATH]
    python .claude/setup/setup_repo.py list ships [--root PATH]

Every tracked file is labeled by .claude/setup/kit-files.json as `ships`
(stays in repos made from the template), `history` or `tooling` (kit-only,
removed during setup). Files matching no label are `unlabeled` (the project's
own files in a new repo; a maintainer error with --kit).

Exit codes: 0 no problems, 1 problems found, 2 bad labels file, git failure
or bad arguments.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

LABELS: tuple[str, ...] = ("ships", "history", "tooling")
SETUP_DIR = Path(__file__).resolve().parent
DEFAULT_ROOT = SETUP_DIR.parents[1]
KIT_FOLDER_NAME = "agentic-dev-kit"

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
    origin = _origin_url(root)
    template = _template_repo(root)
    if origin and template:
        return normalize_repo_url(origin) == normalize_repo_url(template)
    return root.resolve().name == KIT_FOLDER_NAME


def ships_list(root: Path, labels: dict[str, list[str]]) -> list[str]:
    return [p for p in tracked_files(root) if classify(p, labels) == "ships"]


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
    p_list.add_argument("label", choices=["ships"], help="label to list")
    p_list.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="repository root")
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
            for path in ships_list(args.root, labels):
                print(path)
            return 0
    except SetupError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())

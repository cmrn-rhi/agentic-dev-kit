#!/usr/bin/env python3
# version: 1.1.0 | updated: 2026-12-17
"""Read-only SessionStart check comparing local .claude/workflow-manifest.json
against the upstream agentic-dev-kit manifest. Never modifies files.
"""

from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Resolve paths from this file, not the working directory, so the check works
# no matter which folder Claude Code was started from.
REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / ".claude" / "workflow-manifest.json"
TIMEOUT_SECONDS = 3


def parse_semver(value: str) -> tuple[int, ...]:
    parts = []
    for token in value.strip().split("."):
        try:
            parts.append(int(token))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def normalize_repo_url(url: str) -> str:
    cleaned = url.strip().rstrip("/")
    if cleaned.endswith(".git"):
        cleaned = cleaned[:-4]
    if cleaned.startswith("git@github.com:"):
        cleaned = "https://github.com/" + cleaned[len("git@github.com:") :]
    return cleaned.lower()


def is_template_repo_itself(template_repo: str) -> bool:
    if not template_repo:
        return False
    try:
        proc = subprocess.run(
            ["git", "config", "--get", "remote.origin.url"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=2,
            check=False,
            cwd=REPO_ROOT,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    if proc.returncode != 0 or not proc.stdout.strip():
        return False
    return normalize_repo_url(proc.stdout) == normalize_repo_url(template_repo)


def compare_components(local: dict, remote: dict) -> list[str]:
    local_comps = local.get("components", {})
    remote_comps = remote.get("components", {})

    updates: list[str] = []
    for name, r_info in sorted(remote_comps.items()):
        r_ver = str(r_info.get("version", "0.0.0"))
        r_upd = r_info.get("updated", "?")
        if name not in local_comps:
            updates.append(f"- {name}: NEW ({r_ver}, updated {r_upd})")
            continue
        if local_comps[name].get("skipped"):
            continue  # user skipped or kept their own copy; /sync-workflow still lists it
        l_ver = str(local_comps[name].get("version", "0.0.0"))
        if parse_semver(r_ver) > parse_semver(l_ver):
            updates.append(f"- {name}: {l_ver} -> {r_ver} (updated {r_upd})")

    retired = remote.get("retired")
    if isinstance(retired, dict):
        for name, info in sorted(retired.items()):
            if name not in local_comps:
                continue  # skipped or not, an installed retired component is reported
            replaced_by = info.get("replaced_by") if isinstance(info, dict) else None
            if isinstance(replaced_by, str) and replaced_by:
                updates.append(f"- {name}: RETIRED (replaced by {replaced_by})")
            else:
                updates.append(f"- {name}: RETIRED")
    return updates


def main() -> int:
    if not MANIFEST_PATH.is_file():
        return 0

    try:
        local = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0

    if not isinstance(local, dict) or not local.get("check_on_startup", False):
        return 0

    template_repo = (local.get("template_repo") or "").strip()
    if is_template_repo_itself(template_repo):
        return 0

    url = (local.get("template_raw_manifest_url") or "").strip()
    if not url or "<owner>" in url or "<template-repo>" in url:
        return 0

    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "agentic-dev-kit-update-check/1.0"}
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            remote = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        # Fail silently when offline, rate-limited, or unreachable.
        return 0

    try:
        updates = compare_components(local, remote)
    except Exception:  # noqa: BLE001 - an unexpected upstream shape must never break session start
        return 0

    if updates:
        repo_label = template_repo or url
        print("[Workflow update check] agentic-dev-kit has updates for this repo's .claude/ components:")
        for line in updates:
            print(line)
        print(f"Source: {repo_label}")
        print(
            "Action for Claude: Mention these updates briefly at session start and ask "
            "whether the user wants to run /sync-workflow now to review CHANGELOG.md and "
            "pull updates onto a branch for review/commit in GitHub Desktop, or defer. "
            "Do not modify .claude/ without approval."
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
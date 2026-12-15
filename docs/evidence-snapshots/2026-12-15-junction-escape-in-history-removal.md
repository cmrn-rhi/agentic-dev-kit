---
id: agentic-dev-kit:SNAP-002
date: 2026-12-15
status: guarded
status_date: 2026-12-15
title: History removal followed a Windows junction inside docs/ and deleted a file outside the repo
category: security
guardrail_type: [automated-check, unit-test]
reusable_for: [deliverable-report, adoption-rationale, training-exercise]
audience: [developers, new-hires]
related_commit: fe21537
---

# agentic-dev-kit:SNAP-002: History removal followed a Windows junction inside docs/ and deleted a file outside the repo

> **Status note:** Guarded. `_history_paths` in `.claude/setup/setup_repo.py` walks with `os.walk`, prunes symlinks and Windows reparse points (`_is_link`) before descending, and keeps only paths whose `resolve()` is inside the repo root. Covered by `test_remove_history_nested_junction_outside_untouched` and `test_symlinked_docs_outside_root_untouched` (which falls back to `mklink /J`, so it runs on Windows without symlink privilege). Found before any real use.

## Value Statement
> `/setup-repo` deletes the kit's history from a new repo; it can now only ever delete files inside that repo, even when a folder link points elsewhere.

## The "Before" (Vulnerability)
- **What happened:** `remove_history` checked only the top-level `docs/` target, then collected files with `Path.rglob("*")`. A directory junction nested inside `docs/` was descended into, and a file in the junction's target, outside the repo, was deleted.
- **Why it was non-obvious:** An earlier review round had already added confinement (absolute and `..` patterns rejected, a symlinked `docs/` skipped) and tested `docs/` itself as a junction. On Python 3.10 a junction reports `is_symlink()` as False, and `rglob` treats it as an ordinary folder, so the nested case slipped past both the code and the tests. The symlink test was skipped on the dev machine (no symlink privilege), hiding the gap further.
- **Impact if uncaught:** Permanent loss of files outside the repository on the first real `/setup-repo` run where `docs/` contained a junction.

## Turning Point & Root Cause
- **How it was caught:** The final whole-branch review (most capable model) reproduced it in a throwaway temp folder with `mklink /J`; its own dummy file outside the test repo was deleted.
- **Root cause:** The safety check was applied to the starting folder, not to every path the walk produced, and the platform's link detection (`is_symlink`) does not cover Windows junctions on Python 3.10.

## The "After" (Guardrail)
- **What changed:** `_is_link` detects symlinks and reparse points (`FILE_ATTRIBUTE_REPARSE_POINT`); `_history_paths` prunes linked folders before descending and filters every file and folder by `resolve()` under the root. `remove-history` and the new read-only `list history` share that list, so what the user confirms is exactly what is deleted.
- **Ongoing protection:** `test_remove_history_nested_junction_outside_untouched` creates a real junction to an outside folder and asserts the outside file survives; the symlink test now runs via a junction fallback instead of skipping.

## Sanitized Artifact

**Triggering input / broken state:**
```text
project-x/
  docs/HANDOFF.md            (kit handoff marker present)
  docs/superpowers/link  ->  ../outside/   (directory junction)
outside/precious.txt
```

**Expected guardrail output:**
```text
python .claude/setup/setup_repo.py list history
CHANGELOG.md
docs/decisions.tsv
docs/superpowers/specs/a.md
docs/HANDOFF.md

(nothing under docs/superpowers/link/ is listed or removed; outside/precious.txt survives)
```

**Training question:**
Why is checking the folder you start deleting from not enough to keep a recursive delete inside a directory, and what has to be checked instead?

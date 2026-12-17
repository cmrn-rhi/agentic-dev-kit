# Rename `/resume` to `/warm-up` and retire components Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rename the kit's session opener to `/warm-up`, and let the kit declare retired components so projects are told and `/sync-workflow` can remove them.

**Architecture:** A top-level `retired` object in `.claude/workflow-manifest.json` is read by `compare_components` (startup check) and by `/sync-workflow` (instructions). Kit-only tests in `.claude/setup/tests/` guard the manifest and command names.

**Tech Stack:** Python 3.10 stdlib, `unittest`; Markdown command files.

**Spec:** `docs/superpowers/specs/2026-12-17-warm-up-rename-design.md`

## Global Constraints

- Read and write UTF-8 explicitly; keep LF in files the index stores as LF.
- Never run `git commit`/`git push`: each "Commit" step means stop and draft a message for the user to commit in GitHub Desktop (type `feat`/`chore`/`docs`, scope `workflow` optional).
- No version bumps (D011): `commands/warm-up` is `1.0.0`, `updated` `2026-12-17`.
- Dated records keep `/resume`: `docs/superpowers/`, `docs/evidence-snapshots/`, `docs/kit-reports/`, `docs/decisions.tsv`.
- Retired entry shape: `{"replaced_by": "<key>" (optional), "since": "YYYY-MM-DD", "files": [<paths>]}`.
- Test commands: `python -W error -m unittest discover -s <dir>` for `.claude/setup/tests`, `.claude/scripts/tests`, `.claude/skills/decision-log/tests`.

## Review Focus

- Upstream manifest with `retired` but no `components` key, or `retired` not a dict, or an entry not a dict: the startup check must stay silent about retirements, never crash (Task 1 tests).
- A retired component the user marked `"skipped": true` locally (kept their own copy): still reported, since the name collision is the point (Task 1 test).
- `/sync-workflow` must not delete a retired file outside `.claude/` or a project-owned one, even if listed (Task 2 text).
- Grep after the rename must find no stray `/resume` outside dated records (Task 3 verification).
- A future skill folder named like a built-in (e.g. `review`) must fail the name test (Task 2 test covers skills too).

---

### Task 1: Report retired components in the update check

**Files:**
- Modify: `.claude/scripts/check_workflow_updates.py` (`compare_components`, printed heading in `main`)
- Test: `.claude/scripts/tests/test_check_workflow_updates.py`

**Interfaces:**
- Produces: `compare_components(local: dict, remote: dict) -> list[str]` also returns lines `- <key>: RETIRED (replaced by <replaced_by>)`, or `- <key>: RETIRED` when no `replaced_by`.

- [ ] **Step 1: Write failing tests** in `CompareComponentsTests`:
  - `test_retired_installed_reported`: local `{"components": {"commands/resume": {"version": "1.0.0"}}}`, remote `{"components": {}, "retired": {"commands/resume": {"replaced_by": "commands/warm-up", "since": "2026-12-17", "files": [".claude/commands/resume.md"]}}}` → result `== ["- commands/resume: RETIRED (replaced by commands/warm-up)"]`.
  - `test_retired_without_replacement`: same, no `replaced_by` → `["- commands/resume: RETIRED"]`.
  - `test_retired_not_installed_silent`: local `{"components": {}}` → `[]`.
  - `test_retired_skipped_still_reported`: local entry has `"skipped": True` → one RETIRED line.
  - `test_retired_not_a_dict_ignored`: local has `x`; remote `{"components": {}, "retired": ["x"]}` → `[]`.
  - `test_retired_entry_not_a_dict_has_no_replacement`: local has `x`; remote `retired` `{"x": "oops"}` → `["- x: RETIRED"]`.
  - `test_remote_without_components`: local has `commands/resume`; remote is only `{"retired": {...valid entry...}}` → only the RETIRED line.
- [ ] **Step 2: Run** `python -W error -m unittest discover -s .claude/scripts/tests` → the new tests FAIL.
- [ ] **Step 3: Implement** in `compare_components`: after the existing loop, if `remote.get("retired")` is a dict, for each sorted key in local components append the line; `replaced_by` read only when the entry is a dict and the value is a non-empty string. Change the heading in `main` to `"[Workflow update check] agentic-dev-kit has updates for this repo's .claude/ components:"`.
- [ ] **Step 4: Run** the same command → OK.
- [ ] **Step 5: Commit** (draft): `feat(workflow): report retired kit components at startup`.

### Task 2: Manifest `retired`, kit guard tests, `/sync-workflow` instructions, and the rename

The rename and the manifest change must land together, or the guard tests fail.

**Files:**
- Rename: `.claude/commands/resume.md` → `.claude/commands/warm-up.md` (`git mv`)
- Modify: `.claude/workflow-manifest.json`, `.claude/setup/kit-files.json`, `.claude/commands/sync-workflow.md` (steps 3–4)
- Test: `.claude/setup/tests/test_setup_repo.py` (new class `KitNamesTests`; fix line ~203 `resume.md` → `warm-up.md`)

**Interfaces:**
- Consumes: Task 1's line format (shown by `/sync-workflow` text only).
- Produces: manifest keys `components["commands/warm-up"]` and `retired["commands/resume"]`.

- [ ] **Step 1: Write failing tests** in `KitNamesTests` (module constants in the test file):
  - `BUILT_IN_COMMANDS = {"add-dir", "agents", "bug", "clear", "compact", "config", "context", "cost", "doctor", "exit", "export", "feedback", "help", "hooks", "ide", "init", "install-github-app", "login", "logout", "mcp", "memory", "model", "permissions", "plugin", "pr-comments", "release-notes", "resume", "review", "rewind", "security-review", "status", "statusline", "terminal-setup", "todos", "upgrade", "usage", "vim"}` with a comment: extend when Claude Code adds commands.
  - `EVER_SHIPPED = {"commands/resume", "commands/warm-up", "commands/wrap-up", "commands/sync-workflow", "templates/handoff", "scripts/check-workflow-updates", "skills/evidence-snapshots", "skills/decision-log", "skills/kit-report"}`.
  - `test_no_command_or_skill_uses_built_in_name`: stems of `.claude/commands/*.md` and names of dirs in `.claude/skills/` ∩ `BUILT_IN_COMMANDS` == empty set.
  - `test_retired_not_current_and_files_gone`: for each `retired` key: not in `components`; each of its `files` does not exist under the kit root; `since` matches `\d{4}-\d{2}-\d{2}`.
  - `test_every_shipped_component_current_or_retired`: `set(components) | set(retired) == EVER_SHIPPED` and `set(components).isdisjoint(retired)`.
- [ ] **Step 2: Run** `python -W error -m unittest discover -s .claude/setup/tests` → the three new tests FAIL (built-in `resume`; no `retired`; `commands/warm-up` missing).
- [ ] **Step 3: Implement:**
  - `git mv .claude/commands/resume.md .claude/commands/warm-up.md`; in it, set `description` to `Warm up a session in Plan mode by reading CLAUDE.md, the active HANDOFF.md, and current Git state.` and update the version comment's date to `2026-12-17` (version stays `1.0.0`); replace "Resume work cleanly" with "Warm up cleanly".
  - Manifest: replace the `commands/resume` component with `commands/warm-up` (`1.0.0`, `2026-12-17`, `[".claude/commands/warm-up.md"]`); add top-level `"retired": {"commands/resume": {"replaced_by": "commands/warm-up", "since": "2026-12-17", "files": [".claude/commands/resume.md"]}}` after `components`.
  - `kit-files.json`: path `resume.md` → `warm-up.md`; test file line ~203 likewise.
  - `sync-workflow.md` step 3: add a bullet: components in the upstream `retired` that are in the local manifest's `components` are listed in a group "retired upstream" (component, replaced by, which of its `files` exist locally); never pre-selected; the "nothing is newer" stop also requires this group to be empty. Step 4: add a bullet: for each retired component the user approves, delete only its listed `files` that are under `.claude/` and not project-owned (report others), remove its entry from the local manifest's `components`, and if `replaced_by` is not installed, offer to sync it.
- [ ] **Step 4: Run** all three test suites and `python .claude/setup/setup_repo.py check --kit` → OK, 0 problems.
- [ ] **Step 5: Commit** (draft): `feat(workflow): rename /resume to /warm-up; retire old key`.

### Task 3: Rename the command everywhere it is described

**Files:**
- Modify: `.claude/commands/wrap-up.md` (`/resume` → `/warm-up`), `.claude/setup/setup-reference.md` (2 mentions), `.claude/setup/adopt-repo.md` (item 4 list `resume` → `warm-up`), `CLAUDE.md` (Session commands line), `README.md` (lines ~16, 31, 65; table path `warm-up.md`), `CHANGELOG.md`.

- [ ] **Step 1: Replace** each mention. `README.md` line ~65 becomes `/warm-up` (or `/warm-up <subproject>`). Do not touch dated records (Global Constraints).
- [ ] **Step 2: CHANGELOG** in the `[1.0.0]` section: append to the `commands/resume` Added line ` Renamed to commands/warm-up (2026-12-17).`; add `- commands/warm-up (1.0.0): the session opener, renamed from /resume, which Claude Code's built-in /resume can take over. (kit report spec-curation-scripts KR-001)` and `- workflow-manifest.json gains a retired section: the startup check reports retired components a project still has, and /sync-workflow offers to delete their files. Kit tests guard built-in command names and retired entries.`
- [ ] **Step 3: Verify** `grep -rn "resume" --exclude-dir=.git --exclude-dir=__pycache__ . | grep -v -e "docs/superpowers/" -e "docs/evidence-snapshots/" -e "docs/kit-reports/" -e "docs/decisions.tsv" -e "docs/HANDOFF.md"` → only the manifest `retired` entry, the guard test constants, the CHANGELOG history lines, and English uses of "resume" (none expected). Run all three suites → OK.
- [ ] **Step 4: Inbox:** set KR-001, KR-002, KR-003 rows in `docs/kit-reports/inbox/README.md` to `fixed`; resolution filled after the user commits.
- [ ] **Step 5: Commit** (draft): `docs(workflow): describe /warm-up everywhere`.

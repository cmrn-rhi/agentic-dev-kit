<!-- version: 1.0.0 | updated: 2026-12-15 -->
# Hand-off: agentic-dev-kit

**Last updated:** 2026-12-15 | **Commit:** `fe21537` | **Pending commit:** `no`
**Branch:** `main`
**Active design / plan:** `none` (`/setup-repo` + `adopt-repo` done: `docs/superpowers/specs/2026-12-15-setup-repo-design.md`, plan `docs/superpowers/plans/2026-12-15-setup-repo.md`)
**Current stage:** `v1.0.0 pre-release: core commands, decision-log skill, /setup-repo and adopt-repo built; first real setup run next`

## Objective Status
- Tests: setup `26 passed` (`python -W error -m unittest discover -s .claude/setup/tests`); update check `3 passed` (`.claude/scripts/tests`); decision-log `48 passed` (`.claude/skills/decision-log/tests`). `setup_repo.py check --kit`: 0 problems.
- Quality / strict gates: `N/A`
- Open Evidence Snapshots (`detected` / `fixed`): `none` (guarded: agentic-dev-kit:SNAP-001, SNAP-002)
- Decision log: latest `D011`, open `0` (`docs/decisions.tsv`, checker 0 errors)
- Upstream: `origin/main` at `1df431d`; `bce8696..fe21537` not yet pushed. Versions stay 1.0.0 until the first stable release (D011).

## Stage Checklist
- [x] Review kit; harden update check and `/sync-workflow`
- [x] `docs/` layout; commands read paths from `CLAUDE.md`; superpowers enabled
- [x] `decision-log` skill: spec, plan, checker + tests, conversion, kit wiring
- [x] `/setup-repo` + `adopt-repo` (D007–D010): kit file labels, guarded removal, shared reference, README guides, update check honours `"skipped"`
- [ ] First real `/setup-repo` run in a throwaway repo made with "Use this template" (only hand-run so far)
- [ ] Report-back system: lets project repos write issue reports to bring back to the kit (not yet designed)
- [ ] Legend/specification skill: human-readable glossary for every file the kit's tools create
- [ ] Choose a LICENSE for agentic-dev-kit (user to decide)

## Next 1–3 Actions (Start Here)
1. Push `main` in GitHub Desktop, then create a throwaway repo with **Use this template**, open Claude Code there and run `/setup-repo` for real (single project, fake answers). Note anything a fresh session misreads in `.claude/commands/setup-repo.md` or `.claude/setup/setup-reference.md`; delete the repo afterwards.
2. Brainstorm the report-back system (superpowers:brainstorming): how a project repo's agent writes an issue report about a kit tool that the user carries back here. Distinct from Evidence Snapshots, which are project-specific.
3. Later, in `spec-curation-scripts`: `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md` (first real adopt; it uses `doc/`, has its own `evidence-snapshots` skill, two decision-log formats); then fix `linkml_profile_script/assign_nodes.py` (its D92 check reads the design doc).

## Recent Session Notes (keep last 3–5 only)
- **2026-12-15 (setup-repo):** Designed and built `/setup-repo` + `adopt-repo` via subagent-driven development, one GitHub Desktop commit per task (`bce8696`..`fe21537`). Final review caught a junction escape in history removal (SNAP-002, fixed) and an every-session update nag for kept/skipped components (D010). Deferred minors, left by the final review's triage: OneDrive placeholders count as links (safe skip); removal doesn't announce skipped links; rerun re-asks name/layout.
- **2026-12-15:** Built `decision-log` skill (`d51de38`, `42df5ab`). Six minor review findings deferred: empty header names, `D76` vs `D076`, spreadsheet-quoted cells, ASCII-output wording, test `__pycache__`, `decision-log.json` not named in `/sync-workflow`'s protected list.
- **2026-12-15:** Gotcha: on this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); `python3` is the Microsoft Store stub, so hooks use `python`. Python 3.10: `Path.is_symlink()` is False for directory junctions.

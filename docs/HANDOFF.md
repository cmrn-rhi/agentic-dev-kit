<!-- version: 1.0.0 | updated: 2026-12-15 -->
# Hand-off: agentic-dev-kit

**Last updated:** 2026-12-15 | **Commit:** `ff0370d` | **Pending commit:** `no`
**Branch:** `main`
**Active design / plan:** `none` (kit-report done: `docs/superpowers/specs/2026-12-15-kit-report-design.md`, plan `docs/superpowers/plans/2026-12-15-kit-report.md`)
**Current stage:** `v1.0.0 pre-release: core commands, decision-log, /setup-repo, adopt-repo and kit-report built; first real setup trial next`

## Objective Status
- Tests: setup `28 passed` (`python -W error -m unittest discover -s .claude/setup/tests`); update check `3 passed` (`.claude/scripts/tests`); decision-log `48 passed` (`.claude/skills/decision-log/tests`). `setup_repo.py check --kit`: 0 problems.
- Quality / strict gates: `N/A`
- Open Evidence Snapshots (`detected` / `fixed`): `none` (guarded: agentic-dev-kit:SNAP-001, SNAP-002)
- Decision log: latest `D013`, open `0` (`docs/decisions.tsv`, checker 0 errors)
- Upstream: check with `git status -sb` (at writing, `ff0370d` was unpushed). Versions stay 1.0.0 until the first stable release (D011).

## Stage Checklist
- [x] Review kit; harden update check and `/sync-workflow`
- [x] `docs/` layout; commands read paths from `CLAUDE.md`; superpowers enabled
- [x] `decision-log` skill: spec, plan, checker + tests, conversion, kit wiring
- [x] `/setup-repo` + `adopt-repo` (D007–D010)
- [x] Report-back system: `kit-report` skill, kit-only inbox + issue form, `Kit reports:` line, command wiring (D012); `/resume` trailing-hash rule (D013)
- [ ] First real `/setup-repo` run in a throwaway repo made with "Use this template", also exercising `kit-report`
- [ ] `/setup-repo` question: may Claude commit, or does the user commit? Record it in CLAUDE.md's Git line and make `/wrap-up` follow it (user idea, not yet designed)
- [ ] Legend/specification skill: human-readable glossary for every file the kit's tools create
- [ ] Choose a LICENSE for agentic-dev-kit (user to decide)

## Next 1–3 Actions (Start Here)
1. Push `main`. Check https://github.com/cmrn-rhi/agentic-dev-kit/issues/new?template=kit-report.yml shows the Report + Anything else boxes. Then create a throwaway repo with **Use this template**, open Claude Code there, run `/setup-repo` (single project, fake answers). Write a kit report there for anything that confuses it, and try both routes: a pull request into `docs/kit-reports/inbox/` and the issue form. Bring the reports back here; delete the repo afterwards.
2. Brainstorm the commit-permission setup question (superpowers:brainstorming): how `/setup-repo` asks, what CLAUDE.md records, and how `/wrap-up` and the other commands change.
3. Later, in `spec-curation-scripts`: `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md` (first real adopt; it uses `doc/`, has its own `evidence-snapshots` skill, two decision-log formats); then fix `linkml_profile_script/assign_nodes.py` (its D92 check reads the design doc).

## Recent Session Notes (keep last 3–5 only)
- **2026-12-15 (kit-report):** Designed and built the report-back system (D012) via subagent-driven development, one GitHub Desktop commit per task (`f431fb4`..`ff0370d`). User simplified the issue form to one box with the `bug` label. Final review caught a stale inbox rule from that change (fixed before use). `/resume` no longer flags the wrap-up commit (D013). Kit fixes don't sync before the stable release; test in fresh trial repos (D011 note).
- **2026-12-15 (setup-repo):** Built `/setup-repo` + `adopt-repo` (`bce8696`..`fe21537`). Junction escape in history removal fixed (SNAP-002). Deferred minors: OneDrive placeholders count as links; removal doesn't announce skipped links; rerun re-asks name/layout.
- **2026-12-15:** Built `decision-log` skill (`d51de38`, `42df5ab`). Six minor review findings deferred: empty header names, `D76` vs `D076`, spreadsheet-quoted cells, ASCII-output wording, test `__pycache__`, `decision-log.json` not named in `/sync-workflow`'s protected list.
- **2026-12-15:** Gotcha: on this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); `python3` is the Microsoft Store stub, so hooks use `python`. Python 3.10: `Path.is_symlink()` is False for directory junctions.

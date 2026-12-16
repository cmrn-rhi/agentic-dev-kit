<!-- version: 1.0.0 | updated: 2026-12-15 -->
# Hand-off: agentic-dev-kit

**Last updated:** 2026-12-16 | **Commit:** `53a662d` | **Pending commit:** `yes`
**Branch:** `main`
**Active design / plan:** `none` (kit-report done: `docs/superpowers/specs/2026-12-15-kit-report-design.md`, plan `docs/superpowers/plans/2026-12-15-kit-report.md`)
**Current stage:** `v1.0.0 pre-release: core commands, decision-log, /setup-repo, adopt-repo and kit-report built; first setup trial done and its 3 kit reports fixed`

## Objective Status
- Tests: setup `28 passed` (`python -W error -m unittest discover -s .claude/setup/tests`); update check `3 passed` (`.claude/scripts/tests`); decision-log `48 passed` (`.claude/skills/decision-log/tests`). `setup_repo.py check --kit`: 0 problems.
- Quality / strict gates: `N/A`
- Open Evidence Snapshots (`detected` / `fixed`): `none` (guarded: agentic-dev-kit:SNAP-001, SNAP-002)
- Decision log: latest `D015`, open `0` (`docs/decisions.tsv`, checker 0 errors)
- Upstream: check with `git status -sb` . Versions stay 1.0.0 until the first stable release (D011).

## Stage Checklist
- [x] Review kit; harden update check and `/sync-workflow`
- [x] `docs/` layout; commands read paths from `CLAUDE.md`; superpowers enabled
- [x] `decision-log` skill: spec, plan, checker + tests, conversion, kit wiring
- [x] `/setup-repo` + `adopt-repo` (D007–D010)
- [x] Report-back system: `kit-report` skill, kit-only inbox + issue form, `Kit reports:` line, command wiring (D012); `/resume` trailing-hash rule (D013)
- [x] First real `/setup-repo` trial (adk-trial-1): KR-001..003 received by PR #1 and fixed (D014, D015)
- [ ] `/setup-repo` question: may Claude commit, or does the user commit? Record it in CLAUDE.md's Git line and make `/wrap-up` follow it (user idea, not yet designed)
- [ ] Legend/specification skill: human-readable glossary for every file the kit's tools create
- [ ] Choose a LICENSE for agentic-dev-kit (user to decide)

## Next 1–3 Actions (Start Here)
1. Start using the kit on real repos; leave fine tuning until then. First: in `spec-curation-scripts`, `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md` (it uses `doc/`, has its own `evidence-snapshots` skill, two decision-log formats); then fix `linkml_profile_script/assign_nodes.py` (its D92 check reads the design doc).
2. When convenient: brainstorm the commit-permission setup question (how `/setup-repo` asks, what CLAUDE.md records, how `/wrap-up` follows it).
3. After this commit lands, put its hash in the inbox index `resolution` column for KR-001..003.

## Recent Session Notes (keep last 3–5 only)
- **2026-12-16 (trial fixes):** Trial repo adk-trial-1 sent KR-001..003 by PR #1; the duplicate issue-form submission is to be closed by the user. Fixed: license is now an FYI with links and commit order (D015); report files are named `<date>_<source>_<id>_<slug>.md` from the start (D014); the issue form takes an attached file. User wants speed now: one commit, no further fine tuning until real use.
- **2026-12-15 (kit-report):** Designed and built the report-back system (D012) via subagent-driven development, one GitHub Desktop commit per task (`f431fb4`..`ff0370d`). User simplified the issue form to one box with the `bug` label. Final review caught a stale inbox rule from that change (fixed before use). `/resume` no longer flags the wrap-up commit (D013). Kit fixes don't sync before the stable release; test in fresh trial repos (D011 note).
- **2026-12-15 (setup-repo):** Built `/setup-repo` + `adopt-repo` (`bce8696`..`fe21537`). Junction escape in history removal fixed (SNAP-002). Deferred minors: OneDrive placeholders count as links; removal doesn't announce skipped links; rerun re-asks name/layout.
- **2026-12-15:** Built `decision-log` skill (`d51de38`, `42df5ab`). Six minor review findings deferred: empty header names, `D76` vs `D076`, spreadsheet-quoted cells, ASCII-output wording, test `__pycache__`, `decision-log.json` not named in `/sync-workflow`'s protected list.
- **2026-12-15:** Gotcha: on this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); `python3` is the Microsoft Store stub, so hooks use `python`. Python 3.10: `Path.is_symlink()` is False for directory junctions.

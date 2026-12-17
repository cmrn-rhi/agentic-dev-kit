<!-- version: 1.0.0 | updated: 2026-12-15 -->
# Hand-off: agentic-dev-kit

**Last updated:** 2026-12-17 | **Commit:** `b990066` | **Pending commit:** `no`
**Branch:** `main`
**Active design / plan:** `none` (last: `docs/superpowers/specs/2026-12-17-warm-up-rename-design.md`, plan `docs/superpowers/plans/2026-12-17-warm-up-rename.md`)
**Current stage:** `1.1.0: first real adoption (spec-curation-scripts) done; its 3 kit reports fixed; components now versioned on every change (D016)`

## Objective Status
- Tests: setup `31 passed` (`python -W error -m unittest discover -s .claude/setup/tests`); update check `10 passed` (`.claude/scripts/tests`); decision-log `56 passed` (`.claude/skills/decision-log/tests`). `setup_repo.py check --kit`: 0 problems.
- Quality / strict gates: `N/A`
- Open Evidence Snapshots (`detected` / `fixed`): `none` (guarded: agentic-dev-kit:SNAP-001, SNAP-002, SNAP-003)
- Decision log: latest `D019`, open `0`, proposed `0` (`docs/decisions.tsv`, checker 0 errors)
- Upstream: check with `git status -sb`. Every change to a shipped component bumps its version in the manifest and the file header, with a CHANGELOG entry (D016).

## Stage Checklist
- [x] Review kit; harden update check and `/sync-workflow`
- [x] `docs/` layout; commands read paths from `CLAUDE.md`; superpowers enabled
- [x] `decision-log` skill: spec, plan, checker + tests, conversion, kit wiring
- [x] `/setup-repo` + `adopt-repo` (D007–D010)
- [x] Report-back system: `kit-report` skill, kit-only inbox + issue form (D012); trailing-hash rule (D013)
- [x] First setup trial (adk-trial-1, since deleted): KR-001..003 fixed (D014, D015)
- [x] First real adoption (spec-curation-scripts): KR-001..003 fixed in `b990066`: `/resume` → `/warm-up` + manifest `retired` section (D017), `proposed` status with status-aware `supersedes` (D018), independent conversion review (D019); versions to 1.1.0 (D016)
- [ ] `/setup-repo` question: may Claude commit, or does the user commit? Record it in CLAUDE.md's Git line and make `/wrap-up` follow it (user idea, not yet designed)
- [ ] Legend/specification skill: human-readable glossary for every file the kit's tools create
- [ ] Choose a LICENSE for agentic-dev-kit (user to decide)

## Next 1–3 Actions (Start Here)
1. In `spec-curation-scripts`, run `/sync-workflow` to pull the 1.1.0 components (`commands/warm-up` shows as NEW; decision-log, wrap-up, sync-workflow, update check as 1.0.0 → 1.1.0). Then move its separate drafts TSV into its decision log as `proposed` rows (the reason for KR-002), and check the checker passes.
2. Keep using the kit on real work; file kit reports as problems come up.
3. When convenient: brainstorm the commit-permission setup question (how `/setup-repo` asks, what CLAUDE.md records, how `/wrap-up` follows it).

## Recent Session Notes (keep last 3–5 only)
- **2026-12-17 (adoption fixes):** spec-curation-scripts adopted the kit and sent KR-001..003 (route `direct`, committed by the owner). Fixed natively from a short design + plan; the final fresh review caught a dropped proposal reviving its `supersedes` (SNAP-003). The user rejected a "use `related`" fix as misrepresenting proposals; the agreed design keeps `supersedes` honest and the checker reads the row's status. Deferred minors: `/sync-workflow` doesn't mark a retired component the project kept as `"skipped"` (its own copy) and re-reports a declined removal every session; its commit draft omits removed retired components.
- **2026-12-16 (trial fixes):** adk-trial-1 sent KR-001..003 by PR #1. License became an FYI with links and commit order (D015); report files named `<date>_<source>_<id>_<slug>.md` (D014); the issue form takes an attached file.
- **2026-12-15 (kit-report):** Built the report-back system (D012) via subagent-driven development (`f431fb4`..`ff0370d`). Final review caught a stale inbox rule. `/warm-up` (then `/resume`) no longer flags the wrap-up commit (D013).
- **2026-12-15 (deferred minors, setup-repo + decision-log):** OneDrive placeholders count as links; history removal doesn't announce skipped links; rerun re-asks name/layout. Decision-log: empty header names, `D76` vs `D076`, spreadsheet-quoted cells, ASCII-output wording, test `__pycache__`, `decision-log.json` not in `/sync-workflow`'s protected list.
- **2026-12-15 (gotchas):** On this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); `python3` is the Microsoft Store stub, so hooks use `python`. Python 3.10: `Path.is_symlink()` is False for directory junctions. Files are stored LF in the index; working copies may be CRLF (warnings are harmless).

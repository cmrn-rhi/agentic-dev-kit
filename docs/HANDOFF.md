<!-- version: 1.0.0 | updated: 2026-12-15 -->
# Hand-off: agentic-dev-kit

**Last updated:** 2026-12-15 | **Commit:** `42df5ab` | **Pending commit:** `no`
**Branch:** `main`
**Active design / plan:** `none` (decision-log design and plan are done; `/setup-repo` not yet designed)
**Current stage:** `v1.0.0 pre-release: core commands + decision-log skill built; /setup-repo next`

## Objective Status
- Tests: `decision-log checker: 48 passed, 0 failed` (`python -m unittest discover -s .claude/skills/decision-log/tests`); update-check script has no automated tests (manually tested against fake upstreams)
- Quality / strict gates: `N/A`
- Open Evidence Snapshots (`detected` / `fixed`): `none` (1 guarded: agentic-dev-kit:SNAP-001)
- Decision log: latest `D006`, open `0` (`docs/decisions.tsv`, checker 0 errors)
- Upstream: not pushed; raw manifest URL returns 404 until first push

## Stage Checklist
- [x] Review kit; harden update check (cwd-independent, never crashes) and `/sync-workflow` (byte-exact downloads, `settings.json` protected)
- [x] `docs/` layout; commands read paths from `CLAUDE.md`; superpowers enabled; `.superpowers/` ignored
- [x] `decision-log` skill: spec, plan, checker + 48 tests, conversion procedure, kit wiring, final review fixes
- [ ] Choose a LICENSE for agentic-dev-kit (user to decide; remind when `/setup-repo` starts)
- [ ] `/setup-repo` command: layout question (label multi-subproject as "monorepo"), fill `CLAUDE.md`, create HANDOFF, replace kit README/CHANGELOG/HANDOFF/decision log, ask license
- [ ] Legend/specification skill: human-readable glossary for every file the kit's tools create
- [ ] First push to GitHub; re-test the startup update check against the live URL

## Next 1–3 Actions (Start Here)
1. Brainstorm `/setup-repo` (superpowers:brainstorming). First check in with the user on how single-project vs monorepo is explained (when it makes sense, when not, trade-offs); user's rule: monorepo only for interrelated modules that use each other's inputs/outputs and will likely be chained. Remind them to choose the kit's LICENSE.
2. `/setup-repo` must also remove this kit's own `docs/HANDOFF.md`, `docs/decisions.tsv`, `docs/evidence-snapshots/` and `docs/superpowers/` from repos created from the template.
3. Later, separate session in `spec-curation-scripts`: adopt the kit, convert both decision logs, fix `linkml_profile_script/assign_nodes.py` (its D92 check reads the design doc).

## Recent Session Notes (keep last 3–5 only)
- **2026-12-15:** Built `decision-log` skill (`d51de38`, `42df5ab`). Checker exits 3 for logs not yet converted (master_schema log → exit 3). Six minor review findings deferred: empty header names, `D76` vs `D076`, spreadsheet-quoted cells, ASCII-output wording, test `__pycache__`, `decision-log.json` not named in `/sync-workflow`'s protected list.
- **2026-12-15:** Gotcha: on this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); `python3` is the Microsoft Store stub, so hooks use `python`.

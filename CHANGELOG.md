# Changelog

All notable changes to `agentic-dev-kit` commands, skills, scripts, and templates
are documented here. Downstream repositories can inspect this file before pulling
updates via `/sync-workflow`.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and each component uses Semantic Versioning in `.claude/workflow-manifest.json`.

## [1.0.0] - 2026-12-15

### Added
- `commands/resume` (`1.0.0`): Plan-mode session opener supporting `single` and `multi-subproject` layouts.
- `commands/wrap-up` (`1.0.0`): Session checkpoint/closeout with Git hygiene, decision log prompt, Evidence Snapshot trigger, adaptive GitHub Desktop commit drafting, and `/compact` vs `/clear` guidance.
- `commands/sync-workflow` (`1.0.0`): Interactive updater for previewing `CHANGELOG.md` and syncing selected `.claude/` components from `agentic-dev-kit`.
- `templates/handoff` (`1.0.0`): Compact `HANDOFF.template.md` using objective status metrics instead of percentages.
- `scripts/check-workflow-updates` (`1.0.0`): Opt-in, read-only `SessionStart` hook (`check_workflow_updates.py`) that alerts on newer upstream versions and stays silent offline, on unexpected upstream data, or inside `agentic-dev-kit` itself. Registered in `.claude/settings.json` via `$CLAUDE_PROJECT_DIR`, so it runs from any working folder; `settings.json` is project-owned and never overwritten by `/sync-workflow`.
- `skills/decision-log` (`1.0.0`): TSV decision log format (12 columns read by header name, `supersedes`/`related` links, `notes_editable`), restate-and-supersede rule, stdlib read-only checker with `--current`/`--open` views and tests, and reviewed conversion of existing TSV and design-doc logs. `/wrap-up` and `/resume` use it; the default `Decision log` path is now `docs/decisions.tsv`.
- `skills/evidence-snapshots` (`1.0.0`): Two-mode Capture and Roll-Up skill with versioned `metadata` frontmatter and `references/snapshot-schema.md`.
- Kit-only intake for kit reports: `docs/kit-reports/inbox/` and the "Kit report" issue form (`.github/ISSUE_TEMPLATE/kit-report.yml`). `.github/` is labelled `history` in `kit-files.json`, so `/setup-repo` removes it; neither is in the manifest, so neither syncs to projects.
- `skills/kit-report` (`1.0.0`): Writes a sanitized report about a kit tool problem (component, version, file blob hashes) to the `Kit reports:` folder from `CLAUDE.md` (default `docs/kit-reports/`), for submission to agentic-dev-kit by pull request or issue form. Never opens pull requests or issues, and never writes reports inside the kit itself.
- Root `CLAUDE.md` gains a `Kit reports:` line (default `docs/kit-reports/`), filled in by `/setup-repo` and recorded with the docs-folder choice by `adopt-repo`.
- Kit reports wired into the commands: `/wrap-up` gains a kit-report check (skipped in the kit), `/resume` reports how many kit reports are not yet submitted, and `/sync-workflow` treats the kit reports folder as project-owned. `/resume` also now treats a recorded hash that trails `HEAD` by one wrap-up-only commit as expected, not a discrepancy.
- Commands read handoff and decision-log paths from `CLAUDE.md`, so each repo's own folder convention wins; defaults use `docs/` (design docs and plans in superpowers' `docs/superpowers/specs/` and `plans/`).
- `.claude/settings.json` enables the superpowers plugin; `.gitignore` ignores its `.superpowers/` working folder.
- Root `CLAUDE.md`, `README.md`, and `.gitignore` templates with Conventional Commits + curation types and non-ambiguous scope conventions.
- `/setup-repo` command and `adopt-repo` instructions for setting up a new repo from the template or adopting the kit in an existing one. Both are kit-only (not in `workflow-manifest.json`); `/setup-repo` removes itself and `.claude/setup/` when finished.
- `.claude/setup/kit-files.json` (labels every kit file `ships`, `history` or `tooling`) and `setup_repo.py` (check, list, remove-history, finish) with unit tests.
- Components skipped or kept during adoption are recorded in `workflow-manifest.json` at the kit's version with `"skipped": true`. The startup update check ignores them; `/sync-workflow` lists them separately ("skipped locally; newer upstream") so you can opt in, and clears the mark when you sync one.
- `setup_repo.py list history` prints the files `remove-history` would delete; `/setup-repo` shows them for confirmation. `remove-history` never follows symlinks or junctions.
- README: Commands, Starting a new repository, and Adopting the kit in an existing repository sections.

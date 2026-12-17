# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this repo is

<!-- 2–4 sentences describing the repository's purpose.
     If multi-subproject, include a compact table of subprojects and their current state. -->

## Workflow conventions

- **Layout:** `single` <!-- change to `multi-subproject` if applicable -->
- **Session handoff:** `docs/HANDOFF.md` (`single`) or `<subproject>/docs/HANDOFF.md` (`multi-subproject`). Keep under ~80 lines; this tracks current operational state and is distinct from dated design docs and plans.
- **Design docs & plans:** `docs/superpowers/specs/` and `docs/superpowers/plans/` (`single`), or the same folders under `<subproject>/docs/` (`multi-subproject`), using superpowers' dated file names. `.superpowers/` is the plugin's working folder and is gitignored: copy any mockup worth keeping into the design's folder and link it from the design.
- **Session commands:** Start sessions in Plan mode with `/warm-up`; end or checkpoint with `/wrap-up`; pull upstream `.claude/` updates with `/sync-workflow`.
- **Decision log:** `docs/decisions.tsv` <!-- or `<subproject>/docs/decisions.tsv`, or `none`; format: `decision-log` skill -->
- **Kit reports:** `docs/kit-reports/` <!-- reports about kit tools, written by the kit-report skill; one folder per repo -->
- **Git & GitHub Desktop:** Never run `git commit` or `git push`. Commits are reviewed and executed by the human in GitHub Desktop. `/wrap-up` drafts the Summary and Description.
- **Commit style (Conventional Commits + curation types):**
  - Format: `<type>(<scope>): <imperative summary>` (target ≤ 50 chars, max 72).
  - Allowed types:
    - `feat` — new capability or script behavior
    - `fix` — bug fix or guardrail fix
    - `data` — manual curated edits to source-of-truth data files
    - `derived` — script-generated derived updates committed separately from manual edits
    - `test` — adding or updating tests
    - `refactor` — code restructuring with no behavior change
    - `docs` — README, design docs, decision logs, `HANDOFF.md`, Evidence Snapshots
    - `chore` — dependencies, CI, `.claude/` workflow/skill updates
  - **Scope rule:**
    - In `single` repos, `(<scope>)` is optional (omit unless a module name helps).
    - In `multi-subproject` repos, **always include `(<scope>)`** on every commit using the exact non-ambiguous hyphenated name from the Scope glossary below, so commit history stays clear after branches are merged and deleted. Include `Subproject: <folder>/` in the Description when helpful.

### Scope glossary (multi-subproject repos)

| Scope | Path / meaning |
| --- | --- |
| `workflow` | `.claude/` commands, skills, templates, root `CLAUDE.md` |
| `repo` | Root-level repository files (`.gitignore`, root `README.md`, etc.) |
| <!-- e.g. `master-schema` | `master_schema_script/` --> |

## Hard rules

<!-- Replace or extend with repository-specific invariants. Examples: -->
- **Always read and write UTF-8 explicitly.** Never inherit platform default encodings (avoids Windows cp1252 corruption).
- **Never modify immutable `input/` snapshots in place.**
- **Do not add network calls without asking** (exception: the opt-in read-only `.claude/scripts/check_workflow_updates.py` startup check and explicit `/sync-workflow`, controlled by `.claude/workflow-manifest.json`).

## Conventions

- <!-- Language, virtual environment, test runner, file-ownership conventions, etc. -->
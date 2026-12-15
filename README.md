# agentic-dev-kit

A reusable repository template for reproducible, audit-friendly development with
AI coding agents (starting with Claude Code), GitHub Desktop, decision logs, and
Evidence Snapshots. Works for both **single-project** repositories and
**multi-subproject** repositories.

Repository: https://github.com/cmrn-rhi/agentic-dev-kit

## What is included

| Path | Purpose |
| --- | --- |
| `CLAUDE.md` | Starter project instructions: layout declaration, commit vocabulary, scope glossary, and hard rules loaded by Claude Code. |
| `CHANGELOG.md` | Release history for commands, skills, and templates so downstream repos can review changes before syncing. |
| `.claude/commands/resume.md` | `/resume` — Plan-mode session opener that reads `CLAUDE.md` + `HANDOFF.md`, verifies Git state, surfaces updates, and proposes Next Action #1. |
| `.claude/commands/wrap-up.md` | `/wrap-up` — End-of-session check: Git hygiene, decision log prompt, Evidence Snapshot trigger, `HANDOFF.md` refresh, GitHub Desktop commit draft, and `/compact` vs `/clear` guidance. |
| `.claude/commands/sync-workflow.md` | `/sync-workflow` — Interactive updater that compares local `.claude/` versions against `agentic-dev-kit`, shows `CHANGELOG.md`, and pulls approved files for review/commit in GitHub Desktop. |
| `.claude/templates/HANDOFF.template.md` | Compact operational state template (`~60–80 lines`) copied to `docs/HANDOFF.md` or `<subproject>/docs/HANDOFF.md`. |
| `.claude/skills/decision-log/` | Decision log skill: a checked TSV format with structured `supersedes`/`related` links, restate-and-supersede rule, read-only checker (`scripts/check_decision_log.py`, current/open views), and conversion of existing TSV or design-doc logs. Optional project-owned `.claude/decision-log.json` adds custom `decided_by` names. |
| `.claude/skills/evidence-snapshots/` | Two-mode Capture and Roll-Up skill (`SKILL.md` + `references/snapshot-schema.md`) with versioned frontmatter. |
| `.claude/workflow-manifest.json` | Tracks the upstream `agentic-dev-kit` URL and installed version/date of every component. |
| `.claude/scripts/check_workflow_updates.py` | Opt-in, read-only `SessionStart` check that alerts you when `agentic-dev-kit` has newer component versions (3-second timeout, silent offline). |
| `.claude/settings.json` | Registers the `SessionStart` update check hook and enables the [superpowers](https://github.com/obra/superpowers) plugin (Claude Code prompts collaborators to enable it). Project-owned after setup: add your own permissions and hooks freely; `/sync-workflow` never overwrites it. |

## Quick start (using this template for a new repository)

1. In GitHub, enable **Template repository** under **Settings → General** (one-time setup on `agentic-dev-kit`), then click **Use this template** to create a new repository.
2. Edit **`CLAUDE.md`**:
   - Set **Layout** to `single` or `multi-subproject`.
   - Set your **Decision log** path (or `none`).
   - Fill in the **Scope glossary** (for `multi-subproject` repos) and your project's **Hard rules**.
3. Check **`.claude/workflow-manifest.json`**:
   - Already pre-configured to check `https://github.com/cmrn-rhi/agentic-dev-kit` on startup.
   - Set `"check_on_startup": false` if the repo forbids startup network requests (you can still run `/sync-workflow` manually whenever you want).
4. Initialize your first handoff file:
   - Single-project: copy `.claude/templates/HANDOFF.template.md` to `docs/HANDOFF.md`.
   - Multi-subproject: copy it to `<subproject>/docs/HANDOFF.md` (or run `/resume <subproject>` and let Claude initialize it).
5. Replace this `README.md` with your project's own README (keeping a short pointer to `CLAUDE.md` and `.claude/` for collaborators).
6. Review and commit the initial setup in **GitHub Desktop**.

## Daily session rhythm

1. **Start in Plan mode** and run `/resume` (or `/resume <subproject>` in multi-subproject repos).
2. **Work on a dedicated branch** (one branch per feature or subproject). Before risky migrations or major refactors, right-click the clean commit in GitHub Desktop **History → Create Tag...** to create a rollback checkpoint.
3. **Control context deliberately:** Keep autocompact high (e.g., 1M) as a safety net against surprise mid-task compaction, and run `/compact <focus>` or `/clear` yourself at clean boundaries.
4. **End or checkpoint with `/wrap-up`:**
   - Claude checks `git status`, prompts for decision log or Evidence Snapshot updates, refreshes `HANDOFF.md`, and drafts a GitHub Desktop **Summary** and **Description**.
   - Review the diff and commit in **GitHub Desktop** (commands and scripts never auto-commit or push).
   - Run `/clear` after a clean commit milestone, or `/compact <focus>` if staying mid-task.

## Keeping skills up to date across repositories

Each downstream repository owns its committed copy of `.claude/` so workflow updates
are explicit, reviewed, and visible in that repository's Git history and pull requests.

- At session start, `check_workflow_updates.py` compares the local `.claude/workflow-manifest.json` against `agentic-dev-kit`'s manifest (read-only; skips automatically when running inside `agentic-dev-kit` itself).
- When newer versions exist, Claude mentions them and asks whether to run `/sync-workflow` now or defer.
- You can also invoke `/sync-workflow` manually at any time to preview `CHANGELOG.md`, pull selected updates, and commit them as a clean `chore(workflow): ...` PR in GitHub Desktop.

## Maintaining `agentic-dev-kit`

When editing a skill, command, script, or template in this repository:

1. Bump the component's version (SemVer) and `updated` date (`YYYY-MM-DD`):
   - For skills: update `metadata.version` and `metadata.updated` in `SKILL.md`.
   - For commands/templates/scripts: update the `version: ... | updated: ...` header comment.
2. Update the matching entry (and `files` list, if files were added/moved) in `.claude/workflow-manifest.json`.
3. Add a concise entry to `CHANGELOG.md`.
4. Commit and push to `main` via GitHub Desktop.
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
| `.claude/commands/warm-up.md` | `/warm-up` — Plan-mode session opener that reads `CLAUDE.md` + `HANDOFF.md`, verifies Git state, surfaces updates, and proposes Next Action #1. |
| `.claude/commands/wrap-up.md` | `/wrap-up` — End-of-session check: Git hygiene, decision log prompt, Evidence Snapshot trigger, `HANDOFF.md` refresh, GitHub Desktop commit draft, and `/compact` vs `/clear` guidance. |
| `.claude/commands/sync-workflow.md` | `/sync-workflow` — Interactive updater that compares local `.claude/` versions against `agentic-dev-kit`, shows `CHANGELOG.md`, and pulls approved files for review/commit in GitHub Desktop. |
| `.claude/commands/setup-repo.md` | `/setup-repo`: one-time setup for a repo created from this template. Kit-only; removes itself when finished and is not in the manifest. |
| `.claude/setup/` | Setup tooling: `adopt-repo.md` (instructions for adopting the kit in an existing repo), `setup-reference.md` (shared wording), `kit-files.json` (labels each kit file `ships`, `history` or `tooling`), `setup_repo.py` and tests. Kit-only; removed from project repos by `/setup-repo`. |
| `.claude/templates/HANDOFF.template.md` | Compact operational state template (`~60–80 lines`) copied to `docs/HANDOFF.md` or `<subproject>/docs/HANDOFF.md`. |
| `.claude/skills/decision-log/` | Decision log skill: a checked TSV format with structured `supersedes`/`related` links, restate-and-supersede rule, read-only checker (`scripts/check_decision_log.py`, current/open views), and conversion of existing TSV or design-doc logs. Optional project-owned `.claude/decision-log.json` adds custom `decided_by` names. |
| `.claude/skills/evidence-snapshots/` | Two-mode Capture and Roll-Up skill (`SKILL.md` + `references/snapshot-schema.md`) with versioned frontmatter. |
| `.claude/skills/kit-report/` | Reports problems with kit tools back to agentic-dev-kit: writes a sanitized, ready-to-submit `KR-NNN` report file for submission by pull request or issue form (`SKILL.md` + `references/report-schema.md`). |
| `.claude/workflow-manifest.json` | Tracks the upstream `agentic-dev-kit` URL and installed version/date of every component. |
| `.claude/scripts/check_workflow_updates.py` | Opt-in, read-only `SessionStart` check that alerts you when `agentic-dev-kit` has newer component versions (3-second timeout, silent offline). |
| `.claude/settings.json` | Registers the `SessionStart` update check hook and enables the [superpowers](https://github.com/obra/superpowers) plugin (Claude Code prompts collaborators to enable it). Project-owned after setup: add your own permissions and hooks freely; `/sync-workflow` never overwrites it. |

## Commands

- **`/warm-up`**: run at the start of every session, in Plan mode. Reads `CLAUDE.md` and the active `HANDOFF.md`, checks Git state, mentions available kit updates, and proposes Next Action #1.
- **`/wrap-up`**: run to end or checkpoint a session. Checks Git hygiene, prompts for decision log and Evidence Snapshot entries, refreshes `HANDOFF.md`, drafts a GitHub Desktop commit Summary and Description, and advises `/compact` vs `/clear`. It never commits.
- **`/sync-workflow`**: run when the startup check reports newer kit versions, or whenever you want to look. Compares your `.claude/` components with `agentic-dev-kit`, shows the `CHANGELOG.md` entries, and pulls only the files you approve, for review in GitHub Desktop.
- **`/setup-repo`**: run once in a repository freshly created with **Use this template**. Asks a few questions, clears the kit's own history, fills in `CLAUDE.md`, writes a starter README, `HANDOFF.md` and an empty decision log, then removes itself and `.claude/setup/`. Kit-only: not in `workflow-manifest.json` and never synced to project repos.
- **`adopt-repo`**: not a slash command; it is an instruction file for bringing the kit into a repository that already exists. You start it by path (see below). It reviews one item at a time and never overwrites, merges or deletes anything you have not approved. Kit-only, like `/setup-repo`.

## Starting a new repository

1. One-time, on `agentic-dev-kit` itself: in GitHub, enable **Template repository** under **Settings → General**.
2. Click **Use this template** to create your new repository, then clone it and open Claude Code in the clone.
3. Run `/setup-repo`. It first tells you what it is about to remove, the kit's own history (`CHANGELOG.md` and everything in `docs/`), and asks you to confirm before removing anything.
4. It then asks, one question at a time:
   - the project name and a one-line description;
   - the layout, single project or monorepo (it explains the difference when it asks; for a monorepo it also asks for the first subproject folders and scope names);
   - any hard rules for the project ("none for now" is fine);
   - a license: MIT, Apache-2.0, CC-BY-4.0, or none for now;
   - whether to keep the startup update check (sets `check_on_startup` in `.claude/workflow-manifest.json`).

   From the answers it writes `CLAUDE.md`, a starter `README.md`, `HANDOFF.md` and an empty decision log. The setup tooling (`.claude/setup/` and the command itself) is removed last. If setup is interrupted, run `/setup-repo` again; it asks before touching anything already written.
5. If you chose a license, add the file in GitHub: **Add file → Create new file**, name it `LICENSE`, then **Choose a license template**. (Claude does not write license text.)
6. Review the changes and commit in **GitHub Desktop** using the Summary and Description Claude drafts.

## Adopting the kit in an existing repository

1. Clone `agentic-dev-kit` next to your repository, so the two folders sit side by side.
2. Open Claude Code in your **existing** repository and say:
   `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md`
3. Claude surveys your repo (`CLAUDE.md`, README, `.claude/`, `.gitignore`, handoff files, decision logs of any format, `LICENSE`, commit style) and shows what it found. It then walks through the kit's components one item at a time: `CLAUDE.md` and `.claude/settings.json` (merged, never replaced), `.gitignore` (append only), commands, skills, templates and scripts, decision logs (converted into a new file; the original stays), `HANDOFF.md` (seeded from what the survey found), `LICENSE` (only if absent), and `workflow-manifest.json`.
4. For each item it states what you have, what the kit offers, and a proposal (add, merge, convert or skip), then waits for your decision. Nothing is overwritten without your approval; where files collide it shows the diff and defaults to keeping yours.
5. Components you skip, or keep your own copy of, stay in `workflow-manifest.json` marked `"skipped": true`. The startup update check ignores them (no repeated nagging); `/sync-workflow` still lists them as "skipped locally; newer upstream" so you can opt in.
6. Review the changed files and commit in **GitHub Desktop** using the drafted message.

## Daily session rhythm

1. **Start in Plan mode** and run `/warm-up` (or `/warm-up <subproject>` in multi-subproject repos).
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

## Reporting problems with the kit

If a command, skill, script or template from the kit is wrong or unclear, the `kit-report` skill writes a sanitized report (component, version, file blob hashes) into the kit reports folder named in `CLAUDE.md` (default `docs/kit-reports/`).

- Submit it by pull request: copy the file into `docs/kit-reports/inbox/` in this repository.
- Or, without a pull request, paste the whole report file into the "Kit report" issue form.
- Details: [`docs/kit-reports/inbox/README.md`](docs/kit-reports/inbox/README.md).

## Maintaining `agentic-dev-kit`

When editing a skill, command, script, or template in this repository:

1. Bump the component's version (SemVer) and `updated` date (`YYYY-MM-DD`):
   - For skills: update `metadata.version` and `metadata.updated` in `SKILL.md`.
   - For commands/templates/scripts: update the `version: ... | updated: ...` header comment.
2. Update the matching entry (and `files` list, if files were added/moved) in `.claude/workflow-manifest.json`.
3. Add a concise entry to `CHANGELOG.md`.
4. Label every new file in `.claude/setup/kit-files.json` (`ships`, `history` or `tooling`); `python -m unittest discover -s .claude/setup/tests` fails until you do.
5. Commit and push to `main` via GitHub Desktop.
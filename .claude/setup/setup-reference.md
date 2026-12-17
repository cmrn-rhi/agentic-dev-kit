<!-- version: 1.1.0 | updated: 2026-12-17 -->
# Setup reference (shared by `/setup-repo` and `adopt-repo`)

Shared wording and steps. Both setup tools refer to the sections below by name, so the text lives in one place. Kit-only: removed from project repos.

## Layout explanation

Show this text to the user, as written, before asking which layout they want:

> **Single project** (default): Best for standalone projects that can evolve
> independently. One handoff, one decision log, and optional commit scopes.
>
> **Monorepo** (multi-subproject): Best for modules that depend on each other, share
> interfaces, or form parts of a larger system. Each module keeps its own handoff and
> decision log. Choose this when modules evolve together, exchange inputs and outputs, or
> are meant to be chained or combined. The benefit is that changes across modules can be
> committed together in one commit. The cost: `/warm-up` asks which module you're working
> on, and every commit needs a scope. If projects only share a topic or an owner, use
> separate repos.

"Monorepo" is the label shown to people. In `CLAUDE.md` the value stays `multi-subproject`.

## Filling in CLAUDE.md

Edit the existing `CLAUDE.md` in place. Replace only the placeholders below and leave every other line alone.

- **What this repo is:** replace the whole multi-line HTML comment under it (it starts `<!--` and contains `sentences describing the repository's purpose`; all its lines) with 2-4 sentences from the project name and description. For a monorepo, add a compact table of subprojects (folder, one-line purpose, state).
- **Layout:** `single`, or `multi-subproject` for a monorepo. Remove the trailing HTML comment.
- **Session handoff:** `docs/HANDOFF.md` for `single`. For a monorepo, `<subproject>/docs/HANDOFF.md`, naming the real folders.
- **Design docs & plans:** keep the line as it is.
- **Decision log:** `docs/decisions.tsv` for `single`, `<subproject>/docs/decisions.tsv` per subproject for a monorepo, or `none` if the user does not want one. Remove the HTML comment.
- **Kit reports:** keep `docs/kit-reports/` (one per repo, also for a monorepo). Remove the HTML comment.
- **Scope glossary:** for a monorepo, keep the `workflow` and `repo` rows and replace the placeholder row (`| <!-- e.g. `master-schema` ... -->`) with one real row per subproject: a hyphenated scope name and its folder. For `single`, delete the placeholder row and keep the `workflow` and `repo` rows (scopes are optional there).
- **Commit style:** keep every commit type, including `data` and `derived`, in every repo. They are harmless where unused.
- **Hard rules:** keep all existing rules, including the immutable `input/` rule. Remove the "Replace or extend..." HTML comment above them, and add the user's answer from "Hard rules question" below.
- **Conventions:** leave the placeholder for the user unless they offer details (language, environment, test runner, file ownership).

## First HANDOFF.md and decision log

- **HANDOFF.md:** copy `.claude/templates/HANDOFF.template.md` to the handoff path in `CLAUDE.md` (one per subproject for a monorepo). Create folders as needed. Drop the template's version comment line and leave no `<...>` placeholder behind. Fill in:
  - Title: the project or subproject name. Last updated: today's date (replaces `YYYY-MM-DD`). Commit: the current `HEAD` short hash (or `none` if there are no commits yet). Pending commit: `yes`. Branch: `git branch --show-current`.
  - Active design / plan: `none`. Current stage: `just set up`.
  - Objective Status: Tests `not yet under test`; Quality / strict gates `N/A`; Open Evidence Snapshots `none`; Decision log `latest none, open 0` (or `N/A` when the decision log path is `none`).
  - Stage Checklist: replace the three milestone lines with one item, the first task the user names, or `Define first milestone`.
  - Next 1-3 Actions: `1. Fill in the Conventions section of CLAUDE.md` and `2. Commit the setup in GitHub Desktop`.
  - Recent Session Notes: replace the template line with one dated line, `<today>: Set up from agentic-dev-kit`.
  Keep it well under 80 lines.
- **Decision log:** unless the path is `none`, create the file at the path in `CLAUDE.md` containing only the header line of the decision-log skill's format, with tabs between columns and nothing else:

  `id	date	area	decision	reason	cost_if_wrong	decided_by	status	supersedes	related	notes_editable	source`

  Write it as UTF-8 with a trailing newline. Then run `python .claude/skills/decision-log/scripts/check_decision_log.py <log>`; it should report 0 rows and 0 errors.

## Hard rules question

Ask: "Any rules Claude must always follow here?" Give an example or two (for example "never edit files under `data/raw/`", "always run the tests before suggesting a commit"). Add each answer as a bullet in Hard rules, bold lead phrase then detail, matching the existing bullets. "None for now" is a fine answer: add nothing.

## License

Choosing a license is the user's job, not the setup's. Give a short FYI and ask one question: which license, if any, or **none for now**. Claude does not recommend one and never writes license text.

- **Where to choose:** GitHub's guide https://choosealicense.com (code licenses such as MIT or Apache-2.0), and Creative Commons' chooser https://creativecommons.org/chooser/ (CC licenses, usually for data and docs rather than software).
- **Adding the file:** on GitHub, **Add file -> Create new file -> type `LICENSE`**. For a code license, click **Choose a license template**. That list has no CC-BY (its CC0 is a different license), so for a Creative Commons license paste the plain-text legal code from creativecommons.org instead.
- **Order:** commit and push the setup first, then add `LICENSE` on GitHub, then pull it into the local copy. The other order means pulling and merging before the push.
- Record the answer as a line in the README (for example `License: MIT`, or `License: not chosen yet`).

## Starter README

Replace the kit's README with a short one:

```
# <project name>

<one-line description>

License: <MIT | Apache-2.0 | CC-BY-4.0 | not chosen yet>

## Working with Claude

This repository is set up for Claude Code. Start with `CLAUDE.md` for the project's rules and conventions, and see `.claude/` for the session commands (`/warm-up`, `/wrap-up`, `/sync-workflow`) and skills.
```

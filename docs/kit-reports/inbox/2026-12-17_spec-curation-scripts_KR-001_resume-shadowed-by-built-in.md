---
id: KR-001
date: 2026-12-17
component: commands/resume
component_version: 1.0.0
kit_files:
  - path: .claude/commands/resume.md
    blob: 88e0e7c051653127669635ef91457c6addc73212
source: spec-curation-scripts
submitted: no
---
## What happened

During adoption (adopt-repo.md, item 4), the kit's `/resume` command collides with Claude Code's
built-in `/resume`, which reopens a previous conversation's transcript. Built-in commands take
precedence over project commands of the same name, so typing `/resume` reopens an old chat
instead of running the kit's startup briefing. The command was not copied into the project
for this reason.

## What was expected

A session-start command that can actually be invoked. The kit's command does something the
built-in does not: it starts a fresh session from durable state (CLAUDE.md, the active
HANDOFF.md, decision-log summary, unsubmitted kit reports, Git ground truth vs. the handoff,
snapshot backfills) and plans Next Action #1 in Plan mode. It is designed to follow
`/wrap-up` → `/clear`, and works on any machine; the built-in restores one machine's transcript.

## Steps to reproduce

1. Copy `.claude/commands/resume.md` into a project.
2. Type `/resume` in Claude Code.
3. The built-in conversation picker opens; the kit command does not run.

## Suggested fix

Rename the command to `/warm-up` (pairs with `/wrap-up`): `.claude/commands/warm-up.md`, a new
manifest key `commands/warm-up`, and every mention of `/resume` in the kit — at least
`commands/wrap-up.md`, `setup/kit-files.json`, `setup/setup-reference.md`,
`setup/tests/test_setup_repo.py`, `workflow-manifest.json`, `CLAUDE.md` (Session commands line),
`README.md`, and a CHANGELOG entry. Consider how `/sync-workflow` and the update check treat a
removed component key in projects that already adopted `commands/resume`. Worth adding a
setup-time check that no shipped command name matches a Claude Code built-in.

## Project context

Multi-subproject curation repo adopting the kit via adopt-repo.md. No project data involved.

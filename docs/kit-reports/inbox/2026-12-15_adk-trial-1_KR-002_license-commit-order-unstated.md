---
id: KR-002
date: 2026-12-15
component: unlisted
component_version: unknown
kit_files:
  - path: .claude/setup/setup-reference.md
    blob: 03e4a0b9bc6e70726e0b7562b2ce672044bb0b34
  - path: .claude/commands/setup-repo.md
    blob: a2075ceacbaf90a654cb0bcc473cd5dba6f8fba2
source: adk-trial-1
submitted: no
---
## What happened

`.claude/setup/setup-reference.md` `## License` (line 63) tells the user to add the
`LICENSE` file on GitHub's website, while every other setup change is committed
locally in GitHub Desktop. Nothing says how the two commits relate. `/setup-repo`
step 10 (`.claude/commands/setup-repo.md`, line 46) says "Remind the user to add the
`LICENSE` file in GitHub if they chose one, then commit in GitHub Desktop", which
suggests the online commit comes first. Doing it in that order makes the local and
remote branches diverge, so Desktop asks for a pull and adds a merge commit before the
push. The user had to stop and ask whether this meant a separate online commit
followed by a merge.

## What was expected

Clear steps for the two places changes are made, in an order that keeps history linear.

## Steps to reproduce

1. Run `/setup-repo` and pick any license.
2. Follow the step 10 reminder as written: add `LICENSE` on GitHub, then commit
   in GitHub Desktop.
3. Desktop cannot push until it pulls the remote `LICENSE` commit and merges it.

## Suggested fix

State the order in `## License` and in step 10: (1) commit and push the setup in
GitHub Desktop; (2) add `LICENSE` on GitHub (Repository -> View on GitHub opens it);
(3) Fetch origin, then Pull origin in Desktop. Note that the reverse order also works
but adds a merge commit.

## Project context

New single-project repo, GitHub Desktop on Windows, first-time setup.

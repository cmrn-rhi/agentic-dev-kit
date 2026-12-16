# Kit Report Schema

One Markdown file per problem with a kit tool (a command, skill, script or template under `.claude/`). File name: `KR-NNN-<short-slug>.md`, for example `KR-001-setup-repo-rerun-reasks-name.md`.

## Front matter and sections

```markdown
---
id: KR-001
date: 2026-12-15
component: commands/setup-repo
component_version: 1.0.0
kit_files:
  - path: .claude/commands/setup-repo.md
    blob: 3b18e512dba79e4c8300dd08aeb37f8e728b8dad
source: withheld
submitted: no
---
## What happened
## What was expected
## Steps to reproduce
## Suggested fix
## Project context
```

`## Suggested fix` is optional; omit the heading if there is no suggestion. `## Project context` holds only what is needed to understand the problem, sanitized.

## Field rules

- `id`: `KR-NNN`, three digits.
- `date`: the day the report is written, `YYYY-MM-DD`.
- `component`: the key from the project's `.claude/workflow-manifest.json` `components` (for example `skills/evidence-snapshots`). If the file is not in the manifest (a file the kit does not track, or one the project added), write `unlisted` and give the file path in `kit_files`.
- `component_version`: the `version` for that key in the project's manifest, or `unknown` when `component` is `unlisted`.
- `kit_files`: one entry per kit file involved. `path` is repo-relative; `blob` is the full 40-hex output of `git hash-object <path>` for the file as the project has it. In the kit, `git log --all --find-object=<blob>` finds the commit the file state came from; no match means the project edited the file locally.
- `source`: the project name, or `withheld`. Ask the user which; the report may end up in a public pull request or issue.
- `submitted`: `no`, or the pull request or issue URL once submitted.

## Numbering

Take the highest existing `KR-NNN` in the kit-reports folder (by file name) and add 1. Use three digits. Never reuse a number, even if a report was deleted or marked submitted. Start at `KR-001` if the folder has no reports.

## Project folder README template

Written to `<kit reports path>/README.md` on first use.

```markdown
# Kit reports

Reports about problems with agentic-dev-kit tools (commands, skills, scripts, templates under `.claude/`) found while working in this repo. Written by the `kit-report` skill; they are about the kit, not this project. Problems with this project's own code or data belong in Evidence Snapshots.

Submit a report to the kit in one of two ways:

1. **Pull request (primary):** copy the file into `docs/kit-reports/inbox/` in https://github.com/cmrn-rhi/agentic-dev-kit as `YYYY-MM-DD-<source>-KR-NNN-<slug>.md` (`YYYY-MM-DD` is the submission date, which may differ from the report's `date`; `withheld` for `<source>` if the source is withheld), and open a pull request.
2. **Issue form (alternative):** open the "Kit report" issue form in the same repository and paste the whole report file, front matter included.

Details: `docs/kit-reports/inbox/README.md` in the kit repository. Afterwards set `submitted:` in the report to the pull request or issue URL.
```

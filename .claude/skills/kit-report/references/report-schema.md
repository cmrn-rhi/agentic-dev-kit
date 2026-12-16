# Kit Report Schema

One Markdown file per problem with a kit tool (a command, skill, script or template under `.claude/`). File name: `<date>_<source>_<id>_<slug>.md`, for example `2026-12-15_my-project_KR-001_setup-repo-rerun-reasks-name.md`. `_` separates the fields and `-` is used only inside them; `<date>` is the report's `date`, `<source>` its `source` (`withheld` if withheld), `<id>` its `id`. The same name is used in the project and in the kit's inbox.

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

Take the highest existing `KR-NNN` in the kit-reports folder (the `<id>` field of the file names, or the front matter of older files) and add 1. Use three digits. Never reuse a number, even if a report was deleted or marked submitted. Start at `KR-001` if the folder has no reports.

## Project folder README template

Written to `<kit reports path>/README.md` on first use.

```markdown
# Kit reports

Reports about problems with agentic-dev-kit tools (commands, skills, scripts, templates under `.claude/`) found while working in this repo. Written by the `kit-report` skill; they are about the kit, not this project. Problems with this project's own code or data belong in Evidence Snapshots.

Submit a report to the kit in one of two ways:

1. **Pull request (primary):** copy the file into `docs/kit-reports/inbox/` in https://github.com/cmrn-rhi/agentic-dev-kit under its own name, and open a pull request.
2. **Issue form (alternative):** open the "Kit report" issue form in the same repository and attach the report file to the Report box (or paste its contents).

Details: `docs/kit-reports/inbox/README.md` in the kit repository. Afterwards set `submitted:` in the report to the pull request or issue URL.
```

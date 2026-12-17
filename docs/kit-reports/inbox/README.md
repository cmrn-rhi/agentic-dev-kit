# Kit report inbox

Reports about problems with agentic-dev-kit tools, submitted by projects that use the kit. This folder exists only in the kit repository: `/setup-repo` removes it from new projects and it is not in `.claude/workflow-manifest.json`, so it never syncs out.

Reports are written by the `kit-report` skill (see `.claude/skills/kit-report/references/report-schema.md` for the format).

## Submitting

1. **Pull request (primary):** copy the report into this folder under its own name, `<date>_<source>_<id>_<slug>.md` (report date, project name or `withheld`, report id, slug). If you are not the owner of the kit repository, fork it first, then open a pull request.
2. **Issue form (alternative, no pull request needed):** open https://github.com/cmrn-rhi/agentic-dev-kit/issues/new?template=kit-report.yml and attach the report file to the Report box (or paste its contents).

## Working a report

- On receipt, by either route, add an index row with status `new`.
- Save issue-form reports here as files too: download the attached file (or copy the pasted report) and keep it unchanged except set `submitted:` to the issue URL. Keep the reporter's file name, or build `<date>_<source>_<id>_<slug>.md` from its front matter if it was pasted. `route` (`pr`, `issue`, or `direct` for a report the kit owner commits straight to the kit) lives only in the index, not in the file.
- The reporter's `kit_files` blobs show which file state they ran: `git log --all --find-object=<blob>` finds the kit commit. No match means the file was edited locally in their project.
- Status values: `new`, `accepted`, `fixed`, `won't fix`, `duplicate`.
- When a report is `fixed`, record the kit commit in `resolution`.
- A fix bumps the version of every component it changes (manifest entry and the file's own header) and gets a `CHANGELOG.md` entry naming the report (D016).

## Index

| file | component | received | route | status | resolution |
| --- | --- | --- | --- | --- | --- |
| 2026-12-15_adk-trial-1_KR-001_cc-by-not-in-github-picker.md | unlisted (setup-reference) | 2026-12-15 | pr | fixed | `14e248f` |
| 2026-12-15_adk-trial-1_KR-002_license-commit-order-unstated.md | unlisted (setup-reference) | 2026-12-15 | pr | fixed | `14e248f` |
| 2026-12-15_adk-trial-1_KR-003_inbox-filename-manual-and-hard-to-read.md | skills/kit-report | 2026-12-15 | pr | fixed | `14e248f` |
| 2026-12-17_spec-curation-scripts_KR-001_resume-shadowed-by-built-in.md | commands/resume | 2026-12-17 | direct | fixed | (pending commit) |
| 2026-12-17_spec-curation-scripts_KR-002_no-status-for-proposed-decisions.md | skills/decision-log | 2026-12-17 | direct | fixed | (pending commit) |
| 2026-12-17_spec-curation-scripts_KR-003_conversion-needs-independent-review.md | skills/decision-log | 2026-12-17 | direct | fixed | (pending commit) |

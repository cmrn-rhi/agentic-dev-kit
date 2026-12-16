# Kit report inbox

Reports about problems with agentic-dev-kit tools, submitted by projects that use the kit. This folder exists only in the kit repository: `/setup-repo` removes it from new projects and it is not in `.claude/workflow-manifest.json`, so it never syncs out.

Reports are written by the `kit-report` skill (see `.claude/skills/kit-report/references/report-schema.md` for the format).

## Submitting

1. **Pull request (primary):** copy the report into this folder, renamed `YYYY-MM-DD-<source>-KR-NNN-<slug>.md`. `YYYY-MM-DD` is the submission date (it may differ from the report's `date`); `<source>` is the project name, or `withheld`. If you are not the owner of the kit repository, fork it first, then open a pull request.
2. **Issue form (alternative, no pull request needed):** open https://github.com/cmrn-rhi/agentic-dev-kit/issues/new?template=kit-report.yml and paste the whole report file, front matter included, into the Report box.

## Working a report

- On receipt, by either route, add an index row with status `new`.
- Save issue-form reports here as files too: keep the pasted report (front matter included, format: `.claude/skills/kit-report/references/report-schema.md`) unchanged except set `submitted:` to the issue URL. Name the file `YYYY-MM-DD-<source>-KR-NNN-<slug>.md` like the pull-request route, using the reporter's own `id` number and `source` (date = date received). `route` (`pr` or `issue`) lives only in the index, not in the file.
- The reporter's `kit_files` blobs show which file state they ran: `git log --all --find-object=<blob>` finds the kit commit. No match means the file was edited locally in their project.
- Status values: `new`, `accepted`, `fixed`, `won't fix`, `duplicate`.
- When a report is `fixed`, record the kit commit in `resolution`.
- Until the first stable release, fixes do not bump component versions (D011).

## Index

| file | component | received | route | status | resolution |
| --- | --- | --- | --- | --- | --- |

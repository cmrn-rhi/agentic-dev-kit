---
id: KR-003
date: 2026-12-15
component: skills/kit-report
component_version: 1.0.0
kit_files:
  - path: .claude/skills/kit-report/SKILL.md
    blob: 7472326452df0a4ad1225c1d196c81857c63b4a7
  - path: .claude/skills/kit-report/references/report-schema.md
    blob: b3f2dfef9a47ae4713460982dc2a38636ea72dc7
source: adk-trial-1
submitted: no
---
## What happened

`SKILL.md` step 3 (line 28) and `report-schema.md` (line 3) name the local file
`KR-NNN-<short-slug>.md`. `SKILL.md` step 6 (line 33) and the README template
(`report-schema.md`, line 53) then require a different inbox name,
`YYYY-MM-DD-<source>-KR-NNN-<slug>.md`, where the date is the *submission* date.
Two problems:

1. **Manual renaming.** The user has to rename every report by hand at upload time,
   working out the date and source. This is tedious and error-prone, and it gets worse
   when several reports go into one PR. The submission date is also already known to
   the kit: it is the date of the PR's commit.
2. **Hard-to-read name.** Every field is joined with `-`, which is also used inside
   the date, the slug and often the source (for example `adk-trial-1`). In
   `2026-12-15-adk-trial-1-KR-001-cc-by-not-in-github-picker.md` you cannot tell
   where one field ends and the next begins, for a person or a script.

## What was expected

The report is written once, already named the way the kit's inbox expects, so it can
be uploaded as is. The fields in the name are visually and mechanically separable.

## Steps to reproduce

1. Use the `kit-report` skill to write a report in a project.
2. Follow step 6 to submit it by pull request.
3. The local `KR-NNN-<slug>.md` file has to be renamed by hand to the dated inbox
   form before upload.

## Suggested fix

- Have the skill write the file under its final inbox name from the start, using the
  report's front-matter `date` (and `source`). The kit can take the submission date
  from the PR commit date, or from `submitted`, instead of the file name.
- Separate fields with `_` and keep `-` within fields:
  `2026-12-15_adk-trial-1_KR-001_cc-by-not-in-github-picker.md`. Use
  `<date>_<source>_<id>_<slug>.md` locally and in the inbox.
- Update `SKILL.md` steps 3 and 6, `report-schema.md` (file name, README template),
  and the kit's `docs/kit-reports/inbox/README.md` together.

## Project context

KR-001 to KR-003 are being submitted in one PR. The user had to rename KR-001 by
hand to upload it.

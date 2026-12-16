---
name: kit-report
description: Write a report about a problem with an agentic-dev-kit tool (a command, skill, script or template under `.claude/`) so it can be submitted back to the kit. Use when the user says "report this to the kit" or "file a kit report", when `/wrap-up` runs its kit-report check, or when you notice during work that a `.claude/` command, skill, script or template is wrong or unclear (an instruction you had to guess at, a script error, a template that does not fit). In that last case offer in one line and never write a report unasked.
metadata:
  version: "1.0.0"
  updated: "2026-12-15"
---

# Kit Report

Records one problem with a kit tool as a file the user can submit to agentic-dev-kit, where it is fixed once for every project. It is about the kit, not the project: problems with the project's own code or data are Evidence Snapshots.

**Never open pull requests or issues, and never make network calls.** Submitting is always a human action.

**Triggers:**
- On request: *"report this to the kit"*, *"file a kit report"*.
- `/wrap-up` kit-report check. Prompt text:
  > *"This session hit a problem with a kit tool ([component]: [one line]). Want me to write a kit report for agentic-dev-kit?"*
- You notice a kit file is wrong or unclear while working. Offer in one line; write nothing until the user agrees.

---

## Workflow

0. **Kit check.** If both `.claude/setup/kit-files.json` and `docs/kit-reports/inbox/` exist, this is agentic-dev-kit itself. Do not write a report (that would blur reports written with reports received). Say to fix the kit file directly, and offer an Evidence Snapshot if it was a non-trivial bug. Stop.
1. **Locate the folder.** Read the `Kit reports:` line in `CLAUDE.md` (`- **Kit reports:** \`<path>\``): take the first backticked path and ignore any trailing HTML comment. If the line is missing: if `docs/` exists use `docs/kit-reports/`; if `docs/` does not exist, ask the user which folder to use before creating anything (and suggest adding the `Kit reports:` line to `CLAUDE.md`). Whenever `<path>/README.md` is missing, create it (and the folder, if needed) from the template in `references/report-schema.md`; never overwrite an existing README.
2. **Identify the component.** Match the file path against `files` in `.claude/workflow-manifest.json`. Record the component key and version, and run `git hash-object <path>` for each involved file (full 40-hex hash). If no component lists the file, use `component: unlisted` and give the path. If one problem involves files from several components, put the primary component in `component` and list every involved file (path and blob) in `kit_files`.
3. **Draft** the report using `references/report-schema.md` (front matter, sections, field rules, numbering). Name the file `KR-NNN-<short-slug>.md`.
4. **Quality gates (mandatory before writing):**
   - **Sanitization Gate:** Remove real credentials, API keys, client/user names, private URLs, local machine paths, or sensitive records from the report. Replace them with realistic synthetic data. Public reference data (country names, published ontology terms, public standards, field names from published specifications) does not need replacing; keep it if it makes the example clearer. Also ask the user whether `source` may name the project or must be `withheld`, since the report may end up in a public pull request or issue.
   - **Specificity Gate:** Name the exact file and the exact instruction, line or behavior that went wrong. Reject generic platitudes (*"the setup was confusing"*).
5. **Preview and write.** Show the draft and write the file only after the user confirms. Write UTF-8.
6. **Tell the user how to submit.** Two routes: a pull request adding the file to `docs/kit-reports/inbox/` in https://github.com/cmrn-rhi/agentic-dev-kit (primary), or the issue form there (alternative, for people who do not want to make a pull request). Give the inbox file name to use: `YYYY-MM-DD-<source>-KR-NNN-<slug>.md` (`withheld` when the source is withheld), where the date is the submission date, which may differ from the report's `date`. Afterwards `submitted:` should be set to the pull request or issue URL; do it for them when they give you the URL.

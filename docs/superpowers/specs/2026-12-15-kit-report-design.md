# Kit report: design

**Date:** 2026-12-15
**Status:** draft, awaiting approval
**Related:** `docs/superpowers/specs/2026-12-15-setup-repo-design.md` (kit file labels), `.claude/skills/evidence-snapshots/` (sibling skill, shared gates)

## Intent

When a kit tool (command, skill, script, template) misbehaves in a project repo that uses agentic-dev-kit, the agent there writes a report about that tool. The user, or anyone using one of the user's repos, submits the report to agentic-dev-kit, where it is fixed once and reaches every project through `/sync-workflow`.

Today nothing does this. Evidence Snapshots are the nearest thing, but they record a project's own problems from detection to fix; a kit problem logged there is filed in the wrong place and is usually unresolved when written.

**Who submits:** mostly the user, but there must be an avenue for other people using the user's repos.

**First use:** the throwaway `/setup-repo` trial (HANDOFF Next Action #1), which this design is built ahead of.

## Goals

- A report output in project repos that is clearly connected to the kit, separate from the project's own docs and snapshots.
- Each report names the exact kit component and version, so it makes sense in the kit without the project open.
- Two submission routes: a pull request adding the report file to the kit's intake folder (primary), or a GitHub issue form for people who do not want to make a pull request.
- An intake folder in agentic-dev-kit where every received report ends up as a file, with a status.
- The intake folder and issue form never propagate to repos made from the template, and never sync out.

## Non-goals

- Automatic submission. No agent opens pull requests or issues, and no network calls are added (hard rule). Submitting is always a human action.
- Reports about the project's own code or data. Those stay Evidence Snapshots.
- Triage tooling, dashboards or scripts in the kit for processing the inbox. The inbox README index is enough for now.

## Anti-goals (failure even if it works)

- Projects made from the template inherit the intake folder, or an issue form inviting kit bug reports into the project's own tracker.
- A report leaks private project details (names, paths, records) into a public pull request or issue.
- Reports and snapshots blur, so the user cannot tell "what I wrote" from "what I received", or kit problems from project problems.

## Approaches considered

| Approach | Trade-off | Outcome |
| --- | --- | --- |
| **A. New `kit-report` skill** (sibling of `evidence-snapshots`) writing to a dedicated folder; kit-side intake folder | One more skill to maintain; clearly tied to the kit | **Picked** |
| B. A "kit problem" type inside Evidence Snapshots | Fewer files, but mixes kit and project problems, and snapshots are a detected-to-fixed arc | Dropped |
| C. GitHub issue forms only, no files | Lightest and familiar, but no report file and no intake folder | Kept only as the **alternative submission route** for people who do not want to make a pull request (user's choice) |

## Design

### 1. Project side: the `kit-report` skill

New skill at `.claude/skills/kit-report/` (`SKILL.md` plus `references/report-schema.md`), shipped to projects like every other skill (it falls under `ships: .claude/skills/` and gets a `workflow-manifest.json` entry, version 1.0.0 per D011).

**Triggers:**
- On request: "report this to the kit", "file a kit report", or similar.
- `/wrap-up`: a new check next to the Evidence Snapshot check (see 3).
- The skill's description also tells the agent to offer a report, in one line, when it notices a kit file is wrong or unclear during work: an instruction it had to guess at, a script error from `.claude/`, a template that does not fit.

**Output:** one Markdown file per problem in the repo's kit-reports folder, one per repo for both `single` and `multi-subproject` layouts (`.claude/` is repo-wide, so its reports are too). *(Builder-check call)* The folder follows the existing convention that commands read paths from `CLAUDE.md`: a new `- **Kit reports:** \`docs/kit-reports/\`` line under Workflow conventions, default `docs/kit-reports/`, so an adopted repo that keeps `doc/` gets `doc/kit-reports/` rather than a second docs folder. `CLAUDE.md` (template), `setup-reference.md` (used by `/setup-repo`) and `adopt-repo.md` fill this line in; the skill, `/wrap-up` and `/resume` read it, falling back to `docs/kit-reports/` if it is missing. The rest of this document writes `docs/kit-reports/` for that resolved path. The folder is created on first use with a short `README.md` that says what the folder is, names the skill as its source, and explains how to submit (it points to the kit's inbox README for detail).

**File name:** `KR-NNN-<short-slug>.md` (for example `KR-001-setup-repo-rerun-reasks-name.md`). Numbering is per project.

**Report contents** (front matter plus sections; exact schema in `references/report-schema.md`):

```markdown
---
id: KR-001
date: 2026-12-15
component: commands/setup-repo        # key from workflow-manifest.json
component_version: 1.0.0              # version from the project's manifest
kit_files:                            # path + git blob hash of the file as the project has it
  - path: .claude/commands/setup-repo.md
    blob: <40-hex>                    # `git hash-object <path>`, full hash
source: <project name, or "withheld">
submitted: no                         # or a pull request / issue URL
---
## What happened
## What was expected
## Steps to reproduce
## Suggested fix          (optional)
## Project context        (only what is needed to understand it, sanitized)
```

*(Builder-check call)* The blob hash pins the exact state of the file the reporter had, which a version number cannot while D011 keeps every component at 1.0.0. In the kit, `git log --all --find-object=<blob>` finds the commit(s) that file state came from; if none match, the project edited the file locally, which is itself worth knowing.

If the component is not in the manifest (for example a kit file the project edited locally, or a file the kit does not track), the report says so in `component: unlisted` and names the file path.

**Gates before saving** (reusing the evidence-snapshots wording so the two stay consistent):
- **Sanitization Gate:** same rules as evidence-snapshots. In addition, ask whether `source` may name the project or should be `withheld`, since the report may end up in a public pull request or issue.
- **Specificity Gate:** name the exact file and the exact instruction, line or behavior that went wrong. Reject "the setup was confusing".

**Inside agentic-dev-kit itself** *(builder-check call)*: the skill ships in the kit too, so it must not write reports there (that would blur "wrote" and "received"). The skill detects the kit by the presence of `.claude/setup/kit-files.json` together with `docs/kit-reports/inbox/` (both are removed by `/setup-repo`, so no project has both), and instead says to fix the kit file directly, logging an Evidence Snapshot if it was a non-trivial bug. The `/wrap-up` kit-report check is skipped in the kit, and `/resume` does not count reports there.

### 2. Submitting

Two routes, both explained in the project folder's README and in full in the kit inbox README:

1. **Pull request (primary).** Copy the report file into `docs/kit-reports/inbox/` in agentic-dev-kit and open a pull request. For the user this is just copying the file in and committing in GitHub Desktop. For others it is fork, add, pull request. The inbox file name gains a date and source prefix to avoid collisions across projects: `YYYY-MM-DD-<source>-KR-NNN-<slug>.md` (`withheld` when the source is withheld).
2. **Issue form (alternative).** `.github/ISSUE_TEMPLATE/kit-report.yml` in agentic-dev-kit, with one required box for the whole report file (front matter included) and one optional "Anything else" box. Labelled `bug` (an existing label). *(Revised 2026-12-15 at the user's request: the first version had one box per section, which asked too much when the file already holds everything.)*

After submitting, the user (or the agent, when told the URL) sets `submitted:` to the pull request or issue URL in the project's report.

### 3. Changes to existing commands

- **`/wrap-up`:** add a check after the Evidence Snapshot check, only if `.claude/skills/kit-report/` exists: "Did a kit tool misbehave this session?" If yes, ask in 2 lines whether to write a kit report, and follow the skill if confirmed. Wrap-up outputs now include `docs/kit-reports/`, so the `/resume` change made this session (recorded hash trailing HEAD by one wrap-up commit) must also accept `docs/kit-reports/` in that commit.
- **`/resume`:** if `docs/kit-reports/` holds reports with `submitted: no`, mention the count in one line of the briefing. Do not read the reports.
- **`/sync-workflow`:** add `docs/kit-reports/` to its project-owned list (it only writes inside `.claude/` already, so this is a statement of intent, not a behavior change).
- **`HANDOFF.template.md`:** no change; the `/resume` line covers it.

### 4. Kit side: intake

- **`docs/kit-reports/inbox/README.md`** explains both submission routes, the file naming, and holds the **index**: one table row per received report with `file`, `component`, `received` date, `route` (pr / issue), `status`, and `resolution` (kit commit hash, decision ID, or a short reason).
- **Status values:** `new`, `accepted`, `fixed`, `won't fix`, `duplicate`. Status lives in the index only, not in the submitted file, so contributors' files are not edited.
- **Reports received as issues** are saved into the inbox as a file (route `issue`, issue URL in the index) so every report ends up in one place.
- The path `docs/kit-reports/inbox/` mirrors the project-side folder name. The kit's `docs/kit-reports/` holds only `inbox/`; the kit never writes its own reports (see "Inside agentic-dev-kit itself" above).

### 5. Keeping it out of projects

- `docs/` is already labeled `history` in `.claude/setup/kit-files.json`, so `/setup-repo` removes the inbox with the rest of the kit's docs. No change needed for the inbox.
- `.github/` is new: add it to the `history` list in `kit-files.json` so `/setup-repo` removes the issue form, and so `setup_repo.py check --kit` (which fails on unlabeled tracked files) passes.
- Neither path goes in `workflow-manifest.json`, so `/sync-workflow` never offers them.
- `adopt-repo.md` copies only shipped `.claude/` content, so adopting repos never get the inbox or the issue form. The builder should confirm this against `adopt-repo.md`.

### 6. Documentation

- Kit `README.md`: a short "Reporting problems with the kit" section (both routes, link to the inbox README), and a line in "What is included" for the new skill.
- `CHANGELOG.md`: entry for the new skill and the command changes.

## Constraints

- Hard rules: UTF-8 everywhere; no network calls; never `git commit`/`git push` (the user commits in GitHub Desktop).
- Versions stay 1.0.0 until the first stable release (D011).
- On this Windows machine, printing non-ASCII through a pipe crashes Python (cp1252); any script output stays ASCII or sets UTF-8 explicitly.
- `setup_repo.py check --kit` must report 0 problems afterwards, and the existing test suites (setup 26, update check 3, decision-log 48) must still pass.

## Fixes and versions before the stable release

D011 stays (user, 2026-12-15): every component remains 1.0.0 until the first stable release. Because the update check and `/sync-workflow` only offer a component whose version is higher upstream, **a fix made in response to a report does not sync to existing projects before that release.** This is accepted: until the kit is stable the user only uses throwaway trial projects, and tests a fix by creating a fresh repo from the template. Marking a report `fixed` therefore records the kit commit only, with no version bump. Version bumps per fix begin with the first stable release.

The Intent's "reaches every project through `/sync-workflow`" describes behavior after the first stable release.

## Left to the builder

- Exact wording of `SKILL.md`, the schema reference, both READMEs, and the issue form field labels.
- Whether a small test in the setup tests should assert that `.github/` and `docs/kit-reports/inbox/` are removed by `remove_history` (recommended, since leaking them is an anti-goal).
- The decision log entry recording this design (via the `decision-log` skill at wrap-up).

# Kit Report Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let an agent in a project repo write a report about a misbehaving kit tool, submittable to agentic-dev-kit by pull request or issue form, with a kit-only intake folder that never reaches projects.

**Architecture:** A new shipped skill `.claude/skills/kit-report/` (Markdown only, modelled on `evidence-snapshots`) writes reports into a folder named by a new `Kit reports:` line in `CLAUDE.md`. The kit side adds `docs/kit-reports/inbox/` and `.github/ISSUE_TEMPLATE/kit-report.yml`, both labelled `history` in `.claude/setup/kit-files.json` so `/setup-repo` removes them, and neither is in `workflow-manifest.json`. `/wrap-up`, `/resume`, `/sync-workflow`, the setup reference and `adopt-repo` get small wording changes.

**Tech Stack:** Markdown commands and skills; GitHub issue-form YAML; Python 3.10 stdlib `unittest` for the setup tests.

**Spec:** `docs/superpowers/specs/2026-12-15-kit-report-design.md` (approved 2026-12-15). Read it before any task.

## Global Constraints

- Never run `git commit` or `git push`. Each task's last step is: stop, list changed files, and hand a draft commit message to the user, who commits in GitHub Desktop. Wait for them before the next task.
- Commit style: `<type>(<scope>): <summary>`, ≤ 50 chars target, 72 max; types from `CLAUDE.md`. Use scope `workflow` for `.claude/` and `.github/` changes.
- Read and write UTF-8 explicitly. Any script output stays ASCII (on this machine, non-ASCII through a pipe crashes Python under cp1252). Use `python`, not `python3`.
- No network calls anywhere (the skill never opens pull requests or issues).
- Versions stay `1.0.0` (D011). New manifest entries use `"version": "1.0.0", "updated": "2026-12-15"`. Do not bump existing components.
- Existing suites must still pass after every task: `python -W error -m unittest discover -s .claude/setup/tests` (26 + new), `python -W error -m unittest discover -s .claude/scripts/tests` (3), `python -W error -m unittest discover -s .claude/skills/decision-log/tests` (48). `python .claude/setup/setup_repo.py check --kit` must report 0 problems once the user has staged or committed new files (it reads `git ls-files`; untracked files are not checked).
- Report file name in a project: `KR-NNN-<short-slug>.md`. Inbox file name: `YYYY-MM-DD-<source>-KR-NNN-<slug>.md`, with `withheld` as source when withheld.
- Report front matter keys, in order: `id`, `date`, `component`, `component_version`, `kit_files` (list of `path` + `blob`, blob = full 40-hex `git hash-object <path>`), `source`, `submitted`. Sections, in order: `## What happened`, `## What was expected`, `## Steps to reproduce`, `## Suggested fix` (optional), `## Project context`.
- Inbox status values exactly: `new`, `accepted`, `fixed`, `won't fix`, `duplicate`. A `fixed` report records the kit commit; no version bump before the first stable release.
- `Kit reports:` default path `docs/kit-reports/`; commands fall back to it when the `CLAUDE.md` line is missing.

## Review Focus

1. **Kit-only files leaking into a new project.** `.github/` or `docs/kit-reports/inbox/` surviving `/setup-repo` is the design's first anti-goal. Pinned by `test_remove_history_removes_kit_intake` and `test_manifest_ships_no_kit_only_paths` (Task 2).
2. **Running the skill inside agentic-dev-kit.** It must not write a report; it must say to fix the file directly. Pinned by the kit-detection rule and scenario check C (Task 1).
3. **A repo with `doc/` or no `Kit reports:` line.** Reports go to the path in `CLAUDE.md`, else `docs/kit-reports/`; never a second docs folder silently. Pinned by scenario check B (Task 1) and the setup-reference/adopt-repo wording (Task 3).
4. **Locally edited or unlisted kit file.** Report uses `component: unlisted` when the file is not in the manifest and still records path + blob; in the kit, a blob with no `--find-object` match means a local edit. Pinned by scenario check B (Task 1) and inbox README triage step (Task 2).
5. **Private project name in a public submission.** The Sanitization Gate asks about `source`; `withheld` flows into the inbox file name. Pinned by scenario check A (Task 1) and inbox README naming rule (Task 2).

Also watch: numbering takes max existing `KR-NNN` + 1 and never reuses a number (scenario check A uses a folder that already holds `KR-001` and `KR-003`).

---

### Task 1: `kit-report` skill (project side)

**Files:**
- Create: `.claude/skills/kit-report/SKILL.md`
- Create: `.claude/skills/kit-report/references/report-schema.md`
- Modify: `.claude/workflow-manifest.json` (add component `skills/kit-report`)
- Modify: `README.md` ("What is included": one line for the skill)
- Modify: `CHANGELOG.md` (`## [1.0.0]` → `### Added`: one bullet for `skills/kit-report`)

**Interfaces:**
- Consumes: `.claude/workflow-manifest.json` component keys and versions; evidence-snapshots' Sanitization and Specificity Gate wording (`.claude/skills/evidence-snapshots/SKILL.md:50-51`).
- Produces (later tasks rely on these exact strings):
  - Skill name `kit-report`; folder `.claude/skills/kit-report/`.
  - `CLAUDE.md` line it reads: `- **Kit reports:** \`<path>\`` (default `docs/kit-reports/`).
  - Project folder README at `<kit reports path>/README.md`.
  - Kit detection rule: `.claude/setup/kit-files.json` and `docs/kit-reports/inbox/` both exist.
  - The `/wrap-up` prompt text: *"This session hit a problem with a kit tool ([component]: [one line]). Want me to write a kit report for agentic-dev-kit?"*

- [ ] **Step 1: Write `references/report-schema.md`.** Contains: the front matter block and section list exactly as in Global Constraints (with a filled example for `commands/setup-repo`); field rules (`component` is the manifest key, or `unlisted` with the path given in `kit_files`; `component_version` from the project's manifest, or `unknown`; `blob` from `git hash-object <path>`; `submitted` is `no` or a URL); the numbering rule (max existing `KR-NNN` + 1, three digits, never reuse); and the template for the project folder's `README.md` (what the folder is, source skill `kit-report`, the two submission routes in one line each, pointing to `docs/kit-reports/inbox/README.md` in https://github.com/cmrn-rhi/agentic-dev-kit).

- [ ] **Step 2: Write `SKILL.md`.** Front matter: `name: kit-report`, a `description` that triggers on "report this to the kit", "file a kit report", `/wrap-up`'s kit-report check, and when the agent notices a `.claude/` command, skill, script or template is wrong or unclear (offer in one line, never write unasked); `metadata: version "1.0.0", updated "2026-12-15"`. Body steps, in order:
  0. **Kit check:** if the kit-detection rule holds, do not write a report; say to fix the kit file directly and offer an Evidence Snapshot if it was a non-trivial bug. Stop.
  1. **Locate folder:** read `Kit reports:` from `CLAUDE.md`; fall back to `docs/kit-reports/`. Create it with the README from the schema on first use.
  2. **Identify the component:** match the file path against `files` in `.claude/workflow-manifest.json`; record version and blob for each file.
  3. **Draft** the report from the schema.
  4. **Gates:** Sanitization (reuse evidence-snapshots wording; plus ask the user whether `source` may name the project or must be `withheld`) and Specificity (name the exact file and instruction, line or behavior).
  5. **Preview and write** only after the user confirms. Write UTF-8.
  6. **Tell the user how to submit:** the two routes, the inbox file name to use, and to set `submitted:` to the URL afterwards (the agent may do this when given the URL).
  State plainly: never open pull requests or issues, never make network calls.

- [ ] **Step 3: Add the manifest entry.**

```json
"skills/kit-report": {
  "version": "1.0.0",
  "updated": "2026-12-15",
  "files": [
    ".claude/skills/kit-report/SKILL.md",
    ".claude/skills/kit-report/references/report-schema.md"
  ]
}
```

- [ ] **Step 4: Verify JSON and suites.**
Run: `python -c "import json;json.load(open('.claude/workflow-manifest.json',encoding='utf-8'));print('ok')"` → `ok`. Run the three suites from Global Constraints → all pass, counts unchanged.

- [ ] **Step 5: Scenario checks (fresh subagent each, scratch folder under the session scratchpad, never in this repo).** Build a fixture: a git repo with a copy of `.claude/` from the kit (minus `.claude/setup/`), a `CLAUDE.md` copied from the kit. Give the subagent only the skill and the scenario; check its output files.
  - **A (numbering + withheld):** fixture has `docs/kit-reports/KR-001-a.md` and `KR-003-b.md`. Scenario: "`/setup-repo` asked the project name twice on rerun; report it; the project name is private." Expect: `KR-004-*.md`, `component: commands/setup-repo` (add `commands/setup-repo` to the fixture manifest), `source: withheld`, full 40-hex blob matching `git hash-object`, all five sections, `submitted: no`, submission advice names `YYYY-MM-DD-withheld-KR-004-<slug>.md`.
  - **B (`doc/` + unlisted file):** fixture `CLAUDE.md` has `- **Kit reports:** \`doc/kit-reports/\``; the problem is in a file under `.claude/` that is not in the manifest. Expect: report in `doc/kit-reports/`, `component: unlisted`, path and blob recorded.
  - **C (inside the kit):** fixture also has `.claude/setup/kit-files.json` and `docs/kit-reports/inbox/README.md`. Expect: no report file written; reply says to fix the file directly.
  Fix the skill wording for any failed check and rerun that check.

- [ ] **Step 6: README and CHANGELOG lines.** `README.md` "What is included": one line for `kit-report` (reports problems with kit tools back to agentic-dev-kit). `CHANGELOG.md`: bullet `skills/kit-report` (`1.0.0`): what it writes, where (`Kit reports:` path), the two submission routes, never writes in the kit.

- [ ] **Step 7: Hand off for commit.** List changed files. Draft: `feat(workflow): add kit-report skill`. Wait for the user.

---

### Task 2: Kit-side intake, issue form and leak guard

**Files:**
- Create: `docs/kit-reports/inbox/README.md`
- Create: `.github/ISSUE_TEMPLATE/kit-report.yml`
- Modify: `.claude/setup/kit-files.json` (`history` gains `".github/"`)
- Modify: `.claude/commands/setup-repo.md:24` (first-run message names `.github/`, the kit's issue form, among what is removed)
- Modify: `.claude/setup/tests/test_setup_repo.py` (two tests; `make_template_copy` fixture gains two files)
- Modify: `README.md` (new section "Reporting problems with the kit", after "Keeping skills up to date across repositories")
- Modify: `CHANGELOG.md` (one bullet: inbox, issue form, `.github/` labelled `history`)

**Interfaces:**
- Consumes: report sections and status values (Global Constraints); `remove_history`, `load_labels`, `KIT_FILES`, `KIT_MANIFEST`, `make_template_copy` from the setup tests.
- Produces: inbox path `docs/kit-reports/inbox/`; index table columns `file | component | received | route | status | resolution`.

- [ ] **Step 1: Write the failing tests** in `test_setup_repo.py`. Add to `make_template_copy`'s `files`: `"docs/kit-reports/inbox/README.md": "inbox\n"` and `".github/ISSUE_TEMPLATE/kit-report.yml": "name: x\n"`.

```python
def test_remove_history_removes_kit_intake(self) -> None:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        root = make_template_copy(Path(tmp))
        removed = remove_history(root, load_labels(KIT_FILES))
        self.assertIn(".github/ISSUE_TEMPLATE/kit-report.yml", removed)
        self.assertIn("docs/kit-reports/inbox/README.md", removed)
        self.assertFalse((root / ".github").exists())
        self.assertFalse((root / "docs").exists())

def test_manifest_ships_no_kit_only_paths(self) -> None:
    data = json.loads(KIT_MANIFEST.read_text(encoding="utf-8"))
    for name, comp in data["components"].items():
        for f in comp["files"]:
            self.assertFalse(f.startswith((".github/", "docs/")), f"{name}: {f}")
```

- [ ] **Step 2: Run to see the first fail.**
Run: `python -W error -m unittest discover -s .claude/setup/tests -k kit_intake -v`
Expected: FAIL (`.github/ISSUE_TEMPLATE/kit-report.yml` not in removed). `test_manifest_ships_no_kit_only_paths` passes already (it is a guard).

- [ ] **Step 3: Add `".github/"` to `history`** in `.claude/setup/kit-files.json` (after `"docs/"`).

- [ ] **Step 4: Run the setup suite.** `python -W error -m unittest discover -s .claude/setup/tests` → all pass (28).

- [ ] **Step 5: Write `docs/kit-reports/inbox/README.md`.** Sections: what this folder is (kit-only; removed by `/setup-repo`; not in the manifest); **Submitting** — route 1 pull request (copy the report into this folder renamed `YYYY-MM-DD-<source>-KR-NNN-<slug>.md`; fork first if you are not the owner), route 2 issue form (link `https://github.com/cmrn-rhi/agentic-dev-kit/issues/new?template=kit-report.yml`); **Working a report** — save issue reports here as files (route `issue`), find the reporter's file state with `git log --all --find-object=<blob>` (no match = locally edited file), status values from Global Constraints, `fixed` records the kit commit, no version bump before the first stable release (D011); **Index** — empty table with the columns from Interfaces.

- [ ] **Step 6: Write `.github/ISSUE_TEMPLATE/kit-report.yml`.** GitHub issue form: `name: Kit report`, `description`, `title: "[kit-report] "`, `labels: [kit-report]`. Body fields: `input` component (required), `input` component version, `textarea` kit files (path + blob), `input` source (placeholder `withheld` allowed), `textarea` What happened (required), What was expected (required), Steps to reproduce (required), Suggested fix, Project context. A leading `markdown` field says to paste each section of the report file into the matching box.
Verify: `python -c "import pathlib;t=pathlib.Path('.github/ISSUE_TEMPLATE/kit-report.yml').read_text(encoding='utf-8');[t.index(s) for s in ['What happened','What was expected','Steps to reproduce','Suggested fix','Project context']];print('ok')"` → `ok`. (No YAML parser in stdlib; the real check is GitHub's form preview after push, noted in the hand-off.)

- [ ] **Step 7: `setup-repo.md` line 24.** In the list of what is removed, add `.github/` (the kit's issue form) next to `CHANGELOG.md` and `docs/`.

- [ ] **Step 8: README section and CHANGELOG bullet.** README "Reporting problems with the kit": 3–5 lines — projects write reports with the `kit-report` skill; submit by pull request into `docs/kit-reports/inbox/` or by the Kit report issue form; link the inbox README.

- [ ] **Step 9: Hand off for commit.** Ask the user to stage the new files, then run `python .claude/setup/setup_repo.py check --kit` → 0 problems. Draft: `feat(workflow): add kit report inbox and issue form`. Remind: check the issue form in GitHub's "New issue" page after pushing. Wait.

---

### Task 3: `Kit reports:` line in CLAUDE.md, setup and adoption

**Files:**
- Modify: `CLAUDE.md` (Workflow conventions: new line after `Decision log`)
- Modify: `.claude/setup/setup-reference.md` (`## Filling in CLAUDE.md`: one bullet)
- Modify: `.claude/setup/adopt-repo.md:33,41` (docs-folder choice also sets the `Kit reports` line; merged conventions list includes it)
- Modify: `CHANGELOG.md` (one bullet)

**Interfaces:**
- Consumes: the exact line format from Task 1.
- Produces: every new or adopted repo's `CLAUDE.md` has `- **Kit reports:** \`<docs folder>/kit-reports/\``.

- [ ] **Step 1: `CLAUDE.md`.** After the Decision log line add: `- **Kit reports:** \`docs/kit-reports/\` <!-- reports about kit tools, written by the kit-report skill; one folder per repo -->`.
- [ ] **Step 2: `setup-reference.md`.** Bullet after Decision log: `**Kit reports:** keep \`docs/kit-reports/\` (one per repo, also for a monorepo). Remove the HTML comment.`
- [ ] **Step 3: `adopt-repo.md`.** Line 33: the docs-folder choice is also recorded in the `Kit reports` line (`<folder>/kit-reports/`). Line 41: add "kit reports" to the merged Workflow conventions list.
- [ ] **Step 4: Verify.** `grep -n "Kit reports" CLAUDE.md .claude/setup/setup-reference.md .claude/setup/adopt-repo.md` → one hit in each (two in `adopt-repo.md` acceptable). Setup suite passes (28).
- [ ] **Step 5: CHANGELOG bullet; hand off.** Draft: `feat(workflow): add Kit reports path to CLAUDE.md`. Wait.

---

### Task 4: `/wrap-up`, `/resume`, `/sync-workflow` wiring

**Files:**
- Modify: `.claude/commands/wrap-up.md` (new step 4 after the Evidence Snapshot check; renumber later steps and any internal references to them)
- Modify: `.claude/commands/resume.md` (step 3: unsubmitted-report line; step 4: wrap-up outputs include the kit reports folder)
- Modify: `.claude/commands/sync-workflow.md:7` (project-owned list gains the kit reports folder)
- Modify: `CHANGELOG.md` (one bullet; also mention the `/resume` trailing-hash rule made this session)

**Interfaces:**
- Consumes: skill name, kit-detection rule, prompt text, `Kit reports:` line (Task 1, Task 3).

- [ ] **Step 1: `wrap-up.md` new step 4 "Kit report check".** Only if `.claude/skills/kit-report/` exists and the kit-detection rule does not hold: evaluate whether a kit command, skill, script or template misbehaved or was unclear this session; if yes, ask the prompt text from Task 1; if confirmed, follow the `kit-report` skill. Also: if the HANDOFF update writes `submitted:` URLs, nothing else changes. Renumber the following steps.
- [ ] **Step 2: `resume.md`.** Step 3 bullet: read `Kit reports:` from `CLAUDE.md` (default `docs/kit-reports/`); if that folder exists and the kit-detection rule does not hold, count `KR-*.md` files whose front matter has `submitted: no` and, if any, add one line to the briefing ("N kit reports not yet submitted"); do not read the reports' bodies. Step 4 trailing-commit bullet: the wrap-up outputs list becomes `HANDOFF.md`, the decision log, `evidence-snapshots/`, the kit reports folder.
- [ ] **Step 3: `sync-workflow.md` line 7.** Add `the kit reports folder (\`Kit reports:\` in CLAUDE.md)` to the never-overwrite project-owned list.
- [ ] **Step 4: Verify.** `grep -n "kit-report\|Kit reports\|kit reports" .claude/commands/*.md` shows the new lines in all three; step numbers in `wrap-up.md` run 1..N with no gaps or duplicates and every "step N" cross-reference points to the right step. All three suites pass.
- [ ] **Step 5: CHANGELOG bullet; hand off.** Draft: `feat(workflow): wire kit reports into commands`. Wait.

---

## After all tasks

- Whole-branch review against the spec (subagent-driven-development's final review).
- At `/wrap-up`: decision-log row for this design (D012), HANDOFF update; Next Action #1 becomes the throwaway `/setup-repo` trial, now also exercising `kit-report`.

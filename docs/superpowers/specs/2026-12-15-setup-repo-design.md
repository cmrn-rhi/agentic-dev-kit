# `/setup-repo` and `adopt-repo` — design

**Date:** 2026-12-15
**Status:** approved 2026-12-15
**Components:** `.claude/commands/setup-repo.md`, `.claude/setup/` in `agentic-dev-kit`

## Intent

A repository made with **Use this template** starts as a full copy of `agentic-dev-kit`,
including the kit's own history: its `docs/HANDOFF.md`, decision log, Evidence Snapshots,
specs and plans, and its `CHANGELOG.md` and README. Today the README's Quick start asks the
person to clean that up and fill in `CLAUDE.md` by hand (steps 2–5). New repos should
start clean and configured, without inheriting the kit's state.

Existing repositories (first: `spec-curation-scripts`) also need a way to take up the kit.
For them, nothing should be replaced: the person and Claude review what the repo already
has against what the kit offers and decide item by item.

Two separate tools, because the two jobs differ in kind (the user found one dual-mode
command confusing):

- **`/setup-repo`** — a fixed sequence, run once in a fresh template copy, then removes
  itself and every other kit-only file.
- **`adopt-repo`** — a review conversation, run from a session in the existing repo by
  pointing Claude at the kit's local clone
  (`follow ../agentic-dev-kit/.claude/setup/adopt-repo.md`). It is never copied into the
  target repo.

## Goals

1. After `/setup-repo`, a new repo has a filled-in `CLAUDE.md`, a first `HANDOFF.md`, a
   starter README, and none of the kit's own history or setup tooling.
2. The kit stays safe to grow: a test fails when a tracked kit file is not labeled as
   either shipping to projects or kit-only.
3. `adopt-repo` never overwrites or deletes anything in the existing repo without the
   user's approval of that specific item.
4. The layout explanation, `CLAUDE.md`/`HANDOFF.md` steps and license question exist in
   one place, shared by both tools.

## Non-goals

- Converting an existing repo between `single` and monorepo layouts. That is a
  migration, not a setup; it would be its own command if ever needed.
- Writing license text. Claude records the choice; the file comes from GitHub's
  license picker.
- Network access. Both tools work only on local files.

## Anti-goals (failure even if it "works")

- A project repo that still carries kit-only files (kit's handoff, decision rows,
  snapshots, specs, CHANGELOG, setup tooling) after setup.
- `adopt-repo` replacing an existing repo's `CLAUDE.md`, `.claude/settings.json`,
  README or decision logs wholesale.
- The layout explanation drifting between the two tools.
- An interrupted `/setup-repo` leaving a repo that cannot be finished by running it again.

## Constraints

- Hard rules from `CLAUDE.md`: explicit UTF-8 for every read and write; no network calls;
  never `git commit`/`git push` (the user commits in GitHub Desktop).
- Python: standard library only, invoked as `python` (on the user's Windows machine
  `python3` is the Microsoft Store stub). Printed output must be ASCII-safe: printing
  non-ASCII through a pipe crashes Python under cp1252.
- Same style as the decision-log checker: stdlib, `unittest` tests next to the script,
  read-only unless an explicit flag is given.
- Neither tool goes in `.claude/workflow-manifest.json`, so `/sync-workflow` never offers
  or restores them.

## Approaches

1. **Two instruction-only commands plus a shared reference.** Simplest, matches
   `/resume` and `/wrap-up`. Risk: the list of kit-only files goes stale when the kit
   grows, relying on a maintainer checklist line.
2. **The same, plus a small Python script for the mechanical part** (file
   classification, removal, leftover check), with a kit-side test that every tracked
   file is labeled. Exact and repeatable; catches a stale list automatically. Cost:
   a script and tests to maintain in the kit only — they are themselves kit-only and are
   removed from project repos, so no clutter downstream.
3. **One command that detects which situation it is in.** Rejected by the user as more
   confusing.

**Chosen: 2** (user, 2026-12-15). The deciding factor was the automatic stale-list check
while the kit is still growing (the legend skill is next).

## Design

### File layout in the kit

```
.claude/commands/setup-repo.md   # the slash command (must live in commands/)
.claude/setup/
  adopt-repo.md                  # run by path from the target repo; not a slash command
  setup-reference.md             # shared: layout text, CLAUDE.md + HANDOFF steps, license
  kit-files.json                 # labels every tracked kit file: ships | kit-only
  setup_repo.py                  # classification, check, removal
  tests/test_setup_repo.py
```

Putting all setup tooling under `.claude/setup/` (my call) makes removal one folder plus
one command file, and keeps `adopt-repo` out of the slash-command list in new repos
(it is removed anyway).

### `kit-files.json`

Two lists of path patterns (exact paths, or folder prefixes ending in `/`):

- `ships`: files that belong in every project repo — `.claude/commands/{resume,wrap-up,sync-workflow}.md`,
  `.claude/scripts/`, `.claude/skills/`, `.claude/templates/`, `.claude/settings.json`,
  `.claude/workflow-manifest.json`, `.gitignore`, `CLAUDE.md`, `README.md`.
  (`CLAUDE.md` and `README.md` ship but are rewritten by setup.)
- `kit-only`: removed from new repos and never offered by `adopt-repo` —
  `CHANGELOG.md`, `docs/`, `.claude/commands/setup-repo.md`, `.claude/setup/`.

A file matching both lists, or neither, is an error.

### `setup_repo.py`

Subcommands (my call on names; builder may refine):

- `check` (default, read-only): classifies every file from `git ls-files` and prints
  what removal would delete. In the kit (`--kit`, used by the test), an unlabeled or
  double-labeled file is an error (exit 1). In a project repo, an unlabeled file is
  project-owned and kept: files the user added on GitHub before setup (LICENSE, README
  edits, early code) never block setup. (My call, from the builder check.)
- `list ships`: prints the shipping file list (used by `adopt-repo`).
- `remove-history`: deletes the kit's history: `CHANGELOG.md` and the kit's `docs/`
  contents. Guarded by a marker: it runs only while `docs/HANDOFF.md` is the kit's own
  (its title is `# Hand-off: agentic-dev-kit`), and it deletes that file last. So an
  interrupted run can be repeated, and once the kit handoff is gone the step becomes a
  no-op and can never touch the new project's `docs/HANDOFF.md`, decision log or specs.
  (My call, from the builder check.)
- `finish`: deletes the setup tooling (`.claude/setup/`, untracked files inside it
  included, and `.claude/commands/setup-repo.md`). Idempotent.

Both deleting subcommands refuse to
  run (exit 2) when the repo looks like the kit itself (for example, the `origin`
  remote matches the manifest's `template_repo`). Builder picks the detection, but
  running `remove` inside `agentic-dev-kit` must be impossible by accident, including
  in a kit clone with no remote yet (the kit has not been pushed).

Run with `python .claude/setup/setup_repo.py <subcommand>`. All file I/O UTF-8; output
ASCII-safe.

### Kit-side test

`tests/test_setup_repo.py` includes a test that runs the classification against this
kit's real `git ls-files` and fails on any unlabeled or double-labeled file. Plus unit
tests for pattern matching, idempotent `remove-history` and `finish` in a temp folder,
the marker guard (a new project `docs/HANDOFF.md` survives `remove-history`), unlabeled
files kept in project mode, and the kit-refusal guard (`check_workflow_updates.py`
already has an `is_template_repo_itself` check the builder can reuse).
Run: `python -m unittest discover -s .claude/setup/tests`.

### `/setup-repo` flow (fresh template copy)

1. Confirm this is a fresh template copy (kit's `docs/HANDOFF.md` present, or a
   previous partial run). Run `setup_repo.py check` and show what will be removed.
   Then run `setup_repo.py remove-history` (no-op on a rerun).
2. Ask the project name and a one-line description.
3. Show the layout explanation (below) and ask single project or monorepo. For a
   monorepo, ask the first subproject folder names and scopes.
4. Fill in `CLAUDE.md`: "What this repo is", `Layout`, handoff and decision-log paths,
   Scope glossary rows (monorepo). Keep the kit's commit types (including `data` and
   `derived`) and existing hard rules (including the immutable `input/` rule) in every
   repo (user, 2026-12-15: harmless where unused). Ask "Any rules Claude must always
   follow here?" and add answers to Hard rules; "none for now" is fine. Leave
   Conventions placeholders for the user unless they offer details.
5. Ask the license: MIT, Apache-2.0, CC-BY-4.0 (data/docs), or none for now. Record it in
   the README; tell the user to add the file in GitHub via **Add file → Create new file →
   `LICENSE` → Choose a license template**.
6. Write the starter README: name, description, license line, a "Working with Claude"
   section pointing to `CLAUDE.md` and `.claude/`.
7. Create `HANDOFF.md` from `.claude/templates/HANDOFF.template.md` at the path in
   `CLAUDE.md` (per subproject for a monorepo), and an empty decision log with the
   decision-log skill's header if the path is not `none`.
8. Ask whether to keep the startup update check (`check_on_startup`).
9. Run `setup_repo.py finish` (removes the setup tooling, this command included). This
   is always the last file change.
10. Draft a GitHub Desktop commit message (`chore: set up repo from agentic-dev-kit`).

Interruptions: until step 9, `/setup-repo` still exists and every step is safe to
repeat (`remove-history` is a no-op once done). On a rerun, Claude detects
already-written `CLAUDE.md`, README, `HANDOFF.md` and decision log and asks whether to
keep them. After step 9 only the commit message is left. (Builder check: removal moved
to the very end.)

### Layout explanation (shared text, user-approved wording)

> **Single project** (default): Best for standalone projects that can evolve
> independently. One handoff, one decision log, and optional commit scopes.
>
> **Monorepo** (multi-subproject): Best for modules that depend on each other, share
> interfaces, or form parts of a larger system. Each module keeps its own handoff and
> decision log. Choose this when modules evolve together, exchange inputs and outputs, or
> are meant to be chained or combined. The benefit is that changes across modules can be
> committed together in one commit. The cost: `/resume` asks which module you're working
> on, and every commit needs a scope. If projects only share a topic or an owner, use
> separate repos.

`CLAUDE.md` keeps the value `multi-subproject`; "monorepo" is the label shown to people.

### `adopt-repo` flow (existing repo)

Started from a session in the target repo:
`follow ../agentic-dev-kit/.claude/setup/adopt-repo.md` (any path to the kit clone works).

1. Locate the kit clone from the path given; run its `setup_repo.py list ships` to get
   what the kit offers.
2. Survey the target repo: existing `CLAUDE.md`, README, `.claude/` (settings, skills,
   commands), `.gitignore`, handoff-like files, decision logs (any format), LICENSE.
3. Walk the items one at a time. For each: what the repo has, what the kit offers, a
   proposal (add / merge / convert / skip), and the user's decision before any write:
   - `CLAUDE.md`: merge the kit's Workflow conventions and Hard rules into the existing
     file; layout question uses the shared explanation.
   - `.claude/settings.json`: merge the hook and plugin entries; never replace.
   - `.gitignore`: append missing kit lines.
   - commands, skills, templates, scripts: copy from the kit clone. When the repo
     already has a file with the same name (e.g. `spec-curation-scripts` already has
     `.claude/skills/evidence-snapshots/`), show the diff and offer keep, replace or
     merge. Nothing is overwritten without approval of that item.
   - decision logs: convert with the decision-log skill's conversion procedure.
   - `HANDOFF.md`: create from the template, seeded from what the survey found.
   - manifest (user, 2026-12-15, after final review): copy, then record components the
     user skipped, and components whose existing copy was kept, at the kit's current
     version with `"skipped": true`; record merged components at the kit's version.
     The startup update check ignores entries marked `"skipped"` (otherwise it would
     report them every session); `/sync-workflow` lists them separately ("skipped
     locally; newer upstream") so the user can still opt in, and removes the mark when
     the user syncs one. Versions stay 1.0.0 until the first stable release.
   - LICENSE: ask only if the repo has none.
4. Never copy kit-only files. Draft a commit message
   (`chore(workflow): adopt agentic-dev-kit`; scope per that repo's convention).

### Kit documentation changes

- README (user, 2026-12-15): step-by-step guidance for both paths, and a description of
  every command, so a person can use the kit from the README alone:
  - "What is included" table: add rows for `/setup-repo` and `.claude/setup/`
    (`adopt-repo`, shared reference, `kit-files.json`, `setup_repo.py`), noting they are
    kit-only and removed from project repos.
  - "Starting a new repository": Use this template, clone, open Claude Code, run
    `/setup-repo`; what it asks (name, description, layout with the shared layout
    explanation, hard rules, license, update check); what it changes and removes; then
    add the LICENSE in GitHub and commit in GitHub Desktop. Replaces manual Quick start
    steps 2–5.
  - "Adopting the kit in an existing repository": clone the kit next to the repo, open
    Claude Code in the existing repo, say
    `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md`; what the review covers,
    that nothing is overwritten without approval, then commit in GitHub Desktop.
  - A short description of each command (`/resume`, `/wrap-up`, `/sync-workflow`,
    `/setup-repo`, `adopt-repo`): when to use it and what it does.
- README "Maintaining agentic-dev-kit": add "label new files in
  `.claude/setup/kit-files.json`" (the test enforces it).
- `CHANGELOG.md`: entry under 1.0.0 (versions stay 1.0.0 until first push).

## Left to the builder

- Exact subcommand and flag names, output wording, and the kit-detection mechanism for
  `remove`'s guard.
- Whether `check` also verifies the rewritten `CLAUDE.md`/README after setup.
- Structure and wording of `setup-reference.md` and the two command files, within the
  flows above.

## Open (user)

- LICENSE for `agentic-dev-kit` itself (independent of this design; reminder).

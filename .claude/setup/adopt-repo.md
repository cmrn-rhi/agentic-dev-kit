<!-- version: 1.1.0 | updated: 2026-12-17 -->
# adopt-repo: bring agentic-dev-kit into an existing repo

Instructions for Claude. The user starts this from a session in their EXISTING repo (the target) by saying `follow <path-to-kit>/.claude/setup/adopt-repo.md`. The kit is a local clone; call its folder `<kit>`. This file is never copied into the target repo.

This is a review conversation, not an install. The goal is that nothing in the target is overwritten, merged or deleted unless the user approved that specific item.

## Ground rules

- **Never run `git commit`, `git push` or `git add`.** The user commits in GitHub Desktop.
- **No network calls.** Work only on local files. Use `python`, never `python3`.
- **UTF-8 explicitly** for every read and write.
- **One item at a time.** For each item say: what the target has, what the kit offers, and your proposal (**add**, **merge**, **convert** or **skip**). Then stop and wait for the user's decision. Make no write for that item before the decision. Never batch several items into one question.
- **Collisions:** when the target already has a file the kit would write, show the diff (read both files; summarise or show the differing lines) and offer **keep** (leave the target's file), **replace** (use the kit's), or **merge** (combine, showing the result before writing). Default to the safe option, keep.
- **Never replace wholesale** the target's `CLAUDE.md`, `.claude/settings.json`, README or decision logs. These are merged or converted only, and any converted decision log is written as a new file; the original stays.
- **Never offer kit-only files.** Files in the `history` and `tooling` lists of `<kit>/.claude/setup/kit-files.json` (the kit's `CHANGELOG.md`, `docs/`, `/setup-repo` and `.claude/setup/`, including this file) are never copied.
- Keep a running list of decisions (item, choice) as you go. You need it for the manifest (item 10) and the commit message.

Shared wording lives in `<kit>/.claude/setup/setup-reference.md` (in the kit, not the target). Read it first; the sections named below are in that file.

## Steps

### 1. Locate the kit and list what it offers

- Confirm `<kit>` from the path the user gave: it must contain `.claude/setup/setup_repo.py` and `.claude/workflow-manifest.json`. If not, stop and ask.
- Confirm the current folder is a different repo from `<kit>`. If it is the kit itself, stop.
- Run `python <kit>/.claude/setup/setup_repo.py list ships` from the target's folder. It prints the files the kit ships to projects (its root defaults to the kit that contains the script). Group them into components: commands, skills (one folder each), templates, scripts, plus `settings.json`, `workflow-manifest.json`, `.gitignore`, `CLAUDE.md`, `README.md`. This is the only set you may offer.

### 2. Survey the target

Ignore everything under any `input/` folder: those are immutable snapshots, never modified, and nothing there is a handoff, log or file to convert. Read, without changing anything: `CLAUDE.md`; the README; `.claude/` (settings, skills, commands, scripts, templates); `.gitignore`; handoff-like files (`HANDOFF.md`, `docs/*handoff*`, status or notes files); decision logs of any format (TSV files, or decisions written as sections of a design doc); `LICENSE`; the `git log` style of recent commit messages (to learn the scope convention); whether it is a single project or has several subproject folders.

Present the survey as a short table: item, present or absent, a few words on what it is. Note the name of the existing docs folder (for example `doc/` versus `docs/`). Note collisions with kit files by path (for example an existing `.claude/skills/evidence-snapshots/`). If the repo already has a docs folder under a different name from the kit's `docs/`, ask the user which folder to use for the handoff, decision log, and design docs and plans, and record that choice in CLAUDE.md's Session handoff, Design docs & plans, Decision log and Kit reports (`<folder>/kit-reports/`) lines (items 1, 7 and 8 then use that folder). Then ask the user to confirm the survey and the order you propose, and start with the first item in Step 3.

### 3. Walk the items

Go in this order, one item at a time, each with a proposal and the user's decision before any write. If an item does not apply (for example no decision log exists and the user wants none), say so and move on after they agree.

1. **`CLAUDE.md`: merge, never replace.**
   - If the target has none: propose adding the kit's `CLAUDE.md` and then filling it in as described in `## Filling in CLAUDE.md` of the reference.
   - If it has one: propose merging only the kit's **Workflow conventions** (layout, session handoff, design docs and plans, session commands, decision log, kit reports, Git & GitHub Desktop, commit style) and **Hard rules** (UTF-8, immutable snapshots, network calls) into the existing file. Keep every existing line. For each kit rule, point out where it overlaps or conflicts with an existing rule, and let the user choose per rule. Do not duplicate rules the target already states in its own words.
   - Layout: show `## Layout explanation` from the reference and ask single project or monorepo (the survey may already suggest the answer; confirm it). Record `single` or `multi-subproject`. For a monorepo, ask the subproject folders and scope names and add the Scope glossary rows.
   - Use `## Hard rules question` from the reference for any extra rules, and `## Filling in CLAUDE.md` for the handoff, decision-log, kit-reports and glossary paths. Show the proposed edits to the file as a diff before writing.
2. **`.claude/settings.json`: merge, never replace.** Read the target's file (or treat it as `{}`). Add the kit's `hooks.SessionStart` entry (the update check) and the kit's `enabledPlugins` entries, leaving every existing key, hook and plugin in place; skip an entry that is already there. Show the merged JSON, get approval, then write it as valid JSON (check it parses). If the user declines the startup hook, skip it and tell them `check_on_startup` can also be set to `false` in the manifest. If the target has no `.claude/settings.json`, the merge is simply the kit's file.
3. **`.gitignore`: append only.** Compare the kit's lines with the target's, and propose appending only the kit lines that are missing, under a short comment. Never remove or reorder existing lines.
4. **Commands** (`warm-up`, `wrap-up`, `sync-workflow`): copy from `<kit>/.claude/commands/` one command at a time. Collision rules as in the ground rules.
5. **Skills** (one at a time, each skill folder as a unit: `decision-log`, `evidence-snapshots`, and any others the list shows): if the target has no skill of that name, propose **add** (copy the whole folder). If it has one with the same name (for example `evidence-snapshots`), show the diff between the two `SKILL.md` files and the file lists, and offer keep, replace or merge. Skills that exist only in the target (for example project-specific ones such as `component-file-ownership`) are not touched and are not mentioned beyond the survey. If the target's skill is project-specific, keep is usually right; say so as a proposal, not a decision.
6. **Templates and scripts** (`.claude/templates/HANDOFF.template.md`, `.claude/scripts/`): copy, with the same collision rules. Note that the update-check script is what the settings hook runs, so adding the hook (item 2) without the script, or the reverse, is inconsistent; point that out if the user skips one.
7. **Decision logs: convert, never overwrite.**
   - The decision-log skill's Step 5 ("Convert an existing log") is the procedure. Use the target's copy at `.claude/skills/decision-log/SKILL.md` if the skill was just added or already exists; otherwise read it from `<kit>/.claude/skills/decision-log/SKILL.md`. Point to that procedure; do not re-describe it here. It ends with an independent review before approval; give any other file the adoption converts the same kind of review (a fresh reviewer comparing the original and the converted file for anything lost or changed in meaning).
   - A repo may have more than one log in different formats (for example a TSV and decisions written as sections of a design doc). Treat each as its own item: say what the log is, propose converting it (or leaving it as it is), and wait for the user's decision. The original is never edited; the conversion is written as a new file next to it, to be reviewed before it replaces anything.
   - If the target has no decision log, propose a new empty one at the path in `CLAUDE.md` (`## First HANDOFF.md and decision log` in the reference), or `none` if the user does not want one.
   - Set the `Decision log:` line in `CLAUDE.md` to the path of the log the user finally chooses (more than one path is fine for a monorepo).
8. **`HANDOFF.md`: create from the template, seeded from the survey.** If the repo already has a handoff-like file, show it and ask whether to keep it as it is or create the kit's `HANDOFF.md` alongside; never overwrite. Otherwise create it from `.claude/templates/HANDOFF.template.md` at the path in `CLAUDE.md` (per subproject for a monorepo), following `## First HANDOFF.md and decision log`, but seed it from what the survey found instead of the fresh-repo defaults: current stage and Stage Checklist from the repo's README or notes, Objective Status from its tests and open snapshots, Decision log latest id and open count from the log (run the decision-log checker if present). Present the draft and wait for approval before writing. Keep it under 80 lines.
9. **LICENSE: only if absent.** If the repo already has a LICENSE, say so and ask nothing more. If not, use `## License` from the reference: give the FYI, ask one question, and record the answer (a README line if the user agrees). Do not write license text. The README is otherwise left alone: never replace it. The kit's README is not offered; at most propose a "Working with Claude" section (see `## Starter README`) appended to the existing README, and only with approval.
10. **`.claude/workflow-manifest.json`: copy and adjust.** Do this last, once you know every decision. Copy `<kit>/.claude/workflow-manifest.json` to the target (if the target already has a manifest, merge component entries into it instead, keeping its other keys), then:
    - Record every component at the kit's current version. Add `"skipped": true` to the entry of each component the user **skipped** and of each one whose existing copy was **kept** (the user chose their own copy). Merged, replaced and freshly added components get the kit's version with no mark. (Do not remove skipped entries: the update check reports any component missing locally as NEW.)
    - When you propose a skip or keep for a component, tell the user that the startup update check ignores components marked `"skipped"`, and that `/sync-workflow` still lists them (as "skipped locally; newer upstream") so they can opt in later.
    - Ask whether to keep `check_on_startup` as `true`; set the user's answer there, editing only that value.
    - Show the resulting file (or a summary of each component: added / replaced / kept / merged / skipped, and its version) and get approval before writing.

### 4. Verify

- Parse `.claude/settings.json` and `.claude/workflow-manifest.json` as JSON.
- If a decision log is in use, run `python .claude/skills/decision-log/scripts/check_decision_log.py <log>`; it must exit 0.
- Run `git status --short` and list every changed or new file back to the user. Confirm that nothing from the `history` or `tooling` lists was copied, and that `CLAUDE.md`, the settings file, the README and any decision log were merged or converted, not replaced.

### 5. Commit message

Draft a GitHub Desktop commit message and present it as a copy-paste block. Do not commit.

- **Summary:** `chore(workflow): adopt agentic-dev-kit`. Use the scope that fits this repo's convention: in a monorepo with a Scope glossary, `workflow` (as in the kit's own glossary); in a single-project repo where scopes are optional or absent, leave out the parentheses and use `chore: adopt agentic-dev-kit`. Match the convention you saw in the target's recent commits.
- **Description:** a short bulleted list from the running decisions list, grouped as added, merged, converted, kept, skipped. Add reminders that apply: if the user chose a license, add `LICENSE` on GitHub after pushing this commit, then pull (`## License`); any `.converted.tsv` file to review and swap in; fill in the Conventions section of `CLAUDE.md`.

Then tell the user the review is finished and that they can commit in GitHub Desktop.

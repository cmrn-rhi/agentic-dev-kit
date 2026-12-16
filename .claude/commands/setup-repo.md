---
description: One-time setup of a repo created with "Use this template" - clears the kit's own history, fills in CLAUDE.md, writes a starter README, HANDOFF.md and decision log, then removes itself.
---
<!-- version: 1.0.0 | updated: 2026-12-15 -->

Set up this repository from a fresh copy of agentic-dev-kit. Run it once. **Never run `git commit` or `git push`** - the user commits in GitHub Desktop. Ask one question at a time, in plain language, and wait for each answer. Use UTF-8 for every read and write.

Shared wording lives in `.claude/setup/setup-reference.md`; the sections named below are in that file. Read it first.

**Stop rules:** if `check` exits non-zero, or any `setup_repo.py` command exits 2, show the output and stop. Do not work around it.

**Rerun rule:** setup may be interrupted, so each step must tell kit content from content already written. Decide per item:
- `CLAUDE.md` is still the kit's if the HTML comment under "What this repo is" (it starts `<!--` and contains `sentences describing the repository's purpose`) is still there; otherwise it is written.
- `README.md` is still the kit's if its first heading is `# agentic-dev-kit`; otherwise it is written.
- `HANDOFF.md` and the decision log are written if the kit's `docs/HANDOFF.md` is gone and the file exists at the path in `CLAUDE.md`.

For each item that is already written, ask: keep it or rewrite it? Never overwrite without an answer. If the user keeps an item, skip every step that fills it in: keep `CLAUDE.md` means skip step 4 entirely, including the hard-rules question (so no duplicate bullets); keep README skips step 6 (the license answer from step 5 is still recorded only if README is rewritten); keep HANDOFF/decision log skips that file in step 7.

## Steps

1. **Check and clear the kit's history:**
   - Run `python .claude/setup/setup_repo.py check`. If it exits non-zero, stop. (It prints only counts, not file names.)
   - Run `python .claude/setup/setup_repo.py list history`: the exact files `remove-history` would delete right now.
   - If the kit's `docs/HANDOFF.md` (title `# Hand-off: agentic-dev-kit`) is present, this is a first run. Tell the user in plain words, from the `history` and `tooling` lists in `.claude/setup/kit-files.json`: the kit's own history will be removed now (`CHANGELOG.md`, `.github/` (the kit's issue form) and everything in `docs/`: the kit's handoff, decision log, Evidence Snapshots, specs and plans), and the setup tooling (`.claude/setup/` and this command) will be removed at the very end. Show the exact paths from `list history` (so any files the user added under `docs/` are named) and ask the user to confirm before removing anything. If they say no, stop.
   - Then run `python .claude/setup/setup_repo.py remove-history`.
   - If the kit's `docs/HANDOFF.md` is gone, this is a rerun. Say plainly that the project's own `docs/` files are not touched and `remove-history` has nothing left to do (it is a harmless no-op; run it or skip it). If `.claude/setup/` is missing, setup already finished: only the commit message (step 10) is left.

2. **Name and description:** ask the project name, then a one-line description.

3. **Layout:** show the text in `## Layout explanation`, then ask: single project or monorepo? For a monorepo, ask for the first subproject folder name(s) and a short scope name for each.

4. **Fill in `CLAUDE.md`:** follow `## Filling in CLAUDE.md`. Then ask the question in `## Hard rules question` and add the answer ("none for now" is fine).

5. **License:** give the FYI in `## License`, ask the one question, and record the answer for the README.

6. **Starter README:** write it as described in `## Starter README`, with the license line from step 5.

7. **HANDOFF.md and decision log:** create them as described in `## First HANDOFF.md and decision log`, at the paths now in `CLAUDE.md`. Skip the decision log if its path is `none`.

8. **Update check:** ask whether to keep the startup update check (it looks at the kit's GitHub page for newer workflow files when a session starts). Set `check_on_startup` in `.claude/workflow-manifest.json` to `true` or `false` accordingly, editing only that value.

9. **Finish:** run `python .claude/setup/setup_repo.py finish`. This removes the setup tooling, including this command, and is always the last file change - make no edits after it. If `finish` fails partway (for example a locked file), this command file may already be gone: tell the user to fix the cause and rerun `python .claude/setup/setup_repo.py finish` directly.

10. **Commit message:** draft a GitHub Desktop commit message and present it as a copy-paste block:
    - **Summary:** `chore: set up repo from agentic-dev-kit`
    - **Description:** a short bulleted list of what changed. Tell the user to commit and push first, and only then, if they chose a license, add `LICENSE` on GitHub and pull it (`## License`).

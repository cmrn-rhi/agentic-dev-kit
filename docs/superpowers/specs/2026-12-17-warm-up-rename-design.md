# Rename `/resume` to `/warm-up`, and retire components cleanly

Date: 2026-12-17 · Source: kit report `2026-12-17_spec-curation-scripts_KR-001_resume-shadowed-by-built-in.md`

## Why

Claude Code has a built-in `/resume` (reopen a past conversation). Depending on the Claude
Code version or client, it can take precedence over the kit's `/resume`, so typing
`/resume` may never run the kit's session opener (it did in spec-curation-scripts; it did
not in the kit on 2026-12-17). A command that works only sometimes is broken. `/warm-up`
pairs with `/wrap-up` and does not collide.

Renaming exposed a second gap: the update check and `/sync-workflow` only look at
components the kit still has. A project that installed `commands/resume` would be offered
`commands/warm-up` as NEW and keep the old file, and its collision, forever.

## Goals

- The kit's session opener is `/warm-up` everywhere it ships or is described.
- The kit can declare a component retired; projects that still have it are told, with
  its replacement, and `/sync-workflow` offers to delete its files.
- A kit test fails if a shipped command or skill takes a Claude Code built-in name, or if
  a component vanishes from the manifest without a `retired` entry.

## Non-goals

- No migration of existing projects by hand: adk-trial-1 is deleted and
  spec-curation-scripts never installed `/resume`.
- No version bumps (D011): `commands/warm-up` ships at `1.0.0`.
- Dated design docs, plans and evidence snapshots keep saying `/resume`: they are records.

## Approaches

1. **Infer removals** (local key missing upstream). No upkeep, but it flags any
   project-added manifest entries and cannot name a replacement.
2. **Declare removals in a `retired` section** of the kit manifest. Precise and can name
   the replacement; needs an entry per removal, enforced by a test. **Chosen** (user,
   2026-12-17): it fits the manifest's existing declare-and-read style (`"skipped"`).
3. **Both.** More code for little gain over 2.

## Design

**Manifest.** `.claude/workflow-manifest.json` gains a top-level `retired` object:

```json
"retired": {
  "commands/resume": {
    "replaced_by": "commands/warm-up",
    "since": "2026-12-17",
    "files": [".claude/commands/resume.md"]
  }
}
```

`replaced_by` is optional. `commands/resume` leaves `components`; `commands/warm-up`
(`.claude/commands/warm-up.md`, `1.0.0`) joins it.

**Update check** (`check_workflow_updates.py`, `compare_components`). For each upstream
`retired` key that is in the local `components` (skipped or not), add a line
`- commands/resume: RETIRED (replaced by commands/warm-up)`. A missing or malformed
`retired` is ignored. The printed heading becomes neutral enough to cover retirements.

**`/sync-workflow`.** Step 3 lists a "retired upstream" group (component, replacement,
files that exist locally). Step 4, for each one the user approves: delete only its listed
files that are under `.claude/` and not project-owned, remove its entry from the local
manifest, and offer to sync the replacement if it is not installed. Never pre-selected.

**Rename.** `git mv .claude/commands/resume.md .claude/commands/warm-up.md`, then replace
the name in: `commands/warm-up.md` itself, `commands/wrap-up.md`, `setup/kit-files.json`,
`setup/setup-reference.md`, `setup/adopt-repo.md`, `setup/tests/test_setup_repo.py`,
`workflow-manifest.json`, root `CLAUDE.md` (Session commands line), `README.md`,
`CHANGELOG.md` (new entry; the 1.0.0 `commands/resume` line notes the rename). The kit's
own `docs/HANDOFF.md` is updated at wrap-up.

**Tests** (in `.claude/setup/tests/`, kit tooling, not shipped):
- No `.claude/commands/*.md` stem or `.claude/skills/*/` folder name is in a fixed set of
  Claude Code built-in command names (e.g. `add-dir`, `agents`, `clear`, `compact`,
  `config`, `context`, `cost`, `doctor`, `exit`, `export`, `help`, `hooks`, `init`,
  `login`, `logout`, `mcp`, `memory`, `model`, `permissions`, `plugin`, `resume`,
  `review`, `rewind`, `security-review`, `status`, `upgrade`, `usage`, `vim`). Offline; a
  comment says to extend the set when Claude Code adds commands.
- Every `retired` key is absent from `components`, and its `files` do not exist in the kit.
- Every key in a fixed list of all component keys ever shipped (in the test) is either in
  `components` or in `retired`, and every `components` key is in that list, so adding or
  removing a component means touching the list and, for a removal, `retired`. (My call:
  simpler and steadier than reading git history in a test.)

Update-check tests (`.claude/scripts/tests/`): retired-and-installed is reported with its
replacement; retired-but-not-installed is silent; missing/malformed `retired` is ignored.

## Left to the builder

Exact wording of the update-check heading and `/sync-workflow` group text; the final
built-in list.

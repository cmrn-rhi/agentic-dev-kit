# `/setup-repo` and `adopt-repo` Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add `/setup-repo` (one-time setup of a fresh template copy) and `adopt-repo` (reviewed adoption of the kit into an existing repo), backed by a tested file-classification script.

**Architecture:** All setup tooling lives under `.claude/setup/` plus the slash command `.claude/commands/setup-repo.md`. `kit-files.json` labels every tracked kit file; `setup_repo.py` reads it to check, list, remove the kit's history, and finally remove the tooling itself. The two instruction files share `setup-reference.md`.

**Tech Stack:** Python 3 standard library, `unittest`, Markdown command files.

**Spec:** `docs/superpowers/specs/2026-12-15-setup-repo-design.md`

## Global Constraints

- Explicit UTF-8 on every file read and write; stdout/stderr reconfigured with `encoding="utf-8", errors="replace"` (same as `check_decision_log.py:main`).
- Standard library only. Invoke as `python`, never `python3`.
- No network calls.
- Never run `git commit` or `git push`. Each task ends with a checkpoint where the user reviews and commits in GitHub Desktop; the plan gives the suggested message.
- Neither tool is added to `.claude/workflow-manifest.json`.
- Component headers: new Markdown files start with `<!-- version: 1.0.0 | updated: 2026-12-15 -->`; versions stay 1.0.0 until first push.
- Layout explanation text is copied verbatim from the spec's "Layout explanation" section.
- Exit codes for `setup_repo.py`: `0` ok, `1` problems found (`check`), `2` refused, usage error, or unreadable `kit-files.json`.

## Review Focus

1. Running `remove-history` or `finish` inside the kit itself (origin is `https://github.com/cmrn-rhi/agentic-dev-kit.git`) must refuse with exit 2 and delete nothing — test in Task 2.
2. A new project's `docs/HANDOFF.md` (any title other than the kit's) must survive `remove-history` — test in Task 3.
3. Running `remove-history` twice, or after it was interrupted halfway, must succeed and finish the job — test in Task 3.
4. `list ships` run by path from another folder must list the kit's files, not the current folder's — test in Task 2.
5. Files under `docs/` that git does not track (for example a stray `docs/notes.txt`) are still removed by `remove-history` while the kit handoff is present — test in Task 3.

---

### Task 1: File labels and `check`

**Files:**
- Create: `.claude/setup/kit-files.json`
- Create: `.claude/setup/setup_repo.py`
- Test: `.claude/setup/tests/test_setup_repo.py`

**Interfaces:**
- Produces (in `setup_repo.py`):
  - `class SetupError(Exception)`
  - `LABELS = ("ships", "history", "tooling")`
  - `load_labels(path: Path) -> dict[str, list[str]]` — reads `kit-files.json`; raises `SetupError` on bad JSON or a missing key.
  - `matches(path: str, pattern: str) -> bool` — pattern ending in `/` is a folder prefix, otherwise exact; both use `/` separators.
  - `classify(path: str, labels: dict[str, list[str]]) -> str` — one of `LABELS`, `"unlabeled"`, or `"multiple"`.
  - `tracked_files(root: Path) -> list[str]` — `git ls-files` in `root`, POSIX paths, sorted; raises `SetupError` if git fails.
  - `check(root: Path, labels: dict, kit_mode: bool) -> list[str]` — problem lines. `"multiple"` is always a problem; `"unlabeled"` is a problem only when `kit_mode`.
  - `SETUP_DIR = Path(__file__).resolve().parent`, `DEFAULT_ROOT = SETUP_DIR.parents[1]`
  - `main(argv: list[str] | None = None) -> int` with subcommand `check [--kit] [--root PATH]`.

`kit-files.json` content (exact):

```json
{
  "schema_version": "1",
  "ships": [
    ".claude/commands/resume.md",
    ".claude/commands/wrap-up.md",
    ".claude/commands/sync-workflow.md",
    ".claude/scripts/",
    ".claude/skills/",
    ".claude/templates/",
    ".claude/settings.json",
    ".claude/workflow-manifest.json",
    ".gitignore",
    "CLAUDE.md",
    "README.md"
  ],
  "history": ["CHANGELOG.md", "docs/"],
  "tooling": [".claude/commands/setup-repo.md", ".claude/setup/"]
}
```

`history` + `tooling` together are the spec's "kit-only" list (split so the two removal steps each own one).

- [ ] **Step 1: Write failing tests** in `test_setup_repo.py` (same import style as `test_check_decision_log.py`: `sys.path.insert(0, str(Path(__file__).resolve().parents[1]))`):
  - `test_matches_prefix_and_exact`: `matches(".claude/skills/x/SKILL.md", ".claude/skills/")` is True; `matches("CLAUDE.md", "CLAUDE.md")` True; `matches("CLAUDE.md.bak", "CLAUDE.md")` False; `matches(".claude/settings.local.json", ".claude/settings.json")` False.
  - `test_classify_labels`: with the real `kit-files.json`, `README.md` → `"ships"`, `docs/HANDOFF.md` → `"history"`, `.claude/setup/setup_repo.py` → `"tooling"`, `src/app.py` → `"unlabeled"`; a labels dict with `"a/"` in both `ships` and `history` gives `"multiple"` for `a/b`.
  - `test_kit_every_tracked_file_labeled`: `check(DEFAULT_ROOT, load_labels(SETUP_DIR / "kit-files.json"), kit_mode=True) == []` — the maintainer guard.
  - `test_project_mode_keeps_unlabeled`: in a temp git repo (`git init`, write and `git add` `LICENSE` and `.claude/setup/kit-files.json` copied in), `check(..., kit_mode=False) == []` and `kit_mode=True` returns one problem naming `LICENSE`.
  - `test_load_labels_bad_json`: invalid JSON raises `SetupError`; `main(["check", "--root", <temp dir with bad kit-files.json>])` returns 2. (`main` reads labels from `<root>/.claude/setup/kit-files.json`.)

- [ ] **Step 2: Run** `python -m unittest discover -s .claude/setup/tests -v` — expect import failure.

- [ ] **Step 3: Implement** the functions above. `check` output on stdout: one line per problem, then a summary `N files: ships X, history Y, tooling Z, unlabeled U; P problems`. Exit 0 if no problems, else 1.

- [ ] **Step 4: Run** the tests — expect all pass, including the real-kit guard.

- [ ] **Step 5: Checkpoint** — user commits in GitHub Desktop: `feat(workflow): add kit file labels and setup check`.

### Task 2: Kit guard and `list ships`

**Files:**
- Modify: `.claude/setup/setup_repo.py`
- Test: `.claude/setup/tests/test_setup_repo.py`

**Interfaces:**
- Consumes: `load_labels`, `classify`, `tracked_files`, `DEFAULT_ROOT` (Task 1).
- Produces:
  - `is_kit_itself(root: Path) -> bool` — True if `root`'s `remote.origin.url` normalizes equal to the `template_repo` in `root/.claude/workflow-manifest.json`; or, when there is no origin, if `root.name == "agentic-dev-kit"`. Reuse `normalize_repo_url` by importing it from `.claude/scripts/check_workflow_updates.py` (add that folder to `sys.path`).
  - `ships_list(root: Path, labels: dict) -> list[str]` — tracked files classified `"ships"`.
  - `main` subcommand `list ships [--root PATH]` printing one path per line.

- [ ] **Step 1: Write failing tests:**
  - `test_is_kit_itself_real_kit`: `is_kit_itself(DEFAULT_ROOT)` is True.
  - `test_is_kit_itself_by_origin`: temp git repo named `project-x` with the kit's manifest copied and `git remote add origin https://github.com/cmrn-rhi/agentic-dev-kit` → True; with origin `https://github.com/someone/project-x.git` → False.
  - `test_is_kit_itself_no_origin`: temp folder `<tmp>/agentic-dev-kit` (git init, no remote) → True; `<tmp>/project-x` → False.
  - `test_list_ships_from_other_cwd`: with `os.chdir` to a temp dir, capture `main(["list", "ships"])`; output contains `.claude/commands/resume.md` and not `CHANGELOG.md` or `.claude/setup/setup_repo.py`.

- [ ] **Step 2: Run** the tests — expect the new ones to fail.

- [ ] **Step 3: Implement** `is_kit_itself`, `ships_list` and the `list ships` subcommand.

- [ ] **Step 4: Run** the tests — expect all pass.

- [ ] **Step 5: Checkpoint** — `feat(workflow): add kit guard and ships list`.

### Task 3: `remove-history` and `finish`

**Files:**
- Modify: `.claude/setup/setup_repo.py`
- Test: `.claude/setup/tests/test_setup_repo.py`

**Interfaces:**
- Consumes: `load_labels`, `matches`, `is_kit_itself` (Tasks 1–2).
- Produces:
  - `KIT_HANDOFF_TITLE = "# Hand-off: agentic-dev-kit"`
  - `has_kit_handoff(root: Path) -> bool` — `root/docs/HANDOFF.md` exists and one of its first 5 lines, stripped, equals `KIT_HANDOFF_TITLE`.
  - `remove_history(root: Path, labels: dict) -> list[str]` — if not `has_kit_handoff`, returns `[]` and deletes nothing. Otherwise deletes every file on disk (tracked or not) matching a `history` pattern, `docs/HANDOFF.md` last, then empty folders left under those prefixes. Returns removed paths.
  - `finish(root: Path, labels: dict) -> list[str]` — deletes every `tooling` path (`shutil.rmtree` for folder prefixes, `unlink` for files), `.claude/setup/` last; missing paths are skipped. Labels must be loaded before deleting.
  - `main` subcommands `remove-history [--root PATH]` and `finish [--root PATH]`: both return 2 with `refused: this looks like agentic-dev-kit itself` and delete nothing when `is_kit_itself(root)`. Print each removed path and a count.

Helper for tests: `make_template_copy(tmp: Path, name="project-x") -> Path` — `git init` a folder, copy in `kit-files.json` and the manifest, write `CHANGELOG.md`, `docs/decisions.tsv`, `docs/superpowers/specs/a.md`, `docs/HANDOFF.md` (first lines `<!-- version ... -->` then `# Hand-off: agentic-dev-kit`), `README.md`, `.claude/commands/setup-repo.md`, `.claude/setup/setup_repo.py` (dummy), and `git add` them.

- [ ] **Step 1: Write failing tests:**
  - `test_remove_history_removes_kit_history`: after `remove_history`, `CHANGELOG.md` and `docs/` contents are gone; `README.md` and `.claude/setup/` remain.
  - `test_remove_history_untracked_docs_file`: an untracked `docs/notes.txt` is also removed.
  - `test_remove_history_keeps_project_handoff`: replace `docs/HANDOFF.md` with `# Hand-off: project-x` → `remove_history` returns `[]` and every `docs/` file remains.
  - `test_remove_history_rerun_after_interruption`: delete only `CHANGELOG.md` and `docs/decisions.tsv` by hand (simulated partial run, kit handoff still present) → `remove_history` completes; second call returns `[]`.
  - `test_finish_removes_tooling_idempotent`: `finish` removes `.claude/commands/setup-repo.md` and `.claude/setup/`; a second call returns `[]` without error (labels passed in, since the file is gone).
  - `test_main_refuses_in_kit`: in a template copy with origin set to the kit URL, `main(["remove-history", "--root", p])` and `main(["finish", "--root", p])` return 2 and every file remains.

- [ ] **Step 2: Run** the tests — expect the new ones to fail.

- [ ] **Step 3: Implement.**

- [ ] **Step 4: Run** the tests — expect all pass.

- [ ] **Step 5: Checkpoint** — `feat(workflow): add setup removal steps`.

### Task 4: Shared reference and `/setup-repo`

**Files:**
- Create: `.claude/setup/setup-reference.md`
- Create: `.claude/commands/setup-repo.md`

**Interfaces:**
- Consumes: `setup_repo.py check | remove-history | finish` (Tasks 1–3); `.claude/templates/HANDOFF.template.md`; the decision-log skill's 12-column header (copy the header line of `docs/decisions.tsv`).
- Produces: `setup-reference.md` sections, referenced by name from both instruction files: `## Layout explanation`, `## Filling in CLAUDE.md`, `## First HANDOFF.md and decision log`, `## Hard rules question`, `## License`, `## Starter README`.

Contents follow the spec exactly:
- `setup-reference.md`: the layout text verbatim; `CLAUDE.md` fields (What this repo is, `Layout` value `single` or `multi-subproject` with "monorepo" as the label shown, handoff and decision-log paths, Scope glossary rows for a monorepo); keep all commit types and existing hard rules; the hard-rules question with "none for now" allowed; license options (MIT, Apache-2.0, CC-BY-4.0 for data/docs, none for now), recorded in the README, file added via GitHub **Add file → Create new file → `LICENSE` → Choose a license template**; starter README (name, description, license line, "Working with Claude" pointing to `CLAUDE.md` and `.claude/`).
- `setup-repo.md`: the ten-step flow from the spec's "`/setup-repo` flow", in order, with exact script commands (`python .claude/setup/setup_repo.py check`, `... remove-history`, `... finish`); stop if `check` exits non-zero or any script exits 2; on a rerun, ask before overwriting an already-written `CLAUDE.md`, README, `HANDOFF.md` or decision log; `finish` is always the last file change; end with the commit message `chore: set up repo from agentic-dev-kit`; never commit.

- [ ] **Step 1: Write both files.**
- [ ] **Step 2: Verify** — `python -m unittest discover -s .claude/setup/tests -v` still passes (the new files fall under labeled prefixes; `setup-repo.md` is labeled `tooling`).
- [ ] **Step 3: Dry run** — clone the kit locally into the scratchpad (`git clone <kit path> <scratchpad>/project-x`; origin is then a local path, so the guard allows it). Copy over the uncommitted working files if they are not committed yet. Follow `setup-repo.md` there with test answers (name `project-x`, single project, MIT). Expect: `CLAUDE.md` filled, starter README, no `CHANGELOG.md`, new `docs/HANDOFF.md` and `docs/decisions.tsv` (checker: `python .claude/skills/decision-log/scripts/check_decision_log.py docs/decisions.tsv` reports 0 rows, 0 errors), no `.claude/setup/` or `setup-repo.md`. Then repeat on a fresh clone with an interruption after step 4 and confirm a rerun completes. Report results; delete the scratch clones.
- [ ] **Step 4: Checkpoint** — `feat(workflow): add /setup-repo command`.

### Task 5: `adopt-repo`

**Files:**
- Create: `.claude/setup/adopt-repo.md`

**Interfaces:**
- Consumes: `python <kit>/.claude/setup/setup_repo.py list ships` (Task 2); `setup-reference.md` sections (Task 4); the decision-log skill's conversion procedure.

Contents follow the spec's "`adopt-repo` flow": started by `follow <path-to-kit>/.claude/setup/adopt-repo.md` from a session in the target repo; survey; walk items one at a time with add / merge / convert / skip and the user's decision before every write; collisions show the diff and offer keep / replace / merge; `CLAUDE.md` and `.claude/settings.json` are merged, never replaced; `.gitignore` gets missing kit lines appended; manifest copied with skipped components removed and kept or merged components set to `0.0.0`; LICENSE asked only if absent; never copy `history` or `tooling` files; end with `chore(workflow): adopt agentic-dev-kit` (scope per the target repo's convention); never commit.

- [ ] **Step 1: Write the file.**
- [ ] **Step 2: Verify** — tests still pass; read-through against each bullet of the spec's flow and anti-goals (no wholesale replacement of `CLAUDE.md`, settings, README or decision logs). The real first run happens later in `spec-curation-scripts`.
- [ ] **Step 3: Checkpoint** — `feat(workflow): add adopt-repo instructions`.

### Task 6: Kit documentation

**Files:**
- Modify: `README.md`
- Modify: `CHANGELOG.md`

- [ ] **Step 1: README**, per the spec's "Kit documentation changes":
  - "What is included" table: rows for `.claude/commands/setup-repo.md` and `.claude/setup/` (marked kit-only, removed from project repos).
  - New "Commands" section: one short paragraph each for `/resume`, `/wrap-up`, `/sync-workflow`, `/setup-repo`, `adopt-repo` — when to use it and what it does.
  - Replace "Quick start" with "Starting a new repository" (Use this template → clone → open Claude Code → `/setup-repo`; what it asks; what it changes and removes; add LICENSE in GitHub; commit in GitHub Desktop). Keep the one-time "enable Template repository" note.
  - New "Adopting the kit in an existing repository" (clone the kit next to the repo; in the existing repo say `follow ../agentic-dev-kit/.claude/setup/adopt-repo.md`; what the review covers; nothing overwritten without approval; commit in GitHub Desktop).
  - "Maintaining agentic-dev-kit": add "Label every new file in `.claude/setup/kit-files.json` (`ships`, `history` or `tooling`); `python -m unittest discover -s .claude/setup/tests` fails until you do."
- [ ] **Step 2: CHANGELOG** — under `[1.0.0]` → Added: `/setup-repo` and `adopt-repo` (kit-only, not in the manifest), `kit-files.json` and `setup_repo.py` with tests.
- [ ] **Step 3: Verify** — all tests pass: `python -m unittest discover -s .claude/setup/tests -v` and `python -m unittest discover -s .claude/skills/decision-log/tests`.
- [ ] **Step 4: Checkpoint** — `docs: document setup and adoption paths`.

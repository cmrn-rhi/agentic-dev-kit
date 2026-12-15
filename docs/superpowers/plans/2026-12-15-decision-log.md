# Decision Log Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `decision-log` skill to agentic-dev-kit: a fixed TSV format with structured links, a read-only stdlib checker with current/open views, a conversion procedure for existing logs, and hooks into `/wrap-up` and `/resume`.

**Architecture:** One self-contained Python script (`check_decision_log.py`) holds pure functions for loading, row checks, link checks and views, plus a thin CLI; `unittest` tests sit beside it in the skill folder. `SKILL.md` and `references/decision-log-schema.md` carry every judgment rule (recording, restate-and-supersede, conversion). Kit files (commands, template, manifest, docs) point at the skill.

**Tech Stack:** Python 3.9+ standard library only (`argparse`, `dataclasses`, `json`, `re`, `datetime`, `pathlib`, `unittest`); Markdown for the skill.

**Spec:** `docs/superpowers/specs/2026-12-15-decision-log-design.md`

## Global Constraints

- **Never run `git commit` or `git push`** (repo `CLAUDE.md`). Every "Checkpoint" step means: stop, show `git status --short`, and give the user the drafted GitHub Desktop Summary/Description; they commit.
- Prerequisite: the uncommitted `doc/` → `docs/` rename edits must be committed by the user before Task 5 edits the same files.
- Python standard library only; no network calls; checker is read-only.
- Read and write UTF-8 explicitly everywhere (`encoding="utf-8"`); files written by tools are UTF-8 without BOM.
- Columns are read **by header name**, never by position. Column convention order: `id, date, area, decision, reason, cost_if_wrong, decided_by, status, supersedes, related, notes_editable, source`.
- Required columns: `id, date, area, decision, reason, decided_by, status`.
- `status` ∈ `open | decided | superseded | withdrawn`. `decided_by` ∈ `human | agent-accepted | agent`, plus, when `.claude/decision-log.json` lists `people`, each name and `agent-accepted:<name>`.
- IDs match `^D\d+$`; existing IDs are never renumbered. Dates are `YYYY-MM-DD` and valid calendar dates.
- Cells are split on `\t` literally — **no CSV quoting**: a `"` is an ordinary character.
- LF or CRLF are both accepted; only mixed endings warn.
- `decision` cells over 600 characters warn (`LONG_DECISION_CHARS = 600`).
- Exit codes: `0` no errors (warnings allowed), `1` one or more errors, `2` file unreadable / bad arguments / bad config.
- All component versions stay `1.0.0` (nothing released yet); new manifest component `skills/decision-log` at `1.0.0`, `updated: 2026-12-15`.

## Review Focus

1. **Non-ASCII text on a Windows console.** Decision text containing `μ` or `°C` printed by `--current` through a cp1252 pipe must not crash; the CLI reconfigures stdout/stderr to UTF-8 with `errors="replace"`. → Task 3 test `test_views_survive_non_ascii_on_cp1252_stdout`.
2. **A log saved by Excel as "Text (Tab delimited)"** is cp1252, not UTF-8. Expect one clear message naming the file and "not valid UTF-8", exit 2 — not a traceback. → Task 1 test `test_non_utf8_file_raises_logreaderror`, Task 3 test `test_cli_exit_2_on_unreadable_file`.
3. **Literal quotes in a cell** (`Use "label" not ID`) must survive as-is and not shift columns. → Task 1 test `test_quotes_are_literal`.
4. **Whitespace-padded values** (`decided ` or ` D004`) must not produce a vocabulary error and a whitespace warning for the same cell; values are stripped for checks, and a trailing-whitespace warning is raised once. → Task 1 test `test_padded_status_warns_only`.
5. **Trailing newline and blank lines.** A final newline is normal; a blank line mid-file is skipped with a warning naming its line, not counted as a short row. → Task 1 test `test_blank_lines`.

---

## File Structure

| Path | Responsibility |
| --- | --- |
| `.claude/skills/decision-log/scripts/check_decision_log.py` | Load, check, view, CLI. Read-only. |
| `.claude/skills/decision-log/tests/test_check_decision_log.py` | `unittest` suite; builds tiny logs in temp dirs. |
| `.claude/skills/decision-log/SKILL.md` | Triggers and workflow: locate, record, look up, convert. |
| `.claude/skills/decision-log/references/decision-log-schema.md` | Columns, vocab, rules, cross-log citations, conversion mappings, report template. |
| `.claude/commands/wrap-up.md`, `.claude/commands/resume.md` | Call the skill / checker; fallback for non-format logs. |
| `.claude/templates/HANDOFF.template.md` | Add open decision count. |
| `CLAUDE.md`, `README.md`, `CHANGELOG.md`, `.claude/workflow-manifest.json` | Default path, docs, component entry. |

---

### Task 1: Load a log and check each row

**Files:**
- Create: `.claude/skills/decision-log/scripts/check_decision_log.py`
- Test: `.claude/skills/decision-log/tests/test_check_decision_log.py`

**Interfaces:**
- Produces:
  - Constants `ALL_COLUMNS: list[str]` (the 12, in convention order), `REQUIRED_COLUMNS: list[str]`, `STATUSES: tuple[str, ...]`, `DEFAULT_DECIDED_BY: tuple[str, ...]`, `LONG_DECISION_CHARS = 600`.
  - `class LogReadError(Exception)` — missing file, directory, or not UTF-8.
  - `@dataclass Finding(level: str, line: int | None, id: str | None, message: str)`; `level` is `"ERROR"` or `"WARNING"`; `str(finding)` → `ERROR line 5 (D004): <message>` (omit `line …`/`(id)` parts when None).
  - `@dataclass Row(line: int, cells: dict[str, str])` — `cells` keyed by header name, values **stripped**.
  - `@dataclass Log(path: Path, header: list[str], rows: list[Row], findings: list[Finding])` — `findings` holds load-time findings.
  - `load_log(path: Path) -> Log`
  - `load_people(log_path: Path, config: Path | None = None) -> list[str]` — when `config` is None, walk up from `log_path.parent` to the filesystem root looking for `.claude/decision-log.json`; return `[]` if none; raise `LogReadError` on invalid JSON or `people` not a list of strings.
  - `check_rows(log: Log, people: list[str]) -> list[Finding]`

Load-time findings (`load_log`): BOM → WARNING; mixed `\r\n`/`\n` → WARNING; any raw cell with leading/trailing spaces → one WARNING per cell; blank line → WARNING and skipped; missing required column or duplicate column name → ERROR (line 1); row with cell count ≠ header count → ERROR naming expected vs found, row excluded from `rows`; unknown extra columns → no finding (reported by `summary`, Task 3).

`check_rows`: empty required cell; `id` not `^D\d+$`; duplicate `id` (report on the second occurrence, naming the first line); invalid `date`; `status` not in `STATUSES`; `decided_by` not allowed (message lists allowed values); `decision` longer than 600 → WARNING.

- [ ] **Step 1: Write the failing tests**

Test helper (top of test file): `write_log(tmp: Path, rows: list[list[str]], header: list[str] = ALL_COLUMNS, newline: str = "\n", bom: bool = False, encoding: str = "utf-8") -> Path` joins cells with `\t`, lines with `newline`, adds a final newline. `valid_row(id="D001", **overrides) -> list[str]` returns a fully valid row in `ALL_COLUMNS` order (`date="2026-12-15"`, `area="test"`, `decision="Do X."`, `reason="Because Y."`, `decided_by="human"`, `status="decided"`, others empty). Import the script by inserting `Path(__file__).resolve().parents[1] / "scripts"` into `sys.path`.

```python
class LoadAndRowTests(unittest.TestCase):
    def test_valid_log_has_no_findings(self):  # two valid rows, LF
        log = load_log(p); self.assertEqual(log.findings + check_rows(log, []), [])
    def test_crlf_only_is_fine(self):  # newline="\r\n" -> no findings
    def test_mixed_line_endings_warn(self):  # one "\r\n", one "\n" -> 1 WARNING containing "mixed line endings"
    def test_bom_warns(self):  # bom=True -> WARNING containing "BOM"; header still parsed ("id" first)
    def test_non_utf8_file_raises_logreaderror(self):  # decision "μ" written with encoding="cp1252"
        with self.assertRaisesRegex(LogReadError, "not valid UTF-8"): load_log(p)
    def test_missing_file_raises_logreaderror(self): ...
    def test_columns_read_by_name(self):  # header reversed; rows reversed to match -> no findings; row.cells["status"] == "decided"
    def test_extra_column_allowed(self):  # header + ["owner"] -> no findings; cells["owner"] present
    def test_missing_required_column_errors(self):  # drop "status" -> ERROR line 1 mentioning "status"
    def test_duplicate_column_errors(self): ...
    def test_short_row_errors_and_is_excluded(self):  # row with 11 cells -> ERROR "expected 12 cells, found 11"; len(log.rows) == 0
    def test_quotes_are_literal(self):  # decision 'Use "label" not ID' -> cells["decision"] == 'Use "label" not ID'; no findings
    def test_padded_status_warns_only(self):  # status "decided " -> exactly one WARNING (whitespace), check_rows -> []
    def test_blank_lines(self):  # blank line between two rows -> 1 WARNING naming line 3; len(rows) == 2
    def test_empty_required_cell_errors(self):  # reason "" -> ERROR mentioning "reason"
    def test_bad_id_and_duplicate_id(self):  # "D1a" -> ERROR; two "D001" -> ERROR on second naming line 2
    def test_bad_date_errors(self):  # "2026-02-30" -> ERROR
    def test_bad_status_errors(self):  # "Decided" -> ERROR listing open, decided, superseded, withdrawn
    def test_decided_by_defaults_and_people(self):
        # "curator" -> ERROR with people=[]; no finding with people=["curator"];
        # "agent-accepted:curator" ok with people=["curator"]; "agent-accepted:bob" -> ERROR
    def test_long_decision_warns(self):  # 601 chars -> WARNING; 600 -> none
    def test_load_people_walks_up(self):  # tmp/.claude/decision-log.json {"people":["curator"]}, log in tmp/a/docs/ -> ["curator"]
    def test_load_people_bad_json_raises(self): ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: ERROR — `ModuleNotFoundError: No module named 'check_decision_log'`

- [ ] **Step 3: Implement the Task 1 interfaces in `check_decision_log.py`**

Read bytes, decode `utf-8-sig` after recording whether a BOM was present (catch `UnicodeDecodeError` → `LogReadError(f"{path}: not valid UTF-8 ...")`). Detect line endings on the raw text before splitting; split lines with `splitlines()`; cells with `line.split("\t")`. Header line is line 1; physical line numbers are 1-based. Header names are stripped.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: all Task 1 tests `ok`.

- [ ] **Step 5: Checkpoint** — user commits. Draft: `feat(workflow): add decision log loader and row checks`.

---

### Task 2: Check links between decisions

**Files:**
- Modify: `.claude/skills/decision-log/scripts/check_decision_log.py`
- Test: `.claude/skills/decision-log/tests/test_check_decision_log.py`

**Interfaces:**
- Consumes: `Log`, `Row`, `Finding` from Task 1.
- Produces: `parse_refs(cell: str) -> list[str]` (split on whitespace, drop empties); `check_links(log: Log) -> list[Finding]`.

Rules (all ERROR unless stated): a `supersedes` token with a `prefix:` (contains `:`) → ERROR "cannot supersede a decision in another log"; a `related` token with a prefix → WARNING "not verified (other log)"; any unprefixed `supersedes`/`related` ID not in the log; a row superseding itself; a superseded target whose `status` ≠ `superseded`; a row with `status` `superseded` that no row's `supersedes` names; a superseder whose ID number is ≤ the target's or whose date is earlier than the target's; a cycle in the `supersedes` graph (report once per cycle, listing its IDs). Skip rows whose `id` failed Task 1 checks.

- [ ] **Step 1: Write the failing tests**

```python
class LinkTests(unittest.TestCase):
    def test_valid_supersede_chain(self):  # D001 superseded; D002 decided supersedes "D001" -> []
    def test_parse_refs(self):  # parse_refs(" D001  D002 ") == ["D001", "D002"]; parse_refs("") == []
    def test_unknown_ref_errors(self):  # related "D009" -> ERROR naming D009
    def test_self_supersede_errors(self): ...
    def test_target_not_marked_superseded(self):  # D002 supersedes D001, D001 still "decided" -> ERROR on D001's line
    def test_orphan_superseded_errors(self):  # D001 "superseded", nothing supersedes it -> ERROR
    def test_superseder_must_be_later(self):  # D001 supersedes D002 -> ERROR; same IDs order ok but date earlier -> ERROR
    def test_cycle_errors(self):  # D002 supersedes D003, D003 supersedes D002 (both superseded) -> ERROR mentioning "cycle"
    def test_prefixed_related_warns(self):  # related "master_schema_script:D017" -> 1 WARNING "not verified"
    def test_prefixed_supersedes_errors(self): ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: Task 2 tests ERROR with `NameError`/`ImportError` for `check_links`.

- [ ] **Step 3: Implement `parse_refs` and `check_links`**

Build `by_id: dict[str, Row]`; compare ID numbers with `int(id[1:])`; detect cycles with a DFS over `supersedes` edges.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: all tests `ok`.

- [ ] **Step 5: Checkpoint** — user commits. Draft: `feat(workflow): check decision log supersedes links`.

---

### Task 3: Views, summary and CLI

**Files:**
- Modify: `.claude/skills/decision-log/scripts/check_decision_log.py`
- Test: `.claude/skills/decision-log/tests/test_check_decision_log.py`

**Interfaces:**
- Consumes: everything from Tasks 1–2.
- Produces:
  - `current_view(log: Log) -> str` — `decided` rows grouped by `area` (areas in first-appearance order), each line `  D004  <decision>`, under a line `<area>:`.
  - `open_view(log: Log) -> str` — `open` rows, one line each `D066 [<area>] <decision>`; `"No open decisions."` when none.
  - `summary(log: Log, findings: list[Finding]) -> str` — exactly: `<n> rows: open <a>, decided <b>, superseded <c>, withdrawn <d>; latest <Dn>; <e> errors, <w> warnings` followed, only if extra columns exist, by `; extra columns: owner, ...`. Latest = highest ID number; `none` when no rows.
  - `main(argv: list[str] | None = None) -> int` — args: `log` (path), `--current`, `--open`, `--config PATH`. Prints findings (errors first, then warnings, each in file order), then the requested view(s), then `summary`. Returns 0/1/2 per Global Constraints; `LogReadError` → prints `ERROR: <message>` to stderr, returns 2.
  - Module guard: `if __name__ == "__main__": sys.exit(main())`. First thing in `main`: `for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")` when the stream supports `reconfigure`.

- [ ] **Step 1: Write the failing tests**

```python
class CliTests(unittest.TestCase):
    def test_current_view_groups_by_area(self):  # areas "b","a","b" -> output lists "b:" before "a:"; superseded rows absent
    def test_open_view_none(self):  # -> "No open decisions."
    def test_summary_line(self):  # 3 rows (1 open, 1 decided, 1 superseded), D010 highest
        # == "3 rows: open 1, decided 1, superseded 1, withdrawn 0; latest D010; 0 errors, 0 warnings"
    def test_summary_lists_extra_columns(self):  # header + ["owner"] -> endswith "; extra columns: owner"
    def test_cli_exit_codes(self):  # valid -> 0; warning only -> 0; error -> 1 (call main([str(p)]) with redirect_stdout)
    def test_cli_exit_2_on_unreadable_file(self):  # missing path -> 2; stderr contains "ERROR:"; no traceback
    def test_cli_exit_2_on_bad_config(self):  # --config pointing at "{not json" -> 2
    def test_views_survive_non_ascii_on_cp1252_stdout(self):
        # run the script with subprocess.run([sys.executable, script, str(p), "--current"],
        #   env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True)
        # with decision "Range 5 μL at 4 °C" -> returncode 0; "μL".encode("utf-8") in stdout
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: Task 3 tests ERROR (`current_view` / `main` not defined).

- [ ] **Step 3: Implement the Task 3 interfaces**

`main` = `load_log` → `load_people(path, config)` → findings = `log.findings + check_rows + check_links` → print → views → summary.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v`
Expected: all tests `ok`.

- [ ] **Step 5: Smoke-test on a copy of a real log (read-only)**

Run: `python .claude/skills/decision-log/scripts/check_decision_log.py "C:/Users/cmrnr/Documents/GitHub/spec-curation-scripts/master_schema_script/doc/decision_log.tsv"`
Expected: exit 1, **no traceback**, a summary line of `67 rows: ...`. The missing optional columns (`supersedes`, `related`, `notes_editable`) raise nothing; unconverted values do raise ERRORs (`status` like `superseded by D038`, `decided_by` like `curator`). Report the counts to the user; do not modify that file.

- [ ] **Step 6: Checkpoint** — user commits. Draft: `feat(workflow): add decision log views and CLI`.

---

### Task 4: SKILL.md and schema reference

**Files:**
- Create: `.claude/skills/decision-log/SKILL.md`
- Create: `.claude/skills/decision-log/references/decision-log-schema.md`

**Interfaces:**
- Consumes: the CLI from Task 3 (`python .claude/skills/decision-log/scripts/check_decision_log.py <log> [--current] [--open] [--config PATH]`).
- Produces: skill name `decision-log`; frontmatter `metadata.version: "1.0.0"`, `metadata.updated: "2026-12-15"` (same style as `evidence-snapshots/SKILL.md`).

Content requirements (copy values from the spec; do not restate them in SKILL.md, point to the reference):
- `SKILL.md`: `description` naming the triggers from the spec ("record this decision", "log that", "what did we decide about X", `/wrap-up`'s decision check, converting or tidying a decision log). Workflow sections: Locate (path from `CLAUDE.md` `Decision log`; `none` → stop; non-`.tsv` or non-matching header → fallback + once-per-session conversion offer; missing file → create with header after confirming), Record (preview exact rows + any `superseded` status edit; write after confirmation; append at bottom; next ID = highest + 1, zero-padded to 3 for new logs, else matching the log's existing style; run checker), Look up (`--current` / `--open`; open `source` only when reasoning is needed), Convert (follow the reference), Rules (the five rules plus the `notes_editable` exception).
- `references/decision-log-schema.md`: File rules, Columns table (12 columns, required, content), custom names (`.claude/decision-log.json`), status meanings, rules, cross-log citations, a 3-row example log (one superseded, one restating superseder, one open) in a ```tsv block, and the Conversion section: outputs (`<name>.converted.tsv`, `<name>.conversion-report.md`), TSV mappings, markdown mappings (including multi-ID sections and in-place amendments), adoption steps, and a report template whose first heading is `## Unsure (review first)` followed by `## Status mappings`, `## decided_by mappings`, `## Links moved from prose`, `## New restating rows`, `## Cells shortened`.

- [ ] **Step 1: Write both files.**

- [ ] **Step 2: Verify the reference's example log passes the checker**

Run: copy the ```tsv block from the reference into the scratchpad as `example.tsv` (tabs preserved), then `python .claude/skills/decision-log/scripts/check_decision_log.py <scratchpad>/example.tsv --current --open`
Expected: exit 0; summary `3 rows: open 1, decided 1, superseded 1, withdrawn 0; latest D003; 0 errors, 0 warnings`.

- [ ] **Step 3: Verify no stale vocabulary**

Run: `grep -n -E "amends|implemented|notes \(" .claude/skills/decision-log -r`
Expected: matches only where the text explains conversion of old logs (`implemented` → `decided`; "Amends Dx" prose).

- [ ] **Step 4: Checkpoint** — user commits. Draft: `feat(workflow): add decision-log skill instructions`.

---

### Task 5: Wire the skill into the kit

**Files:**
- Modify: `CLAUDE.md` (`Decision log` line)
- Modify: `.claude/commands/wrap-up.md` (step 2)
- Modify: `.claude/commands/resume.md` (step 3)
- Modify: `.claude/templates/HANDOFF.template.md` (Objective Status)
- Modify: `.claude/workflow-manifest.json` (new component)
- Modify: `README.md` (What is included table), `CHANGELOG.md` (1.0.0 Added list)

**Interfaces:**
- Consumes: skill name `decision-log`, checker CLI and summary format from Task 3.

Exact changes:
- `CLAUDE.md`: `- **Decision log:** \`docs/decisions.tsv\` <!-- or \`<subproject>/docs/decisions.tsv\`, or \`none\`; format: \`decision-log\` skill -->`
- `wrap-up.md` step 2: keep the `none`/placeholder skip; if a decision was finalized, follow the `decision-log` skill (preview rows, confirm, append, run checker); if the log is not in the skill's format, propose a freeform entry in the log's existing style and offer conversion once.
- `resume.md` step 3: add a bullet — if the decision log is a `.tsv` in the skill's format, run the checker with no view flags and include its summary line in the briefing, plus `--open` rows only if relevant to Next Action #1; never read the whole log.
- `HANDOFF.template.md`: replace the decision line with ``- Decision log: latest `<e.g. D065 | N/A>`, open `<count | N/A>` ``.
- `workflow-manifest.json`: add `"skills/decision-log": {"version": "1.0.0", "updated": "2026-12-15", "files": [SKILL.md, references/decision-log-schema.md, scripts/check_decision_log.py, tests/test_check_decision_log.py]}` (full `.claude/skills/decision-log/...` paths).
- `README.md`: one table row for `.claude/skills/decision-log/` describing the TSV format, checker and conversion; note `.claude/decision-log.json` is optional and project-owned.
- `CHANGELOG.md`: one `Added` bullet for `skills/decision-log` (`1.0.0`).

- [ ] **Step 1: Make the edits.**

- [ ] **Step 2: Verify**

Run: `python -c "import json;json.load(open('.claude/workflow-manifest.json',encoding='utf-8'));print('ok')"` → `ok`
Run: `python -c "import json,pathlib;m=json.load(open('.claude/workflow-manifest.json',encoding='utf-8'));print([f for c in m['components'].values() for f in c['files'] if not pathlib.Path(f).is_file()])"` → `[]`
Run: `python .claude/scripts/check_workflow_updates.py; echo $?` → `0`
Run: `python -m unittest discover -s .claude/skills/decision-log/tests -v` → all `ok`
Run: `grep -rn "decisions.md" --include=*.md --include=*.json . | grep -v docs/superpowers` → no matches

- [ ] **Step 3: Checkpoint** — user commits. Draft: `feat(workflow): wire decision-log skill into kit` with Description bullets per file.

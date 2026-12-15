# Decision log skill — design

**Date:** 2026-12-15
**Status:** approved 2026-12-15
**Component:** `skills/decision-log` in `agentic-dev-kit`

## Intent

Repositories built with this kit record their non-trivial decisions (workflow, schema,
architecture, curation rules) so a person or an agent can later answer three questions
quickly: *what is decided now*, *why*, and *what did it replace*. Today the kit only
points at a decision-log path; it does not say what an entry looks like, so each repo
invents its own format and the format drifts.

Two real logs motivate this design (both in `spec-curation-scripts`, read-only references):

- `master_schema_script/doc/decision_log.tsv` — 67 rows, columns
  `id, date, area, decision, reason, cost_if_wrong, decided_by, status, source`. Works
  well, but `status` has become free text that mixes state with links
  (`superseded by D062 (drafts); release-ignore-errors part stands`,
  `decided; extended 2026-11-30 (...)`), and `decided_by` has five spellings of three cases.
- `linkml_profile_script/doc/2026-09-01-linkml-profile-derivation-design.md` — decisions
  D1–D123 as bold-headed sections of a 1,455-line design doc, amended in prose
  ("Amended 2026-09-02", "Superseded in timing by D25", "Amends D33"). Because links
  were prose, a later decision (D92) had to build a parser, including direction
  detection, just to find flags resting on amended decisions.

The fix: a fixed TSV schema with **structured links**, a **restate-and-supersede** rule
so every current row stands alone, a **checker script** for everything mechanical, and a
**conversion** path for existing logs in both styles.

## Goals

1. One documented TSV format for decision logs, used by every repo on the kit.
2. Current decisions are exactly the rows whose `status` is not `superseded` or
   `withdrawn`; each such row is self-contained (no reading a chain to know what holds).
3. Links between decisions are columns, never prose, so they can be checked by code.
4. Claude records decisions only with the user's confirmation, and runs the checker
   after every write.
5. Existing logs (TSV and markdown-section style) can be converted, reviewed and adopted.

## Non-goals

- Not an ADR system: no one-file-per-decision, no Context/Consequences essay template.
  Long reasoning stays in design docs; the log points at it.
- No automatic normalization of Excel-saved files (that is a separate tool; see
  `spec-curation-scripts` D067). The checker reports formatting problems, it does not fix them.
- No cross-log reference resolution in v1 (see "Cross-log citations").
- **Not adopting the two reference logs.** This work builds the kit component and tests it
  with fixtures. Converting and adopting the `spec-curation-scripts` logs is a later,
  separate session in that repo. That session must also deal with
  `linkml_profile_script/assign_nodes.py`, which reads `*derivation-design.md` to find
  decisions and amendments (the D92 check): once new decisions go to the TSV it would go
  stale unless pointed at the TSV or retired.

## Anti-goals (failure even if it "works")

- **Renumbering** any existing ID. Design docs, code comments and commits cite them.
- **Silently rewriting** a decision's meaning, including during conversion.
- **Losing history**: a superseded row is never deleted.
- **Replacing the original** log or design doc before the user approves a conversion.
- Any **network call**.

## Approaches considered

| | Approach | Trade-off |
| --- | --- | --- |
| A | Instructions only (`SKILL.md` + schema reference), Claude checks links by reading | No code to maintain, but link integrity across 60–120 rows depends on careful reading — the gap D92 had to close with a parser. |
| **B (chosen)** | **Instructions + a stdlib Python checker** | Claude does judgment (wording, what supersedes what, conversion); the script does every mechanical check and prints the current-decisions view. Cost: one script and its tests. |
| C | Script also performs conversion | Rejected: amendment prose varies ("Amended … by D76", "Superseded in timing by D25", "Amends D33") and needs judgment; rules would be brittle. |

For "the current answer is spread over several rows", the user chose **restate and
supersede** over (b) agents walking the `supersedes` chain and (c) a periodic summary
file. A filtered current-decisions view is available on demand from the checker, so a
summary file is never needed.

## The format

### File

- Path: from the `Decision log` line in `CLAUDE.md`. Kit default becomes
  `docs/decisions.tsv` (`single`) or `<subproject>/docs/decisions.tsv`
  (`multi-subproject`); one log per subproject. Existing repos keep their own path
  (e.g. `master_schema_script/doc/decision_log.tsv`).
- UTF-8 without BOM, tab-separated, one header row, one decision per row. Cells contain
  no tabs or newlines. No quoting is needed or used.
- Line endings: LF or CRLF, consistently. (On Windows with `core.autocrlf=true`, Git
  checks files out as CRLF; flagging that on every run would be noise.) Mixed endings
  in one file are a warning.

### Columns

Every tool reads columns **by header name**, never by position. The order below is the
convention for new logs and for human readability only. A repo may add its own extra
columns; tools leave them untouched and the checker mentions them once in its summary.

| column | required | content |
| --- | --- | --- |
| `id` | yes | `D` + number. New logs use three digits (`D001`). Existing IDs are kept exactly as they are (`D76` stays `D76`). Unique within the log. |
| `date` | yes | `YYYY-MM-DD` the row was written. |
| `area` | yes | Short free-text topic chosen by the repo (`master`, `exports`, `refresh`, …). |
| `decision` | yes | What is decided, stated so it reads correctly on its own. |
| `reason` | yes | Why, in one or two sentences. Longer reasoning lives in `source`. |
| `cost_if_wrong` | no | What breaks or what we pay if this turns out wrong. |
| `decided_by` | yes | `human`, `agent-accepted` (Claude proposed, a person accepted), or `agent` (Claude decided within delegated authority). Repos may opt in to their own names (below). |
| `status` | yes | `open`, `decided`, `superseded`, or `withdrawn`. |
| `supersedes` | no | Space-separated IDs this row replaces. |
| `related` | no | Space-separated IDs this row cites or builds on without changing them. |
| `notes_editable` | no | Follow-ups and anything temporary or qualifying ("curator to inspect example results", "queued after the ID work", "current setup"). The one column anyone may edit or clear at any time. |
| `source` | no | Where the full reasoning is: a design-doc path + section (`docs/…-design.md#d5`), a ruling, or `conversation YYYY-MM-DD`. |

**Custom names (opt-in).** A repo that wants its own people or roles lists them in
`.claude/decision-log.json`, e.g. `{"people": ["curator", "spec-manager"]}`. This file is
project-owned: `/sync-workflow` never writes it. When present, `decided_by` may also be a
listed name (in place of `human`) or `agent-accepted:<name>` (who accepted the proposal).
Without the file, only the three default values are valid.

Status meanings:

- `open` — a question recorded but not yet decided (the row states the question and options).
- `decided` — in force. (`implemented` from the old log folds into this; implementation
  progress belongs in `HANDOFF.md` and Evidence Snapshots, not here.)
- `superseded` — replaced by a later row whose `supersedes` names this ID.
- `withdrawn` — dropped without replacement; the `reason` of the row stays, and the
  withdrawal is explained by a new row or, if none, in `source`.

### Rules

1. **Append, don't rewrite.** New decisions are appended at the bottom with the next ID.
2. **Restate and supersede.** If a decision changes in substance — narrowed, extended,
   partly reversed — append a new row that states the *whole* current decision and lists
   the old ID in `supersedes`. The only edit to the old row is `status: superseded`.
   This includes partial supersession: the new row restates the part that still stands.
3. **In-place edits only for wording** (typos, clarity) that do not change meaning.
   Exception: `notes_editable` may be changed or cleared freely, since it holds
   commentary, not the decision. A follow-up that becomes a decision gets its own row.
4. **Confirm before writing.** Claude proposes the exact row(s) and writes only after the
   user agrees.
5. **Run the checker after every write.** Fix anything it reports before moving on.

### Cross-log citations

IDs are unique only within one log. When text in one subproject cites a decision in
another, it uses `<prefix>:<id>`, e.g. `master_schema_script:D017`. The prefix is the
subproject folder name, or the repo name for a root log — the same rule
Evidence Snapshots use. No extra file records it. In v1 the checker accepts prefixed
IDs in `related` and lists them as "not verified (other log)".

## The checker

`.claude/skills/decision-log/scripts/check_decision_log.py`, Python standard library
only, read-only, ASCII output, explicit UTF-8.

```
python .claude/skills/decision-log/scripts/check_decision_log.py <log.tsv> [--current] [--open]
```

**Errors** (exit 1):
- a required column missing from the header, or a duplicate column name; a row with
  the wrong number of cells
- empty required cell
- `status` or `decided_by` outside the allowed values (including names from
  `.claude/decision-log.json` when it exists)
- malformed or duplicate `id`; malformed `date`
- a `supersedes`/`related` ID that does not exist in the log
- a row named in some `supersedes` whose `status` is not `superseded`, or a
  `superseded` row that no row supersedes
- a cycle in `supersedes`; a row superseding itself
- a row that supersedes a row with a later date or higher ID

**Warnings** (exit 0):
- BOM, mixed line endings, or trailing whitespace (typical of a spreadsheet save)
- a `decision` cell over ~600 characters (consider moving reasoning to `source`)
- prefixed cross-log IDs (not verified)

**Views:**
- `--current`: every `decided` row (id, area, decision), grouped by area.
- `--open`: every `open` row.
- Default run ends with one summary line: row count, counts per status, latest ID.

**Tests:** `unittest` (no pytest dependency) in
`.claude/skills/decision-log/tests/`, one small fixture per error and warning, plus a
valid log, run with `python -m unittest discover .claude/skills/decision-log/tests`.

## Skill workflow (`SKILL.md`)

**Triggers:** "record this decision", "log that", "what did we decide about X",
`/wrap-up`'s decision check, and requests to convert or tidy a decision log.

1. **Locate the log** from `CLAUDE.md`. If the path is `none`, stop. If the file does
   not exist, create it with the header row after confirming.
2. **Record:** propose the row(s) (and any `superseded` status change) in a short
   preview; write after confirmation; run the checker.
3. **Look up:** run `--current` (or `--open`) and answer from that, opening `source`
   only when the user needs the reasoning.
4. **Convert:** see below.

## Conversion

Conversion is a reviewed proposal. It never replaces anything until the user approves.

**Outputs, written next to the original:**
- `<name>.converted.tsv` — the log in the new format.
- `<name>.conversion-report.md` — every change Claude made, grouped: status mappings,
  `decided_by` normalizations, links moved from prose into columns, new restating rows
  added, cells shortened (with where the full text now lives), and anything it was
  unsure about, listed first.

**From a TSV log** (e.g. master_schema):
- Keep every ID, date, area, decision, reason, cost_if_wrong and source text.
- Map `status`: `decided*` and `implemented` → `decided`; `open` → `open`;
  `superseded by Dxxx` → `superseded`, with `Dxxx`'s `supersedes` filled in.
  Qualifiers in the old status cell (e.g. `curator to inspect example results`,
  `current setup`) move to `notes_editable`, and the report lists each move.
- Map `decided_by`: a named person or role (`curator`) → `human`, or kept as the name if
  the user opts in to custom names during review (Claude then proposes the
  `.claude/decision-log.json` file); `Claude, accepted by curator` → `agent-accepted`
  (or `agent-accepted:curator`); `Claude (ruling)`, `Claude (finding)` → `agent`.
- **Partial supersession** (`superseded by D062 (drafts); release-ignore-errors part
  stands`): mark the old row `superseded` and propose a new row, next ID, dated the
  conversion date, that restates the part that stands and lists the old ID in
  `supersedes`; `decided_by` is `human` once the user approves it in review.

**From a markdown design doc** (e.g. LinkML profile, D1–D123):
- One row per decision ID, keeping `Dn`. A section that covers several IDs (e.g.
  `**D11–D13 (original, superseded in part by D42).**`) still yields one row per ID so
  every ID stays citable: split the statement per ID where the section itemizes it;
  otherwise the rows share the section's statement, and the report lists the section
  first, under "unsure", for the user to settle in review. For a normal section: `decision` is the bold statement;
  `reason` is a one- or two-sentence summary of the section; `source` is
  `<doc path>#dn`; `date` is the section's own date if stated, otherwise the doc's
  date, and the report lists every inferred date.
- Prose links become columns: "Superseded by Dy" / "Superseded in timing by Dy" → the
  partial-supersession rule above; "Amends Dx" or "Amended … by Dy" where the original
  section was rewritten in place → the row keeps the section's current text, and the
  amending decision gets the other in `related`; every such case is listed in the report
  for the user to confirm or turn into a restate-and-supersede.
- The design doc is not edited. After adoption, Claude offers (once) to add a line at the
  top of the doc saying new decisions go in the TSV.

**Adoption:** after the user approves, the converted file replaces the original (or, for
markdown, becomes the new log at the `CLAUDE.md` path), the `CLAUDE.md` `Decision log`
line is updated if the path changed, the report is deleted or kept as the user chooses,
and the checker runs clean. The user commits in GitHub Desktop (`docs` type).

## Kit integration

- `CLAUDE.md`: `Decision log` default becomes `docs/decisions.tsv`.
- `/wrap-up` step 2: use the decision-log skill to propose rows; run the checker.
- `/resume` step 3: if a decision log exists, run the checker's default summary and
  mention any `open` rows relevant to Next Action #1; never load the whole log.
- **Logs not yet in the format** (a `Decision log` path that is not `.tsv`, or a TSV
  whose header does not match): `/wrap-up`, `/resume` and the skill never run the checker
  on it. They say once per session that the log can be converted, and otherwise fall
  back to today's behavior (propose a freeform entry in the log's existing style).
- `HANDOFF.template.md`: "Latest Decision Log ID" stays; add open decision count.
- `workflow-manifest.json`: new component `skills/decision-log` (`1.0.0`) with
  `SKILL.md`, `references/decision-log-schema.md`, the checker and its tests.
- `README.md` table and `CHANGELOG.md` entry.

## Before building

The `doc/` → `docs/` rename edits to `CLAUDE.md`, `resume.md` and `wrap-up.md` are
uncommitted in the working tree and touch the same files; commit them first.

## Left to the builder

- Exact wording of `SKILL.md` and the schema reference, within the rules above.
- Checker output layout, argument parsing, and fixture contents.
- Whether the 600-character warning threshold should be a constant or an option.
- How `/resume` phrases the open-decision mention.

## Confirmed with the user (2026-12-15)

- `decided_by` defaults `human` / `agent-accepted` / `agent`, with opt-in custom names.
- Column order as listed (original nine, then `supersedes`, `related`, `notes_editable`,
  `source`), read by name, so order is for people only.
- A notes column that signals it may be edited freely.

## Calls made in this design (check while reviewing)

- The notes column is named `notes_editable`, not `notes (editable)`: spaces and
  brackets in a header have to be quoted in scripts, pandas and spreadsheet formulas,
  and `snake_case` matches `cost_if_wrong`.
- Custom names live in `.claude/decision-log.json` rather than `CLAUDE.md`, so the
  checker reads a small JSON file instead of parsing prose.
- Partial supersession, in-place markdown amendments and multi-ID sections are handled as described in Conversion.
- LF or CRLF both accepted; no `.gitattributes` shipped.
- Logs not yet in the format fall back to freeform entries, with a once-per-session offer to convert.
- Tests live inside the skill folder so they travel with it.

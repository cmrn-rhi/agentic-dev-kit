---
id: KR-002
date: 2026-12-17
component: skills/decision-log
component_version: 1.0.0
kit_files:
  - path: .claude/skills/decision-log/references/decision-log-schema.md
    blob: 2770b647e44ad1510dc89ffccfb1f40f43a61842
  - path: .claude/skills/decision-log/scripts/check_decision_log.py
    blob: fe449a5547db596aba56b70c08f3ce469467b469
source: spec-curation-scripts
submitted: no
---
## What happened

The project keeps proposed decisions (an answer drafted, waiting for the curator's approval)
in a separate drafts TSV, because the schema has no status for them. `status` allows only
`open`, `decided`, `superseded`, `withdrawn` (schema "Status meanings"; checker `STATUSES`).
`open` means "a question recorded but not decided", which doesn't fit a row whose answer is
written and only awaits approval. Drafts kept outside the log are invisible to the checker,
the start command's log summary and `/wrap-up`.

Separately, the schema does not say how an `open` (or proposed) row becomes `decided`:
Rule 2 requires restate-and-supersede for a "change in substance", Rule 3 allows in-place edits
"only for wording", and neither covers answering an open question.

## What was expected

A status for a drafted answer awaiting approval, and a stated rule for resolving `open`/draft
rows.

## Steps to reproduce

1. Draft a decision for a person to approve later.
2. Try to record it in the log: `open` misdescribes it; any other value fails the checker.

## Suggested fix

Add `proposed` to the status list (schema and checker `STATUSES`), meaning "answer drafted,
awaiting approval"; the start command and `/wrap-up` could list `proposed` rows like `open`
ones. Add a rule: an `open` or `proposed` row is resolved by editing `status` to `decided`
(plus `decided_by`, and the date in `notes_editable`) when the approved text is unchanged;
if the approved text differs, add a new row that supersedes it.

## Project context

The drafts file holds two rows awaiting curator approval, with IDs reserved after the log's
latest, so the log's next free ID collides with them.

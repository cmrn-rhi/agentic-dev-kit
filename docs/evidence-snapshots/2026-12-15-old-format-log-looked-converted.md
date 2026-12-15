---
id: agentic-dev-kit:SNAP-001
date: 2026-12-15
status: guarded
status_date: 2026-12-15
title: An old-format decision log passed as converted and invited unreviewed in-place fixes
category: workflow-gap
guardrail_type: [automated-check, unit-test]
reusable_for: [deliverable-report, adoption-rationale, training-exercise]
audience: [developers, data-curators]
related_commit: d51de38
---

# agentic-dev-kit:SNAP-001: An old-format decision log passed as converted and invited unreviewed in-place fixes

> **Status note:** Guarded. `check_decision_log.py` exits 3 with a one-line "not in decision-log format" message when the header lacks any of the 12 columns, and `SKILL.md`, `/wrap-up` and `/resume` treat exit 3 as "offer conversion, never patch rows". Covered by `test_old_format_header_exits_3_without_row_errors`.

## Value Statement
> The kit now refuses to "tidy up" an older decision log row by row, so decisions are only ever reworded through a reviewed conversion with a report, never silently by an agent at the end of a session.

## The "Before" (Vulnerability)
- **What happened:** The skill decided a log was "in format" if it had every *required* column. A real pre-existing log (67 rows) had all of them, so it counted as converted. The checker then reported 79 errors (free-text statuses such as `superseded by D062 (drafts); … part stands`, `decided_by` values such as `curator`, three empty `reason` cells), and `/wrap-up`'s instruction "run the checker and fix anything it reports" pointed the agent at rewriting those rows in place.
- **Why it was non-obvious:** The old log looked almost right: same file type, same core columns. Only the three new optional columns were missing, and "optional" read as "may be absent" rather than "may be empty".
- **Impact if uncaught:** Partial supersessions would be flattened without a restating row, and decided_by values rewritten without review: the decision history the log exists to protect would change meaning without a report.

## Turning Point & Root Cause
- **How it was caught:** The final whole-branch code review ran the checker read-only against the real log and traced what `/wrap-up` would then tell an agent to do.
- **Root cause:** "In format" was defined by required columns only, and the format test lived in prose ("the checker reports a missing required column") instead of in one mechanical signal shared by the skill and the commands.

## The "After" (Guardrail)
- **What changed:** `check_decision_log.py` `main()` checks the header against all 12 `ALL_COLUMNS` first and exits 3 without row checks if any is missing. `SKILL.md` Step 1, `/wrap-up` step 2 and `/resume` step 3 use exit 3 as the format test; the schema reference defines "optional" as "cell may be empty".
- **Ongoing protection:** Any log missing a column gets one line and exit 3, so no row-level errors exist to "fix"; the regression test `test_old_format_header_exits_3_without_row_errors` pins it.

## Sanitized Artifact

**Triggering input / broken state:**
```text
id	date	area	decision	reason	cost_if_wrong	decided_by	status	source
D001	2026-11-16	exports	Store export mappings in one file.	Avoid duplicate mappings.		curator	superseded by D004	foundation design
```

**Expected guardrail output:**
```text
decisions.tsv: not in decision-log format (missing: supersedes, related, notes_editable); convert it first with the decision-log skill
(exit 3)

A log whose header has all 12 columns (optional cells left empty) is NOT flagged this way;
it gets normal row checks and exits 0 or 1.
```

**Training question:**
Why should a tool refuse to report row-level problems in a file that is not yet in its format, instead of reporting all of them?

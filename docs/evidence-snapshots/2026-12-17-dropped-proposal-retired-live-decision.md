---
id: agentic-dev-kit:SNAP-003
date: 2026-12-17
status: guarded
status_date: 2026-12-17
title: A rejected proposal's supersedes link pushed agents to retire a decision still in force
category: edge-case
guardrail_type: [automated-check, unit-test]
reusable_for: [deliverable-report, adoption-rationale, training-exercise]
audience: [developers, data-curators]
related_commit: b990066
---

# agentic-dev-kit:SNAP-003: A rejected proposal's supersedes link pushed agents to retire a decision still in force

> **Status note:** Guarded by the decision-log checker reading each row's status before treating its `supersedes` as in effect (`check_links` in `check_decision_log.py`), with six scenario tests in `test_check_decision_log.py`. Nothing outstanding.

## Value Statement
> When a drafted decision is rejected or approved with changes, the decision log checker no longer tells anyone to retire the rule that is still in force. The log keeps showing what each proposal suggested without changing what is actually decided.

## The "Before" (Vulnerability)
- **What happened:** The first version of the `proposed` status (kit report KR-002) ignored a row's `supersedes` only while it was `proposed`. Once a proposal was rejected (`withdrawn`) or approved with changes (`superseded` by a new row), its old link counted again, and the checker reported the decision it had named as "superseded by D002 but status is 'decided'".
- **Why it was non-obvious:** Every test passed. They covered the proposal while it waited and when it was approved as written, the two cases the feature was designed around. The failure only appears after a proposal is resolved some other way, and the checker's error points at the innocent row, not the proposal.
- **Impact if uncaught:** An agent following the checker marks a decision still in force as `superseded`, silently dropping it from the current decisions (`--current`). The only other way to clear the error was editing the old link in place, which the log's rules forbid.

## Turning Point & Root Cause
- **How it was caught:** The fresh-context final code review, before the change was committed. It reproduced both cases against the checker. A first fix (proposals list their targets in `related`) was rejected by the user because it misrepresented what a proposal suggests.
- **Root cause:** The checker treated `supersedes` as in effect based on the row's current status only for `proposed`, so a status change after resolution revived a link that had never taken effect. Rule 6 also had a proposal approved with changes become `superseded`, a status that already meant "was in effect".

## The "After" (Guardrail)
- **What changed:** `check_links` sorts each `supersedes` link by the naming row's status: `decided`/`superseded` links are in effect, `proposed` links are pending (what they name stays in force; marking it `superseded` on a proposal alone is an error that says so), `withdrawn` links no longer count (what they name may be either status). The schema gained a table of these meanings, and Rule 6 now makes a proposal approved with changes `withdrawn`, with the new row superseding what it actually replaces and citing the proposal in `related`. Tests: `test_proposed_row_names_what_it_would_replace`, `test_proposal_alone_does_not_justify_superseded`, `test_rejected_proposal_leaves_target_in_force`, `test_withdrawn_replacement_may_leave_target_superseded`, `test_proposal_approved_with_changes`, `test_proposal_approved_as_written`.
- **Ongoing protection:** Every checker run (after each log write, at `/warm-up` and in `/wrap-up`) applies the status-aware rule, and the six scenario tests fail if it regresses.

## Sanitized Artifact
**Triggering input / broken state:**
```text
id    status     supersedes   decision
D001  decided                 Drafts are refreshed in report-only mode.
D002  withdrawn  D001         Drafts are not refreshed at all.   (proposal, rejected)
```

**Expected guardrail output:**
```text
Before: ERROR D001: superseded by D002 but status is 'decided'
After:  no findings (D002 is withdrawn, so its supersedes no longer counts)

Still flagged:
D001  superseded
D002  proposed   D001
-> ERROR D001: status is 'superseded' but only proposed rows (D002) name it;
   it stays in force until one is approved
```

**Training question:**
Why is a link's meaning tied to the status of the row that states it, rather than to the link alone, and what would go wrong if a proposal approved with changes were marked `superseded` instead of `withdrawn`?

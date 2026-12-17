---
id: KR-003
date: 2026-12-17
component: skills/decision-log
component_version: 1.0.0
kit_files:
  - path: .claude/skills/decision-log/SKILL.md
    blob: 969af7b4929a49a73bb856fc8a2c21163fb4c4da
  - path: .claude/setup/adopt-repo.md
    blob: aa9002632be1537ff723bf068d39fe0559c81886
source: spec-curation-scripts
submitted: no
---
## What happened

Converting a 69-row TSV log with Step 5 produced a file that passed the checker (exit 0) and
a conversion report, and the author's own byte-level comparison showed every kept cell
identical. A second, independent review (a fresh agent with only the files and the schema)
still found two Important problems the checker cannot detect: a partial supersession
resolved by claiming a later row restated the standing part when it did not (a rule silently
dropped from the current decisions), and two partial supersessions written in decision prose
("Supersedes the names in D038 and D039") with no link in any column or the report.

## What was expected

The conversion procedure to catch these before the user is asked to approve.

## Steps to reproduce

1. Convert a log whose status or decision text records partial supersessions in prose.
2. Run the checker: exit 0. Review own output: passes.
3. An independent review finds lost or unlinked standing parts.

## Suggested fix

In the decision-log skill's Step 5 (and adopt-repo.md item 7), after the checker exits 0 and
before asking for approval: run a second, thorough review of the converted file by a fresh
reviewer (a subagent where available; otherwise a separate self-review pass), checking at
least: (a) every superseded row's standing part is restated in some current row, quoted
side by side; (b) a scan of all decision/reason/source text for "supersedes", "replaces",
"amends", "see Dxxx" and similar, each either linked or listed under Unsure; (c) byte-level
losslessness (encoding, quoting, line endings). Add its findings to the conversion report.
The same applies to any file the adoption converts.

## Project context

Monorepo curation project; log of 69 rows with free-text statuses. The independent review
changed the outcome: one new restating row and several links.

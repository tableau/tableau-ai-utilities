# Worksheet Cleanup

Audit a Tableau workbook for orphaned, empty, duplicate, or broken worksheets against a locked 8-rule catalog, and remove them only with your consent per sheet, writing to a copy of the workbook by default.

**Example:** "Clean up the worksheets in this workbook."

***

## What it does

Runs an 8-rule catalog (WC-ORPHAN-01 through WC-DZV-ONLY-08) against every worksheet in one workbook per run, tiers candidates as Warning or Info, and lists them all in a read-only inventory first. Removal is opt-in per sheet: you answer yes, no or skip for each one, and deletions go to a sibling copy (`{name}_cleaned.twb(x)`) unless you explicitly ask to apply them to the original. Sheets placed on a dashboard or used in a story are never removed; hidden sheets and sheets shown only through dynamic zone visibility are explained and kept. Every removal is read back to confirm, and the original is checked by workbook fingerprint, not file time.

## When to use it

- "I inherited a workbook with a bunch of scratch sheets I don't need."
- "My workbook has empty sheets and sheets bound to fields that no longer exist."
- "I want a pre-publish sweep to remove worksheet-level junk."

## When NOT to use it

- Not for dashboard-level cleanup like zone removal or container flattening (out of scope).
- Not for renaming worksheets (not supported).
- Not for calc cleanup (route to calc-linter and calc-hygiene-scan).
- Not for performance tuning (use workbook-optimizer).
- Not for multi-workbook bulk cleanup (out of scope).
- Not for removing a worksheet referenced by a dashboard action config without your explicit candidate-with-warning acknowledgment.

## How to trigger it

- "clean up worksheets"
- "remove orphan sheets"
- "worksheet-cleanup"
- "audit unused worksheets"
- "prune this workbook"

## What you'll need

- Tableau Desktop 2024.3 or later with the MCP agent connected.
- The workbook open and saved at least once (the skill captures a workbook fingerprint before the run and compares it afterwards).
- Write access to the folder that holds the workbook, for the sibling copy.

## Example walkthrough

**Input:** Clean up worksheets in the currently open workbook.

**Output (Tier A chat summary):**

```
**Worksheet Cleanup: Q3 Sales**
Total worksheets: 24
Candidates: 3 Warning, 2 Info
Diff mode: fresh_scan

Top 3 Warning-tier removals:
1. Sales by Region-Draft: Orphaned scratch sheet. Action-config: verified. Recommended: remove.
2. Sheet 5: Orphaned scratch sheet, Empty shelves, Default name with no content. Action-config: verified. Recommended: remove.
3. Regional Trend: Bound to deleted fields. Action-config: verified. Recommended: investigate.

Changes will be written to a copy: C:\Users\{user}\Documents\Q3 Sales_cleaned.twbx. The original stays unchanged.
Save full candidate report? (y/N)
```

Then each candidate is shown on its own and you answer yes, no or skip. Nothing is batched under a single approval.

## What you get back

- A compact chat summary, then an optional full report file (per-candidate evidence, refusals, consent log, validation results).
- A sibling-copy workbook by default (`{name}_cleaned.twb(x)`). Changes go to the original only when you explicitly ask.
- A `worksheet_cleanup_report/1` handoff for downstream consumers (dashboard-preflight, workbook-auditor, publish-readiness, workbook-summary-onepager).

## Limitations

- One workbook per run. Multi-workbook cleanup is refused.
- Sheets on a dashboard, sheets used in a story, hidden sheets and sheets shown through dynamic zone visibility are never removed; the report explains why.
- Dashboard-action references can be unreadable when the whole-workbook read fails (platform gap). Those candidates are flagged candidate-with-warning and need your explicit acknowledgment before removal.
- Undo is only a safety net: right after an unintended delete the skill undoes once and re-checks. The sibling copy is the real protection; apply changes to the original only when you have a separate backup.
- Can't see inside data apps. It finds them and skips the rules that read shelves; a data app sheet is never removed as empty.

## Troubleshooting

- **"Workbook-fingerprint mismatch before delete."** The workbook state changed between Phase 1 and Phase 2 (someone else edited it, or you saved it manually). Re-run the inventory to refresh detection.
- **"Cannot verify dashboard-action reference for `sheet_X`."** Platform gap. The finding is emitted as candidate-with-warning; explicitly acknowledge if you want it removed anyway, or skip.
- **"It called my data app sheet empty (or a duplicate) and offered to remove it."** It no longer does. A data app keeps its content in an extension, not on Rows, Columns or Marks, so the skill now finds data apps first and skips the empty, duplicate, default-name and formula-only rules for them. A data app on no dashboard is listed as investigate, never remove. If the skill can't tell whether a shelf-less sheet is a data app, it marks it "unable to determine", not empty.
- **"Delete failed but skill marked applied."** Should not happen. If it does, check the sibling copy on disk; the mutation may have written to a temporary path.

## Support

File issues in the Tableau Studio Agent Skills repo.

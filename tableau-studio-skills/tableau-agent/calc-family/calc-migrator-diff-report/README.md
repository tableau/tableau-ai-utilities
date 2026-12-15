# Calc Migrator Diff Report

Produce a per-calc source-DS vs. target-DS formula diff report from a calc-migrator run. Re-validates each calc against current workbook state via V5 formula-hash and workbook fingerprint.

**Example:** "Diff my calc migration."

***

## What it does

Consumes calc-migrator's `calc_migration_report/1` handoff and re-validates every migrated calc against current workbook state. For each calc it surfaces source formula, target formula, field remaps applied, sentinels emitted, validation status, and a downstream routing signal (calc-writer for sentinels, calc-debugger for validation failures, calc-migrator for staleness or unmigrated calcs). Read-only.

## When to use it

- "I just ran calc-migrator and want a before/after report."
- "I want to review what changed in each migrated calc without opening every one in Desktop."
- "I want to know which calcs went stale after I edited them post-migration."

## When NOT to use it

- Not for running the migration itself (route to calc-migrator).
- Not for general calc hygiene audit (route to calc-hygiene-scan).
- Not for rewriting migrated calcs to be simpler or faster (route to calc-writer or calc-optimizer).
- Not for diagnosing NULL returns post-migration (route to calc-debugger).
- Not for workbook-level summary handoff (route to workbook-summary-onepager).
- Not for explaining a single migrated calc (route to calc-explainer).
- Not for documenting every calc (route to calc-documenter).

## How to trigger it

- "calc migration diff"
- "diff my migration"
- "review migration output"
- "calc-migrator-diff-report"
- "show migration changes"
- "per calc migration diff"
- "what did the migration change"
- "audit my migration"

## What you'll need

- Tableau Desktop 2024.3 or later with the MCP agent connected.
- The workbook open.
- A fresh `calc_migration_report/1` handoff in session context. Run calc-migrator first if you have not already; the skill refuses without a handoff.

## Example walkthrough

**Input:** Diff the migration from Sample - Superstore to Orders (Migrated).

**Output:**

```
Calc Migration Diff Report: Sample - Superstore -> Orders (Migrated)
Calcs migrated: 4 (from 6 migration handoffs in this session)
Findings: 4 Warning, 3 Info
Handoff verified: yes. Run stale: not available. Diff mode: fresh_scan.
Each migrated calc re-read just now: 3 match what was migrated, 1 changed, 0 not found.

Warning findings:
  1. [Profit Ratio] Changed since migration: migrated as SUM([Profit]) * 1.05;
     current target is SUM([Profit]) * 1.10. Next: re-run calc-migrator.
  2. [Custom Region Grouping] Unresolved reference: [Custom Region] is not on
     the target. Next: author it with calc-writer.
  3. [Weighted Discount] Validation problem: [Discount] is now a string field
     on the target, so SUM([Discount]) fails. Next: diagnose it with calc-debugger.
  4. [Legacy Discount Rate] Not migrated yet: you asked for it, but the
     migration was not completed. Next: re-run calc-migrator.

Info findings:
  5. [Regional Sales] Clean migration.
  6. [Regional Sales] Field mappings applied: 2 fields confirmed (Sales, Region).
  7. [Constant Threshold] Identical formula, no field references.

8 other calcs on Sample - Superstore were not part of this migration.
Routing offered: calc-migrator (2), calc-writer (1), calc-debugger (1).
Save the full report as .md? Tell me the folder path (or say .txt).
```

## What you get back

- Tier A: compact chat summary with top-5 Warning findings and routing counts.
- Tier B (opt-in): full per-calc report saved as `.md` or `.txt`.
- A `calc_migration_diff/1` handoff for downstream consumers (workbook-auditor).
- Staleness detection: each migrated calc is re-read and compared with what calc-migrator wrote. A run-level workbook-fingerprint check also runs when the migration handoff carries a fingerprint (calc-migrator's currently does not).

## Limitations

- Single-migration-run scope.
- Supports `.md` and `.txt` only.
- DIFF-VALIDATION-04 inherits calc-migrator's `validation_status` field granularity. If calc-migrator emits only `passed` / `failed` without per-check breakdown, this skill inherits that granularity.
- DIFF-UNMIGRATED-06 relies on complete source-DS calc enumeration via `list-available-fields`. If that tool returns incomplete calc lists (rare), findings may miss calcs.
- With 6 or more migrated calcs, the chat summary shows every Warning but collapses Info findings to counts; the full list is in the saved report.
- Read-only: it does not build sheets to compare values. It shows calc-migrator's own optional value check when that ran.

## Troubleshooting

- **"Handoff missing. Please run calc-migrator first."** Expected refusal per Phase 0. Run calc-migrator against your target migration first, then re-invoke this skill.
- **"Changed since migration" on a calc I didn't touch.** The calc's formula re-read now differs from what calc-migrator wrote. Open the calc and compare it with the migrated formula shown in the report.
- **"Skill saved as applied but the diff shows validation failure."** Expected when something changed after the migration (for example a field's data type) or when calc-migrator's optional value check found different values. Route to calc-debugger to review.

## Support

File issues in the Tableau Studio Agent Skills repo.

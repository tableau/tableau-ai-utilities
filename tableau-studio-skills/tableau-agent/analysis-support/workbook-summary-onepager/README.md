# Workbook Summary Onepager

Produce a single-page onepager summarizing a Tableau workbook for a stakeholder who won't open Desktop. Five locked sections aggregated from upstream handoffs when available; local-extract fallback otherwise.

**Example:** "Summarize this workbook for a stakeholder handoff."

***

## What it does

Aggregates three upstream handoffs (calc-documenter, data-model-documenter, dashboard-caption-audit) into 5 locked sections: what the workbook shows, key metrics defined, data sources used, dashboards included, and known limitations. Every section carries a signal-source label (handoff, local_extract, or empty_state) so a reader can trace any fact back to its origin.

## When to use it

- "I need a one-pager on this workbook for a colleague who won't open Desktop."
- "I want to hand this workbook off to a stakeholder with context, not just the file."
- "I need a pre-publish summary of what's inside."

## When NOT to use it

- Not for a live-data snapshot with current metric values (structural summary only).
- Not for rewriting or editing the workbook based on the summary (route to calc-writer or viz-planner).
- Not for multi-workbook batch summary (out of scope).
- Not for tab-order or print-layout audits (route to dashboard-tab-order or dashboard-print-check).
- Not for scoring the workbook design (route to viz-critique-pro-studio).
- Not for a plain-language page about one dashboard (route to stakeholder-translator), a field-level data dictionary (route to data-scribe), or explaining how one sheet works (route to logic-explainer).

## How to trigger it

- "summarize this workbook"
- "one-pager please"
- "workbook onepager"
- "stakeholder summary"
- "workbook-summary-onepager"
- "hand off this workbook"

## What you'll need

- Tableau Desktop 2024.3 or later with the MCP agent connected.
- The workbook open.
- Optionally: fresh handoffs from calc-documenter, data-model-documenter, and dashboard-caption-audit for the richest summary. Without them, the skill falls back to local-extract cleanly.

## Example walkthrough

**Input:** Summarize the currently open Superstore workbook.

**Output:**

```
Workbook Summary Onepager: Superstore

1. What this workbook shows. (From the workbook)
   This workbook has 6 dashboards: Overview, Product, Customers,
   Shipping, Order Details, and 1 more. It focuses on sales performance.

2. Key metrics defined. (From earlier documentation of this workbook, top 5 by reference count)
   Achievement (estimated), Days to Ship Actual, Days to Ship Scheduled,
   Profit Ratio, Sales per Customer.

3. Data sources used. (From earlier documentation, partial coverage)
   Sample - Superstore (3 tables, 33 fields).
   (From the workbook) Sales Commission, Sales Target
   (Row count not available; no data-model documentation for these two).

4. Dashboards included. (From earlier documentation of this workbook)
   Overview, Product, Customers, Commission Model, Shipping - all fully titled.
   Order Details - review before handoff: placeholder title.

5. Known limitations. (Not documented)
   No known limitations documented in the workbook.

Save full onepager to file? (.md or .txt)
```

## What you get back

- Tier A: compact 25-line chat summary with 5 sections and a plain-language source label on each (say "technical wording" to see the internal labels).
- Tier B (opt-in): full onepager saved as `.md` or `.txt` to a user-confirmed path.
- A `workbook_summary/1` handoff for downstream consumers (publish-readiness, workbook-auditor).

## Limitations

- Live-data snapshot out of scope. Section 2 lists metric definitions, not their current values.
- Supports `.md` and `.txt` only.
- Desktop has no workbook-level description (workbook descriptions exist only on Server/Cloud). Sections 1 and 5 read author text from dashboard text zones (for example an About dashboard) and worksheet captions; otherwise Section 1 uses a fixed dashboard-title sentence.
- Data-model handoff is one-datasource-per-run. Multi-DS workbooks get partial handoff coverage plus local-extract fallback for uncovered DSes; the skill labels this transparently.
- `list-available-fields` doesn't surface the Desktop Description field (platform gap), so calc descriptions from Section 2 rely on handoff data preferentially.
- Can't see inside data apps. It finds them and skips the checks that read shelves: app sheets are named in one line, and Section 2's ranking doesn't count metrics they use.

## Troubleshooting

- **"Section 3 shows partial coverage."** Expected on multi-DS workbooks; data-model-documenter is one-DS-per-run. Run it against each datasource for full coverage.
- **"Skill wants a file path before saving."** HC#10 refuses silent writes. Provide an explicit path plus format choice (`.md` or `.txt`).
- **"It treated my data app sheet as empty, or left its metrics out of Section 2."** Data apps are custom extensions with nothing on Rows, Columns or Marks, so the skill can't read what they show. It now names them in one line after Section 4 and says Section 2 doesn't count metrics they use. To include those metrics, ask it to feature them by name.
- **"Rerun produced different content."** Should not happen for the same workbook state. If it does, check whether upstream handoffs went stale between runs; the fingerprint check should have caught it.

## Support

File issues in the Tableau Studio Agent Skills repo.

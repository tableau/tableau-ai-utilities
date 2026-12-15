# Dashboard Tab Order

Audit a Tableau workbook's dashboard tab order (left-to-right navigation) for logical flow against an 8-rule catalog. Read-only. Every finding is a manual Desktop-fix instruction.

**Example:** "Audit my dashboard tab order for logical flow."

***

## What it does

Runs 8 rules against one workbook (entry-point clarity, drill-down grouping, exception-flow placement, orphan tabs, name-consistency, tab-count sanity, hidden-tab presence, device-layout consistency), tiers findings by severity, and produces manual reorder instructions. Positions count dashboards only; worksheets and stories in the strip are listed separately. Refuses to fabricate flow relationships from tab names; you declare the entry-point and drill-down structure at Phase 0.

## When to use it

- "I want to make sure my tab strip reads left-to-right the way people actually navigate."
- "I inherited a workbook with 12 tabs and no obvious flow."
- "I want a pre-publish check for navigation hygiene."

## When NOT to use it

- Not for renaming tabs (rename tabs manually in Desktop).
- Not for applying reorders directly (the skill gives drag-to-fix steps instead).
- Not for dashboard-internal navigation like buttons or jump actions (route to interaction-validator).
- Not for tab-count reduction via worksheet removal (route to worksheet-cleanup).
- Not for scoring overall dashboard design (route to viz-critique-pro-studio).

## How to trigger it

- "audit dashboard tab order"
- "check tab flow"
- "is my navigation logical"
- "dashboard-tab-order"
- "tab strip audit"

## What you'll need

- Tableau Desktop 2024.3 or later with the MCP agent connected.
- The workbook open with 2 or more dashboards.
- A mental model of your intended flow (entry-point dashboard, drill-down parents/children, exception flows). The skill will ask.

## Example walkthrough

**Input:** Audit tab order for Superstore.

**Output:**

Current strip: Archive, Alerts, Executive Overview, Regional Detail, Product Detail. You declare: entry point Executive Overview; drill-down Executive Overview -> Regional Detail, Product Detail; exception flow Alerts.

```
Dashboard Tab Order Audit: Superstore
Dashboards: 5
Entry point: Executive Overview
Findings: 2 Warning, 1 Info

Top 3 Warning-tier findings:
1. Entry point first: "Executive Overview" is at position 3 of 5.
   Desktop fix: drag the "Executive Overview" tab to the far left of the tab strip,
   just left of "Archive".
2. Tabs outside the flow: "Archive" is not in your entry point, drill-down groups
   or exception flows. Desktop fix: add it to a flow, or drag it to the end of the strip.

Save full tab-order report to file?
```

Auto-generated Phone layouts are ignored, so the phone and tablet layout check passes here. Rule IDs and the structured reorder signals are in the saved report.

## What you get back

- Per-finding severity tier, Desktop-fix instruction, and (for positional rules) a structured `reorder_action` handoff signal.
- A `tab_order_report/1` handoff for downstream consumers (dashboard-caption-audit, publish-readiness, workbook-auditor).
- Deterministic sort order so re-runs produce byte-identical output.

## Limitations

- Entry-point is user-declared, not auto-detected. If you decline to declare a flow, DT-ENTRY-01, DT-DRILL-02, DT-EXCEPTION-03, and DT-ORPHAN-04 mark as n/a.
- DT-DEVICE-08 flags a mix of dashboards with and without human-authored Phone or Tablet layouts. Device layouts have no tab order of their own, and Tableau's default Phone layouts (auto-generated on every dashboard) are excluded.
- Hidden dashboards can only be hidden via Story membership in the current Tableau version (platform gap). Right-click dashboard hide is not directly available.
- Reorders are not applied automatically. Follow the drag-to-fix steps for each finding.

## Troubleshooting

- **"Skill won't proceed without a flow declaration."** Either declare your entry-point / drill-down / exception structure, or explicitly decline flow-metadata to skip the four flow-dependent rules.
- **"The phone and tablet layout check fired but I never built a phone layout."** It should fire only when some dashboards have a human-authored layout and others don't. If no dashboard has one, the auto-generated-defaults filter may not be working; file a bug.
- **"Recommended reorder doesn't match my intent."** The rule is inferring from your declared flow. If your intent differs, restate the flow declaration or override the recommendation manually.

## Support

File issues in the Tableau Studio Agent Skills repo.

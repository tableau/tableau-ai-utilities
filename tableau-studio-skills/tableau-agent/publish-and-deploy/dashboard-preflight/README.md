# Dashboard Preflight

**Audit one dashboard's assembly hygiene before it ships.** Read-only. Every finding is a Desktop-fix instruction, never a mutation.

## When to Use

- You built a dashboard and want a sanity check before publish.
- A stakeholder review is scheduled and you want to catch the obvious stuff first.
- You inherited a dashboard and want to know what needs cleanup before you show it.

## When Not to Use

- **Whole-workbook hygiene.** Use `publish-readiness` for unused fields, orphaned scratch sheets, performance, calc hygiene, naming consistency across the workbook.
- **Text correctness.** Use `desktop-spellcheck` for spelling, capitalization, typography.
- **Localization.** Use `i18n-scanner` for hard-coded currency, date-format collisions, region-specific vocabulary.
- **Interaction behavior.** Use `interaction-validator` for testing whether filter actions actually fire.
- **Tooltip and annotation content.** Use `caption-and-tooltip-advisor` for weak tooltips and captions.
- **Chart selection.** Use `chart-swap-advisor` if you're not sure the chart type is right.
- **Building or editing.** Use `viz-planner` or `worksheet-builder` for authoring.

## The 8-Check Catalog

Every run evaluates the dashboard against a locked catalog of 8 checks. Each finding cites a specific rule ID:

| ID | Check | What It Catches |
|---|---|---|
| P-ZONE-01 | Zone Alignment | Zones extending past canvas bounds, sub-pixel gaps, near-miss alignment |
| P-SHEET-02 | Sheet-to-Zone Mapping | Dead references to deleted sheets |
| P-FILTER-03 | Filter-Action Wiring | Filter actions with invalid sources, targets, or fields |
| P-PARAM-04 | Parameter Linkage | Parameters referenced but not connected to any calc, filter, or dynamic zone |
| P-TITLE-05 | Title and Caption Presence | Missing titles on worksheets or the dashboard itself |
| P-CANVAS-06 | Canvas-Size Sanity | Canvas dimensions not matching a known device class without explicit rationale |
| P-FIT-07 | View-Fit Legality | View fit mismatched with chart type per the shared portfolio catalog |
| P-CONTAINER-08 | Container-Nesting Soundness | Orphan floats, zero-dimension containers, excessive nesting depth |

## What You Get

A report grouped by severity (Blocking, Warning, Info). Every finding includes a Desktop-fix instruction. Optional handoff to Publish Readiness so it skips its own dashboard-hygiene checks.

## Example Trigger Phrases

- "Preflight this dashboard"
- "Check my dashboard before I publish"
- "Is this dashboard ready for review"
- "Dashboard sanity check"
- "Audit this dashboard's assembly"

## Output Handoff

Emits `dashboard_preflight_report/1` per the locked schema in `skill-expertise/handoff_schema.md`. Consumed by publish-readiness and workbook-auditor.

## Known Limitations

- One dashboard per run. Batching is refused.
- If a sheet's `get-xml` (`kind: worksheet`) call fails after one retry, the affected checks are partial UNSCANNED findings. Fallback to `list-available-fields` + dashboard-XML hints. (The older 500 on dashboard-bound sheets did not recur on 2026-12-03.)
- Cannot verify visual pixel-level alignment. Sees coordinates, not rendered output.
- Cannot simulate interaction firing (use interaction-validator for that).
- Can't see inside data apps or dashboard extensions. It finds them and skips the check that reads marks (P-FIT-07); the other checks still run.

## Troubleshooting

- **"It called my data app zone empty or a dead reference, or flagged its view fit."** It no longer does. Data app sheets and dashboard extensions are found first (from the workbook's extension list, or from sheet contents if that list isn't available). Their zones are valid; P-FIT-07 is listed as not applicable, and a parameter the app may read is "linkage not confirmed" instead of orphaned. How the app renders after publish isn't checked here; open the published workbook in a browser.

## Distribution

Ships with Tableau Studio. Also available on Skills Exchange for latest-version pulls between Studio releases.

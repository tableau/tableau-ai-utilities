# Interaction Validator

Post-build verification for Tableau dashboard wiring. Reads each action's and zone's configuration from the workbook (source, targets, field mapping, visibility binding) and flags mismatches with the evidence, reads data where it helps (baseline rows, tooltip fields), and reports which interactions need a manual click test because no tool can fire them.

**Example:** "Verify my dashboard wiring" reads 2 filter actions and 1 zone binding, flags 1 filter action whose mapped field no longer exists (Dead Wiring, with the fix), marks the rest as wiring present with a manual click test, confirms 1 cross-datasource field-name match and 1 tooltip-field-presence check. Ends with a Recommendations block.

***

## What it does

Sweeps the dashboard systematically so you don't have to manually click every mark and check every target sheet across every parameter value. Where the tool surface supports triggering a state change (e.g. verifying tooltip fields are on Detail, checking cross-datasource field-name matches), it does the real empirical diff. Where the tool surface can't trigger the interaction (no tool sets an existing parameter's value, no tool simulates a mark selection, and this read-only skill doesn't edit sheets to stage a Filters-shelf proxy), it reports "cannot verify, manual check required" with the exact Desktop steps for you to run yourself.

Configuration problems (a missing source or target sheet, a mapped field that no longer exists, a zone bound to a missing field) are reported with the action or zone they come from. Behavior findings stay symptom-based: when a target sheet doesn't respond in your manual test, the report says "Sheet X did not respond to Y" and appends the most likely cause from a common-causes table.

Every phase restores original state (parameter value, filter, set membership) after testing. If a restoration step fails, the run stops immediately rather than pushing forward on unknown state.

## When to use it

- "I clicked a mark and nothing happened, is my filter action broken"
- "Did that fix my action actually work" (after you've edited action wiring in Desktop)
- "Verify all the interactions on this dashboard before I ship it"
- "Is my parameter actually connected to anything"
- "Is this dynamic zone visibility working"
- "Did the cross-datasource filter propagate"

## When NOT to use it

- Not for building or editing actions, parameters, sets, or zone visibility (that's authoring; use the built-in Studio authoring skill (`tableau-desktop-authoring`) or calc-writer)
- Not for data quality issues, nulls, or wrong values (use data-quality-review)
- Not for performance problems
- Not for interaction design or strategy questions like "what interactions should I add" (use viz-planner)
- Not for explaining why a dashboard is wired or built the way it is (use logic-explainer)
- Not for URL actions or go-to-sheet actions — these are untestable from this environment and get reported as "cannot verify, manual check required"
- Not for standalone worksheets. Interaction validation applies to dashboard wiring; workbooks with only loose worksheets have nothing to test.

## How to trigger it

- "Test my actions"
- "Validate interactions"
- "Is this filter working"
- "Check my parameter"
- "Nothing happens when I click"
- "Why isn't this sheet updating"
- "Interaction validator"
- "Does this parameter do anything"
- "Is this set action connected"
- "Verify my dashboard wiring"
- "Did that fix my action or parameter"
- "Retest this action"
- "Check if the wiring is fixed now"
- "Is dynamic zone visibility working"
- "Why won't this zone show/hide"

## What you'll need

- Tableau Studio with the target workbook open and the dashboard you want validated already built
- The MCP tools Interaction Validator uses: `get-sheets`, `list-available-fields`, `get-summary-data`, `get-xml` (`kind: dashboard` and `kind: none`, for action and zone configuration), and optionally `get-desktop-state` (active dashboard) and `activate-sheet` + `capture-window-screenshot` (which zones are showing)
- For dashboards with 8+ candidate source sheets, you'll be asked which to prioritize (default cap of 6 for filter-action sweeps because runtime is O(source × target))
- For dashboards with 20+ sheets, you'll be asked whether to validate all targets or focus on a specific zone

## Example walkthrough

**Input:** "Verify the wiring on my Regional Sales Overview dashboard."

**Output:**

```
Interaction Validation - Regional Sales Overview
Scanned 2026-09-11. 4 sheets, 3 parameters, 2 filter actions detected.

Parameter values and mark clicks can't be triggered from here, so those
interactions are listed under Untestable Items with a manual test. The
wiring itself was read from the workbook.

Baseline: 4 of 4 sheets returned at least 2 rows of data.

Wiring Check:
  - Filter action "Map to Detail": Region Map -> Segment Detail, All
    Fields. Wiring present and consistent. Status: Manual check.
  - Filter action "Map to Customers": Region Map -> Top Customers,
    Selected Fields, Region -> Customer Region. Customer Region is not
    in Customer_360. Status: Dead Wiring. Fix: in Dashboard > Actions,
    map Region -> Region.
  - Zone "Detail Panel": bound to [Show Details]. Present. Status:
    Manual check.

Empirically Verified:
  - Tooltip field presence on "Top Customers": all 4 tooltip fields
    confirmed on Detail. Present (hover display still needs a look).

Cross-Datasource Field-Name Check:
  - Sales_Extract and Customer_360 both expose a "Region" field with
    matching names. This is necessary but not sufficient for cross-DS
    filtering — Tableau also requires the fields to be explicitly
    linked (chain-link icon in the Data pane when both datasources
    are active). MANUAL CHECK: right-click Region on Customer_360 in
    the Data pane and confirm the chain-link icon is connected, not
    broken.

Dynamic Zone Visibility:
  - Zone "Detail Panel" is bound to [Show Details] (read from the
    dashboard). The toggle can't be triggered from here. MANUAL CHECK:
    flip [Show Details] on the dashboard and confirm Detail Panel
    shows and hides.

Untestable Items (tool gap, not skill failure):
  - Parameter [Fiscal Year]: cannot verify. Manually change, confirm
    "Region Map" and "Segment Detail" respond.
  - Parameter [Metric Selector]: cannot verify. Manually change on the
    dashboard, confirm "Trend by Region" and "Top Customers" respond.
  - Parameter [Show Details]: see Dynamic Zone Visibility.
  - Filter action Map to Detail (Region Map -> Segment Detail): cannot
    verify. Click a region on the map, confirm Segment Detail filters.
  - Filter action Map to Customers (Region Map -> Top Customers): fix
    the mapping first, then click a region and confirm.
4 of 5 interaction types require manual verification.

Recommendations:
  1. Highest priority: fix the Map to Customers field mapping, then
     ask for a retest.
  2. Manually sweep the parameters. If either has a target sheet
     that doesn't respond, check whether the parameter is on any
     shelf/encoding on that sheet.
  3. Manually test Map to Detail, and flip [Show Details] to confirm
     the zone toggles.

Caveat: behavior causes are probable causes based on common patterns.
The Dead Wiring item above comes from the action's own settings; the
click tests still have to be done in Desktop.
```

## What you get back

- **Full validation report** structured per `skill-expertise/report_format.md`: Summary, per-phase result tables, Dead Wiring section, Untestable Items section, and 1-3 concrete Recommendations.
- **Wiring check** from the workbook's action and zone settings: source and target sheets exist, mapped fields exist, zone bindings point at real fields or parameters. Mismatches are reported as Dead Wiring with the evidence.
- **Empirical verification** where tools support it: baseline data, tooltip field presence (via `get-summary-data`), cross-datasource field-name matches.
- **"Cannot verify, manual check required"** with exact Desktop click-paths for the interactions that can't be triggered from here today: parameter value changes, mark selections (filter actions, set actions), and dashboard zone visibility bindings.
- **Dead Wiring vs. Not Connected split.** A non-response isn't automatically a bug. Dead Wiring means the target has the same dimension as the source and plausibly should respond. Not Connected means no shared dimension — probably deliberate exclusion.
- **Common-causes table** appended when Dead Wiring is reported. Symptom → likely root cause (parameter not on any shelf, "Selected Sheets" instead of "All Sheets", cross-DS fields not linked despite matching names, etc.).
- **State restoration** after every test. Non-negotiable. If restoration fails, the run stops.
- **Retest mode.** After you report fixing a dead wire, Interaction Validator re-runs only the failing item's phase on the affected sheets and produces a delta report ("FIXED" vs "STILL DEAD").
- **Proactive offer** after viz-planner or worksheet-builder finishes assembling a dashboard. Offered once per session, doesn't auto-run, doesn't re-offer if declined.

## Limitations

- **Most interactions cannot be empirically triggered from this environment (confirmed 2026-08-07, re-tested 2026-12-03).** No tool sets an existing parameter's value (`author-parameter` is create-only and throws "caption collision" on re-use). No tool simulates a mark selection. A Filters-shelf filter isn't a valid proxy, and this read-only skill doesn't stage one. Interaction Validator reports these as "cannot verify" with manual test instructions rather than pretending it verified them.
- **Configuration, not behavior.** Action and zone settings are read from the workbook, so missing targets, unmapped fields and broken zone bindings are reported with evidence. Whether a click actually responds still needs your manual test; when it doesn't, the report gives the symptom and the likely cause from a common-causes table.
- **Highlight actions are visual-only.** No data change fires, so they can't be empirically diffed. Reported as "visual-only, not empirically verifiable."
- **URL actions and go-to-sheet actions are untestable** from this environment.
- **Sets are hard to discover** without XML access. Interaction Validator tries the field inventory and calc formula references first. If detection fails, it reports the limitation and asks you to name the set rather than guessing.
- **Read-only.** Never creates worksheets, calcs, actions, parameters, or sets. Never uses `author-parameter` to stage a test fixture (this skill is read-only, and no tool can delete a parameter once created). If a fixture is needed, you're asked to create it manually.
- **Runtime scales with dashboard size.** Filter action sweeps are O(source × target). Cap defaults to 6 source sheets, adjustable on request.

## Troubleshooting

- **"Everything shows 'cannot verify'."** Expected as of the current platform version. The tools needed to set an existing parameter's value or simulate a mark selection don't exist yet. The manual test instructions in the report are the current workaround.
- **"A sheet shows 'excluded — insufficient baseline data'."** The Pre-Test Baseline Gate requires ≥ 2 data rows for meaningful diffing. If a target sheet has 0-1 rows, it's excluded from the diff to prevent false "no change detected" conclusions. Verify the datasource connection and shelf configuration on that sheet.
- **"A cross-datasource filter looks dead but the field names match."** Two possible causes: names don't match exactly (e.g. "Region" vs "Sales Region"), or names match but the fields aren't linked for data blending (user-confirmed 2026-08-07). Check the chain-link icon in the Data pane when both datasources are active. Interaction Validator names both possible causes in the report rather than assuming naming is the fix. If the names differ, the filter action can use Selected Fields to map the source field to the target field.
- **"The dynamic zone visibility MANUAL CHECK didn't work when I followed it."** The Layout pane control is easy to miss on first try. Confirmed sequence: click the zone once, then in the Layout pane use the Item hierarchy dropdown at the top to select the specific worksheet object (not a parent Tiled/Vertical/Horizontal container). The "Control visibility using this field/parameter" checkbox appears near the TOP of the Layout pane, not the bottom. If you can't find it, you're probably on a parent container instead of the exact item.
- **"The parameter change tested clean but the sheet still looks wrong."** Parameter drives a calc used only in a tooltip or Detail (not on primary encodings). The data changed, but the visible marks didn't. Add the calc to a visible shelf if it should affect the view.
- **"No diff shows anywhere across a whole phase."** Check whether a global filter is already applied and masking changes before concluding everything is broken. Interaction Validator reports the ambiguity rather than declaring a false "all broken."

## Support

File issues in the same channel you use for other Tableau Studio skill feedback. Include the workbook name, the dashboard name, which interaction you expected to work, the report Interaction Validator produced, and whether the manual check confirmed or contradicted the report.

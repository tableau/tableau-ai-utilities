# Consolidation Patterns

Named consolidation patterns referenced by the A-E cluster taxonomy. Each pattern has numbered Desktop steps the author applies manually.

## Pattern: dashboard-action-filter-swap

**When.** Cluster A (filter variant) where the author wants to collapse N filter-variant sheets into 1 sheet with a user-controlled filter.

**Prerequisite.** Author confirms the kept sheet carries the correct baseline configuration.

**Steps.**
1. In the Tabs strip, right-click each duplicate sheet other than the kept one → Delete. Confirm.
2. Add a new worksheet named "Filter Selector" (or similar). Drag the filter field onto Rows. Change the mark type to Text or Shape so the values show as a clickable list.
3. In the dashboard that will carry the kept sheet, drag Filter Selector onto the canvas as a floating zone.
4. Dashboard menu → Actions → Add Action → Filter.
5. In the action dialog: Source Sheets = Filter Selector. Target Sheets = the kept sheet. Run on = Select. Clearing the selection = Show all values.
6. Hide the Filter Selector title (right-click → Hide Title).
7. Test: click a value in Filter Selector; kept sheet should update.

## Pattern: measure-swap-via-dashboard-action

**When.** Cluster B (aggregation variant) where the author wants to collapse N aggregation-variant sheets.

**Prerequisite.** The aggregations are commutative-enough that users can swap between them without re-interpreting the chart.

**Steps.** (The slug is kept for compatibility; the switch is a parameter, not a dashboard action.)
1. Confirm with the author which aggregation is the default. Keep that sheet.
2. Create a parameter "Aggregation" (data type String, allowable values List: "Sum", "Average", "Median", or whichever aggregations the variant sheets use), with the default aggregation as its current value.
3. Create a calc, e.g. `CASE [Aggregation] WHEN "Sum" THEN SUM([Sales]) WHEN "Average" THEN AVG([Sales]) WHEN "Median" THEN MEDIAN([Sales]) END`, using the measure the variant sheets share.
4. In the kept sheet, replace the measure pill with the calc. Right-click the parameter in the Data pane → Show Parameter, and add the parameter control to the dashboard.
5. Test: changing the parameter control swaps the aggregation shown.
6. Then delete the other variant sheets: right-click each in the Tabs strip → Delete.

**Fallback if the author prefers not to add a parameter.** Keep both sheets. Rename to clarify ("Sales SUM," "Sales AVG"). Document the choice in the sheet captions (`rename-to-clarify`).

## Pattern: dynamic-zone-visibility-swap

**When.** Clusters A, B, C, D (any multi-variant cluster) where the author wants to keep every variant but show one at a time in the same spot.

**Prerequisite.** Tableau 2022.3+ (dynamic zone visibility is a modern feature).

**Steps.**
1. Create a parameter "Show View": Boolean for two variants, or String with a List of the variant names for more.
2. Create one Boolean calc per variant that is TRUE when that variant should show, e.g. `[Show View] = "Bar"` (for a Boolean parameter, use `[Show View]` for one zone and `NOT [Show View]` for the other). Zone visibility needs a Boolean that does not vary by dimension, which a parameter-only calc satisfies.
3. In the dashboard that will carry the swap, add all variant sheets as separate zones in the same container.
4. Select each zone, and in the Layout pane check "Control visibility using value" and pick that variant's Boolean calc.
5. Let users switch: right-click the parameter → Show Parameter and place the control on the dashboard. If a field in the data holds the variant names, a parameter action (Dashboard menu → Actions → Add Action → Change Parameter) from a selector sheet can set it instead.
6. Test: changing the parameter switches which zone is visible.

**Fallback for pre-2022.3.** Keep all variants on separate dashboard tabs. Add a navigation button on the main tab that routes to each variant.

## Pattern: delete-older-version

**When.** Cluster E (deprecated version), Cluster D (chart-type variant) where the author chose a type and wants to remove the other, or Cluster C (sort variant) where the author chose the default sort.

**Prerequisite.** Author confirmed the kept version has every feature the deleted version had.

**Steps.**
1. Open both sheets side-by-side in the Tabs strip.
2. Diff manually: fields, filters, aggregations, mark types, captions.
3. If the kept version is complete, right-click the deprecated sheet in the Tabs strip → Delete.
4. Save the workbook.

**Safety.** The author can undo the delete with Ctrl+Z before saving. Once saved, the deleted sheet is gone (unless the author has a backup copy of the .twbx).

## Pattern: rename-to-clarify

**When.** The author decides to keep multiple variants as intentional. The duplicates are not actually consolidated; they just need clearer naming so the next person inheriting the workbook understands.

**Steps.**
1. For each kept variant, right-click the tab name → Rename.
2. Rename to a pattern that includes the varying dimension: "Sales SUM," "Sales AVG," "Sales MEDIAN."
3. Add a caption to each sheet explaining why it exists: "Shown for peer-review audiences who need the average."
4. If the sheets are on dashboards, verify the dashboard labels still make sense.

**Follow-up.** Run caption-and-tooltip-advisor on the renamed sheets to make sure the new names flow through tooltips and captions correctly.

## Pattern selection logic

This table is the single source of truth for cluster-to-pattern mapping; SKILL.md "Severity", `cluster-taxonomy.md` and README.md follow it. Each cluster letter has a default pattern:

| Cluster | Default pattern | Fallback |
|---|---|---|
| A | dashboard-action-filter-swap | rename-to-clarify |
| B | measure-swap-via-dashboard-action | rename-to-clarify |
| C | delete-older-version | dynamic-zone-visibility-swap |
| D | delete-older-version | rename-to-clarify |
| E | delete-older-version | (no fallback; this is cleanup) |

The skill emits the default pattern unless the author's declared constraints rule it out (the author declines a parameter, Tableau version < 2022.3, etc.). No other pattern name may be recommended (SKILL.md V8).

Plain-language names used in the chat reply (slugs stay in the saved file and the handoff):

| Slug | Plain name |
|---|---|
| dashboard-action-filter-swap | Filter action swap |
| measure-swap-via-dashboard-action | Measure swap |
| dynamic-zone-visibility-swap | Show/hide swap |
| delete-older-version | Delete the older copy |
| rename-to-clarify | Rename to clarify |

## Non-mutation discipline

The skill never applies any of these patterns itself. Every step above is a numbered Desktop instruction the author follows manually. HC-1 is non-negotiable.

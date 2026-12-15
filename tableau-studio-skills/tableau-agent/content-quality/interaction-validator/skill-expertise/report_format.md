# Interaction Validation Report Format

Render as plain markdown, bullet points instead of tables where the chat
surface doesn't render tables well (mirror data-quality-review's convention:
use bullets, not tables, in the actual chat response — the pipe tables below
are the internal design shape, not the literal render format).

## Overflow Rule

If any list in the report exceeds 8 items, group by pattern rather than
enumerating each item individually. For example:
- Instead of listing 12 non-responsive sheets one by one, write: "All 12 sheets in Zone 2 non-responsive to [parameter]"
- Instead of listing 9 responsive targets, write: "All sheets except [Sheet A, Sheet B] responded"

This keeps reports scannable even for large dashboards.

## Status Labels

Every finding ends with exactly one status label:
- **Dead Wiring** — a structural mismatch quoted from the action or zone configuration (missing source or target, unmapped field, zone bound to a missing field), or a non-response the user reported from a manual test.
- **Not Connected** — the target shares no field with the source; probably a deliberate exclusion.
- **Manual check** — wiring is present and consistent (or could not be read), and the behavior needs the user's click test.

User-facing text never shows phase numbers, gate names or tool names.

```
# Interaction Validation Report
## Dashboard: [name]
## Date: [today's date]

### Summary
- Wiring check: X actions and Y bound zones read — Z consistent, W Dead Wiring [or: not checked, read failed]
- Parameters: X found — [tool-triggered: Y responsive, Z dead] OR [cannot verify: no tool sets an existing parameter's value]
- Filter actions: X source sheets — [tool-triggered results] OR [cannot verify: no tool simulates a mark selection]
- Set actions: X — [tool-triggered results] OR [cannot verify: same mark-selection gap]
- Dynamic zone visibility: X bound zone(s) [or X name-based candidate(s)] — manually confirmed [working / broken / not checked]
- Highlight actions: manually confirmed [working / broken / not checked] (visual-only; source and targets from the wiring check)
- Tooltip interactions: X field(s) confirmed present on Tooltip/Detail via data read
- Cross-DS filters: [active / inactive / not applicable] — if inactive, name-mismatch, All Fields without a mapping, or missing-link (see Common Causes)

**Most interaction types cannot be triggered by any tool in this environment**
(see SKILL.md Platform Status: no command sets an existing parameter's value or
simulates a mark selection). Where that applies, this report
states "wiring present, cannot verify" rather than a false pass/fail, and asks
the user to manually click-test and report back. Treat user-reported manual
results as authoritative — log them as confirmed, not "unverified."

### Wiring Check Results
- **[Action name]** ([filter / parameter / set / highlight], on [select / hover / menu]) — [source sheet] -> [target sheet(s) / parameter / set], [All Fields / Selected Fields: source -> target pairs]. [Consistent / the failed rule and its evidence]. Status: [Dead Wiring / Not Connected / Manual check]
- **Zone [name]** — bound to [field or parameter]. [Present / missing]. Status: [Dead Wiring / Manual check]
More than 8 actions: group by source sheet, render every Dead Wiring item, at most 8 other lines, then "+N more actions: wiring present and consistent, manual check".

### Parameter Results
- **[Parameter name]** — [if tool-triggered: tested old->new value, responsive/non-responsive sheets] OR [cannot verify from here — ask user to manually toggle the control and report which sheets respond]

### Filter Action Results
- **[Source sheet] -> [target sheet(s)]** — dimension [field]. [If tool-triggered: coverage] OR [cannot verify from here — ask user to click a mark and report which targets filtered]

### Set Action Results
- **[Set name]** — source [sheet], target set [set]. [If tool-triggered: results] OR [cannot verify from here — ask user to click a mark and report set membership change]

### Dynamic Zone Visibility Results
- **[Zone]** controlled by **[parameter/field]** — [manually confirmed working/broken, per user report] OR [candidate found, not yet confirmed — ask user to toggle and report]

### Cross-Datasource Filter Results
- Shared dimension: [name]. Source DS: [...]. Target DS: [...]. Active: [yes/no, per user report]. If inactive: check both (1) exact name match and (2) field-linking (chain-link icon in Data pane) — matching names alone do not guarantee cross-DS propagation (user-confirmed 2026-08-07). For differently named fields, the filter action needs Selected Fields with a source -> target mapping.

### Dead Wiring (Action Required)
[Confirmed-dead items — either from a tool-driven diff, or from user-reported manual testing. Include "Probable cause:" line from the Common Causes table for each item.]

### Not Connected (Likely Intentional)
[Non-responses where the target has no shared dimension — probably deliberate]

### Untestable Items

Fixed order: parameters, filter actions, set actions, dynamic zones, highlight
actions, URL and go-to-sheet actions, cross-datasource filters; within a type,
alphabetical by source sheet, then target.

**When 3+ interaction types share the same blocking reason** (e.g., all require
mark selection or parameter-value-set), collapse them into a single grouped
block rather than repeating the limitation per item:

- **Blocked by: [shared reason, e.g. "no tool simulates mark selection"]**
  Affected: [Parameter sweep (X parameters), Filter actions (Y source sheets), Set actions (Z sets), Cross-DS filters]
  Manual test: [one consolidated instruction, e.g. "Click marks on each source sheet and confirm targets respond. Toggle each parameter control and confirm dependent sheets update."]

**When fewer than 3 items are untestable**, list individually:
- [Interaction type] — [specific reason]. Manual test: [specific instruction].

Always end with a count: "X of Y interaction types require manual verification."

### Recommendations
[1-3 concrete, actionable next steps based on the findings above]

### Interaction Summary Lines
One line per interaction, in the Untestable Items order, for other skills to read:
Interaction: [type] | source: [sheet] | target: [sheet / parameter / set / zone] | status: [Dead Wiring / Not Connected / Manual check / FIXED / STILL DEAD]
```

## Rendered Example (live path)

```
Interaction Validation Report
Dashboard: Regional Sales Overview
Date: 2026-12-14

Summary
- Wiring check: 2 actions and 1 bound zone read — 2 consistent, 1 Dead Wiring
- Parameters: 1 found — cannot verify: no tool sets an existing parameter's value
- Filter actions: 1 source sheet — cannot verify: no tool simulates a mark selection
- Dynamic zone visibility: 1 bound zone — not checked
- Tooltip interactions: 3 fields confirmed present on Detail
- Cross-DS filters: not applicable, single datasource

Wiring Check Results
- Map to Detail (filter, on select) — Region Map -> Segment Detail, All Fields. Consistent. Status: Manual check
- Map to Trend (filter, on select) — Region Map -> Trend by Region, Selected Fields: Region -> Sales Region. Sales Region is not in the Sales datasource. Status: Dead Wiring
- Zone Detail Panel — bound to [Show Details]. Present. Status: Manual check

Dead Wiring (Action Required)
- Map to Trend: mapped target field Sales Region not found. Probable cause: the field was renamed to Region. Fix: in Dashboard > Actions, edit Map to Trend and map Region -> Region.

Untestable Items
- Blocked by: no tool sets a parameter's value or simulates a mark selection
  Affected: Parameter [Show Details], filter action Map to Detail, zone Detail Panel
  Manual test: click a region on Region Map and confirm Segment Detail filters; flip Show Details and confirm Detail Panel shows and hides.
3 of 4 interaction types require manual verification.

Recommendations
1. Fix the Map to Trend field mapping, then ask me to retest it.
2. Run the two manual click tests above and tell me what happened.

Interaction Summary Lines
Interaction: parameter | source: Show Details control | target: Detail Panel | status: Manual check
Interaction: filter action | source: Region Map | target: Segment Detail | status: Manual check
Interaction: filter action | source: Region Map | target: Trend by Region | status: Dead Wiring
Interaction: dynamic zone | source: [Show Details] | target: Detail Panel | status: Manual check
```

Omit a section entirely if that phase found nothing to test (e.g. no
parameters exist in the workbook) — don't render an empty table/list with a
"none found" placeholder unless it's a meaningful negative (e.g. "Cross-DS
filters: not applicable, single datasource").

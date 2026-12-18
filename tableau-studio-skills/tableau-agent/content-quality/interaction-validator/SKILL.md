---
name: interaction-validator
description: "Use when the user says 'Test my actions', 'is this filter working?', 'nothing happens when I click', 'does this parameter do anything?' Checks dashboard actions, parameters, set actions, and dynamic zone visibility for wiring problems, and says what needs a manual check. Do NOT use to build or edit actions or parameters (tableau-desktop-authoring) or to explain why a dashboard is built this way (logic-explainer)."
---

# Interaction Validator

Post-build behavioral verification for dashboard wiring. Action and zone
configuration is readable (`get-xml` with no `kind` for actions, `kind: dashboard`
for zones), so the Structural Check confirms each action's source, targets and
field mapping and each zone's visibility binding, and quotes the configuration
behind every structural finding. No tool fires an interaction (see Platform
Status), so behavior itself is never diagnosed from here: where a working
trigger exists the skill changes state (parameter values, filters, set
membership) and diffs `get-summary-data` before/after across every candidate
target sheet; otherwise it reports a manual check. Behavior findings are
symptom-based: "Sheet X did not respond to Y".

**Why this exists:** nobody manually clicks every mark and checks every target
sheet across every parameter value — this does that sweep systematically and
catches dead wiring that would otherwise persist silently for months.

***

## When to use (full trigger detail)

Checks dashboard actions, parameters, set actions, and dynamic zone visibility for wiring problems. Most interaction types cannot be triggered from this environment (no tool sets an existing parameter's value or simulates a mark selection; see Platform Status) — for those, this skill reads the action and zone configuration to confirm the wiring is present and consistent, reports structural mismatches as Dead Wiring with the evidence, and reports cannot verify, manual check required for the behavior rather than a pass/fail. It still does real empirical checks where possible (baseline data, tooltip field presence, cross-datasource field-name matches). Trigger on test my actions, validate interactions, is this filter working, check my parameter, nothing happens when I click, why isnt this sheet updating, interaction validator, does this parameter do anything, is this set action connected, verify my dashboard wiring, did that fix my action or parameter, retest this action, check if the wiring is fixed now, is dynamic zone visibility working, why wont this zone show/hide. Also offer proactively right after a dashboard build completes. Do NOT trigger for building or editing actions/parameters/sets/zone visibility (thats authoring — defer to the built-in Studio authoring skill (tableau-desktop-authoring) or calc-writer), explaining why a dashboard is wired or built the way it is (defer to logic-explainer), data quality issues (defer to data-quality-review), performance problems, or interaction design/strategy (defer to viz-planner). Add a filter action is authoring; is my filter action working is this skill.

## Non-Negotiable Rule: State Restoration

Every phase must restore original state (parameter value, filter, set
membership) after testing. If a restoration step fails, **stop immediately and
tell the user** rather than continuing with an already-corrupted baseline —
dont push forward into the next phase on top of unknown state.

***

## Platform Status (confirmed 2026-08-07, re-tested 2026-12-03)

Phases below point here instead of repeating dated notes.
- **No tool sets an existing parameter's value.** `author-parameter` is create-only (details in Phase 1), so the parameter sweep can't run.
- **No tool simulates a mark selection.** Filter, set and highlight actions fire on select or hover, so none of them can be triggered.
- **Filters shelf:** reachable since 2026-12-03 only by editing and applying worksheet XML, which mutates the sheet. This read-only skill never does it, and a Filters-shelf filter isn't the same event as a mark selection anyway.
- **Action and zone configuration is readable.** `get-xml` (no `kind`) returns the whole workbook, including every action's source, targets and field setting; `get-xml` (`kind: dashboard`) returns the dashboard's zones and, where set, their visibility binding. The Structural Check uses both.
- **Sets** are invisible to the field tools (`list-available-fields`, `resolve-field`); find a set's name in a set action's configuration or a calc formula, or ask the user.
- **Modal dialogs** in Desktop can block tool calls; ask the user to dismiss them.

***

## Tool Signatures (Quick Reference)

### Currently Productive Tools (deliver value today)
- `get-sheets` — enumerate sheets, dashboards, parameters
- `get-desktop-state` — Phase 0: the active dashboard, when several exist and the user didn't name one
- `list-available-fields` — field landscape and type metadata
- `get-summary-data` — read actual data (baseline health, tooltip field presence)
- `get-xml` (`kind: dashboard`) — Structural Check: zones, member sheets and zone visibility bindings of the target dashboard
- `get-xml` (no `kind`) — Structural Check: whole-workbook XML; read only the actions, the Parameters data source and the datasource sections (extract or live)
- `activate-sheet` + `capture-window-screenshot` — Phase 4, optional: one screenshot of the dashboard to see which zones are showing right now. `activate-sheet` only changes which tab is showing; switch back to the user's sheet afterwards.

### Not Supported (platform gaps)
- `author-parameter` — create-only; cannot set existing parameter values
- Filter-shelf placement — `add-field` has no Filters target; the only route
  is editing and applying worksheet XML, which this read-only skill never does
- Mark selection simulation — no tool exists for this

**get-summary-data**
- `worksheetId` (string, required) — target worksheet id from `get-sheets`, not the sheet name
- `columns` (array of strings, optional) — field names to include; omit for all shelved fields
- `maxRows` (integer, default 200, max 1000, optional)
- Returns: untyped tabular data matching the worksheets current shelf/encoding state. Row shape is not formally specified by the platform — parse dynamically based on what comes back.

**author-parameter**
- Listed for reference only: this skill never calls `author-parameter` (see Phase 4, step 4).
- `caption` (string, required) — parameter name
- `value` (string, required) — value to set
- `datatype` (enum: integer|real|string|boolean|date, default integer)
- `members` (array of strings, optional) — discrete domain values
- Returns: no documented return schema. Confirm success by re-reading summary data on dependent sheets, not by parsing this tools response.

**get-sheets**
- No required parameters. Call once at the start of Phase 0 to enumerate sheets, dashboards, and parameters before any other tool call.

**list-available-fields**
- Optional `verbosity` (slim|full). Call once per datasource in Phase 0, after `get-sheets`, to know the field landscape before picking test dimensions in later phases.

***

## Phase 0: Orientation

1. `get-sheets` — enumerate sheets, dashboards, and any parameters listed.
2. `list-available-fields` on the primary datasource(s) to know the field landscape (every datasource a sheet on the target dashboard uses, since the Structural Check matches action fields against them).
3. **Early exit:** If the dashboard contains only one sheet and no parameters are detected, report: No interactions to validate — this dashboard has a single sheet with no parameters, filters, or sets wired. and stop.
4. If more than one dashboard exists and the user didn't name one, call `get-desktop-state`. If the active sheet is a dashboard, validate it and say so ("Validating [name]; name another dashboard or say 'all' to change that"). Otherwise ask which to validate (Which dashboard should I validate? Or all of them?). Skip the question if there's only one.
5. Note all parameters found. If none are discoverable, skip Phase 1 with a note rather than failing.
6. If the workbook has no dashboards at all (only loose worksheets), report: No dashboards found — interaction validation applies to dashboard wiring (filter/parameter/set actions), so theres nothing to test on standalone worksheets. and stop.
7. **Reuse session results.** If logic-explainer or worksheet-builder already listed this dashboard's actions, zones or parameters in this session and the user hasn't edited the dashboard since, use that list as the starting inventory and skip re-reading it. In Retest (Phase 6), or after any edit the user mentions, always re-read the XML in the Structural Check.

Scope table (whats testable, what isnt) is in `skill-expertise/scope.md` — consult
it once per session if unsure whether an interaction type can be verified.

## Tool-Gap Gate (Consolidated Check)

No tool sets an existing parameter's value or simulates a mark selection, and
this read-only skill doesn't place filters (see Platform Status). Record this
once and skip Phases 1, 2 and 3 as a block. Phase 5 is not skipped: it runs as
field-name matching only, with no triggering. Do not enter each skipped phase
individually only to exit with the same cannot verify conclusion.

Proceed directly to:
- **Pre-Test Baseline Gate** (confirm sheets have data)
- **Structural Check** (action and zone configuration from the workbook and
  dashboard XML)
- **Phase 4: Dynamic Zone Visibility** (binding from the Structural Check;
  name-based candidate detection only as a fallback)
- **Phase 5: Cross-Datasource Filter Check** (field-name matching only, no
  triggering)
- **Tooltip field-presence check** (confirm tooltip fields on Detail via
  `get-summary-data`)
- **Report rendering** (using the grouped Untestable Items block for all
  skipped phases)

This avoids entering 3 phases only to immediately exit each one, saving tokens
and producing a less repetitive report.
## Pre-Test Baseline Gate

Before diffing in any phase, confirm that `get-summary-data` returns ≥ 2 data
rows for each target sheet. If a sheet returns empty or single-row data:
- Exclude it from that phases diff
- Note in the report: Sheet [X] excluded — insufficient baseline data for meaningful comparison (0–1 rows). Verify datasource connection and shelf configuration.

This prevents false no change detected conclusions on sheets that simply have no data to diff.

**Extract vs live (from the datasource sections of the Structural Check's workbook XML read):**
- **Extract:** the baseline reflects the last extract refresh. An empty or one-row sheet may be a stale or filtered extract; say so rather than calling the sheet broken.
- **Live:** a slow or empty `get-summary-data` may be a connection problem. Retry once after a short pause; still empty: exclude the sheet and note "live connection returned no data".
- **Several datasources on one dashboard:** run the gate per sheet as usual, and group the excluded sheets by datasource in the report so a single failing connection is obvious.

The Structural Check reads below can be issued together with the baseline `get-summary-data` calls; neither depends on the other.

## Structural Check (live path, read-only)

Runs on every validation. It reads how the wiring is configured; it cannot fire an interaction, so a clean structural result means "wiring present and consistent", never PASS.

1. **Reads (issue together):** `get-xml` (`kind: dashboard`) for the target dashboard: member sheets, zones, and any zone visibility binding (the field or parameter a zone's visibility is tied to). `get-xml` (no `kind`): the whole workbook. Actions are stored at workbook level, so read every action's name, type, trigger (select, hover or menu), source sheet(s), target sheets (or target dashboard minus any excluded sheets) and, for filter actions, the field setting (All Fields, or Selected Fields with source-to-target field pairs). Keep only actions whose source is this dashboard or a sheet on it. From the same read, note the Parameters data source and whether each datasource is an extract or live; ignore everything else.
2. **Action rules.** Apply in this order and stop at the first failure for that action:
   - **S1 Source:** every source sheet is a member sheet of this dashboard. Fail: Dead Wiring, "source sheet [X] is not on this dashboard".
   - **S2 Target:** every target sheet exists in the workbook, and a target on this dashboard is one of its member sheets. Fail: Dead Wiring, "target [X] not found".
   - **S3 Fields (filter actions):** Selected Fields: each mapped target field exists, by exact name, in the target sheet's datasource (Phase 0 `list-available-fields` result). Fail: Dead Wiring, "mapped field [F] is not in [datasource]". All Fields: at least one dimension on the source sheet exists by exact name in the target sheet's datasource. Fail: Not Connected (likely intentional), unless a same-concept field with a different name exists there (e.g. Region vs. Sales Region), in which case Dead Wiring with the fix "use Selected Fields and map [source field] to [target field]".
   - **S4 Parameter actions:** the target parameter exists in the Parameters data source. Fail: Dead Wiring, "parameter [P] no longer exists". If no calc formula references it, add "not referenced by any calc; it may still drive a filter, reference line or bin — manual check" (not Dead Wiring).
   - **S5 Set actions:** the target set is named in the action. Its membership stays unverifiable (sets are invisible to the field tools).
   - **All rules pass:** "Wiring present and consistent". Status: Manual check (the click test still has to be done by the user).
3. **Zone rules.** For each zone with a visibility binding: the bound field or parameter exists (parameters in the Parameters data source, fields in `list-available-fields`). Exists: "zone [Z] bound to [name]". Missing: Dead Wiring, "zone [Z] is bound to [name], which no longer exists". Phase 4 uses these bindings.
4. **Evidence.** Every structural finding quotes the action or zone it comes from (name, source, target, fields), so the user can find it in Desktop's Dashboard > Actions dialog or the zone's Layout pane.
5. **Field setting not readable.** If an action's targets or field setting can't be read from the XML, don't guess: report "configuration not readable for [action]" as a Manual check.
6. **Read fails.** Retry once. Still failing: mark the Structural Check "not checked", fall back to name-based candidate detection in Phase 4 and manual checks, and say so in the Summary.

## Phase 1: Parameter Sweep

**Current status: cannot execute as designed (see Platform Status).**
`author-parameter` is create-only — calling it again on an existing caption to
change its value throws caption collision instead of updating it, and no
tool sets an existing parameters current value. Skip straight to reporting:
Cannot verify — no tool available to change an existing parameters value.
Manually test by changing the [Parameter Name] control on the dashboard and
confirming [sheet(s)] respond. Do not attempt the steps below until a working
tool exists.

Per parameter (if a working value-set path is ever found): read baseline
`get-summary-data` on every sheet in the target
dashboard (batch this in one pass) → change the parameter to a different valid
value (next member if discrete, midpoint if range, a
known-valid alternate if string) → read post-change summary data on every sheet
(batch this too) → diff → **restore the original value** → record which sheets
changed (responsive) vs. didnt (either not wired to the parameter, or wired
only to a non-visible calc like a tooltip).

For range/continuous parameters, avoid picking a midpoint that coincidentally
falls on the same bucket/breakpoint as the original value (e.g. same bin in a
histogram calc) — if the first diff shows no change, retry once with a value
clearly outside the original bucket before concluding non-responsive.

On live (non-extract) connections, allow a brief pause between the mutate call
and the post-change read — an immediate re-read can return a stale cached
result and produce a false no change detected.

## Phase 2: Filter Action Sweep (per dashboard)

**Current status: the apply a filter on the source sheet approximation
below cannot execute (see Platform Status).** The Structural Check still
confirms each filter action's source, targets and field mapping. The approximation requires placing a filter on the source
sheets Filters shelf. `add-field` can't reach that shelf, and the only route
(editing and applying the worksheet XML) mutates the sheet, which this
read-only skill never does.
Even where reachable, a Filters-shelf filter is not the same event as a mark
selection, which is what a filter action actually fires on — so the
approximation was already an imperfect proxy, and this skill won't mutate a
sheet to attempt it. Skip this phases steps and report per source→target pair: Cannot
verify — no tool simulates a mark selection, and this skill doesn't edit sheets.
Manually click a mark on [source sheet] and confirm [target sheet(s)] filter
as expected. Do not stage `add-field` edits and leave them unapplied as a
substitute test — an unapplied cache file proves nothing about the live
dashboard.

Simulates a mark selection since no tool selects marks directly (kept below
for reference in case a Filters-shelf or mark-selection command is added
later). Source sheet
cap defaults to 6 (flag and ask the user to prioritize if more exist, since
this is O(source x target)); if the user specifies a different cap (e.g.,
test all 10), honor their preference with a note about increased runtime.

Per candidate source sheet:

1. Pick a low-cardinality dimension on that sheet using this tiebreaker order:
   dimension already on Color or Shape mark → then lowest cardinality (< 8
   members preferred) → then alphabetical as final tiebreaker. This ensures
   consistent test selection across sessions. If no dimension on the sheet has
   < 8 members, drop the threshold and use whichever dimension has the lowest
   cardinality available — dont skip the sheet.
2. Baseline `get-summary-data` on every other sheet on the dashboard.
3. Apply a filter isolating one member of that dimension on the source sheet.
4. Post-action `get-summary-data` on every other sheet.
5. Diff — which targets narrowed to that member (wired) vs. didnt (not targeted, or broken).
6. **Remove the filter**, restoring the source sheet.

## Phase 3: Set Action Sweep

**Current status: cannot execute (see Platform Status).** Change Set
Values actions fire on mark selection, same gap as Phase 2 — nothing here can
simulate a click, so a membership change on the set's underlying dimension
has no tool-driven path. Report per source→set pair: Cannot
verify — no tool can simulate a mark selection to trigger the set action.
Manually click a mark on [source sheet] and confirm set membership /
downstream sheets respond as expected.

Sets are invisible to the field tools. A set action's target set is named in
its configuration (Structural Check, rule S5); otherwise try calc references
(a calc's formula that references a set with IN/OUT logic). If detection fails
entirely, dont guess — report: Could not enumerate sets from available tools.
To test set actions, tell me which set to target, and skip the phase.

## Phase 4: Dynamic Zone Visibility Check

Dynamic zone visibility hides/shows a dashboard zone (a container or a floating
sheet/object) based on a boolean parameter or field. The binding lives in the
dashboard XML, which the Structural Check reads with `get-xml` (`kind: dashboard`):

**Bindings found (Structural Check zone rules):** report each bound zone
with its field or parameter, plus any Dead Wiring from a missing field.
The toggle itself still can't be triggered (no tool sets an existing
parameter's value), so each binding is a Manual check: flip the control in
Desktop and confirm the zone shows/hides. Optional: `activate-sheet` the
dashboard, take one `capture-window-screenshot` to note which bound zones
are showing at the current value, then switch back to the user's sheet. A
screenshot shows only what is on screen right now.

**Fallback (no binding found, or the dashboard XML read failed):** steps 1-2
below. Steps 3-4 always apply.

1. From `get-sheets` and any parameters noted in Phase 0, look for
   a boolean parameter or boolean-typed calc whose name suggests a
   show/hide role (e.g. Show Details, Toggle Panel). If none is found,
   report: No boolean parameter/calc found suggesting dynamic zone visibility
   — if a zone should be toggled, tell me which parameter or field controls
   it, and skip the rest of this phase.
2. If a candidate is found, this still cannot be triggered end-to-end for the
   same reason as Phase 1: no tool sets an existing parameter's value, and
   the dashboard XML showed no zone bound to that candidate (or could not be
   read). Report: Found candidate visibility control **[name]**, but
   no zone binding to it was found and the toggle can't be triggered from here.
   Manually check it in Desktop: click the zone once, then in the **Layout**
   pane (left side), use the **Item hierarchy** dropdown at the top to select
   the specific worksheet object (not a parent Tiled/Vertical/Horizontal
   container) — the **Control visibility using this field/parameter**
   checkbox appears near the **top** of the Layout pane once that exact item
   is selected, not the bottom. Set it to **[name]**, then flip the value and
   confirm the zone shows/hides. Confirmed by user 2026-08-07: the controls
   position (top vs. bottom of the pane) and its dependency on selecting the
   exact item via the hierarchy dropdown were both easy to miss on first try —
   lead with the hierarchy-dropdown step, not just check the Layout pane.
3. Do not guess which zone a candidate parameter controls, and do not claim a
   zone is wired for dynamic visibility unless the binding was seen in the
   dashboard XML or confirmed in Desktop — the toggle behavior itself is
   never verified from here.
4. Never call `author-parameter` to stage a test fixture for this phase (or
   any phase). This skill is read-only, and no tool can delete a parameter once it's created. If a fixture parameter is needed, ask the
   user to create it manually.

## Phase 5: Cross-Datasource Filter Check

Only if the dashboard spans multiple datasources. This phase always runs, as
field-name matching only: match shared dimension names across datasources and
compare them with each cross-datasource filter action's field setting from the
Structural Check. The triggering half (filter a shared value on a sheet from
datasource A, check whether sheets from datasource B respond) can't run (see
Platform Status), so active/inactive is a Manual check. If two fields look
like the same concept but have different names (e.g. Region vs. Sales Region),
flag that mismatch explicitly — it's a likely cause of dead cross-DS
filtering. You cannot fix it here, only report it, with the fix: the filter
action should use Selected Fields and map the source field to the target field
(e.g. Region → Sales Region), or the fields should be renamed to match.

**User-confirmed dead-wiring cause, 2026-08-07:** a cross-DS filter action can
fail even when the field names match exactly (e.g. both datasources have a
Category field with identical string values) — Tableau requires the fields
to be explicitly **linked** for cross-datasource filtering to propagate, not
just same-named. This is a data-blending relationship the user sets up in the
Data pane (right-click the field on the secondary datasource → look for a
broken vs. connected chain-link icon next to the field name when both
datasources are active in the same view), separate from and in addition to
matching names. When reporting a dead cross-DS filter with matching field
names, name **both** possible causes, not just the naming-mismatch one: (1)
names dont match, or (2) names match but the fields arent linked — ask the
user to check the chain-link icon in the Data pane before assuming a naming
fix is needed. When names don't match, also check the action's field setting
from the Structural Check: All Fields relies on matching names, while Selected
Fields with an explicit source-to-target mapping handles different names.

## Phase 6: Retest (On Request)

After the user reports fixing a dead wire, re-run only the failing items
phase on the affected sheets. Do not re-run the entire validation — scope the
retest to:
- The specific parameter, source sheet, or set that was flagged
- Only the target sheets that were non-responsive

Compare results to the prior report and update status:
- FIXED: Sheet [X] now responds to [interaction]
- STILL DEAD: Sheet [X] remains non-responsive to [interaction]

If a prior Interaction Validation Report exists in this sessions context,
automatically reference it when generating the retest report — highlight what
changed vs. what persists.

***

## Dead Wiring vs. Likely-Intentional

A non-response isnt automatically a bug. In the report, split non-responses
into:
- **Dead Wiring (Action Required):** target sheet contains the same dimension
  as the filter source — it plausibly *should* respond and didnt.
- **Not Connected (Likely Intentional):** target has no shared dimension —
  softer heading, probably deliberate exclusion.

Highlight actions are visual-only (no data change) — flag as visual-only, not
empirically verifiable rather than pass/fail. URL and go-to-sheet actions are
untestable in this environment — report them as cannot verify, manual check
required, dont attempt to simulate them.

***

## Common Causes (Symptom → Likely Root Cause)

When reporting Dead Wiring, append the most likely cause from this table to
help the user know where to look (but caveat that this skill detects symptoms,
not confirmed root cause):

| Symptom | Likely Root Cause |
|---|---|
| Target non-responsive to parameter change | Calc references the parameter but isnt placed on any shelf/encoding on the target sheet |
| Target non-responsive to filter action | Filter action excludes this target sheet, OR the targets datasource doesnt contain the filtered dimension |
| Only some targets respond to filter | Action is configured with Selected Sheets rather than All Sheets — non-responding targets are excluded |
| Set action has no downstream effect | Set is not referenced in any calc on the target sheet, OR the set calc exists but isnt on a shelf |
| Cross-DS filter inactive | Two possible causes: (1) dimension names dont match exactly across datasources (e.g. Region vs. Sales Region), OR (2) names match exactly but the fields arent explicitly **linked** for data blending (user-confirmed 2026-08-07) — check the chain-link icon next to the field in the Data pane when both datasources are active. |
| Filter action dead on a target whose field has a different name | The action uses All Fields, which relies on matching names. Fix: edit the action to use Selected Fields and map the source field to the target field (e.g. Region → Sales Region). |
| Parameter change affects data but not visible marks | Parameter drives a calc used only in a tooltip or detail — not visible on primary encodings |

**Caveat in every report:** Behavior causes are probable causes based on common patterns. Structural findings (missing source or target, unmapped field, missing zone binding) come from the action and zone configuration and are quoted with their evidence, but whether a click actually responds still needs a manual test.

***

## Scaling Guidance

**For dashboards with 20+ sheets:** Ask before running: This dashboard has
[N] sheets — want me to validate all targets, or focus on a specific
zone/section? If the user specifies a focus area, only include those sheets
as targets (still test all source sheets within that zone up to the cap).

**For dashboards with more than 8 actions (Structural Check):** group the
findings by source sheet. Render every Dead Wiring item, then at most 8 other
action lines in total, and close with a count line for the rest ("+N more
actions: wiring present and consistent, manual check").

***

## Output

Render the full report using the structure in `skill-expertise/report_format.md`.
Always include Summary, per-phase result tables, a Dead Wiring section, an
Untestable Items section, and 1-3 concrete Recommendations. Every finding ends
with one status label (Dead Wiring, Not Connected, or Manual check), and the
report closes with one parseable summary line per interaction (format in
`report_format.md`). List Untestable Items in this fixed order: parameters,
filter actions, set actions, dynamic zones, highlight actions, URL and
go-to-sheet actions, cross-datasource filters; within a type, alphabetical by
source sheet, then target. User-facing text never shows phase numbers, gate
names or tool names. Skip a phases
section entirely (dont render an empty table) if that phase found nothing to
test (e.g. no parameters exist).

***

## Error Handling

| Failure | Recovery |
|---|---|
| `get-summary-data` returns empty | Retry once without changing the sheet. Still empty: exclude the sheet from the baseline and note 'no data returned; check the data source connection'. Never add fields to shelves. |
| Parameter change fails | Report could not test [parameter] — verify it exists and has a valid domain and move on. |
| `author-parameter` errors caption collision when trying to change an existing parameters value | This is the expected outcome (see Platform Status), not a transient failure — do not retry. Report per Phase 1s guidance: no tool sets an existing parameters value; give manual test instructions instead. |
| Filter/set action test needs to simulate a mark selection | No tool does this (see Platform Status). A Filters-shelf filter isn't a valid proxy, and this read-only skill doesn't edit sheets to stage one. Do not stage an `add-field` edit and leave it unapplied as a substitute — report cannot verify, manual check required per Phases 2-3s guidance instead. |
| `get-xml` (`kind: dashboard` or no `kind`) fails or times out | Retry once. Still failing: mark the Structural Check "not checked", fall back to name-based zone detection and manual checks, and say so in the Summary. |
| A tool call hangs or returns a garbled result (a Desktop dialog may be open) | Ask the user to dismiss any open dialog in Tableau Desktop, then retry once. Don't keep issuing calls while a dialog may be blocking. |
| Dashboard has 8+ candidate source sheets | Cap at 6 (or user-specified cap), ask the user which to prioritize. |
| Set detection fails | Report the limitation, ask the user to name the set. |
| No diff shows anywhere across a whole phase | Check whether a global filter is already applied and masking changes before concluding everything is broken — report the ambiguity rather than a false all broken. |
| Target sheet data identical pre/post but plausibly should respond | Flag: Sheet [X] may respond on a field not currently visible. Ask the user to add [suspected field] to Detail themselves and say when to retest; never add it yourself (this skill never adds fields to shelves), and dont just mark it dead. |
| Baseline gate fails (< 2 rows) | Exclude from diff, note in report. Do not attempt to diff single-row or empty sheets. |

***

## Proactive Offer

After `viz-planner` or `worksheet-builder` finishes assembling a dashboard,
offer once: Want me to verify all interactions are wired correctly? Dont
auto-run — the user may still be tweaking the build. Dont re-offer for the
same dashboard in the same session if declined.

If the user asks why an action or zone is wired the way it is (rather than
whether it works), offer logic-explainer instead; if it isn't installed, point
them to Dashboard > Actions in Desktop.

***

## Out of Scope

Building/editing actions, parameters, or sets (→ the built-in Studio authoring skill, tableau-desktop-authoring, /
calc-writer), explaining why a dashboard is wired or built the way it is (→ logic-explainer), data quality issues (→ data-quality-review), performance tuning,
and interaction design/strategy (→ viz-planner). This skill only reads and
temporarily perturbs state — it never creates worksheets, calcs, or actions.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

# Rule Catalog Reference
Locked reference file for worksheet-cleanup's 8-rule cleanup catalog. Cited by HC#13 and V1. Every candidate maps to exactly one primary rule; multi-rule candidates tier by highest severity. Every rule below includes detection criteria, evidence pattern, edge cases, and worked examples.

## Rule Precedence

**Severity tiering.** Warning-tier rules take precedence over Info-tier when multi-rule tagging fires. Order among Warning-tier: rule ID ascending (WC-ORPHAN-01 before WC-HIDDEN-02). Order among Info-tier: rule ID ascending.

**Multi-rule tagging.** A candidate can trigger multiple rules simultaneously (common for orphaned + empty, or hidden + empty, combinations; orphaned and hidden never fire together because WC-ORPHAN-01 requires a visible sheet). Skill emits all triggered rule IDs in `rules_triggered[]`; severity tier set by highest match.

**Fallback discipline.** When a rule's detection depends on a platform tool that's unavailable or unreliable (a known platform gap), skill emits sentinel `"unable to determine"` for that rule per HC#5. Rule is not treated as either true or false; user sees the sentinel and decides.

***

## WC-ORPHAN-01: Orphaned Scratch Sheet

**Severity:** Warning
**Detection:** A worksheet from the `get-sheets` enumeration with `dashboard_placements: []` (zero placements) AND worksheet is not `hidden: true`.

**How `dashboard_placements` is derived (locked).** Never take it from a `get-sheets` field. Derive it from the workbook XML (the whole-workbook `get-xml` (`kind: none`) read, or the per-dashboard reads in the fallback):
1. For every dashboard, collect the `name` attribute of every zone; a worksheet whose name exactly matches (case-sensitive) a zone `name` is placed on that dashboard.
2. For every story, a worksheet is placed when the story references it directly, or references a dashboard that has the worksheet as a zone. List stories as `Story: {story name}` in `dashboard_placements`.
3. If dashboards could be read but stories could not, story placement is `"unable to determine"` and the candidate's recommended action is `investigate`, not `remove`.

**Evidence pattern:** `worksheet_name: "..."; dashboard_placements: []; hidden: false`.

**Edge cases:**
- Worksheet on a dashboard that was recently deleted → fires WC-ORPHAN-01 (correct behavior; the worksheet is now genuinely orphaned).
- Worksheet used in a story but on no dashboard → does NOT fire (story use is a placement).
- Workbook published with sheets shown as tabs (user-stated) → fires, but `recommended_action: investigate`; the sheet may be a visible tab.
- Worksheet used as a filter-action source but not visually placed → fires WC-ORPHAN-01 with action-config-warning tier if the action reference is unverifiable.
- Newly-created worksheet before user places it on a dashboard → fires WC-ORPHAN-01 (expected in early workbook state).
- Data app sheet, or a sheet whose content isn't readable, with no placement → fires, but `recommended_action: investigate`, never `remove`; it may be viewed as its own tab (`data_apps.md`).

**Worked example:**

Superstore has a worksheet `Sales by Region-Draft`. It is not on any dashboard, not hidden. Fires WC-ORPHAN-01. Severity Warning. Recommended action: `remove`.

***

## WC-HIDDEN-02: Hidden Worksheet with No Dashboard Use

**Severity:** Warning
**Detection:** Worksheet has `hidden: true` in XML AND no dashboard placement (step 1 of the WC-ORPHAN-01 derivation).

**Why this is never a direct removal candidate.** Tableau only lets you hide a sheet that is used in a dashboard or a story. A hidden worksheet with no dashboard placement is therefore either used in a story, or the placement evidence is incomplete. Resolve it with step 2 of the WC-ORPHAN-01 derivation:
- **Story reference found** → refused for removal under HC#6 with the route "remove it from the story first". `recommended_action: keep`, `removal_status: refused`.
- **No story reference found, or stories unreadable** → `recommended_action: investigate`, evidence notes that a hidden sheet should have a dashboard or story use and none was found. Never `remove` on this rule alone.

**Evidence pattern:** `worksheet_name: "..."; hidden: true; dashboard_placements: []; story_check: "referenced" | "not found" | "unable to determine"`.

**Edge cases:**
- Hidden worksheet that is also an action source or target → the action reference is a confirmed reference (HC#6) when actions were read; otherwise action-config-warning tier per HC#3, and still `investigate` at most.
- Worksheet hidden AND placed on a dashboard → does NOT fire WC-HIDDEN-02 (dashboard_placements non-empty).
- WC-ORPHAN-01 never fires together with WC-HIDDEN-02 (WC-ORPHAN-01 requires `hidden: false`).

**Worked example:**

Superstore has a worksheet `Old-Analysis-Q2` marked hidden, not on any dashboard. The story `Q2 Review` shows it on a story point. Fires WC-HIDDEN-02. Severity Warning. Recommended action: `keep`; removal refused with "remove it from the story `Q2 Review` first".

***

## WC-EMPTY-03: Empty Shelves

**Severity:** Warning
**Detection:** `get-xml` (`kind: worksheet`) returns worksheet with all mark-shelf placements empty: no fields on Rows, Columns, Text, Detail, Color, Size, Shape, Tooltip, Label, or Filter shelves. Parameter-only placements are excluded from the empty check.

**Evidence pattern:** `worksheet_name: "..."; shelves: {rows: [], columns: [], marks: {detail: [], color: [], ...}, filters: []}`.

**Edge cases:**
- Worksheet whose only placement is a parameter (for example on Text or Detail) with no measures/dimensions → does NOT fire WC-EMPTY-03 (parameter-only placement). Parameters cannot be placed on the Filters shelf, so a Filters-shelf entry is always a field.
- Worksheet with a hidden field on Detail → fires WC-EMPTY-03 (hidden fields don't count as active placements for this rule).
- `get-xml` (`kind: worksheet`) reliability gap on dashboard-bound sheets → skill emits `"unable to determine"` sentinel for WC-EMPTY-03 per HC#5. No false positive.
- Data app sheet (its content is an extension, not shelf fields) → does NOT fire. A shelf-less sheet that data app detection couldn't classify ("content not readable") → `"unable to determine"`, never `remove` (`data_apps.md`).

**Worked example:**

Superstore has a worksheet `Blank Test` created by dragging a chart type from the Show Me panel but then having every field removed. Fires WC-EMPTY-03. Severity Warning. Recommended action: `remove` (or `investigate` if the user recalls creating it for a specific purpose).

***

## WC-DUPE-04: Duplicate Near-Identical Worksheet

**Severity:** Info
**Detection:** Two or more worksheets with identical shelf configurations AND identical field references AND identical mark type. Skill treats all matching worksheets as duplicate candidates.

**Evidence pattern:** `duplicate_group: [worksheet_a, worksheet_b, ...]; identical_shelves: true; identical_fields: true; identical_mark_type: true`.

**Edge cases:**
- Two worksheets with same shelves but different filters → does NOT fire WC-DUPE-04 (filter difference means intent difference).
- Two worksheets with same shelves and fields but different names (`Sales by Region`, `Sales by Region v2`) → fires WC-DUPE-04. Naming variance is expected; content variance is what the rule checks.
- Exact-match only. Near-duplicates with minor formatting differences (e.g., different color palette applied) are NOT caught.
- Two data app sheets, or sheets whose content isn't readable → not compared. Two empty shelf signatures are not a match.

**Worked example:**

Superstore has `Region-Bar-A` and `Region-Bar-B`, both showing SUM(Sales) by Region on a bar chart with identical filters. Fires WC-DUPE-04 for both. Skill lists both as duplicate candidates. User picks which to keep. Severity Info.

***

## WC-DEAD-FIELD-05: Worksheet Bound to Deleted Fields

**Severity:** Warning
**Detection:** Worksheet has shelf placements referencing fields that `resolve-field` fails to locate on the active datasource. Sentinel `unresolved: <field_name>` populates.

**Evidence pattern:** `worksheet_name: "..."; broken_field_refs: ["<field_name>"]; resolve_status: unresolved`.

**Edge cases:**
- Calc referenced on a shelf was deleted → fires WC-DEAD-FIELD-05.
- Field renamed on datasource → fires WC-DEAD-FIELD-05 (Tableau's rename-detection isn't always propagated to shelf refs, so the shelf ref becomes broken).
- Field exists on a different datasource than the worksheet's active DS → fires WC-DEAD-FIELD-05 for the active DS scope. Skill notes `cross_datasource_reference: <source_ds>.<field>` if that's the case.
- `resolve-field` case-sensitivity concern: if the shelf ref uses a different case than the actual field name, WC-DEAD-FIELD-05 will fire incorrectly. Skill notes this in evidence and recommends manual verification before removal.

**Worked example:**

Superstore has a worksheet `Container Cost Analysis`. The referenced calc `[Container Cost]` was deleted from the Orders datasource. Fires WC-DEAD-FIELD-05. Severity Warning. Recommended action: `investigate` (worksheet may be salvageable if user recreates the calc; recommend `remove` only after user confirms the calc is genuinely gone).

***

## WC-DEFAULT-NAME-06: Default Name + No Shelf Content

**Severity:** Warning
**Detection:** Worksheet name matches default patterns AND WC-EMPTY-03 also fires. Both conditions required to reduce false positives on legitimate placeholder sheets.

**Default name patterns (locked, case-sensitive):**
- English: `Sheet 1`, `Sheet 2`, ..., `Sheet N` (numeric suffix)
- French: `Feuille 1`, `Feuille 2`, ..., `Feuille N`
- Spanish: `Hoja 1`, `Hoja 2`, ..., `Hoja N`
- German: `Blatt 1`, `Blatt 2`, ..., `Blatt N`

**Evidence pattern:** `worksheet_name: "Sheet 3"; matches_default_pattern: true; empty_shelves: true`.

**Edge cases:**
- Worksheet named `Sheet 1` with content on shelves → does NOT fire WC-DEFAULT-NAME-06 (WC-EMPTY-03 condition unmet). User may have kept the default name intentionally.
- Worksheet named `Sheet-Alpha` (custom, not matching pattern) with empty shelves → fires WC-EMPTY-03 only, not WC-DEFAULT-NAME-06.
- Locales beyond the four supported → skill emits `"unable to determine"` sentinel for the name check. Rule still fires on WC-EMPTY-03 alone if applicable.
- Data app sheet named `Sheet 4` → does NOT fire (WC-EMPTY-03 never fires on a data app sheet). A "content not readable" sheet → `"unable to determine"`.

**Worked example:**

Superstore has `Sheet 5` created by a Show Me click and then abandoned. Empty shelves. Fires WC-DEFAULT-NAME-06 AND WC-EMPTY-03. Severity Warning. Recommended action: `remove`.

***

## WC-FORMULA-ONLY-07: Formula-Only Worksheet (Unused Calc Placeholders)

**Severity:** Info
**Detection:** Every field on the worksheet is a calculated field, AND the worksheet is not on any dashboard or story (WC-ORPHAN-01 derivation), AND all calcs are also unused elsewhere in the workbook. All three conditions must be true. Weak signal by design.

**Evidence pattern:** `worksheet_name: "..."; fields_on_shelves: ["<calc_a>", "<calc_b>"]; all_calculated_fields: true; dashboard_placements: []; calcs_used_elsewhere: false`.

**Edge cases:**
- Worksheet with two calcs where one is used on another worksheet → does NOT fire WC-FORMULA-ONLY-07 (third condition unmet).
- Worksheet with one row-level calc and one native field → does NOT fire WC-FORMULA-ONLY-07 (second condition unmet: not all calculated).
- Calc-usage source, in order: (1) a calc-documenter handoff in the session whose hash matches the current workbook (HC#15); (2) otherwise the whole-workbook XML: a calc counts as used elsewhere when its internal name (the bracketed `name` of its `<column>`, for example `[Calculation_1234567890]`) appears in any other worksheet's XML or in another calc's formula. Only if neither source is available does the skill emit `"unable to determine"` per HC#5.
- Data app sheet → does NOT fire (no shelf fields; an empty field list never counts as all calculated). A calc in a data source a data app reads is "usage not confirmed", so the third condition is `"unable to determine"` on every sheet that uses it (`data_apps.md`).

**Worked example:**

Superstore has a worksheet `Calc Sandbox` using only `[Profit Ratio Custom]` and `[Sales x1.5]`, not on any dashboard, and both calcs are unreferenced anywhere else. Fires WC-FORMULA-ONLY-07. Severity Info. Recommended action: `remove` (or `keep` if user wants the calcs preserved via the sandbox; user's call).

***

## WC-DZV-ONLY-08: Dynamic Zone Visibility Target Only

**Severity:** Info
**Detection:** Every dashboard placement of the worksheet is a zone whose visibility is controlled by a field or parameter (Dynamic Zone Visibility, DZV), so the sheet can be invisible in the default view. A DZV target is always a placed zone (DZV works by toggling a zone that is on the dashboard), so there is no "DZV target with no placement" case.

**What the rule does.** It is a keep signal, not a removal candidate. A DZV zone is a confirmed placement, so HC#6 refuses removal with the route "remove the zone from the dashboard first". The rule exists so the report explains why a sheet that looks unused on screen is kept. `recommended_action: keep`, `removal_status: refused`.

**Evidence pattern:** `worksheet_name: "..."; dashboard_placements: ["..."]; dzv_controlled: true; visibility_control: "<field or parameter name>" | "unable to determine"`.

**Edge cases:**
- Visibility control unreadable (a known platform gap) → the DZV label is `"unable to determine"` per HC#5, but the zone placement is still confirmed, so removal is still refused.
- DZV zone shows the worksheet as one option among several (sheet swap) → fires WC-DZV-ONLY-08; the note says removing the sheet would break the swap.
- Worksheet has a DZV zone on one dashboard AND an always-visible zone elsewhere → does NOT fire WC-DZV-ONLY-08 (not every placement is DZV-controlled); HC#6 still refuses removal.

**Worked example:**

Superstore has a worksheet `Regional Detail-DZV`. Its zone on the `Executive Overview` dashboard is shown only when the `Show Detail` parameter is `true`; it has no other placement. Fires WC-DZV-ONLY-08. Severity Info. Recommended action: `keep`; removal refused (remove the zone from the dashboard first if the user is intentionally simplifying).

***

## Failure Modes This Reference Prevents

- **False-positive on parameter-only worksheets** (WC-EMPTY-03 excludes parameter-only placements).
- **False-positive on legitimate default-named placeholder** (WC-DEFAULT-NAME-06 requires both name-pattern AND empty-shelves).
- **False-positive on formula-only sandbox that's actually in use** (WC-FORMULA-ONLY-07 requires three conditions, most notably calcs-unused-elsewhere).
- **Removing a DZV-controlled sheet** (a DZV zone is a confirmed placement; WC-DZV-ONLY-08 is a keep signal and HC#6 refuses removal).
- **Removing a hidden sheet that a story uses** (WC-HIDDEN-02 resolves story use before any recommendation; never `remove` on that rule alone).
- **Treating story-only sheets as orphans** (story references count as placements in the WC-ORPHAN-01 derivation).
- **Silent WC-DEAD-FIELD-05 fire on case-mismatch** (case-sensitivity concern flagged in evidence, recommends manual verification).
- **Silent WC-DUPE-04 fire on cosmetic-only duplicates** (requires exact-match on shelves + fields + mark type).
- **Removing a data app sheet as empty** (data app sheets have no shelf fields; WC-EMPTY-03, WC-DUPE-04, WC-DEFAULT-NAME-06 and WC-FORMULA-ONLY-07 don't apply to them, per `data_apps.md`).

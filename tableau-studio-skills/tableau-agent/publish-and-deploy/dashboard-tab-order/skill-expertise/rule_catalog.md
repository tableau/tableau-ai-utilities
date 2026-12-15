# Rule Catalog Reference
Locked reference file for dashboard-tab-order's 8-rule tab-order catalog. Cited by HC#3 and V1. Every finding maps to exactly one primary rule; multi-rule findings tier by highest severity. Every rule below includes detection criteria, evidence pattern, threshold defense (where applicable), edge cases, and worked examples.

## Rule Precedence

**Severity tiering.** Warning-tier rules take precedence over Info-tier when multi-rule tagging fires. Order among Warning-tier: rule ID ascending by number (DT-ENTRY-01 before DT-DRILL-02). Order among Info-tier: rule ID ascending by number.

**Multi-rule tagging.** A workbook can trigger multiple rules simultaneously. Skill emits all triggered rule IDs in `rules_triggered[]`; severity tier set by highest match.

**Fallback discipline.** When a rule's detection depends on data that's unavailable (device-layout XML unreadable, flow-metadata declined), skill emits an appropriate sentinel per HC#5 or HC#6.

***

## DT-ENTRY-01: Entry-Point Clarity

**Severity:** Warning
**Signal source:** user-declared flow_metadata + workbook XML
**Detection:** User declares the entry-point tab at Phase 0. Rule fires when the declared entry-point tab is not the leftmost tab in the strip. Applies only when workbook has 2 or more dashboards.

**Evidence pattern:** `declared_entry_point: "Executive Overview"; leftmost_tab: "Detail Report"; entry_point_position: 3; leftmost_position: 1`.

**Edge cases:**
- User declines to declare entry-point at Phase 0. Rule marked `n/a: flow_metadata_declined`; skill proceeds with the 4 rules that don't require flow metadata (SKILL.md HC#6).
- Workbook has fewer than 2 dashboards. Rule not applicable; skill exits cleanly per HC#7.
- Declared entry-point tab does not exist in the workbook (typo). Skill re-prompts user once (SKILL.md Phase 0b) rather than firing the rule.

**Worked example:**
Workbook has 5 dashboards, tab order: Detail Report, Regional Sales, Executive Overview, Alerts, Archive. User declares Executive Overview as entry-point. Fires DT-ENTRY-01. Severity Warning. Desktop fix: "Drag 'Executive Overview' from position 3 to position 1 in the tab strip."

***

## DT-DRILL-02: Drill-Down Grouping

**Severity:** Warning
**Signal source:** user-declared flow_metadata
**Detection:** User declares parent-child drill-down relationships at Phase 0. Rule fires when a declared child tab is not adjacent to its parent tab in the strip. The expected order is the parent followed immediately by its children in the order the user declared them.

**Evidence pattern:** `drill_group: {parent: "Executive Overview", children: ["Regional Detail", "Product Detail"]}; parent_position: 1; child_positions: [4, 5]; adjacent_expected_positions: [2, 3]`.

**Edge cases:**
- User declares child tabs but no parent tab. Skill re-prompts for the parent designation.
- Multiple parents claim the same child. Skill flags the conflict and asks the user to resolve.
- Parent-child relationships not declared. Rule marked `n/a: flow_metadata_declined`.

**Worked example:**
Workbook has 5 dashboards: Executive Overview, Alerts, Archive, Regional Detail, Product Detail. User declares Executive Overview as parent with children [Regional Detail, Product Detail]. Fires DT-DRILL-02. Severity Warning. Desktop fix: "Drag 'Regional Detail' from position 4 to position 2 (adjacent to Executive Overview) and 'Product Detail' from position 5 to position 3."

***

## DT-EXCEPTION-03: Exception-Flow Placement

**Severity:** Info
**Signal source:** user-declared flow_metadata
**Detection:** User declares exception-flow tabs at Phase 0 (e.g., alert dashboards, error-state dashboards). Rule fires when a declared exception-flow tab is positioned before the primary navigation flow completes.

**Evidence pattern:** `exception_flows: ["Alerts"]; alerts_position: 2; primary_flow_positions: [1, 3, 4]; alerts_positioned_before_primary_flow_completes: true`.

**Edge cases:**
- Exception flow tabs not declared. Rule marked `n/a: flow_metadata_declined`.
- Exception flow is intentionally at position 1 (e.g., critical-alert dashboards). User can override by not declaring it as exception-flow; skill respects user intent.
- Multiple exception-flow tabs interspersed with primary flow. Skill flags each separately.

**Worked example:**
Workbook has 4 dashboards: Executive Overview, Alerts, Regional Detail, Product Detail. User declares Alerts as exception-flow. Fires DT-EXCEPTION-03. Severity Info. Desktop fix: "Consider moving 'Alerts' from position 2 to position 4 (after the primary Executive Overview → Regional Detail → Product Detail flow)."

***

## DT-ORPHAN-04: Orphan Tabs

**Severity:** Warning (Info when only an entry point is declared)
**Signal source:** user-declared flow_metadata + workbook XML
**Detection:** Dashboard tab exists in the strip but is not referenced in any Phase 0 flow declaration (entry-point, drill-down parent or child, exception-flow).

**Evidence pattern:** `orphan_tabs: ["Archive"]; flow_metadata_references: ["Executive Overview", "Regional Detail", "Product Detail", "Alerts"]; not_in_flow: ["Archive"]`.

**Edge cases:**
- Flow-metadata declined entirely. Rule marked `n/a: flow_metadata_declined` because there's no flow to compare against.
- Orphan tab is intentional (e.g., admin-only dashboard the user wants to keep but not include in the flow). User can declare it as exception-flow to remove the flag.
- Workbook has only entry-point declared, no drill-down or exception-flow. Every other tab is unreferenced by design, so the rule fires once at Info with the full list (not one Warning per tab), and the fix suggests declaring drill-down groups.

**Worked example:**
Workbook has 5 dashboards. User declares Executive Overview as entry-point, Regional Detail + Product Detail as drill-down children, Alerts as exception-flow. Archive is not mentioned. Fires DT-ORPHAN-04 for Archive. Severity Warning. Desktop fix: "Add 'Archive' to a flow declaration (drill-down child of a parent tab, or exception-flow), or intentionally position it at the end of the tab strip if it's admin-only."

***

## DT-NAMING-05: Name-Consistency

**Severity:** Info
**Signal source:** workbook XML
**Detection:** Tab names mix casing conventions or separators.

**Casing patterns detected:**
- Title Case: "Executive Overview", "Regional Detail"
- Sentence case: "Executive overview", "Regional detail"
- lowercase: "executive overview", "regional detail"
- UPPERCASE: "EXECUTIVE OVERVIEW"
- snake_case: "executive_overview"
- kebab-case: "executive-overview"

**Detection triggers** when the tab strip contains 2 or more casing patterns, or 2 or more separator styles (spaces vs. hyphens vs. underscores). Fixes rename toward the target convention the user chose in Phase 0, or else toward the pattern most tabs already use (tie: Title Case).

**Evidence pattern:** `casing_patterns_detected: ["Title Case", "lowercase"]; tabs_with_pattern_a: ["Executive Overview", "Regional Detail"]; tabs_with_pattern_b: ["archive", "alerts"]`.

**Edge cases:**
- Workbook has only 1 tab. Rule not applicable per HC#7.
- All tabs use the same casing pattern. Rule clears; not fired.
- Tabs use non-Latin scripts (Japanese, Cyrillic). Skill flags as `"unable to determine"` for casing pattern; user reviews manually.

**Worked example:**
Workbook has 4 dashboards: Executive Overview, Regional Detail, archive, alerts. Fires DT-NAMING-05. Severity Info. Desktop fix: "Rename 'archive' to 'Archive' and 'alerts' to 'Alerts' for Title Case consistency, or rename the others to lowercase."

***

## DT-TABCOUNT-06: Tab-Count Sanity

**Severity:** Warning
**Signal source:** workbook XML
**Detection:** Workbook has more than 10 dashboard tabs.

**Threshold defense:** The default 10-tab threshold is a heuristic, not a measured cutoff. Miller's 7±2 (short-term memory capacity for information chunks) is stretched to about 10 for navigation elements the reader only needs to recognize, not remember. Past that, a strip is harder to scan for stakeholders unfamiliar with the workbook, so anything beyond is flagged as a candidate for reorganization (grouping via drill-down parents, hiding admin-only tabs, or splitting into multiple workbooks). The user can set a different threshold in Phase 0; the report records the value used.

**Evidence pattern:** `dashboard_count: 14; threshold: 10; excess: 4`.

**Edge cases:**
- Workbook has exactly 10 tabs. Does NOT fire; considered clean at the boundary.
- Workbook has 11-13 tabs. Fires with a "consider grouping via drill-down parents" recommendation.
- Workbook has 14+ tabs. Fires with a stronger "consider splitting into multiple workbooks or hiding admin-only tabs" recommendation.
- Hidden tabs count toward the total? For DT-TABCOUNT-06, visible tabs only. Hidden tabs are surfaced separately in DT-HIDDEN-07.

**Worked example:**
Workbook has 14 visible dashboards. Fires DT-TABCOUNT-06. Severity Warning. Desktop fix: "Consider grouping related tabs into drill-down flows (e.g., a parent 'Regional' tab with 4 regional-detail children accessed via jump actions), hiding admin-only tabs, or splitting into multiple workbooks. Current tab count exceeds the 10-tab threshold."

***

## DT-HIDDEN-07: Hidden-Tab Presence

**Severity:** Info
**Signal source:** workbook XML
**Detection:** Workbook contains dashboards with `hidden: true` in workbook XML.

**Evidence pattern:** `hidden_dashboards: ["Draft Metrics", "Deprecated Q2 View"]; hidden_count: 2`.

**Edge cases:**
- Zero hidden dashboards. Rule clears; not fired.
- Hidden dashboard is referenced by a jump action or filter action from a visible tab. Skill still flags it (Info-tier) but adds a note that removing it would break the referencing action; routes to `interaction-validator` for cross-check.
- Hidden dashboard is user-intentional (e.g., admin-only draft state). User can dismiss the finding; Info-tier reflects this ambiguity.

**Worked example:**
Workbook has 3 visible dashboards and 2 hidden dashboards (Draft Metrics, Deprecated Q2 View). Fires DT-HIDDEN-07. Severity Info. Desktop fix: "Review hidden dashboards. If Draft Metrics is production-ready, unhide it. If Deprecated Q2 View is stale, consider removing via worksheet-cleanup skill. Otherwise dismiss this finding."

***

## DT-DEVICE-08: Device-Layout Consistency

**Severity:** Info
**Signal source:** workbook XML (device-layout section of each dashboard)
**Background:** Device layouts (Phone, Tablet) arrange zones inside one dashboard. They have no tab order of their own; the tab strip order is the same on every device. The earlier "device-layout tab order differs from desktop" definition rested on a property that does not exist and is retired.
**Detection:** Among the visible dashboards, at least one has an authored Phone layout and at least one has none (same test separately for Tablet). Phone viewers moving through the tabs then get a tailored layout on some tabs and the default on others. **Excludes auto-generated device layouts** (`<devicelayout auto-generated='true'>`) — Tableau creates these by default on every dashboard, so they don't reflect a deliberate authoring choice and count as "none". Only device layouts a human has actually edited (no `auto-generated='true'` flag, or the flag is absent) count as authored.

**Evidence pattern:** `authored_phone: ["Overview", "Alerts"]; no_authored_phone: ["Regional Detail"]; mixed: true`.

**Edge cases:**
- No dashboard has an authored device layout (all default or auto-generated). Rule clears; not fired. This is the common case and must not be flagged.
- Every visible dashboard has an authored Phone layout. Rule clears for Phone.
- Device-layout XML unreadable (`get-xml` (`kind: dashboard`) failure) on some dashboards. Evaluate the rest; emit `"unable to determine"` per HC#5 for the unread ones, and do not fire on them.
- The mix is intentional (e.g., only the entry point is built for phones). User can dismiss; Info-tier reflects that.

**Worked example:**
Overview and Alerts have authored Phone layouts; Regional Detail has only the auto-generated one. Fires DT-DEVICE-08. Severity Info. Desktop fix: "Open Regional Detail, click Device Preview in the Dashboard pane, choose Phone, and add a Phone layout, or dismiss if only some tabs are meant for phones." `reorder_action: null` (not positional).

***

## Failure Modes This Reference Prevents

- **Fabricating entry-points via name-pattern matching** — HC#6 requires user declaration. Reference file's DT-ENTRY-01 detection criteria explicitly cite user-declared flow_metadata as the signal source.
- **Silent DT-DRILL-02 assumptions** — HC#5 sentinel discipline blocks fabricating parent-child relationships when flow-metadata is declined.
- **DT-TABCOUNT-06 threshold ambiguity** — the default 10-tab threshold is a stated heuristic (Miller's 7±2); a user who prefers another limit sets it in Phase 0 and the report records it.
- **DT-HIDDEN-07 false positive on referenced hidden tabs** — Cross-check routing to `interaction-validator` for hidden tabs referenced by jump/filter actions.
- **DT-DEVICE-08 fabrication on unreadable device-layout XML** — Sentinel discipline per HC#5 prevents assuming a dashboard has (or lacks) an authored device layout when the XML can't be verified.
- **Rule ambiguity on multi-signal cases** — precedence tie-breaks are locked (severity tier → rule ID ascending).
- **Casing pattern misdetection on non-Latin scripts** — DT-NAMING-05 emits `"unable to determine"` for non-Latin tab names rather than fabricating a casing verdict.

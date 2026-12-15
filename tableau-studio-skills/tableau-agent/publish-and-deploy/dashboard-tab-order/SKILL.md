---
name: dashboard-tab-order
description: "Use when the user says 'Audit my dashboard tab order', 'check tab flow', 'is my navigation logical?' Checks the order of dashboard tabs against 8 navigation rules (entry point, drill-down grouping, orphan tabs, and more) and gives drag-to-fix steps. Read-only. Not for navigation buttons or actions (interaction-validator) or tab renames."
---

# Dashboard Tab Order

## When to use (full trigger detail)

Audit a Tableau workbooks dashboard tab order (left-to-right navigation) for logical flow against a locked 8-rule catalog (entry-point clarity, drill-down grouping, exception-flow placement, orphan tabs, name-consistency, tab-count sanity, hidden-tab presence, device-layout consistency). Read-only. Every finding is a manual Desktop-fix instruction (drag the tab in the strip) plus a structured reorder signal. Entry-point is user-declared at Phase 0. Trigger with audit dashboard tab order, check tab flow, is my navigation logical, dashboard-tab-order, tab strip audit. Do NOT trigger on. renaming tabs, applying reorders directly, dashboard-internal navigation like buttons or jump actions (defer to interaction-validator), tab-count reduction via worksheet removal (defer to worksheet-cleanup), or scoring the overall dashboard design (defer to viz-critique-pro-studio).

## Purpose

Audit a Tableau workbooks dashboard tab order (left-to-right navigation in the tab strip) for logical flow against a locked 8-rule catalog. Read-only. Every finding is a manual Desktop-fix instruction (drag the tab to a specific position in the strip); the skill also emits a structured `reorder_action` signal for each positional fix.

## Trigger Conditions

- "audit dashboard tab order"
- "check tab flow"
- "is my navigation logical"
- "dashboard-tab-order"
- "tab strip audit"
- "check my tab order"
- "audit tab navigation"

## Do NOT Trigger On

- Renaming tabs (rename manually in Desktop).
- Applying tab reorders directly (mutation). This skill gives drag-to-fix steps and does not mutate.
- Dashboard-internal navigation (buttons, jump actions, sheet swaps within a dashboard) → defer to `interaction-validator`.
- Tab-count reduction via worksheet or dashboard removal → defer to `worksheet-cleanup`.
- Scoring overall dashboard design → defer to `viz-critique-pro-studio`.
- Print-layout audit → defer to `dashboard-print-check`.
- Caption or title audit within tabs → defer to `dashboard-caption-audit`.

## Scope Boundaries

- **IN.** One workbook per run. Read-only. 8-rule tab-order catalog. User declares entry-point at Phase 0. Manual Desktop-fix instructions per finding plus handoff schema `tab_order_report/1`. Wide-workbook scale handling per HC#15.
- **OUT.** Any tab or workbook mutation. Renaming tabs. Applying reorders. Dashboard-internal navigation (buttons, jump actions). Tab-count reduction via removal. Multi-workbook batch runs.
- **What counts.** Positions count dashboards only, numbered left to right among visible dashboards. Worksheets and stories mixed into the strip are listed separately in the report and never fire a rule; Desktop-fix steps name the neighboring dashboard ("drag X to just left of Y") so they work even when worksheets sit between dashboards.
- **Edge cases.** Dashboards hidden because a story uses them are reported under DT-HIDDEN-07 with the story name and left out of position math. If the user says the workbook is published with "Show Sheets as Tabs" turned off, viewers never see the strip: say so in the report header and treat positional findings as author-facing only.

## The 8-Rule Tab-Order Catalog (Locked)

Every finding cites a rule ID. Multi-rule findings are tagged with all applicable IDs; severity tier set by highest match. Full detection criteria and worked examples in `skill-expertise/rule_catalog.md`.

| # | Rule | ID | Severity | Detection |
|---|---|---|---|---|
| 1 | Entry-point clarity | DT-ENTRY-01 | Warning | User-declared entry-point tab (Phase 0) is not the leftmost tab in the strip. Fires when workbook has 2+ dashboards. |
| 2 | Drill-down grouping | DT-DRILL-02 | Warning | Tabs the user identifies as drill-down destinations are not adjacent to their parent tabs. Fires when Phase 0 flow-metadata captures parent-child relationships. |
| 3 | Exception-flow placement | DT-EXCEPTION-03 | Info | Tabs the user identifies as exception or alert flows are not positioned after the primary navigation flow. Fires when Phase 0 flow-metadata captures exception designations. |
| 4 | Orphan tabs | DT-ORPHAN-04 | Warning (Info when only an entry point is declared) | Dashboard tab exists in the strip but is not referenced in any Phase 0 flow declaration (entry-point, drill-down, exception). When the user declared only an entry point, every other tab is unreferenced by design, so the rule fires once at Info listing them all. |
| 5 | Name-consistency | DT-NAMING-05 | Info | Tab names mix casing conventions (e.g., some Title Case, some lowercase) or mix separators (e.g., some spaces, some hyphens). |
| 6 | Tab-count sanity | DT-TABCOUNT-06 | Warning | Workbook has more visible dashboard tabs than the threshold (default 10; the user can change it in Phase 0). A heuristic based on Miller's 7±2: long tab strips are harder to scan for stakeholders unfamiliar with the workbook. |
| 7 | Hidden-tab presence | DT-HIDDEN-07 | Info | Workbook contains hidden dashboards. Flagged for governance review; hidden dashboards can indicate draft state, deprecated content, or intentional consumer-hiding for internal use. Info-tier because hidden-tab presence is legitimate in some workflows. |
| 8 | Device-layout consistency | DT-DEVICE-08 | Info | Some dashboards in the flow have an authored Phone (or Tablet) layout and their sibling dashboards have none, so phone viewers moving through the tabs get a tailored layout on some tabs and the default on others. Device layouts arrange zones inside one dashboard and have no tab order of their own; the tab strip order is the same on every device. Excludes auto-generated device layouts (`auto-generated=true`), which Tableau creates by default on every dashboard and dont reflect a deliberate authoring choice. |

**Multi-rule tagging.** A workbook can fire multiple rules simultaneously (common: DT-ENTRY-01 + DT-ORPHAN-04 both fire when the leftmost tab isnt the users declared entry-point and additional tabs arent in the flow-metadata). Skill emits all triggered rule IDs in `rules_triggered[]`; severity tier set by highest match. Deterministic sort key per HC#10: severity tier → rule ID ascending by number.

**Fallback discipline (HC#5).** When rule detection depends on data thats unavailable or unreliable (e.g., device-layout XML unreadable for DT-DEVICE-08), skill emits `"unable to determine"` sentinel per HC#5. Rule is not treated as either true or false; user sees the sentinel and decides.

## Workflow Phases

- **Phase 0 Scope + Flow Declaration.** Confirm workbook is open via `get-sheets`. If the call fails, returns no workbook, or the session is disconnected, stop and tell the user to confirm Tableau Studio is open with a workbook loaded — do not proceed to Phase 1 on an empty or failed inventory read. Enumerate dashboards. If workbook has fewer than 2 dashboards, exit cleanly with "tab order not applicable" per HC#7. Otherwise: **ask the user to declare the entry-point tab** and, optionally, drill-down groupings and exception flows. In the same question, offer two optional overrides: the tab-count threshold (default 10) and the target naming convention (default: the pattern most tabs already use). Capture in `flow_metadata`. If user declines to declare (or answers "any of them are fine"), apply the declined-metadata rule in HC#6 and emit `flow_metadata_declined: true` in the handoff.
- **Phase 0b Name check.** Check every declared tab name against the dashboard inventory (exact match, then case-insensitive). If any name doesn't match, re-prompt once listing the real dashboard names. If it still doesn't match, drop that name from `flow_metadata`, say so, and continue; never guess the closest match.
- **Phase 1 Tab-Strip Inventory.** Read tab order and hidden-tab flags via `get-xml` (`kind: none`, the whole workbook, read once). Read device-layout XML for phone/tablet variants via `get-xml` (`kind: dashboard`), one call per dashboard, issued in parallel batches of up to 10. Discard any `<devicelayout auto-generated=true>` before DT-DEVICE-08 evaluation — Tableau creates these by default on every dashboard, so they are not evidence of a deliberate authoring choice. `get-xml` (`kind: dashboard`) has failed with 500/`operation-failed` on populated, dashboard-bound sheets in earlier versions (not reproduced in the 2026.3.1 re-test); if it fails or returns partial device-layout data on a non-auto-generated layout, do not retry more than once — emit the DT-DEVICE-08 `"unable to determine"` sentinel per HC#5 rather than treating a failed read as "no device layout declared."
- **Phase 2 Rule Evaluation (numbered checklist).**
  1. For each of the 8 rules in the catalog, apply the detection criteria from `skill-expertise/rule_catalog.md`.
  2. If the user declined flow metadata, mark the HC#6 rules `n/a: flow_metadata_declined`.
  3. If detection depends on data thats unavailable (device-layout XML unreadable), emit `"unable to determine"` sentinel for that rule per HC#5.
  4. If detection succeeds and the rule fires, populate `rules_triggered[]` with the rule ID and evidence citation.
  5. If detection succeeds and the rule clears, mark `rules_cleared[]` with the rule ID.
- **Phase 3 Severity Tiering + Recommendations.** For multi-rule findings, tier by highest severity. For each finding, produce a manual Desktop-fix instruction ("drag {tab_name} from position {N} to position {M} in the tab strip, just left of {neighbor}") and, for positional rules (HC#16), a structured `reorder_action` signal. Children of a drill group go immediately after their parent in the order the user declared them; exception flows go after the last primary-flow tab in declared order.
- **Phase 4 Validate.** Run the 6-check V-gate: rule coverage, sentinel discipline, ordering determinism, handoff completeness, reorder simulation, evidence positions.
- **Phase 5 Deliver.** Two-tier: compact Tier A chat summary with counts and top 3 Warning-tier findings; opt-in Tier B file save with full findings per HC#12.

## Hard Constraints

**HC#1 Read-only always.** Never mutates the workbook. Never reorders the tab strip. Every finding is a manual Desktop-fix instruction plus a handoff signal.

**HC#2 One workbook per run.** Multi-workbook runs refused; run once per workbook.

**HC#3 8-rule catalog locked.** No rule omitted, no fabricated rule added. Detection follows the criteria in `skill-expertise/rule_catalog.md`.

**HC#4 Every finding is a manual Desktop-fix instruction plus handoff signal.** User applies fixes manually via drag-and-drop in the tab strip.

**HC#5 Sentinel discipline.** Missing data uses `"unable to determine"`. Never fabricate assumptions about tab flow, entry-point, or drill-down relationships without user-declared metadata.

**HC#6 User declares entry-point at Phase 0.** Skill does not auto-detect entry-point via name-pattern matching or leftmost-tab assumption. Phase 0 asks the user. **Declined-metadata rule (the one place it is defined):** if declined, the 4 flow rules DT-ENTRY-01, DT-DRILL-02, DT-EXCEPTION-03 and DT-ORPHAN-04 evaluate as `n/a: flow_metadata_declined` (an orphan tab only means something relative to a declared flow); the other 4 rules (DT-NAMING-05, DT-TABCOUNT-06, DT-HIDDEN-07, DT-DEVICE-08) still evaluate cleanly.

**HC#7 Single-dashboard workbook sentinel.** If workbook has fewer than 2 dashboards, exit cleanly with "tab order not applicable" message. Zero-dashboard workbooks also exit cleanly.

**HC#8 Refuse to fabricate.** No inferred flow relationships. No guessed entry-points. No invented drill-down patterns.

**HC#9 Diff-mode transparency** (portfolio-wide HC#13). The workbook fingerprint is the visible dashboard list in tab order plus the hidden-dashboard list, from the Phase 1 read. `diff_mode` is `reused_verbatim` when this session already holds a `tab_order_report/1` with the same fingerprint, the same `flow_metadata` and the same Phase 0 overrides: reuse its findings and say "Reused from the earlier check in this session; say 'rescan' for a fresh check." It is `targeted_rescan` when the fingerprint matches but `flow_metadata` or the overrides changed: re-evaluate only the affected rules. Otherwise it is `fresh_scan`. The value goes in the handoff and Tier B; Tier A says it in plain words.

**HC#10 Ordering determinism** (portfolio-wide HC#14). Same input produces byte-identical top-3 and full rule list across runs. Same flow_metadata input produces same rules_triggered ordering.

**HC#11 Handoff-or-declined labeled.** Every rule emits `flow_metadata_source: "user_declared" | "declined" | "n/a"` so downstream consumers know whether flow-metadata was provided.

**HC#12 Never silent file write.** Tier B full report save requires user path confirmation.

**HC#13 Handoff staleness detection** (portfolio-wide HC#15). If skill consumes upstream handoffs (from workbook-auditor for delta tracking, or an earlier `tab_order_report/1`), compare their workbook fingerprint (HC#9) with the current one; a mismatch forces local re-derivation.

**HC#14 Reference-file grounding.** All 8 rules cite their detection criteria and worked examples in `skill-expertise/rule_catalog.md`. Skill cites the reference file when a user challenges a finding; never argues from taste.

**HC#15 Wide-workbook scale handling.** For workbooks with 10 or more dashboards or 5 or more device-layout variants, skill emits a wide-workbook-notice in Tier A ("this workbook has N dashboards and M device-layout variants; Tier A will truncate to top 5 per severity tier") and adjusts rendering: Tier A shows top 5 Warning-tier findings + top 5 Info-tier findings + a totals line. Full findings list still lands in the Tier B file save. **Very-wide tier (30 or more dashboards):** Tier A keeps the same truncation, and Tier B is written in chunks of 10 dashboards by strip position, each with its own findings list; in chat, offer "say 'next 10' to see the next chunk."

**HC#16 Structured reorder signal (the one place the positional list is defined).** Positional rules are DT-ENTRY-01, DT-DRILL-02 and DT-EXCEPTION-03: each finding emits a `reorder_action` in the handoff schema with source position, target position, and the tab name to reorder. Non-positional rules are DT-ORPHAN-04, DT-NAMING-05, DT-TABCOUNT-06, DT-HIDDEN-07 and DT-DEVICE-08 (rename, hide/unhide, group, split or add-layout fixes): they emit `reorder_action: null` and rely on `desktop_fix` alone; this is expected, not a gap.

## Validation Gate (6-Check)

- **V1 Rule Coverage.** All 8 rules evaluated. Every rule has a `rules_triggered`, `rules_cleared`, or sentinel entry.
- **V2 Sentinel Discipline.** Any rule with missing metadata or unreadable data emits appropriate sentinel per HC#5 and HC#6.
- **V3 Ordering Determinism.** Rules_triggered sort key deterministic per HC#10.
- **V4 Handoff Completeness.** `tab_order_report/1` schema fully populated. Every finding includes `desktop_fix` (manual instruction); `reorder_action` is populated or `null` per the HC#16 lists.
- **V5 Reorder Simulation.** Build the fixed order: put each moved tab at its `target_position` (a position in the final order) and fill the remaining positions with the unmoved tabs in their current relative order. Re-evaluate DT-ENTRY-01, DT-DRILL-02 and DT-EXCEPTION-03 on that order. None may fire. Fail: recompute the target positions.
- **V6 Evidence Positions.** Every position cited in `evidence`, `desktop_fix` and `reorder_action.source_position` matches the tab's index in `current_tab_order`. Fail: rebuild the finding from the inventory.

## Two-Tier Delivery

**Tier A (chat).** Compact summary: workbook name, dashboard count, entry-point declaration status, findings by severity tier, top 3 Warning-tier findings with Desktop-fix instructions. Tier A uses plain rule names (Entry point first, Drill-down tabs next to parent, Exception tabs last, Tabs outside the flow, Consistent tab names, Too many tabs, Hidden dashboards, Phone and tablet layouts); rule IDs, the diff-mode value and `reorder_action` appear only in Tier B and the handoff.

Template (findings):

```
**Dashboard Tab Order Audit: {workbook_name}**
Dashboards: {N} ({K} worksheets and stories in the strip listed separately)
Entry point: {declared name | not declared}
Findings: {N_warning} Warning, {N_info} Info ({N_sentinel} could not be checked)
{Only when reused: Reused from the earlier check in this session; say 'rescan' for a fresh check.}

Top 3 Warning-tier findings:
1. {plain_rule_name}: {evidence}. Desktop fix: {manual_fix_instruction}.
2. ...
3. ...

Save full tab-order report to file?
```

Template (all clear):

```
**Dashboard Tab Order Audit: {workbook_name}**
Dashboards: {N}. Entry point: {name}, first in the strip.
All 8 checks passed: drill-down tabs sit next to their parents, exception tabs come last, every tab is in your flow, names are consistent, {N} tabs is within the {threshold}-tab limit, {no hidden dashboards | hidden dashboards: list}, phone and tablet layouts are consistent.
```

Template (flow declined):

```
**Dashboard Tab Order Audit: {workbook_name}**
Dashboards: {N}. No flow declared, so entry point, drill-down, exception and orphan checks were skipped.
Checked: tab names, tab count, hidden dashboards, phone and tablet layouts.
Findings: {N_warning} Warning, {N_info} Info
{Top findings as above}
Tell me your entry-point dashboard (and any drill-down groups) to run the other 4 checks.
```

**Tier B (opt-in file save).** Full report `.md` written to user-confirmed path per HC#12. Includes per-rule detail with rule IDs, evidence citation from XML, diff mode, Desktop-fix instructions, handoff YAML block with reorder_action per finding.

## Handoff Schema

Emits `tab_order_report/1`:

```yaml
tab_order_report:
  version: 1
  run_timestamp: <ISO 8601>
  workbook:
    name: <string>
    fingerprint: <visible dashboards in tab order + hidden dashboards (HC#9)>
    dashboard_count: <int>
  diff_mode: <"fresh_scan" | "reused_verbatim" | "targeted_rescan">
  overrides:
    tab_count_threshold: <int, default 10>
    naming_convention: <string, default majority pattern>
  flow_metadata:
    entry_point: <tab_name | null>
    drill_down_groups: [{parent: <tab_name>, children: [<tab_name>]}]
    exception_flows: [<tab_name>]
    flow_metadata_source: <"user_declared" | "declined" | "n/a">
  current_tab_order: [<tab_name>]
  non_dashboard_tabs: [<worksheet or story name>]
  hidden_tabs: [<tab_name>]
  device_layouts:
    authored_phone: [<dashboard_name>]
    authored_tablet: [<dashboard_name>]
  rules_triggered:
    - id: <rule_id>
      severity: <"Warning" | "Info">
      evidence: <string>
      desktop_fix: <string>
      reorder_action: <null | {tab_name: <string>, source_position: <int>, target_position: <int>}>
  rules_cleared: [<rule_id>]
  sentinels:
    - id: <rule_id>
      reason: <"flow_metadata_declined" | "device_layout_unreadable" | "unresolved-other">
  totals:
    warning_count: <int>
    info_count: <int>
    sentinel_count: <int>
  routing_offered:
    worksheet_cleanup: <boolean>
    interaction_validator: <boolean>
    dashboard_caption_audit: <boolean>
  v_gate:
    v1_rule_coverage: <pass|fail>
    v2_sentinel_discipline: <pass|fail>
    v3_ordering_determinism: <pass|fail>
    v4_handoff_completeness: <pass|fail>
    v5_reorder_simulation: <pass|fail>
    v6_evidence_positions: <pass|fail>
```

Downstream consumers:

- **dashboard-caption-audit** for cross-check on tab naming consistency.
- **publish-readiness** for pre-publish tab-order check.
- **workbook-auditor** for tab-order delta tracking across runs.

## Common Mistakes (Anti-Patterns)

- **Auto-detecting entry-point via name patterns.** HC#6 requires user declaration. Never assume "Overview" or "Home" or leftmost-tab is the entry-point without user input.
- **Fabricating drill-down relationships.** If the user declines to declare flow-metadata, the HC#6 flow rules evaluate as `n/a`. Never invent parent-child relationships.
- **Showing rule IDs, diff-mode values or `reorder_action` in Tier A.** Use the plain rule names; the rest belongs in Tier B and the handoff.
- **Mutating the tab strip.** HC#1 makes this skill read-only always. Every fix is a manual Desktop instruction plus a handoff signal.
- **Extending scope to dashboard-internal navigation.** HC#3 locks the catalog to tab-strip-level rules. Buttons, jump actions, and sheet swaps route to `interaction-validator`.
- **Silent file write on Tier B save.** HC#12 requires user path confirmation.

## Adjacent-Skill Routing

- **Downstream opt-in:** `dashboard-caption-audit` for cross-check on tab naming consistency, `publish-readiness` for pre-publish tab-order sweep, `workbook-auditor` for delta tracking, `worksheet-cleanup` when DT-TABCOUNT-06 or DT-HIDDEN-07 points to dashboards that could be removed (`routing_offered.worksheet_cleanup`).
- **Refusal routes:** tab renaming → manual rename in Desktop; dashboard-internal navigation → `interaction-validator`; tab-count reduction via removal → `worksheet-cleanup`; overall design review → `viz-critique-pro-studio`.

## Known Limitations

- **Entry-point detection is user-declared, not auto-detected** per HC#6; declining applies the HC#6 declined-metadata rule.
- **Device-layout XML reliability gap** (variant of the `get-xml` (`kind: dashboard`) reliability gap). DT-DEVICE-08 falls back to `"unable to determine"` sentinel per HC#5 when device-layout XML cant be read.
- **Hidden-tab detection is XML-based.** DT-HIDDEN-07 detects declared hidden-tab flags in workbook XML. If a dashboard is hidden via a mechanism the XML doesnt expose, the rule may miss it.
- **DT-TABCOUNT-06 threshold is heuristic.** The default 10-tab threshold is based on Miller's 7±2, extended to 10 for tabs readers only need to recognize; the user can change it in Phase 0. Documented in `skill-expertise/rule_catalog.md`.
- **"Show Sheets as Tabs" is not read.** Whether a published workbook shows tabs is a publish setting the skill cannot see; the user has to say so (Scope Boundaries).

## Error Handling

| Situation | Response |
|---|---|
| A modal dialog in Desktop blocks tool calls (calls hang or return a dialog error) | Ask the user to dismiss the dialog, then retry the blocked call once. |
| Some dashboards' device-layout XML can't be read (partial inventory) | Retry each failed read once. Evaluate DT-DEVICE-08 on the dashboards that were read, emit `"unable to determine"` for the rest, and mark the report "Partial: N of M dashboards' layouts checked". The tab-order rules still run, because they use the whole-workbook read. |
| Whole-workbook `get-xml` (`kind: none`) fails | Retry once, then stop: tab order and hidden flags come from it. Say which step failed and that no findings were produced. |
| Declared names still don't match after the Phase 0b re-prompt | Drop the unmatched names, list them in the report, and evaluate the rest of the flow. |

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

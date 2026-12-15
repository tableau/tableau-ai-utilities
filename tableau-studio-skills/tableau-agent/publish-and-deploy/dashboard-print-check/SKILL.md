---
name: dashboard-print-check
description: "Use when the user says 'Is this dashboard print-ready?', 'print check', 'audit this dashboard for print'. Checks a dashboard's print layout: fixed vs. range size, container overflow, black-and-white color safety, and text legibility, with fix steps. Read-only. Not for PDF/PowerPoint export or general dashboard hygiene (dashboard-preflight)."
---

# Dashboard Print Check

## When to use (full trigger detail)

Audit a Tableau dashboard for print-layout hygiene against a locked 4-check catalog (fixed-size vs range-size sanity, container overflow at print DPI, color-safe check for black-and-white printing, text-object legibility at print DPI). Read-only. Every finding is a manual Desktop-fix instruction. Export-format compatibility (PDF, PowerPoint, image) is not supported. Container-overflow findings route to dashboard-preflight for deeper container-nesting analysis via handoff. Trigger with audit this dashboard for print, print check, print layout audit, is this dashboard print-ready, dashboard-print-check. Do NOT trigger on. export-format compatibility like PDF or PowerPoint conversion (not supported), interactive-element behavior in print like filter states or tooltip visibility (out of scope), multi-dashboard batch runs, non-print dashboard hygiene (defer to dashboard-preflight), or chart-type appropriateness for print (defer to chart-swap-advisor).

## Purpose

Audit one Tableau dashboard for print-layout hygiene against a locked 4-check catalog and a print target (default Letter landscape). Read-only. Every finding is a manual Desktop-fix instruction; the skill never mutates. Export-format compatibility (PDF, PowerPoint, image conversion) is out of scope.

Change log: 2026-09-16, the catalog went from 8 checks to 4 (see Retired checks).

## Trigger Conditions

- "audit this dashboard for print"
- "print check"
- "print layout audit"
- "is this dashboard print-ready"
- "dashboard-print-check"
- "check the print layout"
- "print-config audit"

## Do NOT Trigger On

- Export-format compatibility (PDF, PowerPoint, image conversion, filter-state preservation on export) → not supported.
- Interactive-element behavior in print (filter state, tooltip visibility, action responsiveness) → out of scope.
- Multi-dashboard batch runs → out of scope; one dashboard per run.
- Non-print dashboard assembly hygiene (zone alignment, filter-action wiring, parameter linkage) → defer to `dashboard-preflight`.
- Chart-type appropriateness for print → defer to `chart-swap-advisor`.
- Container-nesting soundness beyond print-DPI overflow → defer to `dashboard-preflight` via routing handoff.
- Deep dashboard design review or scoring → defer to `viz-critique-pro-studio`.

## Scope Boundaries

- **IN.** One dashboard per run. Read-only. A print target (paper size and orientation) and font threshold set in Phase 0. 4-check print catalog (see below). Optional on-screen screenshot as supporting evidence. Sentinel discipline for empty-dashboard cases per HC#9. Handoff schema `dashboard_print_report/1`. Routing offered to `dashboard-preflight` for container-nesting deep-dive when container overflow fires.
- **OUT.** Any dashboard mutation. Export-format compatibility. Interactive-element behavior. Multi-dashboard runs. Deep container-nesting analysis beyond print-DPI overflow. Rendering a print preview (no tool renders one; a screenshot shows only the on-screen dashboard). Reading File > Page Setup values (orientation, print scaling); fix steps point there instead.

**Edge cases.**

| Case | Handling |
|---|---|
| Range size | Use the maximum width and height for DPC-SIZE-02's aspect check and DPC-OVERFLOW-04, and say so in the evidence. DPC-SIZE-02 still fires for the sizing mode. |
| Automatic size | No dimensions to compare: DPC-SIZE-02 fires; DPC-OVERFLOW-04 emits `"unresolved"`. |
| Device layouts (Phone, Tablet) | Evaluate the Default layout only and note "device layouts not checked". |
| Floating zone extending past the canvas | A floating zone whose x + w or y + h is larger than the root zone's w or h (same XML units) fires DPC-OVERFLOW-04 with the zone name, tiered Info per HC#12. |
| Continuous color on a worksheet | A continuous (`:qk`) Color pill with a sequential palette is a lightness ramp that prints distinguishably in grayscale: DPC-COLORSAFE-05 does not fire for it. A palette whose name contains "diverging", or one whose type can't be read, is checked as usual (both ends can print as the same gray). |
| Tiny dashboard (one zone or one worksheet) | Run all 4 checks normally; no truncation. Tier A header says "single-sheet dashboard". |
| 20+ worksheets on the dashboard | Read worksheet XML in batches of 10 with a progress note per batch (Phase 1). |
| Data app or dashboard extension zone | A valid zone, not blank. DPC-SIZE-02 and DPC-OVERFLOW-04 still apply; DPC-COLORSAFE-05 and in-app text for DPC-TEXTLEGIBLE-08 are not applicable (`skill-expertise/data_apps.md`). |

**Rescope note.** Export-format compatibility (PDF, PowerPoint) is out of scope for this skill. Export tools exist, but this skill audits the dashboard layout only.

## The 4-Check Print Catalog (Locked)

Every finding cites a check ID. Multi-check findings are tagged with all applicable IDs; severity tier set by highest match.

| # | Check | ID | Severity | Detection |
|---|---|---|---|---|
| 1 | Fixed-size vs range-size sanity for print, plus print-aspect-ratio layout risk | DPC-SIZE-02 | Warning | Two-part check on the dashboards `<size>` element. (1) Sizing mode: fires if the dashboard uses `range` or `automatic` size mode — print rendering is unstable across page sizes without fixed pixel dimensions. (2) Aspect-ratio layout risk: even when fixed, fires if width:height (or height:width) is 2:1 or more — a fixed-size dashboard that's extremely wide or extremely tall will need heavy scaling or cropping to fit a standard print page in either orientation. Page orientation is set per sheet in File > Page Setup, not in the dashboard size, so the fix names both options (landscape orientation, or a less extreme size). Evidence cites which sub-check fired (sizing-mode, aspect-ratio, or both). |
| 2 | Container overflow at print DPI | DPC-OVERFLOW-04 | Warning | Compares the dashboard's width and height (range size: the maximum) with the Phase 0 print target's page size at 100 px per inch, the scale of Tableau's own paper presets (Letter Landscape 1100 x 850, Letter Portrait 850 x 1100, A4 Landscape 1169 x 827, A4 Portrait 827 x 1169). Fires when either dimension exceeds the page by more than 0.1 in (10 px), or when a floating zone extends past the canvas (Scope edge cases). At 100% scale such a dashboard is shrunk or split across pages, depending on File > Page Setup > Print Scaling. Routes to `dashboard-preflight` via `routing.dashboard_preflight: true` when this fires for deeper container-nesting analysis. |
| 3 | Color-safe check for black-and-white printing | DPC-COLORSAFE-05 | Info | Per-worksheet numbered checklist. (1) Enumerate worksheets on dashboard via `get-xml` (`kind: dashboard`). (2) Read shelf composition for each via `get-xml` (`kind: worksheet`). (3) Check if `Color` shelf has any pill placement (a continuous pill with a sequential palette does not count; see Scope edge cases). (4) Check if `Shape`, `Size`, and `Label` shelves are all empty (no redundant encoding). (5) If both conditions hold, worksheet fires for this dashboard. (6) Dashboard fires if any worksheet triggers steps 3-5. Data app sheets are left out of step 1 as not applicable (an empty Color shelf there is not a pass). See `skill-expertise/check_catalog.md` for evidence pattern and worked example. |
| 4 | Text-object legibility at print DPI | DPC-TEXTLEGIBLE-08 | Warning | A dashboard text object (dashboard XML) or a worksheet title or caption (worksheet XML) declares a font size below the Phase 0 threshold (default 8pt, measured at 100% print scale). Prints too small to read. Text drawn inside a data app isn't in the XML: not applicable. |

**Retired checks.** DPC-ORIENTATION-03 (Orientation Fit), DPC-MARGINS-07 (Margin Sanity), DPC-PAGEBREAK-01 (Page-Break Placement), and DPC-HEADFOOT-06 (Header/Footer Presence) are removed from the catalog: none of their settings appeared in the dashboard or worksheet XML of any staged fixture, so they could never fire or clear. The shape concern behind Orientation Fit lives on in DPC-SIZE-02's aspect-ratio sub-check, and orientation and print scaling are named in fix steps as File > Page Setup settings. Do not report findings under these IDs.

**Multi-check tagging.** A dashboard can fire multiple checks simultaneously (common: DPC-SIZE-02 + DPC-OVERFLOW-04 both fire when a range-sized dashboard also has content overflowing the print-safe area). Skill emits all triggered check IDs in `checks_triggered[]`; severity tier set by highest match. Deterministic sort key per HC#7: severity tier → check ID ascending by numeric suffix (DPC-SIZE-02, DPC-OVERFLOW-04, DPC-COLORSAFE-05, DPC-TEXTLEGIBLE-08).

## Workflow Phases

- **Phase 0 Scope and print target.** Confirm workbook is open via `get-sheets`. Confirm target dashboard name; if the name isn't found, list the real dashboard names and ask. Ensure only one dashboard per run per HC#2. Set the print target (Letter, A4 or Legal, portrait or landscape, or custom width x height in inches; default Letter landscape) and the font threshold (default 8pt). Use what the user stated; if you are already asking which dashboard, ask for both in the same question; otherwise use the defaults and say how to change them ("say 'A4 portrait' to re-check"). Record both in the report and handoff.
- **Phase 1 XML Extraction.** Read the dashboard's XML via `get-xml` (`kind: dashboard`): size mode and dimensions, zones (including floating zones and device layouts), and dashboard text-object font sizes. In the same batch, call `get-workbook-extensions` once: it lists each extension and the worksheet or dashboard it belongs to, used only for data app detection (Phase 1a). Then read `get-xml` (`kind: worksheet`) for every worksheet on the dashboard: shelf composition for DPC-COLORSAFE-05 and title and caption font sizes for DPC-TEXTLEGIBLE-08. With 20 or more worksheets, read them in batches of 10 with a progress note per batch. File > Page Setup values are not read (see Scope Boundaries).
- **Phase 1a Data app detection.** Before Phase 2, follow `skill-expertise/data_apps.md` (Detection): extension list first, then the Phase 1 worksheet XML, then "content not readable". Mark each worksheet on the dashboard and each extension zone, and apply that file's table in Phase 2. If the file won't open: treat any sheet or dashboard named by `get-workbook-extensions` as a data app or extension, leave it out of DPC-COLORSAFE-05, and record it as not applicable.
- **Phase 1.5 Screenshot (optional).** When any check fires, or the user asks, `activate-sheet` the dashboard, take one `capture-window-screenshot`, then switch back to the sheet the user was on. Use it to confirm tiny text and colors that look alike in grayscale. The screenshot shows only what is on screen at screen size, not a print preview, so it supports a finding but never sets its severity on its own (HC#12).
- **Phase 2 Check Evaluation (numbered checklist).**
  1. For each of the 4 checks in the catalog, apply the detection criteria.
  2. If a checks signal source (dashboard XML or worksheet XML) is unreadable for this dashboard, emit `"unresolved"` sentinel for that check per HC#5.
  3. If detection succeeds and the check fires, populate `checks_triggered[]` with the check ID and evidence citation.
  4. If detection succeeds and the check clears, mark `checks_cleared[]` with the check ID (used for handoff completeness).
  5. For DPC-COLORSAFE-05, batch the per-worksheet `get-xml` (`kind: worksheet`) reads across all worksheets on the dashboard rather than issuing them one at a time; this matters most on wide dashboards with many zones (see HC#15).
  6. If one worksheet's `get-xml` read fails, emit `"unresolved"` for that worksheet only and evaluate the rest.
  7. For data app and extension zones, record each skipped check in `not_applicable[]`, never in `checks_cleared[]`. A content-not-readable worksheet gets `"unresolved"` for DPC-COLORSAFE-05, like a failed read.
- **Phase 3 Severity Tiering.** For multi-check findings, tier by highest severity, then apply the HC#12 Info conditions. Sort output by tier → check ID per HC#7.
- **Phase 4 Routing Signal.** If DPC-OVERFLOW-04 fires, populate `routing_offered.dashboard_preflight: true` in the handoff. Skill emits the routing offer to the user; never auto-invokes `dashboard-preflight`.
- **Phase 5 Validate.** Run the 6-check V-gate: check coverage, sentinel discipline, ordering determinism, handoff completeness, Warning evidence, finding count.
- **Phase 6 Deliver.** Two-tier: compact Tier A chat summary with counts and top 3 Warning-tier findings; opt-in Tier B file save requires user path confirmation per HC#10.

## Hard Constraints

**HC#1 Read-only always.** Never mutates the dashboard. Never modifies print config. Every finding is a manual Desktop-fix instruction.

**HC#2 One dashboard per run.** Multi-dashboard runs refused; run once per dashboard.

**HC#3 4-check catalog locked.** No check omitted, no fabricated check added. Detection follows the criteria in the catalog above.

**HC#4 Every finding is a manual Desktop-fix instruction.** User applies fixes; skill never mutates.

**HC#5 Sentinel discipline for unreadable signal.** When a checks dashboard-XML or worksheet-XML signal source is unreadable for this dashboard, emit `"unresolved"` per-rule rather than guessing. Never fabricate assumptions about default print behavior.

**HC#6 Diff-mode transparency** (portfolio-wide HC#13). The dashboard fingerprint is: size mode, width x height, zone count, and the sorted worksheet list, all from the Phase 1 `get-xml` (`kind: dashboard`) read. `diff_mode` is `reused_verbatim` when this session already holds a `dashboard_print_report/1` for the same dashboard and print target, the fingerprint matches, and the user hasn't said they changed anything: reuse the earlier findings without re-reading worksheet XML, and say "Reused from the earlier check in this session; say 'rescan' for a fresh check." It is `targeted_rescan` when only the worksheet list differs: re-read only the added worksheets. Otherwise it is `fresh_scan`. The value goes in the handoff and Tier B only; Tier A says it in plain words.

**HC#7 Ordering determinism** (portfolio-wide HC#14). Same input produces byte-identical top-3 and full check list across runs.

**HC#8 Refuse to fabricate.** No inferred print-config values. No guessed rendering behavior at print DPI; a screenshot is on-screen evidence, not a print preview. No invented findings.

**HC#9 Sentinel discipline for empty-dashboard.** If a dashboard has zero zones or is a blank canvas, exit cleanly with "no print-relevant content found" per HC#5. A dashboard whose only content is a data app or dashboard extension is not a blank canvas.

**HC#10 Never silent file write.** Tier B full report save requires user path confirmation.

**HC#11 Container overflow routes to dashboard-preflight.** Skill does not perform deep container-nesting analysis inline. When DPC-OVERFLOW-04 fires, emit `routing.dashboard_preflight: true` and let the user opt in to the deeper analysis. Preserves scope separation between print-specific concerns (this skill) and dashboard assembly hygiene (dashboard-preflight).

**HC#12 XML-signal basis.** DPC-OVERFLOW-04 and DPC-TEXTLEGIBLE-08 rely on XML values (dashboard size, zone bounds, declared font sizes), optionally supported by the Phase 1.5 screenshot; no tool renders a print preview. A finding from either check is tiered Info instead of Warning when any of these holds: (1) the size compared is a range-size maximum, not a fixed size; (2) the only overflow is a floating zone extending past the canvas; (3) the font size is inherited rather than declared and was resolved from workbook XML; (4) the only evidence is the screenshot, with no XML value. Otherwise the catalog severity stands. The user is told each finding's basis (XML, screenshot, or both).

**HC#13 Handoff staleness detection** (portfolio-wide HC#15). If skill consumes upstream handoffs (from `dashboard-preflight` for prior container analysis, or an earlier `dashboard_print_report/1`), compare their dashboard fingerprint (HC#6) with the current one; a mismatch forces local re-derivation.

**HC#14 Handoff-or-local labeled.** Every check emits `signal_source: "dashboard_xml" | "worksheet_xml" | "unresolved"` in the handoff so downstream consumers know the evidence origin.

**HC#15 Wide-dashboard scale handling.** For dashboards with 100 or more zones or 50 or more text objects, skill emits a wide-dashboard-notice in Tier A output ("this dashboard has N zones and M text objects; Tier A will truncate findings to top 5 per severity tier") and adjusts rendering: Tier A shows top 5 Warning-tier findings + top 5 Info-tier findings + a totals line. Full findings list still lands in the Tier B file save. Per-check evaluation still runs on every zone and text object; only the presentation layer truncates. The 100-zone threshold is high because Tableau's dashboard XML nests layout, legend, filter and title zones, so raw zone counts run high even on simple dashboards.

**HC#16 Reference-file grounding.** DPC-TEXTLEGIBLE-08 default threshold (8pt; the user can change it in Phase 0, and the report records the value used) is documented with empirical defense in `skill-expertise/check_catalog.md`. DPC-COLORSAFE-05 detection uses the 6-step numbered checklist in the catalog reference. Skill cites the reference file when a user challenges a threshold; never argues from taste.

## Validation Gate (6-Check)

- **V1 Check Coverage.** All 4 checks evaluated. Every check has either a `checks_triggered` or `checks_cleared` entry (or a sentinel for unresolved cases). A check whose only targets are data apps is covered by its `not_applicable` entry; not-applicable skips never make the run partial.
- **V2 Sentinel Discipline.** Any check whose signal source is unreadable emits `"unresolved"` sentinel per HC#5. No fabricated defaults.
- **V3 Ordering Determinism.** Check list sort key deterministic per HC#7.
- **V4 Handoff Completeness.** `dashboard_print_report/1` schema fully populated. `routing.dashboard_preflight` set correctly when DPC-OVERFLOW-04 fires.
- **V5 Warning Evidence.** Every Warning cites an XML value (size, zone bound, font size, shelf content); any finding supported only by the screenshot is Info per HC#12. Fail: re-tier or drop the finding.
- **V6 Finding Count.** The Tier A Warning count plus Info count equals the length of `checks_triggered`. Fail: rebuild Tier A from the handoff.

## Two-Tier Delivery

**Tier A (chat).** Compact summary: dashboard name, print target and font threshold, total checks evaluated, findings by severity tier, top 3 Warning-tier findings with Desktop-fix instructions, unresolved count if any check's signal was unresolved. Tier A uses plain-language finding names (Size mode and shape, Fits the page, Black-and-white safety, Text size); check IDs and the diff-mode value appear only in Tier B and the handoff.

Template (findings):

```
**Dashboard Print Check: {dashboard_name}**
Print target: {paper} {orientation}, text threshold {N}pt ({stated | default; say 'A4 portrait' to re-check})
Checks evaluated: {N_evaluated} of 4 ({N_unresolved} could not be checked)
Findings: {N_warning} Warning, {N_info} Info
{Only when reused: Reused from the earlier check in this session; say 'rescan' for a fresh check.}

Top 3 Warning-tier findings:
1. {plain_name}: {evidence} (basis: {XML | XML and screenshot}). Desktop fix: {manual_fix_instruction}.
2. ...
3. ...

Next step: {offer dashboard-preflight for container overflow when Fits the page fires}
Save full print report to file?
```

Template (all clear):

```
**Dashboard Print Check: {dashboard_name}**
Print target: {paper} {orientation}, text threshold {N}pt
All 4 checks passed: fixed size and printable shape, fits the page, safe in black and white, text at or above {N}pt.
Basis: dashboard and worksheet XML{, plus a screenshot}. This is not a print preview; print one test page (File > Print) before a large print run.
```

Template (partial run):

```
**Dashboard Print Check: {dashboard_name}** (Partial: {N_evaluated} of 4 checked)
Not checked: {plain_name} ({reason, e.g. worksheet XML could not be read for 'Sales Map'})
Findings among checked items: {N_warning} Warning, {N_info} Info
{Top findings as above}
Not a clean result: re-run after {fix for the failed read}.
```

**Data apps line.** When Phase 1a found a data app or extension (or a possible one), every template adds the one-line `Not applicable:` note from `skill-expertise/data_apps.md` after the Findings line (or the all-clear line). It doesn't change the counts or make the run partial. On an all-clear run, "safe in black and white" covers only the worksheets checked.

**Tier B (opt-in file save).** Full report `.md` written to user-confirmed path per HC#10. Includes per-check detail with check IDs, evidence citation from XML, diff mode, Desktop-fix instructions, handoff YAML block.

## Handoff Schema

Emits `dashboard_print_report/1`:

```yaml
dashboard_print_report:
  version: 1
  run_timestamp: <ISO 8601>
  workbook:
    name: <string>
  dashboard:
    name: <string>
    fingerprint: <size mode, width x height, zone count, sorted worksheet list (HC#6)>
  print_target:
    paper: <"Letter" | "A4" | "Legal" | "custom WxH in">
    orientation: <"portrait" | "landscape">
    page_px: <width x height at 100 px per inch>
    source: <"user" | "default">
  font_threshold_pt: <int, default 8>
  diff_mode: <"fresh_scan" | "reused_verbatim" | "targeted_rescan">
  checks_triggered:
    - id: <check_id>
      severity: <"Warning" | "Info">
      evidence: <string>
      signal_source: <"dashboard_xml" | "worksheet_xml" | "unresolved">
      screenshot_support: <boolean>
      desktop_fix: <string>
  checks_cleared: [<check_id>]
  not_applicable:            # data app and extension zones (skill-expertise/data_apps.md); [] when none
    - id: <check_id>
      target: <sheet or dashboard name>
      reason: <"data_app" | "possible_data_app" | "dashboard_extension">
  sentinels:
    - id: <check_id>
      reason: <"no-print-relevant-content" | "unresolved-other">
  totals:
    warning_count: <int>
    info_count: <int>
    sentinel_count: <int>
  routing_offered:
    dashboard_preflight: <boolean>
    viz_critique_pro_studio: <boolean>
    chart_swap_advisor: <boolean>
  v_gate:
    v1_check_coverage: <pass|fail>
    v2_sentinel_discipline: <pass|fail>
    v3_ordering_determinism: <pass|fail>
    v4_handoff_completeness: <pass|fail>
    v5_warning_evidence: <pass|fail>
    v6_finding_count: <pass|fail>
```

Downstream consumers:

- **dashboard-preflight** (routing target when DPC-OVERFLOW-04 fires).
- **publish-readiness** (post-print-check readiness sweep before governance publish).
- **workbook-auditor** (tracks print-config deltas across runs).

## Common Mistakes (Anti-Patterns)

- **Fabricating a checks signal.** When a checks dashboard-XML or worksheet-XML signal is unreadable, emit `"unresolved"` sentinel per HC#5. Never assume default print settings or dashboard properties.
- **Treating the screenshot as a print preview.** `capture-window-screenshot` shows the on-screen dashboard only. DPC-OVERFLOW-04 and DPC-TEXTLEGIBLE-08 stay XML-based; apply the HC#12 Info conditions.
- **Auto-invoking dashboard-preflight.** When DPC-OVERFLOW-04 fires, offer the routing; don't call `dashboard-preflight` on the user's behalf. User opts in.
- **Showing check IDs or diff-mode values in Tier A.** Use the plain-language names; IDs belong in Tier B and the handoff.
- **Silently mutating print config.** HC#1 makes this skill read-only always. Every fix is a manual Desktop instruction.
- **Deep container-nesting analysis inline.** HC#11 routes to `dashboard-preflight` for that.
- **Silent file write on Tier B save.** HC#10 requires user path confirmation.
- **Treating a data app or extension zone as empty or print-safe.** Never call it blank, clear DPC-COLORSAFE-05 for it because its Color shelf is empty, or guess how it prints or renders (`skill-expertise/data_apps.md`).

## Adjacent-Skill Routing

- **Routing target (opt-in per finding):** `dashboard-preflight` for container-overflow deep-dive when DPC-OVERFLOW-04 fires.
- **Downstream opt-in:** publish-readiness (post-print-check sweep), workbook-auditor (print-config delta tracking).
- **Refusal routes:** export-format compatibility → not supported; multi-dashboard runs → not supported; non-print assembly hygiene → `dashboard-preflight`; chart-type appropriateness → `chart-swap-advisor`; deep design review → `viz-critique-pro-studio`.

## Known Limitations

- **No print preview.** DPC-OVERFLOW-04 and DPC-TEXTLEGIBLE-08 detect via XML signals (dashboard size, zone bounds, font size declarations). The optional screenshot shows the on-screen dashboard, not the printed page. HC#12 lists when findings tier as Info.
- **Dashboard or worksheet XML unreadable on some dashboards** (variant of the `get-xml` (`kind: dashboard`) reliability gap). Sentinel `"unresolved"` per rule per HC#5.
- **Export-format compatibility not in scope.** PDF and PowerPoint export are not audited.
- **Page Setup not read.** Orientation and print scaling (File > Page Setup) are not read from the workbook; fixes name them as manual steps.
- **Interactive-element behavior in print not audited.** Filter states, tooltip visibility, action responsiveness all out of scope.
- **DPC-COLORSAFE-05 detection is best-effort.** Detects color-as-sole-encoding via worksheet XML mark shelves. Does not account for accessibility-safe palettes (e.g., ColorBrewer safe schemes) that print acceptably in grayscale despite using color encoding. Continuous sequential palettes are the one exception (Scope edge cases).

## Error Handling

| Situation | Response |
|---|---|
| Dashboard name not found | List the real dashboard names from `get-sheets` and ask which one. Never use a closest match. |
| Range size | Use the maximum width and height (Scope edge cases) and tier DPC-OVERFLOW-04 Info per HC#12. |
| One worksheet's `get-xml` (`kind: worksheet`) fails | Retry once, then emit `"unresolved"` for that worksheet only and evaluate the others; the run is partial (Partial template). |
| `get-xml` (`kind: dashboard`) fails | Retry once, then stop: every check depends on it. Use the Partial template with 0 of 4 checked. |
| A modal dialog in Desktop blocks tool calls (calls hang or return a dialog error) | Ask the user to dismiss the dialog, then retry the blocked call once. |
| `activate-sheet` or `capture-window-screenshot` fails, or the screenshot shows the wrong view | Skip the screenshot, keep the XML findings, say "screenshot not taken", and switch back to the user's sheet if the tab changed. |
| User gives an unsupported paper size | Ask for width x height in inches and use it as a custom target. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (worksheet XML) in `skill-expertise/data_apps.md` and say data apps were found from sheet contents. If that can't tell either, mark shelf-less worksheets "content not readable" (`"unresolved"` for DPC-COLORSAFE-05; Partial template), never empty. |
| An extension is listed but its sheet or zone can't be matched | Name the extension as "sheet not identified" on the Not applicable line, and emit `"unresolved"` for DPC-COLORSAFE-05 on every shelf-less worksheet on the dashboard (Partial template). |
| A worksheet's XML has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. The usual rules apply (no Color pill, so DPC-COLORSAFE-05 doesn't fire for it). |

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before Phase 2, with the extension list first, then worksheet XML, then "content not readable". Skip what doesn't apply (DPC-COLORSAFE-05, in-app text), keep the size, page and title checks, say what wasn't checked, and never guess how an app prints.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

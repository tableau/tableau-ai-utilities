---
name: format-drift-scanner
description: "Use when the user says 'Check my formatting', 'are my dates and numbers consistent?', 'format drift', 'check number formats'. Finds inconsistent number, date, currency, and font formats across the workbook and gives manual fix steps. Read-only."
---

# Format Drift Scanner

## When to use (full trigger detail)

Audit a Tableau workbook for number, date, and font format-string drift across measure placements, date pills, and text objects. Runs a locked drift catalog (currency-symbol mismatch, decimal-places mismatch, date-format mismatch, thousands-separator mismatch, font-family drift, font-size drift, negative-number-treatment drift) per data source per workbook, groups findings by drift type and severity, and produces a Desktop-fix report. Number, date and font format-string drift only (see the Scope note). Trigger with format drift, check my formatting, audit format consistency, are my dates and numbers consistent, format-drift-scanner, check number formats, date format audit. Do NOT trigger on colors, borders, shading or other visual styling (not in scope), spelling (desktop-spellcheck), locale fragility (i18n-scanner), dashboard assembly (dashboard-preflight) or whole-workbook pre-publish hygiene (publish-readiness); the full list is under Do NOT Trigger On.

## Purpose

Scan a Tableau workbook for format-string drift across every measure placement, date pill, and text object. Read-only. Every finding cites a locked drift-type rule and produces a Desktop-fix instruction, never a mutation.

Positioned parallel to desktop-spellcheck and i18n-scanner in the pipeline. Spellcheck owns text-copy correctness. i18n-scanner owns locale-fragility. Format Drift Scanner owns cross-worksheet format-string consistency (number formats, date formats, font families and sizes).

**Scope note (2026-09-10 rescope):** This skill was originally scoped as format-consistency-scanner with palette compliance as a fourth check. Palette compliance was dropped by choice: color style-rules were silently dropped on apply in testing, so color fixes couldn't be verified. Colors can be read from the XML and `capture-window-screenshot` can show the Desktop window, so this is a scope decision, not a platform limit. Current scope is number-string, date-string, and font drift only.

## Trigger Conditions

- format drift
- check my formatting
- audit format consistency
- are my dates and numbers consistent
- format-drift-scanner
- check number formats
- date format audit
- font consistency check

## Do NOT Trigger On

- Colors, borders, shading, palettes or other visual styling, even when phrased as "check my formatting" (not supported; palette checks were dropped, see the Scope note).
- Text-copy correctness like spelling and typography (defer to `desktop-spellcheck`).
- Localization fragility, hard-coded currency, regional date-format collisions (defer to `i18n-scanner`).
- Applying format changes (all fixes are Desktop-manual per HC#1).
- Dashboard assembly hygiene (defer to `dashboard-preflight`).
- Chart-type selection (defer to `chart-swap-advisor`).
- Whole-workbook pre-publish hygiene (defer to `publish-readiness`).
- Change-over-time (defer to `workbook-auditor`).
- Data-quality issues in the underlying data (defer to `data-quality-review`).
- Calc-behind-the-format authoring (defer to calc-orchestrator).

## Scope Boundaries

- **IN.** Number format-string drift audit across every measure placement per data source. Date format-string drift audit across every date pill. Font family and font size drift audit across text objects, axis labels, tooltip labels, and worksheet titles. Locked severity tiers per drift catalog. Read-only output. Handoff schema `format_drift_report/1`.
- **OUT.** Any workbook mutation. Applying any format change. Palette / color compliance. Rendered visual output evaluation (pixel-level anything). Locale fragility. Text correctness. Whole-workbook governance.

**Cross-datasource workbooks.** Number format drift is per-DS-scoped: a currency-symbol mismatch on DS-A does not fire against DS-B. Date format drift is per-DS-scoped too. Font drift is workbook-scoped (fonts are UI-level, not DS-scoped). Cross-DS format drift follows HC#12: Info when the workbook contains rationale text, Warning when it doesn't.

**Scale bands.**

- **Tiny (<10 measure placements).** Full audit. No batching needed.
- **Typical (10-50 placements).** Full audit. Batching per Tool Sequence.
- **Wide (50-100 placements).** Full audit. Info findings collapse into a `<details>` block after the first 5 per drift type.
- **Very wide (100+ placements).** Full audit. Warn user up-front of longer runtime. `get-xml` (`kind: worksheet`) batches capped at 10 worksheets per parallel call regardless of workbook size (per Tool Sequence). Offer to scope by data source or drift-type per HC#5; if the user declines to scope and the workbook exceeds 300 placements, proceed but cap Info-tier findings rendered inline at 5 per drift type (per Overflow Handling in `skill-expertise/report_template.md`) rather than holding the full set in context.

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open. Reuse `get-sheets` output if a prior skill already called it. **Prior-report reuse:** if a `format_drift_report/1` handoff exists in session context or on disk, offer to diff. Diff-mode trigger map:
  - Measure count changed since prior report → full re-scan.
  - Date-pill count on any worksheet changed → full re-scan.
  - Any worksheet renamed, added, or removed → full re-scan.
  - User session references a format fix (I just aligned the currency symbols on Sales) → re-scan the affected drift type.
  - If none of the above changed, reuse prior findings verbatim and note diff-mode in the report.
- **Phase 0a Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection). Rung 2 is applied to each worksheet's XML as Phase 1 reads it. Mark each worksheet as data app, possible data app, content not readable, or normal, and each dashboard that has a dashboard extension, then apply that file's table from Phase 1 on. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, leave its measure placements and date pills out of every comparison, keep font checks on its title, and say "not scanned: formats inside data app X".
- **Phase 1 Inventory.** Enumerate every measure placement (via `search-workbook-fields` for shelf placements), every date pill (via `get-xml` (`kind: worksheet`)), and every text object with a font declaration (via `get-xml` (`kind: worksheet` or `kind: dashboard`)). Multi-DS workbooks inventory per DS.
  - **Reading order (fixed).** Worksheets in `get-sheets` order; within a worksheet, Rows, then Columns, then the Marks card, then the worksheet's title, axis and tooltip text. Dashboards follow, in `get-sheets` order, with text objects in XML order. Every list in the report and every tie-break uses this order.
  - **Data app sheets.** Leave any measure placement or date pill on a data app sheet out of the inventory, `placement_counts` and baselines; inventory its title and text elements as usual. An extension zone is not a text object (`skill-expertise/data_apps.md`).
- **Phase 2 Extract Format Strings.** For each measure placement, capture the explicit format from the worksheet XML's style rules (`text-format` values; see `skill-expertise/drift_catalog.md`) and, if there is none, the inherited value from the field's `default-format`. For each date pill, capture the date-format string and the pill's date level. For each text object, capture font family and font size. A format string the rules can't parse is recorded raw as `unparsed` (see Error Handling).
- **Phase 3 Detect Drift.** Compare format strings within each drift type per the classification rules in `skill-expertise/drift_catalog.md`, against the baseline set by HC#11 (user-named standard, else the most frequent explicit format, ties broken by reading order). Format strings that differ from the baseline fire the drift rule.
- **Phase 4 Assemble Report.** Group findings by drift type (Currency, Decimals, Date, Separator, Font Family, Font Size, Negative Treatment) and severity (Warning, Info; no catalog rule produces Blocking). Every finding includes a Desktop-fix instruction and the format to standardize to (the baseline). Report shape follows `skill-expertise/report_template.md`.
- **Phase 5 Deliver.** Compact chat summary first (drift-type counts + top 3 findings + standardize-to line). Emit `format_drift_report/1` to session context every run, whether or not a file is written. Offer to write the full report to Downloads (`.md` or `.txt`). Close by offering a scoped re-run (only the drift types or worksheets the user says they fixed) once they've made changes.

## The 7-Drift Catalog

Full detail lives in `skill-expertise/drift_catalog.md`. Summary:

1. **F-CURRENCY-01 Currency-Symbol Mismatch.** Measures within the same DS use inconsistent currency symbols ($, €, £, ¥, etc.) or mix formatted-currency with plain-number formatting.
2. **F-DECIMAL-02 Decimal-Places Mismatch.** Same measure appears with different decimal-place formats across worksheets (SUM(Sales) shows as $1,234 on one sheet and $1,234.56 on another).
3. **F-DATE-03 Date-Format Mismatch.** Same date field renders with different format strings across worksheets (MM/DD/YYYY on one, DD-MMM-YYYY on another, YYYY-MM-DD on a third).
4. **F-SEPARATOR-04 Thousands-Separator Mismatch.** Same measure uses inconsistent thousands separators (1,234 vs 1234 vs 1 234 vs 1.234).
5. **F-FONT-FAMILY-05 Font-Family Drift.** Multiple font families used across text objects, axis labels, tooltips, or worksheet titles without a stated design rationale.
6. **F-FONT-SIZE-06 Font-Size Drift.** Font sizes vary across similar text elements (worksheet titles at 12pt on some sheets and 14pt on others; tooltip labels at 9pt vs 11pt).
7. **F-NEGATIVE-07 Negative-Number-Treatment Drift.** Negative numbers rendered inconsistently (parentheses `(1,234)` vs minus-sign `-1,234`), read from the negative section of the format string. Color isn't part of a Tableau number format.

**Data app sheets:** F-CURRENCY-01 through F-SEPARATOR-04 and F-NEGATIVE-07 are not applicable (no shelf placements to compare; the app formats its own numbers and dates). F-FONT-FAMILY-05 and F-FONT-SIZE-06 still check the title and any text the XML holds. On "content not readable" sheets these are not checked and the run is Partial.

## Hard Constraints

**HC#1 Read-only always.** Never invoke `author-calc`, `bind-template`, `build-and-apply-worksheet`, or any mutating tool. Every finding is a Desktop-fix instruction the user applies manually via right-click > Format > select field/axis/tooltip > adjust.

**HC#2 One workbook per run.** Multi-workbook audits are refused. Users invoke separately per workbook.

**HC#3 Bulk-action refusal.** If the user asks to fix all format drift or align every currency symbol, refuse and route: format changes are Desktop-manual per HC#1.

**HC#4 No fabricated findings.** Every finding cites a specific drift-catalog rule ID (F-CURRENCY-01 through F-NEGATIVE-07) with the specific format strings that differ. If a format string cannot be read (e.g., `get-xml` (`kind: worksheet`) fails on a dashboard-bound sheet), flag UNSCANNED with `reason: fallback_unavailable`.

**HC#5 User-named-drift-type wins.** If the user asks for just check the date-format drift or audit only currency symbols, run only the specified drift type and skip the rest.

**HC#6 Never localize.** Locale-fragility (regional date-format collisions, hard-coded currency for global audiences) routes to i18n-scanner. Drift Scanner treats format strings as-authored, not as-locale-appropriate.

**HC#7 Sentinel discipline.** Use `null`, `[]`, `unscanned` for missing data. Never blank fields in the handoff schema.

**HC#8 Refuse to fabricate.** If the V-gate cannot pass after one retry, refuse delivery and diagnose. Never fake a V-gate pass.

**HC#9 Partial-info handling.** If the ask includes partial context (audit format drift but skip the fonts), deliver on the specified drift types and note which were skipped.

**HC#10 Adjacent-skill routing.** Text-copy correctness routes to `desktop-spellcheck`. Locale fragility routes to `i18n-scanner`. Dashboard assembly hygiene routes to `dashboard-preflight`. Chart-type selection routes to `chart-swap-advisor`.

**HC#11 Baseline classification.** For each measure (or date field and level) within a DS scope, or each font category at workbook scope, the baseline is, in this order: (1) a standard the user names ("use `$#,##0.00` as the standard for Sales", "titles should be 14pt"); (2) otherwise the most frequent explicit format among its placements; (3) on a tie, the tied format seen first in the Phase 1 reading order. Inherited defaults never become the baseline while an explicit override exists. Record the rule used (`user_named`, `most_frequent`, `tie_reading_order`) with each baseline. Format strings that differ fire the drift rule. Never invent a synthetic baseline; every baseline is a format observed in the workbook or named by the user.

**HC#12 Cross-DS drift: one rule.** Same measure name across different data sources with different formats is Info when the workbook contains rationale text, and Warning when it doesn't. Rationale text means a worksheet caption, dashboard title or dashboard text object that explains the difference (for example "figures in local currency", a currency or region label). Multi-currency reporting is a legitimate use case; drift within one DS is not.

## Common Mistakes

Behaviors this skill must never exhibit, even under user pressure:

1. **Inferring drift from field name alone.** Two measures named Sales on different worksheets are not automatically a mismatch; read the actual format strings from XML. Names are user-authored and unreliable.
2. **Fabricating a drift finding to fill an empty severity band.** If a severity section is empty, render `_None._`. Never invent a fake drift finding.
3. **Rewriting the drift catalog mid-run.** The 7-drift catalog and severity assignments are locked in `skill-expertise/drift_catalog.md`.
4. **Silently skipping placements that fail `get-xml` (`kind: worksheet`).** Every placement identified in Phase 1 must appear in the report, even if downstream format-string extraction fails. Missing placements are UNSCANNED, not omitted.
5. **Applying a fix in Desktop.** All findings are Desktop-manual per HC#1. Never invoke `author-calc`, `bind-template`, or any mutating tool.
6. **Confusing legitimate multi-currency reporting with drift.** Cross-DS format differences with rationale text in the workbook are Info-tier, not Warning per HC#12.
7. **Treating font-family drift as always-Warning.** Two font families for the same element category (e.g., Tableau Light for KPIs vs Tableau Book for body text) is a legitimate design choice when documented. Undocumented drift is the Warning case.
8. **Treating a data app sheet as empty or guessing its formats.** Never call a data app sheet empty or unformatted because it has no shelf fields, never compare or baseline formats inside an app, and never say how it will render (`skill-expertise/data_apps.md`).

## Validation Gate (4-Check Read-Only)

**V1 Format-String Completeness.** Every measure placement, date pill, and text object identified in Phase 1 has a resolved format string in Phase 2 (or sentinel `unscanned` with rationale). No placements silently omitted.

**V2 Drift-Catalog Match.** Every finding references a specific catalog rule ID (F-CURRENCY-01 through F-NEGATIVE-07) with the two-or-more differing format strings that fired the rule.

**V3 Handoff Completeness.** Every field in `format_drift_report/1` populated per `skill-expertise/handoff_schema.md`. Sentinel values acceptable per HC#7.

**V4 Explicit-Override and Count Check.** Every finding includes at least one explicit override (not an inherited default) among its differing format strings, per the inherited-vs-explicit rule in `skill-expertise/drift_catalog.md`; and the `findings_by_drift_type` counts add up to the number of findings, as do the severity counts.

Any V-gate failure blocks delivery per HC#8. Fail-open is NOT applied since the skill is read-only.

## Tool Sequence

Locked sequence to minimize latency and honor tool dependencies.

- **Phase 0.** Reuse session-context `get-sheets` if available. Otherwise, call `get-sheets` + `get-datasources` in parallel.
- **Phase 0a.** `get-workbook-extensions` once, in parallel with the Phase 0 calls: which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address (`skill-expertise/data_apps.md`). If it is unavailable or fails twice, use rung 2 of detection.
- **Phase 1.** `list-available-fields` (verbosity: full) per DS in parallel. `search-workbook-fields` for shelf placements per measure. Batch worksheet XML reads (`get-xml` (`kind: worksheet`)) in groups of ~10; for workbooks with 30+ worksheets, give one short progress note per batch of 10, no more.
- **Phase 2.** Extract format strings from Phase 1 XML in memory. No additional tool calls.
- **Phase 3-4.** In-memory drift detection and assembly. No tool calls.
- **Phase 5.** No tool calls unless file-write opted in.

**Batching rules.**

- Never call `get-sheets` twice per run.
- Never call `list-available-fields` twice per DS unless truncated.
- `get-xml` (`kind: worksheet`) called once per worksheet. Reuse session-context reads from prior skills.
- `resolve-field` only when a fields DS scope is ambiguous.

**Early-exit condition.** If Phase 1 inventory returns zero measure placements AND zero date pills AND zero text objects, skip Phases 2-4, deliver no formattable elements in this workbook report. If the workbook has data apps, say instead that their formats live inside the apps and weren't scanned; never call it a workbook with nothing to format.

## Handoff Contract

Emits `format_drift_report/1` per `skill-expertise/handoff_schema.md`. Consumed by:

- **publish-readiness.** Format drift counts inform pre-publish hygiene summary.
- **workbook-auditor.** Format-drift findings enrich change digests when the user aligns formats.
- **i18n-scanner.** Format drift findings that overlap with locale patterns are noted (e.g., `$` symbol at the currency drift level is a candidate locale finding).

## Known Limitations

- `get-xml` (`kind: worksheet`) reliability on dashboard-bound populated sheets (platform gap). Fallback: use `list-available-fields` metadata (limited format-string surface). Placements flagged UNSCANNED when fallback fails.
- Cannot detect rendered visual differences that are not encoded in the format string (e.g., a locale override at render time).
- Cannot detect font drift on chart marks (mark labels vs. axis labels) when the underlying mark type doesnt expose font attributes in XML.
- One workbook per run. Batching refused per HC#3.

## Error Handling

| Failure | Response |
|---|---|
| `get-sheets` fails | Report tool failure, ask user to reopen workbook. Do not proceed. |
| `list-available-fields` fails | Retry once. If still failing, refuse delivery and diagnose. Do not partially inventory. |
| `get-xml` (`kind: worksheet`) fails on dashboard-bound sheet | Fallback to `list-available-fields` metadata. Flag partial placements as UNSCANNED with `reason: fallback_unavailable`. |
| `get-xml` (`kind: dashboard`) fails | Flag dashboard-level text-object findings as UNSCANNED. Continue with worksheet-level checks. |
| A format string is custom or can't be parsed by the drift catalog rules | Record the raw string, mark the placement `unparsed` (listed in `unscanned_placements` with `reason: unparsed_format`), leave it out of the baseline, and continue. Never guess its symbol, decimals or separator. |
| `search-workbook-fields` fails | Flag shelf-placement-count findings as UNSCANNED. Continue with format-string audit on any placements found via `get-xml` (`kind: worksheet`) direct reads. |
| Datasource disconnects mid-run | Flag every check depending on that DS as UNSCANNED with `reason: tool_failure`. Continue with DS-independent checks (font drift). |
| Field-level permission denial (RLS) blocks a measure | Flag the specific placement UNSCANNED with `reason: fallback_unavailable`. Never treat as absence. |
| Workbook has zero measure placements AND zero date pills AND zero text objects | Report no formattable elements in this workbook. Suggest viz-planner or worksheet-builder. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of detection (the Phase 1 worksheet XML) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (Partial verdict, named in `notes`), never empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it on the Data apps line as "sheet not identified", and mark the number and date checks on every shelf-less sheet as not checked (Partial). |
| A worksheet has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. The usual rules apply. |
| User asks to align formats automatically | Refuse per HC#1 and HC#3. Route to Desktop UI (Format pane) with the list of drift findings. |
| User asks about color palette drift | Refuse per HC#10 and the scope note (palette checks were dropped by choice). |
| User names a house standard ("use this format as the standard") | Use it as the baseline for that measure or font category per HC#11, record `user_named`, and re-evaluate only the affected drift type. |
| User asks about text spelling | Refuse per HC#10. Route to desktop-spellcheck. |
| User asks about locale fragility | Refuse per HC#10. Route to i18n-scanner. |

## Examples

**Example 1: Clean workbook.** User: Check my formatting. Agent inventories 45 measure placements, 12 date pills, 28 text objects across 3 data sources. All format strings within each drift category align. Reports 0 Warning, 0 Info. Format-string consistency across all 3 data sources and 8 worksheets. Emits handoff.

**Example 2: Currency-symbol drift.** User: Are my numbers consistent? Agent finds SUM(Sales) formatted as `$#,##0` on one worksheet and `#,##0` (no currency) on another within the same DS. Reports F-CURRENCY-01 Warning with the two format strings and the Desktop-fix: Right-click SUM(Sales) on the affected worksheet > Format > Numbers > Currency (Custom).

**Example 3: Cross-DS Info.** User: Format drift audit. Agent finds Sales measure formatted as `$#,##0` in USD DS and `€#,##0` in EUR DS, and a dashboard text object reads "Figures in local currency". Reports F-CURRENCY-01 Info (not Warning) per HC#12: multi-DS currency difference with rationale text, consistent with legitimate multi-currency reporting. Without that text, the same difference would be a Warning.

**Example 4: Bulk-action refusal.** User: Fix all format drift. Agent refuses per HC#1 and HC#3: Format changes are Desktop-manual. I can list every drift finding with the specific right-click > Format path, and you apply each in Desktop. Want the full list?

**Example 5: Scoped audit (HC#5).** User: Just check the date formats. Agent runs F-DATE-03 only, reports drift findings for date pills only, notes in the handoff that other drift types were skipped by user request.

## Relationship to Other Skills

- **Peer to desktop-spellcheck.** Spellcheck owns text-copy correctness. Format Drift Scanner owns format-string consistency.
- **Peer to i18n-scanner.** i18n-scanner owns locale-fragility. Format Drift Scanner owns cross-worksheet drift regardless of locale.
- **Upstream of publish-readiness.** Drift findings inform pre-publish hygiene.
- **Adjacent to dashboard-preflight.** Preflight owns assembly hygiene. Drift Scanner owns format-string hygiene.
- **Never overlaps with data-quality-review, data-scribe, calc-family, or worksheet-builder.**

## MCP Skill Mapping

Desktop-native. No MCP dependency.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before Phase 1, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (number and date drift on the app, formats inside it), keep what still works (title fonts, dashboard text objects, other sheets), say what wasn't scanned, never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

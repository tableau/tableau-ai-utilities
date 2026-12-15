---
name: workbook-summary-onepager
description: "Use when the user says 'Summarize this workbook', 'one-pager please', 'stakeholder summary', 'hand off this workbook'. Writes a one-page summary for someone who won't open Desktop: what it shows, key metrics, data sources, dashboards, and known limits. Read-only."
---

# Workbook Summary Onepager

## When to use (full trigger detail)

Produce a single-page onepager summarizing a Tableau workbook for handoff to a stakeholder who wont open Desktop. Five locked sections. what this workbook shows (plain language), key metrics defined (calc-family), data sources used (data-and-model), dashboards included (build-and-design), known limitations (author-declared or empty-state). Read-only. Opportunistically consumes calc-documenter, data-model-documenter, and dashboard-caption-audit handoffs when available in session context; local-extract fallback otherwise with formula-hash and workbook-fingerprint staleness detection per HC#13. Two-tier delivery. compact Tier A chat summary plus opt-in Tier B file save as .md or .txt per HC#10 and HC#15. Trigger with summarize this workbook, one-pager please, workbook onepager, stakeholder summary, workbook-summary-onepager, hand off this workbook. Do NOT trigger on. exporting a live-data snapshot (out of scope, structural summary only), rewriting or editing the workbook based on the summary (route to calc-writer or viz-planner), multi-workbook batch summary (out of scope), auditing dashboard tab order or print layout (route to dashboard-tab-order or dashboard-print-check), a plain-language version of one dashboard for a non-technical reader (route to stakeholder-translator), a field-level data dictionary (route to data-scribe), or explaining how one sheet or dashboard works (route to logic-explainer).

## Purpose

Produce a single-page onepager summarizing a Tableau workbook for a stakeholder who will not open Desktop. Five locked sections aggregated from upstream handoffs (calc-documenter, data-model-documenter, dashboard-caption-audit) when available in session context; local-extract fallback otherwise. Read-only. File-write only for the onepager artifact. Every section cites its signal source per HC#5 so the reader can trace where each fact came from.

## Trigger Conditions

- summarize this workbook
- one-pager please
- workbook onepager
- stakeholder summary
- workbook-summary-onepager
- hand off this workbook
- give me a workbook summary
- write up this workbook for a colleague

## Do NOT Trigger On

- Live-data snapshot (query workbook for current metric values) → out of scope. Summary is structural, not data-content.
- Rewriting or editing the workbook based on the summary → route to `calc-writer` or `viz-planner`.
- Multi-workbook batch summary → out of scope. One workbook per run.
- Auditing dashboard tab order → route to `dashboard-tab-order`.
- Auditing dashboard print layout → route to `dashboard-print-check`.
- Grading the workbook design → route to `viz-critique-pro-studio`.
- Documenting every calc in detail → route to `calc-documenter` for the full dictionary.
- Explaining a single specific calc in plain language → route to `calc-explainer`.
- Translating one dashboard for my VP / a plain-language version for a non-analyst → route to `stakeholder-translator`.
- Data dictionary / what do these fields mean → route to `data-scribe`.
- Explaining how this sheet or dashboard works (filters, calcs, actions) → route to `logic-explainer`.

## Scope Boundaries

- **IN.** One workbook per run. Read-only. Five-section locked catalog. Opportunistic handoff consumption from `calc_documentation/1`, `data_model_documentation/1`, and `caption_audit_report/1` when in session context. Local-extract fallback via `list-available-fields`, `get-sheets`, `get-datasources`, `get-xml` (`kind: none`, `kind: worksheet` or `kind: dashboard`). `signal_source` labeled per section (`handoff`, `local_extract` or `empty_state`). Handoff staleness detection per HC#13 (portfolio-wide HC#15). Two-tier delivery: compact Tier A chat + opt-in Tier B file save as `.md` or `.txt`.
- **OUT.** Any workbook mutation. Live-data snapshot (queries for current metric values). Multi-workbook runs. PDF or DOCX output (`.md` and `.txt` only). Rewriting content the author declared (author text preserved verbatim per HC#6).
- **OUT, with routes.** A plain-language page about one dashboard for a non-technical reader → `stakeholder-translator` (manual: describe what the dashboard answers in the Tier B file yourself). Field-by-field definitions → `data-scribe` (manual: Data pane, right-click a field > Describe). How one sheet or dashboard's filters, calcs and actions work together → `logic-explainer` (manual: open the sheet and review its Filters shelf and calc formulas). If the peer skill isn't installed, give the manual step only.

## The 5-Section Onepager Catalog (Locked)

Every section is populated from upstream handoff, local extract, or an empty-state prose fallback. No section is silently omitted. Full detection criteria and worked examples in `skill-expertise/section_catalog.md`.

| # | Section | Signal source preference | Required |
|---|---|---|---|
| 1 | What this workbook shows | Author text in the workbook (a text zone on a dashboard named About / Read Me, from `get-xml` `kind: dashboard`), quoted verbatim; else the fixed dashboard-title template | Yes |
| 2 | Key metrics defined | `calc_documentation/1` handoff → top 5 most-referenced calcs. Else a data-scribe metric dictionary for definitions. Local-extract fallback: `list-available-fields` on the primary datasource, ranked by worksheet usage. | Yes |
| 3 | Data sources used | `data_model_documentation/1` handoff → per-DS summary with row count and relationship shape. Local-extract fallback: `get-sheets` datasource enumeration plus `get-datasources` connection type. | Yes |
| 4 | Dashboards included | `caption_audit_report/1` handoff → dashboard names with title/caption presence flags. Local-extract fallback: `get-sheets` dashboard enumeration. Worksheet-only workbooks list worksheets instead. | Yes |
| 5 | Known limitations | A text zone or worksheet caption starting with Known limitations: / Limitations: (or a variant heading in `section_catalog.md`), else empty-state prose (No known limitations documented in the workbook.) | Yes |

Tableau Desktop has no workbook-level description field (workbook descriptions exist only on Tableau Server/Cloud), so Sections 1 and 5 read author text from dashboard text zones and worksheet captions.

**No section omitted.** If a section cant be populated with real evidence, the skill renders an empty-state prose fallback rather than skipping the section per HC#3 and HC#11.

**Section ordering is locked** per HC#7. Same input produces byte-identical section ordering.

## Tools Used

| Phase | Tool | Purpose | Depends on |
|---|---|---|---|
| 0 | `get-sheets` | Workbook open check; sheet, dashboard and datasource names; workbook folder (`location`) | None |
| 0 | `get-workbook-extensions` | Called once, right after `get-sheets`: which worksheets are data apps and which dashboards hold extensions, and packaged or web address when the output says so (`skill-expertise/data_apps.md`, Detection) | `get-sheets` |
| 0-1 | `list-available-fields` | Calc count for the fingerprint; Section 2 calc list and formulas | `get-sheets` |
| 2 | `get-xml` (`kind: dashboard`) | One batched pass over dashboards: titles, text zones (Sections 1, 4, 5) | Dashboard list from `get-sheets` |
| 2 | `get-xml` (`kind: none`) | Whole-workbook read: which worksheets use each calc (Section 2 ranking), worksheet captions (Section 5), primary datasource | `get-sheets` |
| 2 | `get-datasources` | Connection type per datasource: live or extract, published when the result shows it (Section 3) | `get-sheets` |
| 5 | File write | Tier B only, after path and format confirmation (HC#10) | User confirmation |

## Workbook Fingerprint

The fingerprint is a plain string built from Phase 0-1 reads, used for HC#8 diff mode and HC#13 staleness: `sheets=<all sheet names, sorted ascending, joined by |>; datasources=<datasource names, sorted ascending, joined by |>; calcs=<calc count from list-available-fields>`. Same workbook state, same string. Any added, removed or renamed sheet or datasource, or a change in calc count, changes it.

## Override Points

Each override is optional; the default is shown in brackets.
- **Feature these metrics:** the user names calcs for Section 2 [top 5 by reference count]. Named calcs that don't resolve in `list-available-fields` are reported, not invented.
- **Hidden dashboards:** include or exclude [include, flagged hidden].
- **Wording:** non-technical or technical [non-technical: plain labels only; technical adds the `signal_source` and sentinel values to Tier A].

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open via `get-sheets`. If the call fails, returns no workbook, or the session is disconnected, stop and tell the user to confirm Tableau Studio is open with a workbook loaded — do not proceed to Phase 1 on an empty or failed inventory read. Ensure one workbook per run per HC#2. When local-extract falls back to `list-available-fields` (Section 2) and that call returns empty on a connected-but-broken datasource, retry once, then render Section 2 as Metric definitions could not be read this run (tool error) with `signal_source: empty_state` and reason `read_failed`. Never use the No calcs defined prose for a read failure. **Tiny-workbook fast path:** if `get-sheets` shows one sheet and `list-available-fields` shows no calcs, skip Phase 1 handoff discovery and the `get-xml` (`kind: none`) read; Section 2 renders its empty-state prose directly.
- **Phase 0a Data app detection.** Right after `get-sheets`, call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection). Rung 2 uses the worksheet entries in the Phase 2 `get-xml` (`kind: none`) read; on the tiny-workbook fast path, use rung 1 only. Mark each worksheet data app, possible data app, content not readable, or normal, and apply that file's table in every section. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, leave it out of Section 2's usage ranking, and name it in one line after Section 4.
- **Phase 1 Handoff Discovery.** Build the workbook fingerprint (see Workbook Fingerprint). Check session context for three upstream handoffs: `calc_documentation/1`, `data_model_documentation/1`, `caption_audit_report/1`. For each, verify workbook-fingerprint match against current state per HC#13 staleness detection. Populate `handoffs_available[]` with fresh handoffs; log stale or missing handoffs in `handoffs_missing[]`. Also look for a data-scribe metric dictionary: one produced earlier in this session, or `[datasource-name]_metric_dictionary.md` / `.txt` in the workbook's folder (from `get-sheets` `location`). **Reuse shortcut:** if a `workbook_summary/1` from earlier in this session has the same fingerprint and the same fresh-handoff set, set `diff_mode: reused_verbatim`, re-emit that summary and skip Phase 2 reads.
- **Phase 2 Section Population (numbered checklist).**
  1. Section 1 (What this workbook shows): issue one batched `get-xml` (`kind: dashboard`) pass over the dashboard list (not one call per dashboard) and reuse it for Sections 4 and 5. If a dashboard whose name contains About, Read Me or ReadMe (case-insensitive) has a text zone, quote its first text zone verbatim (HC#6). Else use the fixed template: `This workbook has N dashboards: A, B, C.` (dashboard titles, or names when there is no title, in the order `get-sheets` lists them; first 5 then `and N more`) followed by at most one sentence `It focuses on [shared theme of the titles].` Only name a theme that appears in the titles.
  2. Section 2 (Key metrics): if the user named metrics (Override Points), use those. Else, if `calc_documentation/1` handoff is fresh, extract top 5 most-referenced calcs from the reference graph. If missing/stale, local-extract the primary datasources calc list via `list-available-fields` and rank by the number of worksheets whose XML in the `get-xml` (`kind: none`) read references the calc (internal name or caption); ties name ascending. Label it: ranked by worksheet usage; run calc-documenter for reference-graph ranking. Primary datasource = the one with the most fields placed on worksheets; ties name ascending. If a data-scribe dictionary was found, use its one-line definitions for calcs that still exist, labeled as from the data dictionary. Add a review-before-handoff note listing any of the listed calcs that are used on a dashboard sheet and whose formula has no `//` comment. Data app and content-not-readable sheets have no shelf fields to read, so they are not counted in the ranking or the primary-datasource pick; the data app line says so, and a metric is never called unused because only an app may use it.
  3. Section 3 (Data sources): if `data_model_documentation/1` handoff is fresh, extract per-DS summary. If missing/stale, local-extract from `get-sheets` datasource enumeration with `row_count: unknown` sentinel, and read connection type from `get-datasources` (`row_count: live` for live connections; `source_type: published` only when the result shows it).
  4. Section 4 (Dashboards): if `caption_audit_report/1` handoff is fresh, extract dashboard names with title/caption presence flags. If missing/stale, local-extract dashboard names from `get-sheets` with `title_present: unknown` sentinels. Exclude hidden dashboards only if the user asked. Add a review-before-handoff note for any dashboard whose title is missing or a placeholder (title or name matches `^(Dashboard|Sheet|Story) \d+$`). If the workbook has no dashboards, list worksheets instead (see `section_catalog.md` Section 4). A data app sheet is described as a data app (custom extension) whose content isn't readable from the workbook, never as empty or simple; a dashboard with a dashboard extension is listed as usual. Add the data app line after Section 4 (`skill-expertise/data_apps.md`, What to tell the user).
  5. Section 5 (Known limitations): from the batched dashboard reads and the worksheet captions in the `get-xml` (`kind: none`) read, take any text zone or caption that starts with Known limitations: or Limitations: (or a variant heading in `section_catalog.md`), quoted verbatim. If none, render empty-state prose. Never add skill-inferred limitations here.
- **Phase 3 Signal-Source Attribution.** For each section, populate `signal_source: handoff | local_extract | empty_state`. HC#5 requires transparent attribution; user must be able to tell where each fact came from.
- **Phase 4 Validate.** Run the 5-check V-gate: section coverage, signal-source attribution, ordering determinism, handoff completeness, inventory match.
- **Phase 5 Deliver.** Two-tier: compact Tier A chat summary with all 5 sections in ~25 lines. Optional Tier B file save requires user path confirmation per HC#10 and format choice (`.md` or `.txt` only). Tier B branches: if a file already exists at the path, ask once: overwrite, or save as a new name (`_v2`, `_v3`); never overwrite silently. If the write fails, keep the Tier A summary in chat, say in plain words that the file was not saved and why, and offer another path.

## Hard Constraints

**HC#1 Read-only against the workbook always.** Never mutates. File-write only for the onepager artifact (Tier B).

**HC#2 One workbook per run.** Multi-workbook runs refused.

**HC#3 5-section coverage locked.** No section omitted, no fabricated section added. Every section renders content or an empty-state prose fallback.

**HC#4 Refuse to fabricate.** No inferred metrics, no guessed row counts, no invented author intent. Sentinels: `null`, `unknown`, empty-state prose.

**HC#5 Signal-source labeled per section.** Every section records `signal_source: handoff | local_extract | empty_state` in the `workbook_summary/1` YAML so attribution can be traced. Tier A states the same origin in plain words: handoff → From earlier documentation of this workbook; local_extract → From the workbook; empty_state → Not documented. Never render a fact without stating its origin.

**HC#6 Author text preserved verbatim.** If the workbook has author text (a dashboard text zone or a worksheet caption) used in a section, its quoted byte-identical. Skill supplements around author intent; never rewrites or paraphrases.

**HC#7 Ordering determinism** (portfolio-wide HC#14). Section order locked (Section 1 → Section 5). Same input produces identical section order and identical facts; Section 1 uses the fixed template when there is no author text.

**HC#8 Diff-mode transparency** (portfolio-wide HC#13). Repeat invocations against unchanged workbook + handoff state record `diff_mode: reused_verbatim` in the YAML and show Unchanged since the last summary in Tier A (targeted_rescan shows Updated since the last summary; fresh_scan shows nothing). Fresh-scan / reused-verbatim / targeted-rescan enum.

**HC#9 Handoff-or-local labeled.** Every handoff-consuming section records which handoffs were fresh, which were stale, and which fell back to local-extract. `handoffs_consumed[]` and `handoffs_missing[]` populated in the report metadata.

**HC#10 Never silent file write.** Tier B save requires user path confirmation AND format choice (`.md` or `.txt`). No default writes to Downloads.

**HC#11 Empty-state prose over blank sections.** When a section has no data (no calcs, no dashboards, no author-declared limitations), render explicit empty-state prose (No calcs defined in this workbook, No known limitations documented in the workbook) rather than a blank line.

**HC#12 Length cap.** Tier A output stays under 30 lines total across all 5 sections. Tier B is unbounded but structured per the same 5-section skeleton.

**HC#13 Handoff staleness detection required** (portfolio-wide HC#15). For each of the 3 upstream handoffs, verify workbook-fingerprint match against current state (fingerprint defined in Workbook Fingerprint). Mismatch forces local-extract fallback for that section. Fingerprint mechanism verified sound during dashboard-tab-order behavioral run.

**HC#14 Reference-file grounding.** All 5 sections cite their detection criteria and worked examples in `skill-expertise/section_catalog.md`. Skill cites the reference file when a user challenges section content.

**HC#15 File format lock.** Tier B supports `.md` or `.txt` only. If user requests an unsupported format, skill refuses with a route to convert `.md` externally.

**HC#16 Wide-workbook scale handling.** For workbooks with 50+ calcs or 10+ dashboards, skill emits a wide-workbook-notice in Tier A (this workbook has N calcs and M dashboards; Section 2 truncates to top 5 by reference count, Section 4 truncates to top 10 dashboards, full list lands in Tier B). Truncation applies to Tier A only; Tier B is unbounded. **Very-wide tier** (200+ calcs or 30+ dashboards): read dashboards with `get-xml` (`kind: dashboard`) in batches of 10 with a one-line progress note per batch (Read dashboards 11-20 of 34), and if the `get-xml` (`kind: none`) read fails or comes back truncated, rank Section 2 by name ascending and label it. **Tiny tier** (one sheet, no calcs): Phase 0 fast path.

## Validation Gate (5-Check)

- **V1 Section Coverage.** All 5 sections rendered in locked order.
- **V2 Signal-Source Attribution.** Every section has `signal_source` populated per HC#5.
- **V3 Ordering Determinism.** Same workbook + same handoff state → identical section order and identical facts per HC#7.
- **V4 Handoff Completeness.** `handoffs_consumed[]` and `handoffs_missing[]` populated. Fingerprint match verified for every consumed handoff.
- **V5 Inventory Match.** The dashboard count and datasource count in the output equal the `get-sheets` inventory (minus hidden dashboards only if the user excluded them), and every metric named in Section 2 resolves in `list-available-fields`. Fail: fix the section from the inventory before delivery.

## Two-Tier Delivery

**Tier A (chat).** Compact 5-section summary in ~25 lines total. Plain labels only (HC#5): no `signal_source`, `diff_mode` or sentinel values unless the user chose technical wording. Sentinels render as: `row_count: unknown` → Row count not available; `row_count: live` → Live connection, row count not read; `title_present: unknown` → Title not checked.

Template:

```
**Workbook Summary Onepager: {workbook_name}**
{Unchanged since the last summary | Updated since the last summary | omit this line on a fresh scan}

**1. What this workbook shows.** ({plain origin}) {author text verbatim OR fixed template}
**2. Key metrics defined.** ({plain origin}) {top 5 calcs by reference count}
**3. Data sources used.** ({plain origin}) {datasource names with row-count / relationship-shape summary}
**4. Dashboards included.** ({plain origin}) {dashboard names with title/caption presence flags; review-before-handoff notes}
{Data app line, only when data apps or extensions were found: see skill-expertise/data_apps.md}
**5. Known limitations.** ({plain origin}) {author-declared limitations OR empty-state prose}

Save full onepager to file? (.md or .txt)
```

**Tier B (opt-in file save).** Full onepager `.md` (default) or `.txt` written to user-confirmed path per HC#10. Unbounded length; same 5-section skeleton. Includes the `workbook_summary/1` YAML block with `signal_source`, `diff_mode` and sentinel values (the only place they appear in the default wording). The YAML is shown in chat only when the user or a downstream skill asks for it.

Tier B `.md` skeleton (for `.txt`, same order with plain-text headings and `|`-separated rows):

```
# Workbook Summary: {workbook_name}
Prepared {date}. Source of each section is shown in brackets.

## 1. What this workbook shows
[{plain origin}] {author text verbatim OR fixed template}

## 2. Key metrics defined
| Metric | What it does | Used on |
|---|---|---|
| {calc name} | {definition or "Not documented"} | {N worksheets} |
{review-before-handoff note, if any}

## 3. Data sources used
| Data source | Connection | Rows | Shape |
|---|---|---|---|
| {name} | {Live / Extract / Published / Not available} | {N or Row count not available} | {relationship shape or Not documented} |

## 4. Dashboards included
{N} dashboards; {M} flagged for review before handoff.
| Dashboard | Title | Caption | Notes |
|---|---|---|---|
| {name} | {Yes / No / Not checked} | {Yes / No / Not checked} | {Hidden; review before handoff: placeholder title; has a dashboard extension} |
{data app line, if any}

## 5. Known limitations
[{plain origin}] {author text verbatim OR empty-state prose}

## Metadata (for other skills)
{workbook_summary/1 YAML}
```

Overflow: Tier B never truncates. When Section 4 has more than 25 dashboards, keep every row and put the count line above the table so the reader can scan it; flagged dashboards sort first, then the `get-sheets` order.

## Handoff Schema

Emits `workbook_summary/1`:

```yaml
workbook_summary:
  version: 1
  run_timestamp: <ISO 8601>
  workbook:
    name: <string>
    fingerprint: <string, per Workbook Fingerprint>
  diff_mode: <fresh_scan | reused_verbatim | targeted_rescan>
  handoffs_consumed:
    - schema: <calc_documentation/1 | data_model_documentation/1 | caption_audit_report/1>
      fresh: <boolean>
      fingerprint_match: <boolean>
  handoffs_missing: [<schema_name>]
  sections:
    - id: 1
      name: What this workbook shows
      signal_source: <handoff | local_extract | empty_state>
      content: <string>
    - id: 2
      name: Key metrics defined
      signal_source: <handoff | local_extract | empty_state>
      content: <string>
      metric_count: <int>
      truncation_applied: <boolean>
    - id: 3
      name: Data sources used
      signal_source: <handoff | local_extract | empty_state>
      content: <string>
    - id: 4
      name: Dashboards included
      signal_source: <handoff | local_extract | empty_state>
      content: <string>
      dashboard_count: <int>
      truncation_applied: <boolean>
    - id: 5
      name: Known limitations
      signal_source: <handoff | local_extract | empty_state>
      content: <string>
      author_declared: <boolean>
  tier_b_saved:
    path: <string|null>
    format: <md | txt | null>
  v_gate:
    v1_section_coverage: <pass|fail>
    v2_signal_source_attribution: <pass|fail>
    v3_ordering_determinism: <pass|fail>
    v4_handoff_completeness: <pass|fail>
    v5_inventory_match: <pass|fail>
```

Downstream consumers: `publish-readiness` (post-summary pre-publish sweep), `workbook-auditor` (summary delta across runs).

## Common Mistakes (Anti-Patterns)

- **Fabricating row counts or metric values.** When `data_model_documentation/1` handoff is missing, emit `row_count: unknown` sentinel. Never guess.
- **Silently omitting a section.** HC#3 requires all 5 sections rendered. Empty-state prose per HC#11 for sections with no data.
- **Rewriting author text.** HC#6 preserves author intent verbatim. Skill supplements around it; never paraphrases.
- **Showing internal labels to a stakeholder.** Tier A uses plain labels (HC#5); `signal_source`, `diff_mode` and sentinel values stay in the YAML unless the user chose technical wording.
- **Auto-invoking calc-documenter / data-model-documenter / dashboard-caption-audit.** Opportunistic consumption per HC#9; never chains-call upstream skills. User runs upstream skills separately if fresh handoffs are wanted.
- **Silent file write on Tier B save.** HC#10 requires path confirmation and format choice (`.md` or `.txt` only).
- **Requesting unsupported output format.** PDF, DOCX, HTML refused per HC#15. Route to external converter.
- **Ignoring handoff staleness.** HC#13 requires fingerprint verification. Stale handoff forces local-extract fallback, never silent stale-data rendering.
- **Calling a data app sheet empty, simple or unused.** It has no shelf fields to read. Describe it as a data app (custom extension) whose content isn't readable from the workbook, and never guess what it shows or how it renders (`skill-expertise/data_apps.md`).

## Adjacent-Skill Routing

- **Upstream opportunistic:** `calc-documenter` (produces `calc_documentation/1`), `data-model-documenter` (produces `data_model_documentation/1`), `dashboard-caption-audit` (produces `caption_audit_report/1`).
- **Downstream opt-in:** `publish-readiness` (post-summary pre-publish sweep), `workbook-auditor` (summary delta tracking).
- **Refusal routes:** live-data snapshot → out of scope; workbook rewrites → `calc-writer` / `viz-planner`; tab-order audit → `dashboard-tab-order`; print-layout audit → `dashboard-print-check`; dashboard design scoring → `viz-critique-pro-studio`; one-dashboard plain-language page → `stakeholder-translator`; data dictionary → `data-scribe`; how one sheet works → `logic-explainer`.

## Known Limitations

- **Live-data snapshot out of scope.** Summary is structural, not data-content. Section 2 lists metric definitions; not their current values.
- Supports `.md` and `.txt` only per HC#15.
- **No workbook-level description in Desktop.** Workbook descriptions exist only on Tableau Server/Cloud, so they are never read. Sections 1 and 5 use dashboard text zones and worksheet captions; Section 1 falls back to the dashboard-title template when there is no About / Read Me text.
- **`get-xml` (`kind: worksheet`) reliability gap on dashboard-bound sheets**. Section 4 dashboard enumeration may hit unreadable dashboards; skill emits `unknown` sentinel for those dashboards per HC#4.

## Error Handling

| Failure | What to do |
|---|---|
| Tier B file already exists at the chosen path | Ask once: overwrite, or save as `_v2` (then `_v3`). Never overwrite silently. |
| Tier B write fails (permission, bad path, disk) | Keep the Tier A summary in chat. Say the file was not saved and why in plain words; offer another path. |
| A Desktop dialog is open and tool calls hang or fail | Stop calling tools. Ask the user to dismiss the dialog in Desktop, then resume at the phase in progress. |
| `get-xml` (`kind: dashboard`) fails on every dashboard | Section 4 lists names from `get-sheets` with Title not checked, plus `Titles could not be read for N of N dashboards`. Section 1 uses the template with dashboard names. Mark the run Partial. |
| `get-xml` (`kind: none`) fails or is truncated | Section 2 ranks by name ascending, labeled; Section 5 uses dashboard text zones only and says worksheet captions were not checked. |
| `get-datasources` fails | Section 3 shows Connection: Not available for each datasource. |
| A named override metric doesn't resolve | List it as Not found in this workbook; never invent a definition. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (worksheet entries in the `get-xml` (`kind: none`) read) and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" and list them on the Partial line; never call them empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it in the data app line as "sheet not identified", and mark every shelf-less sheet as not checked for Section 2's usage ranking (Partial line). |
| A worksheet's XML has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it: listed by name, and zero worksheet usage in Section 2's ranking. |
- **DPC-style aspect-ratio and orientation properties are out of scope.** Section 4 lists dashboards by name and caption presence; layout details defer to `dashboard-print-check`.
- **`resolve-field` case-sensitivity concern** (a known platform gap, shared with calc-family skills). Section 2 metric-ranking uses handoff data preferentially to avoid triggering this gap.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before Section 2 ranks metrics: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (usage ranking for app sheets), keep what still works (names, titles, captions, dashboard membership), say what wasn't checked, and never guess. Data app sheets skipped by design don't make the run Partial; content-not-readable sheets do.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

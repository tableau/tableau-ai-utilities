---
name: extract-optimizer
description: "Use when the user says 'Why is my extract so slow?', 'why is my extract so big?', 'optimize this extract', 'set up incremental refresh'. Reviews extract settings (incremental key, aggregation, hidden fields, extract filters) and recommends changes with expected impact. Advisory only. Not for dashboard speed (workbook-optimizer)."
---

# Extract Optimizer

## When to use (full trigger detail)

Advise on Tableau extract configuration for refresh speed and storage efficiency. Audits four locked dimensions (D1 Incremental Refresh Key, D2 Aggregation, D3 Hidden-Field Pruning, D4 Filter-at-Extract) with quantified impact per recommendation. Advisory-only. Refuses live-connection sources with a create an extract first message. Triggers on optimize this extract, extract settings, extract configuration audit, why is my extract so slow, why is my extract so big, incremental refresh setup, should I aggregate, extract tuning. Do NOT trigger for connection setup (use data-source-connector), Server/Cloud publishing (out of scope), calc perf (use calc-optimizer), dashboard or workbook performance (use the built-in workbook-optimizer), or cross-workbook hygiene (use publish-readiness).

## Purpose

Advise on Tableau extract configuration for refresh speed and storage efficiency. Extracts are configured once at setup and rarely revisited, so misconfigurations accumulate silently as extracts grow. Audits four dimensions, quantifies impact, and produces Desktop UI instructions for every recommendation.

## Trigger Conditions

optimize this extract, extract settings, extract configuration audit, why is my extract so slow to refresh, why is my extract so big, incremental refresh setup, should I aggregate this extract, extract tuning, help me tune my extract.

Do NOT trigger on: connection setup (`data-source-connector`); publishing to Server/Cloud (out of scope); data-quality issues (`data-quality-review`); pre-publish hygiene (`publish-readiness`); calc-level perf (`calc-optimizer`); dashboard or workbook performance (the built-in `workbook-optimizer`).

## Scope Boundaries

- IN: four-dimension audit of every extract in the workbook (D1 Incremental Refresh Key, D2 Aggregation, D3 Hidden-Field Pruning, D4 Filter-at-Extract). Quantified impact (rows removed, fields pruned, filter-scope narrowing). Severity-tiered findings.
- OUT: connection or auth setup (`data-source-connector`); Server/Cloud extract publishing (out of scope); Performance Recorder analysis (Desktop-only, no MCP tool); calc-level perf (`calc-optimizer`); dashboard or workbook performance (the built-in `workbook-optimizer`); cross-workbook hygiene (`publish-readiness`); mutating extract settings (Desktop UI only).

### Edge-Case Boundaries

| Edge Case | Handling |
|---|---|
| Live connection (no extract) | HC#4 refusal. Create an extract first, then re-invoke. |
| Cross-DS extract behavior | Refuse. |
| Federated sources (multi-source extracts) | Refuse. |
| Extract file corruption (post-refresh) | Refuse: extract file appears corrupted; re-refresh from Data → Extract → Refresh. Detection: only when the user reports it or a tool error names the extract file as unreadable; this skill does not probe for corruption. |
| Refresh currently in progress | Wait or refuse: extract refresh in progress; re-invoke after refresh completes. Detection: only when the user says so or a tool call reports the data source is busy refreshing. |
| Published data source with an extract | The extract and its settings live on the published copy on Tableau Server or Cloud, not in this workbook, so this Desktop audit cannot read or change them. Say so, and point the user to the data source's owner (Server/Cloud is out of scope). |
| Connector-specific push-down (Snowflake, BigQuery) | Report standard four-dimension audit. |
| Sample size below 1,000 rows per extract | Report findings; flag quantified impacts as unverified: sample size below reliable threshold. |
| Wide extract (>200 fields) | Run as usual; list D3 candidates grouped by table, with the overflow rule in `output_template.md`. |
| Very large extract (>100M rows, from the first row count) | Before the remaining `get-summary-data` counts, tell the user in one line that each count runs against an extract of that size and may take a while, then continue. |

## Hard Constraints

- HC#1: Advisory-only. Zero mutating tool calls. Every fix is a Desktop UI instruction.
- HC#2: Four dimensions locked (D1-D4) in `skill-expertise/extract_dimensions.md`. Never invent a fifth.
- HC#3: Quantified impact required for every recommendation. Should improve performance hedging is banned.
- HC#4: Live-connection refusal. If the target has no extract, refuse with create an extract first, then re-invoke.
- HC#5: Batched inventory calls. Phase 1 batches all inventory tools; never re-call mid-workflow.
- HC#6: Refuse out-of-scope questions by exact slug.
- HC#7: Validation Gate before delivery. Every recommendation must pass V1 (D-ID cited), V2 (severity matches rubric), V3 (quantified impact present), V4 (evidence re-checked against the XML and calc reads).
- HC#8: Disagreement branch is scoped. Offer at most one alternate recommendation. Never chain a second alternate; route to Tableau docs.
- HC#9: Dimension precedence when multiple D-dimensions fire on same extract: D3 > D4 > D2 > D1. Higher precedence wins; lower still reports but flagged as secondary. Ties resolved by higher percent-reduction wins, then by D-precedence.

## Tools Used

- `get-datasources` — Phase 1 (batched inventory).
- `get-sheets` (`kind: worksheet`) — Phase 1 (sheet enumeration for field-placement + filter cross-reference).
- `get-sheets` (`kind: dashboard`) — Phase 1 (batched with worksheets).
- `list-available-fields` (verbosity: full) — Phase 1 (field inventory, calc detection, calc formulas for the D3 calc-reference check).
- `get-xml` (`kind: none`) — Phase 1b (whole workbook XML: the target data source's extract settings, i.e. refresh mode and incremental key if set, extract filters, aggregation, hidden fields).
- `get-xml` (`kind: worksheet`) — Phase 1 (per sheet: filters, shelves, encodings and tooltips, the evidence for D2, D3 and D4).
- `get-workbook-extensions` — Phase 1 (batched, once: which worksheets are data apps and which dashboards hold extensions, for Phase 1c; `skill-expertise/data_apps.md`).
- `get-summary-data` — Phase 2-5 (row-count + aggregation + filter-impact sampling).

Zero mutating tool calls. Zero file writes.

### Phase 1 Batching Order

Batch call sequence in this exact order (never mid-workflow re-call):

1. `get-datasources` (identifies extracts vs. live).
2. `get-sheets` (`kind: worksheet` or `kind: dashboard`; sheet inventory).
3. `list-available-fields` (verbosity: full) per data source.
4. `get-xml` (`kind: none`) once, for the extract settings (Phase 1b).
5. `get-xml` (`kind: worksheet`) for every worksheet from step 2 that uses the target data source, in batches of 10 sheets with an inline progress note per batch.
6. `get-workbook-extensions` once (data app detection, Phase 1c).

Sampling calls (`get-summary-data`) happen in Phase 2-5, one per dimension needing sample data, batched per field where possible.

## Sample-Size Reliability Threshold

Impact estimates are reliable when the sample includes at least **1,000 rows**. Below that threshold:

- Report findings using the locked severity rubric.
- Flag the quantified impact as **unverified: sample size below reliable threshold (1,000 rows).**
- Severity does not downgrade.

## Workflow Phases

1. **Phase 0 Intake.** Confirm target data source via `get-datasources`. If live connection, execute HC#4 refusal. **Early exit:** if the workbook has no extracts at all, report no extracts to audit and stop; skip every later phase. Then, in one line, state the defaults and proceed unless the user overrides them:
   - **Dimensions:** all four (D1-D4). The user may name a subset; dimensions not run render "Not run (user choice)." in their D-section.
   - **Severity cutoffs:** as in `extract_dimensions.md`. The user may give their own cutoffs; V2 then checks against those, and the Summary states them.
   - **Baseline numbers:** if the user states the current refresh time or extract file size, record them and express each impact against them (e.g., ~38% fewer fields, roughly 1.9 GB of today's 3 GB, with the D3 width caveat). Don't ask for them otherwise.
2. **Phase 1 Inventory.** Batch-call per Phase 1 Batching Order above. Never re-call mid-workflow.
3. **Phase 1b Extract Settings.** From the `get-xml` (`kind: none`) read, record for the target data source's extract: refresh mode (full or incremental, and the incremental key if set), existing extract filters, whether aggregation for visible dimensions is on, and hidden fields. Any setting the XML does not show is recorded as not shown in workbook XML; never guess it. Every finding cites the relevant current setting as evidence.
3a. **Phase 1c Data App Detection.** Before D2, D3 or D4 use any sheet, follow `skill-expertise/data_apps.md` (Detection): rung 1 uses the `get-workbook-extensions` result, rung 2 the Phase 1 `get-xml` (`kind: worksheet`) reads. Mark each worksheet data app, possible data app, content not readable, or normal, and note which data source each app reads (every audited data source if that isn't known). If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, leave it out of the D2 and D4 every-sheet comparisons, and add "may be used by data app "X"; check the app first" to every D2, D3 and D4 finding.
4. **Phase 2 D1 Incremental Refresh Key.** If Phase 1b shows incremental refresh already set, skip D1 sampling and render D1 as None, citing the current key. Otherwise identify candidate keys (datetime or bigint insert timestamps or sequences) via field scan; MIN/MAX sampling gives the range for the impact estimate but cannot prove a key only increases, so ask the user to confirm rows are only appended. If Phase 1b could not show the refresh mode, direct the user to verify current mode in Desktop before applying. Flag Warning if a strong candidate exists. Always include the caveat that incremental refresh does not pick up updated or deleted rows (see `extract_dimensions.md` D1).
5. **Phase 3 D2 Aggregation.** If row-level extract with every sheet aggregating on the same few dimensions (dimensions read from each sheet's `get-xml` shelves and encodings), recommend aggregation-on-extract with correct grain, with the non-additive caveat in `extract_dimensions.md` D2. Data app sheets are left out of "every sheet"; if an app reads this data source, add the data app line ("check the app before aggregating"). A sheet whose content isn't readable makes D2 partial.
6. **Phase 4 D3 Hidden-Field Pruning.** Cross-reference every field vs. sheet placement, using each sheet's `get-xml` (`kind: worksheet`) rows, columns, encodings, tooltips and filters. Fields never placed anywhere and not referenced by any calc formula (from `list-available-fields`, full verbosity, including calcs that are themselves referenced by placed calcs) become pruning candidates. Estimate file-size reduction. If a data app reads this data source, every candidate is "may be used by data app "X"; check the app before hiding", never just unused. A sheet whose content isn't readable makes D3 partial.
7. **Phase 5 D4 Filter-at-Extract.** Read every sheet's filters from its `get-xml` (`kind: worksheet`) read. Filters used on every sheet with the same value or range become filter-at-extract candidates; skip any that Phase 1b shows is already an extract filter. Report row-reduction estimate. Data app sheets are left out of "every sheet"; if an app reads this data source, add the data app line ("check the app before filtering"). A sheet whose content isn't readable makes D4 partial.
8. **Phase 5.5 Precedence Resolution.** When multiple D-dimensions fire on same extract, apply HC#9 precedence (D3 > D4 > D2 > D1). Higher precedence rendered primary; lower rendered secondary with precedence note. On tied percent-reduction, D-precedence breaks the tie.
9. **Phase 5.7 Validation Gate.** Before delivery, confirm all four:
   - **V1 D-ID citation.** Every finding cites a dimension ID (D1-D4). No unlabeled findings.
   - **V2 Severity match.** Every severity matches `impact_rubric.md` (or the user's stated cutoffs). No off-rubric severity.
   - **V3 Quantified impact.** Every recommendation cites a specific row/field/size number. No hedged language. A finding that can't be quantified is listed under Not Quantified, never dropped silently and never counted as clean.
   - **V4 Evidence re-check.** Every D3 candidate is confirmed absent from every calc formula in the `list-available-fields` read, and every D4 candidate filter is confirmed present, with the same value or range, on every sheet in the `get-xml` reads. A candidate that fails is removed. Data app sheets are not part of "every sheet" here (not applicable, not partial), and every D2, D3 and D4 finding on a data source a data app reads carries the data app line.
   Failing any gate blocks delivery until the finding is fixed, moved to Not Quantified, or removed.
10. **Phase 5.8 Disagreement Branch (conditional).** If user disputes a recommendation:
   - Offer one alternate (typically the next-highest-precedence dimensions fix).
   - If rejected, route to Tableaus extract configuration docs. Never a second alternate.
11. **Phase 6 Report Assembly.** Grouped by dimension, severity-ranked (Warning, then Note, then Info). Each finding: D-ID, evidence (including the current extract setting from Phase 1b), quantified impact, Desktop UI fix path, precedence note if secondary.
12. **Phase 7 Handoff.** Calc perf → `calc-optimizer`. Dashboard or workbook performance → the built-in `workbook-optimizer`. Full pre-ship → `publish-readiness`. Emit `extract_audit_handoff/1` YAML if downstream skill requested.

## Output Template

Every delivery follows `skill-expertise/output_template.md` (locked). Sections in fixed order: Summary, Findings by Dimension, Not Quantified, Handoff. Validation Gate failures block template rendering per templates fallback handling.

## Downstream Handoff Contract

Downstream skills may request `extract_audit_handoff/1`:

- `datasource_name` — the audited data source.
- `extracts` — array (one entry per extract found); each has `extract_name`, `findings` (D1-D4 with severity, quantified_impact_string, verified), `dimension_precedence_applied` (bool).
- `summary_counts` — `critical`, `warning`, `note`, `info` integer counts. `critical` is always 0 (no dimension defines a Critical tier); the key stays for schema compatibility.
- `verified` — true if all findings sample sizes ≥ 1000, false otherwise.
- `notes` — optional free text.

Downstream skills refuse unknown schema versions.

## Error Handling

| Situation | Response |
|---|---|
| Live connection, no extract | HC#4 refusal. Ask user to create extract first. |
| No extracts in workbook | Report cleanly: no extracts to audit. Stop after Phase 0 (early exit). |
| A tool call hangs with no response (`get-xml`, `get-summary-data` or another read) | Ask the user to check Desktop for an open dialog and dismiss it, then retry once. If it still hangs, mark the dimensions that needed that read as not audited: tool did not respond, and continue with the rest. |
| `get-xml` (`kind: none`) fails | Retry once. Then record every extract setting as not shown in workbook XML, keep the D1 instruction to verify refresh mode in Desktop, and continue. |
| `get-xml` (`kind: worksheet`) fails on a sheet | Retry once. Then mark D2, D3 and D4 partial (Partial: N of M sheets read) and never call a field unused or a filter shared on the strength of the sheets that were read. |
| Sampling returns zero rows | Report extract appears empty or disconnected. |
| Sampling partial (some fields returned, others failed) | Proceed with returned fields. Flag failed dimensions as sampling failed: not audited. |
| Multi-extract mid-audit failure | Complete audit on extracts that succeeded. Report failed extract separately. |
| Extract file corruption (the user reports it, or a tool error names the extract file as unreadable) | Refuse: extract file appears corrupted; re-refresh from Data → Extract → Refresh. |
| Refresh in progress (the user says so, or a tool call reports the data source is busy refreshing) | Refuse: extract refresh in progress; re-invoke after refresh completes. |
| Cross-DS or federated extracts | Refuse per Edge-Case Boundary. |
| Symptom outside D1-D4 | Say the symptom is outside this audit's four dimensions (D1-D4) and suggest Desktop's Performance Recorder (Help > Settings and Performance > Start Performance Recording) to find the cause. |
| User asks to modify extract settings | Refuse: Desktop UI action. Provide dialog paths. |
| Validation Gate fails V1 | Drop the unlabeled finding. |
| Validation Gate fails V2 | Recompute severity from rubric. |
| Validation Gate fails V3 | Do NOT deliver a hedged recommendation. List the dimension under 'Not quantified: sampling insufficient' with the extract name, so the user knows it wasn't checked. Never count it as clean. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (the Phase 1 sheet reads) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" and handle them like a sheet whose read failed (D2, D3 and D4 partial), never as empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name the extension in the Data apps line as "sheet not identified", add the data app line to every D2, D3 and D4 finding, and count every shelf-less sheet as not read (D2, D3 and D4 partial). |
| A sheet's XML reads fine but has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it; the usual D2, D3 and D4 rules apply. |

## Common Mistakes to Avoid

- Hedging impact (should improve performance). Quantify it, or list the dimension under Not Quantified.
- Running Performance Recorder-style analysis. Not available; stick to config audit.
- Drifting into calc, dashboard, or cross-workbook perf. Refuse and route.
- Overwriting a batched inventory. Batch once in Phase 1.
- Skipping the Validation Gate. Every finding must pass V1, V2, V3, V4.
- Calling a field unused when a calc references it. D3 candidates must be absent from every calc formula.
- Treating a data app sheet as empty, calling fields a data app may read unused, or guessing how an app renders. Data apps have no shelves; see `skill-expertise/data_apps.md`.
- Recommending incremental refresh without the updated/deleted rows caveat, or aggregation without the COUNTD/median/LOD caveat.
- Chaining alternates past the first. HC#8 caps at one.

## Known Limitations

- **Cannot run Performance Recorder.** Impact estimates from inventory, not measured latency.
- **Cannot see refresh-log history.** Cant diagnose historical events.
- **Row-reduction estimates for D4 depend on current filter values.** Actual reduction may vary as data grows.
- **Sample size below 1,000 rows flags impacts as unverified.**

## MCP Skill Mapping

No direct MCP equivalent. Desktop-agent-native extract-configuration skill.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before D2-D4 use any sheet: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply, keep what still works (D1, extract settings, every other sheet), say what wasn't checked, and never guess. Every extract change for a data source an app may read says "check the app first".
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

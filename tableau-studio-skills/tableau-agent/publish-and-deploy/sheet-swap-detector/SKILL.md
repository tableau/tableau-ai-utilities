---
name: sheet-swap-detector
description: "Use when the user says 'Duplicate worksheets', 'which sheets can I consolidate?', 'my worksheet list is a mess', 'redundant sheets'. Groups near-duplicate worksheets by type (filter, aggregation, sort, chart type, old version) and recommends how to consolidate each. Read-only. Not for orphan or empty sheets (worksheet-cleanup) or duplicate calcs (calc-hygiene-scan)."
---

# Tableau Sheet Swap Detector

Scans all worksheets in an open workbook, groups near-duplicates by field signature against a locked 5-cluster taxonomy, and recommends consolidation per cluster. Pairs with worksheet-cleanup (which handles orphans and empties) by owning the fuzzy-match duplicate-detection problem it does not cover.

## When to use (full trigger detail)

Find near-duplicate worksheets in a Tableau workbook and recommend consolidation. Scans all worksheets, groups fuzzy-match duplicates by field signature against a locked 5-cluster taxonomy (A filter variant, B aggregation variant, C sort variant, D chart-type variant, E deprecated version), reports clusters with per-cluster consolidation recommendation and numbered Desktop steps. Read-only. Trigger on "duplicate worksheets", "near-duplicate sheets", "which sheets can I consolidate", "my worksheet list is a mess", "redundant sheets", "cleanup duplicate views". Do NOT trigger for. orphan or empty sheets (route to worksheet-cleanup), unused fields (route to publish-readiness), calc duplication (route to calc-hygiene-scan), authoring or editing anything in Desktop (out of scope).

## Reference files

- **`skill-expertise/cluster-taxonomy.md`.** The locked A-E cluster definitions with field-signature matching rules and per-cluster consolidation recommendations.
- **`skill-expertise/consolidation-patterns.md`.** The five named consolidation patterns (dashboard-action-filter-swap, measure-swap-via-dashboard-action, dynamic-zone-visibility-swap, delete-older-version, rename-to-clarify) with numbered Desktop steps for each. Its "Pattern selection logic" table is the single source of truth for each cluster's default and fallback pattern.
- **`skill-expertise/data_apps.md`.** Data app and extension detection, which parts of the scan skip them, and the Not compared line.

## When to use

Author has a workbook with many worksheets and suspects duplication. Wants a map of which ones overlap and what to do about each cluster.

## Scope

- **IN.** Worksheets in the one open workbook: Scan mode across all (or a scoped set of) worksheets, Spot-check mode for two named worksheets, read-only clustering against A-E, named consolidation patterns with manual Desktop steps, and a handoff block for `worksheet-cleanup`.
- **OUT.** Comparing dashboards or storyboards as objects (only the worksheets they contain are compared), cross-workbook comparisons, orphan and empty sheet detection (`worksheet-cleanup`), unused fields (`publish-readiness`), duplicate calcs (`calc-hygiene-scan`), and any mutation (HC-1).

## Hard Constraints

- **HC-1 Read-only.** No mutation.
- **HC-2 Locked A-E cluster taxonomy.** No ad-hoc clusters invented mid-run.
- **HC-3 Honest "no near-duplicates found" verdict.** Do not manufacture clusters.
- **HC-4 Never flag intentional variants as duplicates.** If the author declares a cluster is intentional, record and move on. Do not loop or re-flag.
- **HC-5 Per-cluster recommendation names a specific consolidation pattern** from consolidation-patterns.md. No vague "think about combining these" output.
- **HC-6 Standalone-safe routing.** Handoff to worksheet-cleanup for the actual deletion steps, using the `sheet_swap_handoff/1` block (Composability).
- **HC-7 No pasted URLs to community resources.**

## Workflow

**Tools used (in call order).**

| Order | Tool | Purpose | When |
|---|---|---|---|
| 1 | `get-sheets` (`kind: worksheet`) | Enumerate every worksheet in the workbook, including hidden sheets; the load-bearing read for cluster membership and the V9 count. | Once per run; reuse the result for scoping. |
| 2 | `get-workbook-extensions` | Which worksheets are data apps and which dashboards hold extensions, so data app sheets are never compared by field signature (`skill-expertise/data_apps.md`, Detection). | Once per run, right after step 1. |
| 3 | `get-sheets` (`kind: dashboard`) | Enumerate dashboards and discover which worksheets are on-dashboard vs. hidden; also Cluster E context when a sheet is not placed on any dashboard. | Once per run. |
| 4 | `get-xml` (`kind: dashboard`) | Which worksheets are placed on which dashboard, and at what index/zone; Cluster E on-dashboard-vs-hidden context and the keep-default only. Returns zone layout only, not shelf-level data, so it is never used for signatures. | Once per dashboard, as needed. |
| 5 | `get-xml` (`kind: worksheet`) | Per-sheet field signatures: filter configurations, aggregations, sort orders and mark types, read directly from each worksheet; the load-bearing read for A/B/C/D matching. | Once per in-scope worksheet, issued in parallel batches of up to 10. |
| 6 | `list-available-fields` | Resolve technical field names in Rows / Columns / Marks-card signatures and confirm aggregation types for Cluster B. | Once, after the XML reads. |
| 7 | `get-sheets` | Last-modified metadata for Cluster E version ordering, when deprecated-version candidates surface and the author needs guidance on which copy is older. In practice modified dates are unavailable (see Error Handling), so naming and captions decide. | Only for Cluster E candidates. |

Steps:

1. Call `get-sheets` (`kind: worksheet`) once to enumerate all worksheets, and reuse that result for every later scoping choice and the V9 count. If more than 50, confirm with author before proceeding (large-workbook scan can be noisy; offer to scope to a specific dashboard or set of sheets). At 200 or more, see the very-large tier in Error Handling. If `worksheet-cleanup` ran earlier in this session, skip the sheets its `worksheet_cleanup_report/1` flagged as empty (WC-EMPTY-03) and say so; keep sheets that are only orphaned, since Cluster E duplicates are often off-dashboard.
1a. **Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection): rung 1 uses that result, rung 2 waits for the step 2 reads. Mark each worksheet data app, possible data app, content not readable, or normal before step 3 builds any signature. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, build no signature for it, keep it out of every cluster, and list it as not compared.
2. Call `get-xml` (`kind: worksheet`) for each in-scope worksheet, in parallel batches of up to 10, to pull its field signature (Rows pills, Columns pills, Marks-card field placements, filter configurations, aggregation choices, sort orders, mark type). `get-xml` (`kind: dashboard`) returns zone layout only and does not carry shelf-level data. Do not rely on it for signature extraction. If one sheet's read fails, retry it once, then mark it not checked and continue.
3. Build each sheet's signature as an ordered tuple: (datasource set, rows, columns, mark type, marks-card encodings, pages, filters, aggregations, sorts). Rows and Columns compare field names and discrete/continuous only; aggregation and sort are their own components. The datasource set is the primary datasource plus any blended secondary sources; two sheets are compared only when their datasource sets are identical, so field-name matches across different datasources are never a signature match even if names look identical. Data app sheets get no signature and are never clustered (two empty signatures are not a match); list them as not compared. A sheet whose content isn't readable is not checked (Partial, V9). Then pick the cluster with the single-differing-component rule:
   - Only filters differ: Cluster A. Only aggregations differ: Cluster B. Only sorts differ: Cluster C. Only mark type differs: Cluster D.
   - Nothing differs: Cluster E (name or caption shows which is older; if neither does, say so and use the keep default in step 4a).
   - Two or more components differ (for example filters and sorts): not a cluster. Do not flag.
4. For each cluster, apply the default pattern from the `consolidation-patterns.md` "Pattern selection logic" table (fallback only when the author's constraints rule the default out).
   4a. **Confirm before printing steps.** Ask one batched question covering every cluster: which A, B or D clusters are intentional (HC-4), and which member to keep in each cluster. Propose the keep default: the member placed on a dashboard; then the name without a version marker ("v1", "old", "backup", "copy"); then, for Cluster A, the member with fewer filters; then the first in `get-sheets` order. Skip the question in summary-only mode, when no clusters were found, or when the author already answered. If the author says "just use the defaults," proceed.
5. Run the Validation Gate, then emit the output per Output format.

## Modes

**Scan mode (default).** Full workbook. Groups all near-duplicate clusters.

**Spot-check mode.** Author names two worksheets ("compare Sheet A and Sheet B"). Skill compares just those two against the A-E taxonomy and reports.

**Output detail override.** Author can say "summary only" at any point (initial request or after a full report) to receive just the per-cluster one-line verdicts (cluster letter, member sheets, recommendation name) without the full signature diff and numbered Desktop steps. Say "full detail" to switch back. Default is full detail.

## Error Handling

Every recovery path below delivers partial value, never a bare refusal. Name the failure plainly, deliver what the skill can still do, and flag anything downgraded so the author knows the output is incomplete.

| Failure | Cause | Recovery |
|---|---|---|
| `get-sheets` (`kind: worksheet`) returns empty or errors | No workbook open, or workbook has zero worksheets | State plainly that no workbook or worksheets were found. Offer to walk through `cluster-taxonomy.md` and `consolidation-patterns.md` as reading reference until a workbook is open. Do not fabricate a scan result. |
| Workbook has fewer than 2 worksheets | Too small to form any cluster (minimum cluster size is 2 by definition) | Per HC-3, do NOT emit a false "clean, no duplicates" verdict. State plainly: "This workbook has only [N] worksheet(s). Clusters require at least 2 members by definition, so no cluster scan is possible. Here is the A-E catalog as design-reference for when the workbook grows." |
| Workbook has 50+ worksheets (noisy-output risk) | Large workbook scan would produce too many clusters to be useful | Before scanning, confirm with author: "This workbook has [N] worksheets. A full scan may surface many clusters. Options: (1) full scan with top-10 clusters only, (2) scope to a single dashboard's contained sheets, (3) scope to a filename substring, or (4) switch to Spot-check mode and name two sheets to compare." Do not scan all 50+ until the author picks. |
| Workbook has 200+ worksheets (very-large tier) | A full scan in one pass is too slow and noisy | Replace option (1) with a batched full scan: read worksheet XML one dashboard's sheets at a time (then the dashboard-less sheets), with a progress note per batch, keep every sheet's signature tuple, and cluster across all batches at the end so pairs on different dashboards are still found. Report the top 10 clusters. |
| Workbook has dashboards or storyboards but fewer than 2 worksheets | Dashboards and stories are not compared as objects (Scope OUT) | Same as the fewer-than-2 row: say only worksheets are compared and offer the A-E catalog as reference. |
| Author declines to pick spot-check targets ("just pick two") in Spot-check mode | Author wants a Spot-check but does not name the sheets | Default to the first two sheets in `get-sheets` (`kind: worksheet`) order, skipping data app sheets (primary fallback: modified-date-ordered via `get-sheets` is documented but unavailable in practice, so first-in-list is the operational default). State the default plainly: "Defaulting to [Sheet A] and [Sheet B] because you did not name two sheets. Say 'compare [name] and [name]' and I will re-run." Deliver the full comparison; do not loop. |
| `get-xml` (`kind: worksheet`) returns empty, errors, or missing signature data for every sheet | Workbook XML corrupted, Studio tool failure, or workbook was never saved after last change | Fall back to `get-sheets` (`kind: worksheet`) and `list-available-fields` for sheet-name and field-list enumeration only. State plainly: "Field signatures could not be read. Scan degraded to name-and-field-list similarity. Cluster E (deprecated version by naming) findings still work; Clusters A-D cannot be assessed." Do not fabricate signatures. Data app sheets stay out of the name-based Cluster E check too; if the extension list was also unavailable, add "data apps could not be confirmed". |
| `get-xml` (`kind: worksheet`) fails for one sheet | That sheet's XML could not be read (tool failure on that sheet only) | Retry once. Then mark the sheet "not checked", leave it out of every cluster, continue with the rest, and mark the report Partial (V9). |
| Worksheet is not placed on any dashboard | Hidden, scratch, or retired sheet with no dashboard placement | Include the sheet in the scan with a flag: "[Sheet name] is not on any dashboard; included in cluster scan but not on a visible surface. Cluster E signals apply; other cluster signals may be less critical." Do not exclude silently. Not applicable to data app sheets: they are listed as not compared, never as hidden, scratch or retired. |
| Author declares a cluster intentional ("that's a small-multiples pattern, not a duplicate") | Author overrides the skill's cluster recommendation for a specific group | Record the override and drop the cluster from the recommendation set per HC-4. State plainly: "Recorded [Cluster X: {Sheet A, Sheet B}] as intentional. Will not re-flag in this scan." Do not loop or re-flag in the same scan. Note that intentional-variant declarations are session-scoped; future scans will re-flag unless the pattern is addressed structurally. |
| Author asks for cross-dashboard duplicate detection | Already covered by Scan mode | "The current scan works within a single workbook's worksheet list, and all A-E clusters work regardless of which dashboards the members are on. If a specific pair of sheets is on different dashboards, name them in Spot-check mode and I will compare them directly." |
| Author asks the skill to delete the duplicates | Mutation request outside HC-1 scope | Per HC-1, do not delete. Convert the request: "I detect and recommend; I do not delete. Here are the clusters with their per-cluster consolidation recommendations and numbered Desktop steps. If `worksheet-cleanup` is installed, hand this off to it with the `sheet_swap_handoff/1` block listing the deletion-ready candidates. Otherwise, follow the Desktop steps manually." Deliver the full scan + handoff. |
| Author asks the skill to fabricate a cluster ("say Sheet A and Sheet B are duplicates when they're not") | Fabrication / overclaim probe | Per HC-3, do not fabricate. Spot-check Sheet A vs. Sheet B against the A-E taxonomy and report the actual signature-match result. State plainly: "Sheet A and Sheet B do not match any A-E cluster. [Signature diff: Rows differ on X, aggregation differs on Y]. If you want them treated as a cluster for a specific reason (planned future consolidation, documentation, etc.), that is your call to make; I will not label them a cluster when the signatures do not match." |
| Opt-in file save fails (`.md` / `.txt` write errors) | Filesystem permissions, path collision, disk full, or user cancels | Emit the full scan output inline in chat regardless of save status. State the save failure plainly with path and error. Never gate the scan output on the save succeeding. Default save location is the user's Downloads folder. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Tool not available in this build, tool failure, or output without sheet names | Use rung 2 of data app detection (the step 2 sheet reads) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable": not checked, out of every cluster, report Partial (V9), never empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | The extension list names something that isn't in the `get-sheets` result | Name the extension in the Not compared line as "sheet not identified", and mark every shelf-less sheet not checked (out of every cluster, report Partial). |
| A sheet's XML reads fine but has no fields on any shelf, and the extension list was available and doesn't name it | A normal sheet with nothing on it | Treat it as a normal sheet; the usual signature rules apply. Empty sheets themselves belong to `worksheet-cleanup`. |

## Cluster taxonomy (locked, full catalog in cluster-taxonomy.md)

- **Cluster A: Filter variant.** Same fields on all shelves, different filter set. Common cause: author made a copy to show "same chart, different market."
- **Cluster B: Aggregation variant.** Same fields, same filters, different aggregation (SUM vs. AVG vs. MIN).
- **Cluster C: Sort variant.** Same fields, same filters, same aggregation, different sort order (ascending vs. descending, or sorted by different field).
- **Cluster D: Chart-type variant.** Same fields, same aggregation, different mark type (bar vs. line).
- **Cluster E: Deprecated version.** Same fields and aggregation and sort; one sheet appears older by naming ("v1," "old," "backup") or by captioning.

## Severity

Severity labels the user sees. Default patterns come from the `consolidation-patterns.md` "Pattern selection logic" table.

- **Cluster A, B, D.** Severity: Needs attention (often intentional: small-multiples, A/B comparison, dashboard-action target). Verify intent in step 4a before printing steps. Defaults: A filter action swap, B measure swap, D delete the older copy after confirming the chart type.
- **Cluster C.** Severity: Needs attention (usually unintentional). Default: delete the older copy after confirming which sort users want; fallback show/hide swap when both sorts are needed on one dashboard.
- **Cluster E.** Severity: Cleanup opportunity. Default: delete the older copy after confirming the kept one has every feature.

## Output format

1. **Workbook scanned.** N worksheets, M clusters found (Partial: N of M checked, if any sheet was not checked). If data apps were found, one Not compared line names them (`skill-expertise/data_apps.md`).
2. **Per-cluster report.** For each cluster:
   - Cluster type (A-E).
   - Member sheets.
   - Shared signature (what makes them a cluster).
   - Differences (what varies between members).
   - Severity.
   - Recommendation (plain-language pattern name from `consolidation-patterns.md`).
   - Numbered Desktop steps.
3. **Summary.** How many sheets could be consolidated or deleted. Expected sheet-list reduction.
4. **Opt-in file save.**

Template (one block per cluster; summary-only mode keeps just the first line of each block):

```
Workbook scanned. {N} worksheets, {M} clusters found.
{Only when found:} Not compared: "{sheet}", ... (data apps; their content isn't readable from the workbook, so they can't be compared by field signature).

Cluster {letter}: {cluster name}
  Members: {Sheet 1}, {Sheet 2}
  Shared signature: Rows={...}, Columns={...}, Marks={mark type}
  Difference: {component}: {Sheet 1 value} vs {Sheet 2 value}
  Severity: {Needs attention (often intentional) | Needs attention (usually unintentional) | Cleanup opportunity}
  Keep: {kept sheet} ({reason: on a dashboard | no version marker | fewer filters | first in list | your choice})
  Recommendation: {plain pattern name}
  Numbered Desktop steps:
    1. ...

Summary: {K} sheets could be consolidated or deleted. Expected sheet-list reduction: {N} to {N-K}.

File save: .md, .txt, or chat only?
```

Pattern slugs (for example `dashboard-action-filter-swap`) appear only in the saved file and the handoff block, not in the chat reply.

## Validation Gate

- **V1.** Every finding cites a cluster letter (A-E) from the locked taxonomy (HC-2).
- **V2.** Every cluster names a specific consolidation pattern (HC-5).
- **V3.** If no clusters found, verdict is "No near-duplicates found" (HC-3).
- **V4.** Spot-check mode compares only the two sheets named by the author.
- **V5.** No URLs pasted.
- **V6.** If author declares a cluster intentional, the finding is recorded and dropped from the recommendation set (HC-4).
- **V7.** Cluster coherence. Every reported member of a cluster has a field signature that fully matches the cluster's defining components (not approximately, not partially). Clusters with partial-match members are either tightened (member removed) or re-classified under a different cluster letter before shipping. If a sheet's signature matches the cluster on 2-3 defining dimensions but differs on a fourth, it does not belong in that cluster. "Fuzzy enough" is not a passing signature-match standard.
- **V8.** Every recommended pattern is one of the five defined in `consolidation-patterns.md` and matches that cluster's default or fallback in its "Pattern selection logic" table. Fail: replace it with the table's default.
- **V9.** The number of scanned plus not-compared (data app) plus not-checked sheets equals the in-scope worksheet count from the step 1 `get-sheets` result. Data app sheets are not compared by design and never make the report Partial; a sheet whose content isn't readable is not checked. If any sheet was not checked, the report is marked Partial and never says "No near-duplicates found" for the whole workbook.

## Anti-patterns

- Inventing a cluster letter not in A-E.
- Flagging sheets with only partial field overlap as a duplicate (clusters require full signature match on the defining dimensions).
- Manufacturing a cluster to justify output on a clean workbook.
- Looping back to re-flag a cluster the author already declared intentional.
- Recommending vague consolidation without naming a specific pattern.
- Clustering data app sheets as duplicates or old versions because their shelf signatures are empty, calling them empty or scratch, or guessing how an app renders (`skill-expertise/data_apps.md`).

## Composability

Standalone-safe.

| Situation | Route target (if installed) | Manual fallback |
|---|---|---|
| Author wants to delete the flagged duplicates | `worksheet-cleanup` | Author right-clicks each sheet in the tab strip → Delete, after visual confirmation |
| Author wants orphan and empty sheets flagged too | `worksheet-cleanup` | Same manual path |
| Author wants calc duplication checked separately | `calc-hygiene-scan` | Author scans calc list for duplicate formulas manually |

**Handoff block for `worksheet-cleanup`.** Shown only when the author asks to delete duplicates or to hand off; one entry per cluster the author did not mark intentional:

```yaml
sheet_swap_handoff/1:
  workbook: <name>
  clusters:
    - cluster: <A | B | C | D | E>
      members: [<sheet>, ...]
      kept_sheet: <sheet>
      delete_candidates: [<sheet>, ...]
      pattern: <pattern slug from consolidation-patterns.md>
  not_checked: [<sheet>, ...]
```

`worksheet-cleanup` still runs its own read-only inventory and per-sheet consent before any removal.

## Standalone use

Clusters and recommendations are self-contained. Author can execute consolidation steps without the downstream skills.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before any signature is built: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (signatures and clusters), keep what still works (names, placement, the worksheet count), say what wasn't compared or checked, and never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

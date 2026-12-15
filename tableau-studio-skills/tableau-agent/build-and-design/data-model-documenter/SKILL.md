---
name: data-model-documenter
description: "Use when the user says 'Document this data model', 'export the tables and relationships', 'share this data model'. Exports a data source's model (tables, relationships, join conditions, calc dependencies) to a shareable markdown file. Read-only plus one file. Not for field meanings (data-scribe), change history (workbook-auditor) or join advice (join-and-relationship-advisor)."
---

# Data Model Documenter

## When to use (full trigger detail)

Export a Tableau data sources logical model (tables, relationships, join conditions, calc-to-field dependencies) to a shareable markdown file. Read-only plus one file write per run. Uses get-datasources, list-datasource-logical-tables, get-xml (kind: none) for relationships and join clauses, list-available-fields, get-sheets, one get-summary-data count per table, and get-datasource-underlying-data for tables no sheet exposes. Never overwrites a file: if the name is taken it writes a new one (_v2, _v3). Trigger phrases and exclusions are in Trigger Conditions below.

## Purpose

Export a Tableau data sources logical model (tables, relationships, join conditions, calc-to-field dependencies) to a shareable markdown file. The model lives inside the workbook and cannot easily be shared with anyone who doesnt open Tableau. Read-only plus one file write per run.

## Trigger Conditions

document this data model, export data model, share this data model, document the data source structure, export the tables and relationships, make a data model doc, data model export.

Do NOT trigger on: documenting what individual fields mean (`data-scribe`); tracking what changed in the model over time (`workbook-auditor`); recommending changes to the model (`join-and-relationship-advisor`); connecting a new data source (`data-source-connector`); auditing the model for issues (`data-quality-review` or `join-and-relationship-advisor`).

## Scope Boundaries

- IN: exporting the logical model of one data source per run: table inventory with row-count estimates, relationship map with cardinality and join conditions, calc-dependency graph, field-list per table with datatypes. Output as a single markdown file. One-to-one export (current state), no diff.
- OUT: field-meaning documentation (`data-scribe`); change-over-time diffing (`workbook-auditor`); model recommendations (`join-and-relationship-advisor`); connection setup (`data-source-connector`); data-content audit (`data-quality-review`); publishing the doc anywhere (Desktop-only file write); more than one data source per run; parameter reference resolution (parameters labeled Not Extractable, no reference tracing).

### Edge-Case Boundaries

Edge cases (multi-source, federated, blended, single-table, published, tiny and very large models, tables no sheet exposes) are handled in one place: the Error Handling table below.

## Hard Constraints

- HC#1: Read-only plus single write. Uses only read tools plus one `Write` call for the output file.
- HC#2: Fresh-filename discipline. If the target path exists, increment `_v2`, `_v3`.
- HC#3: Current-state export only. No diff, no snapshot, no history. Route to `workbook-auditor` for change tracking.
- HC#4: Locked output template in `skill-expertise/output_template.md`. Deterministic output.
- HC#5: One data source per run. Multi-source workbooks require repeated invocations.
- HC#6: Refuse out-of-scope questions by exact slug.
- HC#7: Validation Gate before delivery. Every export must pass V1 (template compliance), V2 (file write succeeded), V3 (row counts + Not Extractable section rendered), V4 (counts in the file match tool output).
- HC#8: Disagreement branch is scoped. If the user disputes the output, offer one alternate rendering (concise vs. full). Never offer a second alternate; point the user to Tableau's documentation instead.
- HC#9: Parameters are out of scope for calc parsing. Detected calcs that reference parameters get the reference listed as `[parameter name] (parameter — out of scope)` rather than resolved.

## Tools Used

| Order | Tool | Phase | Returns / used for | Depends on |
|---|---|---|---|---|
| 1 | `get-datasources` | 0 | Enumerate data sources, identify the target, connection type (live or extract) | None |
| 2 | `get-sheets` | 1 | Which sheets exist, so you know which tables a sheet exposes | Step 1 |
| 3 | `list-datasource-logical-tables` | 1 | The logical tables of the target data source (Table Inventory rows) | Step 1 |
| 4 | `list-available-fields` (verbosity: full) | 1 | Per-table fields, datatypes, roles, calc formulas | Step 1 |
| 5 | `get-xml` (`kind: none`) | 1b | The whole workbook XML: the target data source's relationship and join definitions (tables on each side, join type, every join clause) and any relationship Performance Options the author set | Steps 1 and 3 |
| 6 | `get-summary-data` | 3 | One COUNT per table for the row count, and COUNTD/COUNT per candidate key side for cardinality, where an existing sheet exposes the table | Steps 2 and 5 |
| 7 | `get-datasource-underlying-data` | 3 | Rows of a table no sheet exposes, to count rows and keys without placing a field | Step 3 |
| 8 | `Write` | 5 | The single output file | Phase 4.5 gate passed |
| 9 | `Read` | 5b | Re-read the written file to confirm it rendered | Step 8 |

Zero mutating tool calls on the workbook. One file write per run.

## Sample-Size Reliability Threshold

An aggregate COUNT or COUNTD from `get-summary-data`, or a `get-datasource-underlying-data` read that returned the whole table, is an exact count, not a sample: report it with no threshold label. If the sheet used has filters, the count covers only the filtered rows: label it **filtered sheet count**.

A `get-datasource-underlying-data` read that stopped at a row limit is a **sample**. For a sample:

- Report the row count as **at least {N} (read limit reached)**, never as an estimate of the total.
- Cardinality measured on a sample of fewer than **1,000 rows** is flagged **unverified: sample size below reliable threshold (1,000 rows).**
- Do not suppress the finding.

## Cardinality Inference (Locked)

For every relationship pair reported in the Relationship Map, cardinality and referential integrity (RI) are empirically sampled, not guessed — this mirrors `join-and-relationship-advisor`s method:

- **The candidate key is the field pair in the join clause** read from the workbook XML in Phase 1b. Fall back to a name match only when the XML shows no clause.
- Compute `COUNTD(key) / COUNT(key)` on each side of the candidate join key, excluding null keys from both counts, via `get-summary-data` (a sheet exposes the table) or over the rows from `get-datasource-underlying-data` (no sheet does).
- **Locked cutoff:** ratio = 1.0 (every non-null key is distinct) → that side is **one**. Ratio < 1.0 → that side is **many**. No rounding: a single duplicate key makes the side many. Cardinality is the product (one-to-one, one-to-many, many-to-one, many-to-many).
- **Model settings are reported separately from measured values.** If the relationship's definition in the workbook XML records Performance Options the author set (cardinality, referential integrity), report them in the Relationship Map's model-setting columns exactly as recorded. If the XML does not show a setting, write Unknown; never infer one. Joins have no cardinality option: write `not applicable (join)` in that column.
- RI (referential integrity) is reported as Unknown unless the model explicitly records it — this skill does not attempt to verify orphan keys; report Unknown rather than guessing Yes.
- Apply the Sample-Size Reliability Threshold above: only a measurement on a sample (a read that hit a row limit) of fewer than 1,000 rows is labeled unverified: sample size below reliable threshold (1,000 rows); never suppress it.
- If no candidate key is detectable between two related tables (no name match, no user-resolvable key), report cardinality as not extractable: no candidate key identified rather than fabricating a value.
- This skill reports cardinality as a factual sample result only. It does not recommend a join-vs-relationship model choice — that recommendation, plus fanning-risk diagnosis, belongs to `join-and-relationship-advisor`; route there if the user asks should this be a join or relationship.
- **Batching for many relationship pairs.** For data sources with more than ~10 relationship pairs, batch cardinality sampling in groups of ~5 pairs with inline progress notes, mirroring the wide-workbook field-enumeration batching already used for `list-available-fields`. Never fire all pair samples in one unbatched burst on a wide multi-table model.

## Calc-Parsing Precedence (Locked)

Parse calc formula text outer to inner. Never re-order. Deterministic output.

| Order | Layer | Signature | Handling |
|---|---|---|---|
| 1 | Nested calcs | `[calc_name]` where calc_name is another calculated field | Resolve one level of nesting. Deeper nesting reports as `[calc_name] (nested)`. |
| 2 | LOD-referenced dimensions | Inside `{FIXED [...] : ...}`, `{INCLUDE [...] : ...}`, `{EXCLUDE [...] : ...}` | Track LOD-context dimensions separately from raw field refs. Report as `[dim_name] (LOD context)`. |
| 3 | Table-calc referenced fields | Inside `WINDOW_*`, `RUNNING_*`, `PREVIOUS_VALUE`, `LOOKUP`, `RANK*` (`RANK`, `RANK_DENSE`, `RANK_MODIFIED`, `RANK_PERCENTILE`, `RANK_UNIQUE`), `TOTAL` | Report as `[field_name] (table calc)`. `INDEX()`, `FIRST()`, `LAST()` and `SIZE()` take no field and add no reference. |
| 4 | Raw field references | Bare `[field_name]` at row level | Report as `[field_name]`. |
| 5 | Parameters (out of scope) | `[parameter_name]` where field is a parameter | Report as `[parameter_name] (parameter — out of scope)`. Do NOT resolve or trace. |

**Nested calc depth:** Resolve one level. Deeper nesting is documented as (nested) without recursion. Prevents infinite loops and keeps output bounded.

## Workflow Phases

1. **Phase 0 Intake.** Confirm target data source via `get-datasources`. If multi-source, ask which; refuse all (one data source per run). State the defaults in one line and proceed unless the user overrides any of them:
   - **Output path:** `{datasource-name}_model.md` next to the workbook, or a path the user gives.
   - **Rendering:** full (default) or concise (Calc-Dependency Graph shows names and references without formula text).
   - **Field appendix (section 5):** included (default) or skipped (the section then renders one line: Skipped at the user's request).
   - **Previous export:** if `{datasource-name}_model.md` (or a `_vN` copy) already exists at the target, `Read` the newest one and take its Generated date for the Previous export line. Do not diff it (current-state export only).
2. **Phase 1 Inventory.** Batch-call `get-datasources`, `get-sheets`, `list-datasource-logical-tables`, `list-available-fields` (verbosity: full). Tables come from `list-datasource-logical-tables`; fields, datatypes, roles and calc formulas from `list-available-fields`. Record the counts each tool returned (tables, fields, calcs) for V4.
3. **Phase 1b Read relationships.** Call `get-xml` (`kind: none`) once. In the target data source's definition, read every relationship and join: the tables on each side, the type (relationship, or inner/left/right/full join), every join clause (field pair and operator), and any Performance Options the author set. Record the relationship count for V4. If the call fails, see Error Handling.
4. **Phase 2 Calc Dependency Graph.** Parse formula text per Calc-Parsing Precedence table. Build `{calc name} → [ordered references list]` map.
5. **Phase 3 Row-Count and Cardinality.** One `get-summary-data` COUNT per table that a sheet exposes; `get-datasource-underlying-data` for a table no sheet exposes. For every relationship pair, measure each side per Cardinality Inference above. Cache both. Apply the Sample-Size Reliability Threshold labeling to each independently.
6. **Phase 4 Assembly.** Fill `skill-expertise/output_template.md`. Sections: metadata, table inventory, relationship map, calc-dependency graph, appendix, Not Extractable.
7. **Phase 4.5 Validation Gate.** Before write, confirm all four:
   - **V1 Template compliance.** Every locked section renders; no placeholder `{...}` remains; Not Extractable section renders even if empty.
   - **V2 File-write pre-check.** Target path is writable (permissions, disk space). If not, refuse per Error Handling.
   - **V3 Row-count + Not-Extractable coverage.** Row counts include their labels (exact, filtered sheet count, at least N, unverified, or not extractable); Not Extractable lists sets, hierarchies, parameters explicitly (with the empty wording from the template if none).
   - **V4 Counts match tool output.** Table count = tables from `list-datasource-logical-tables`; relationship count = relationships and joins read in Phase 1b; calc count = calcs from `list-available-fields`; field count = fields from `list-available-fields`. Any mismatch blocks the write until fixed.
   Failing any gate blocks the write.
8. **Phase 4.6 Disagreement Branch (conditional).** If user disputes the output shape after delivery:
   - Offer one alternate rendering (concise vs. full, or with/without appendix).
   - If rejected, point the user to Tableau's documentation. Never a second alternate.
9. **Phase 5 Write to Disk.** Write to target path. If collision, increment `_v2`, `_v3`. Report actual output path.
10. **Phase 5b Re-read.** `Read` the written file once. Confirm all six section headings are present, no `{...}` placeholder remains, and the table, relationship and calc counts match V4. If anything is missing, tell the user exactly what, and offer a corrected export (a new run writes a new `_vN` file; never overwrite).
11. **Phase 6 Handoff.** Field-meaning → `data-scribe`. Change tracking → `workbook-auditor`. Model recommendation → `join-and-relationship-advisor`. Emit `model_doc_handoff/1` YAML if downstream skill requested.

## Output Template

Every delivery follows `skill-expertise/output_template.md` (locked). Sections in fixed order: metadata, table inventory, relationship map, calc-dependency graph, appendix, Not Extractable. Validation Gate failures block the write per template fallback handling.

## Downstream Handoff Contract

Downstream skills may request `model_doc_handoff/1`:

- `datasource_name` — the audited data source.
- `output_file_path` — actual path written (post-collision increment).
- `table_count` — integer.
- `relationship_count` — integer.
- `calc_count` — integer.
- `not_extractable` — object with `sets`, `hierarchies`, `parameters` arrays (each entry a name string; empty array if none surfaced).
- `row_counts_verified` — true only if every row count is exact and unfiltered (no at least, filtered sheet count, unverified or not extractable label), false otherwise.
- `notes` — optional free text.

Downstream skills refuse unknown schema versions.

## Error Handling

| Situation | Response |
|---|---|
| Multi-source workbook | Ask which source. If the user says all, refuse: one data source per run. |
| Federated multi-source | Refuse. |
| Blended sources | Refuse. Blending is query-time, not model-time, so there is no model to document. |
| Single-table source (`list-datasource-logical-tables` returns one table and Phase 1b finds no joins) | Relationship Map renders one row: single table: no relationships or joins. Skip cardinality measurement. All other sections render as usual. |
| Tiny model (single table, fewer than 10 fields) | As single-table above; skip batching and progress notes. All six sections still render (V1). |
| Published data source | Document what the tools return. If the workbook XML holds no relationship or join definitions for it (the model is stored with the published data source on Tableau Server or Cloud), render the Relationship Map as not extractable: published data source, model not stored in this workbook. |
| Very wide workbook (>100 fields, >20 tables) | Batch `list-available-fields` in groups of ~10 with inline progress notes. |
| Very large model (>500 fields) | Batch as for very wide, apply the field-appendix overflow rule in `output_template.md` to every table over 100 fields, and tell the user before starting that the run takes several batches. |
| Data source with >10 relationship pairs | Batch cardinality measurement in groups of ~5 pairs with inline progress notes. |
| Sets, hierarchies, parameters | Labeled Not Extractable. Do NOT attempt reference resolution. |
| `get-xml` (`kind: none`) fails or returns no definition for the target data source | Retry once. Then render the Relationship Map as not extractable: tool failure. Tables, fields and calcs from the other calls still render. |
| `list-datasource-logical-tables` fails | Retry once. Then take table names from `list-available-fields` if it shows them, and compare V4 against that source; otherwise mark the Table Inventory not extractable: tool failure. |
| A count or row read (`get-summary-data`, `get-datasource-underlying-data`) hangs with no response | Ask the user to check Desktop for an open dialog and dismiss it, then retry once. If it still hangs, mark that table's row count and cardinality not extractable: tool failure, and continue with the rest. |
| Sampling returns zero rows | Note row-count unavailable; extract may be disconnected. Proceed with rest. Flag as unverified. |
| No candidate key detectable for a relationship pair | Report cardinality as not extractable: no candidate key identified. Never guess. |
| Row read stopped at a row limit (a sample) | Row count is at least {N} (read limit reached). Cardinality measured on fewer than 1,000 sampled rows per side gets the unverified: sample size below reliable threshold (1,000 rows) label. Do not suppress. |
| Logical table not referenced by any worksheet shelf | Read its rows with `get-datasource-underlying-data` instead. Only if that read fails or returns nothing, report row count and cardinality for that table/pair as not extractable: no worksheet exposes this table and the direct read failed. Never place a field solely to enable sampling. |
| User asks for a join-vs-relationship recommendation | Route to `join-and-relationship-advisor` by exact slug. This skill reports sampled cardinality as fact, not a model recommendation. |
| Partial `list-available-fields` failure | Proceed with returned fields. Flag failed tables as not extractable this run: tool failure. |
| Calc-formula parse failure | List calc with formula; empty References; note unable to parse. |
| Calc references a field that no longer exists in the data source | This state typically arises from legacy/imported workbooks where a referenced field was later deleted — Desktops own calc authoring validates field references and blocks creating such a calc fresh. When encountered (existing workbook), apply the standard rule: list the calc with its formula text, empty References, note unable to parse: referenced field not found. |
| Target path exists | Increment filename. Report actual output path. |
| Target path unwritable | Refuse with specific error (permissions, disk full). Ask user for alternate path. |
| User asks for a diff | Refuse: this skill exports the current state only. Route to `workbook-auditor` by exact slug. |
| User asks for field meaning | Route to `data-scribe` by exact slug. |
| User asks for model recommendations | Route to `join-and-relationship-advisor` by exact slug. |
| User asks to document all sources | Refuse: one data source per run. Ask which one. |
| Validation Gate fails V1 (template incomplete) | Do NOT write. Report the specific missing section. |
| Validation Gate fails V2 (path unwritable) | Do NOT write. Refuse per unwritable path row above. |
| Validation Gate fails V3 (row counts or Not Extractable missing) | Complete the gap before writing. |
| Validation Gate fails V4 (a count differs from tool output) | Do NOT write. Recount from the cached tool output and fix the file content. If a count still differs, report which count and why. |
| Phase 5b re-read shows a missing section or placeholder | Tell the user exactly what is missing. Offer a corrected export as a new run (new `_vN` file); never overwrite. |

## Common Mistakes to Avoid

- Overwriting an existing output path. Increment; never overwrite.
- Documenting more than one source per run. Refuse and ask which.
- Producing a diff. Thats `workbook-auditor` territory.
- Documenting field meaning beyond datatype. Thats `data-scribe` territory.
- Attempting to resolve parameter references. Parameters are out of scope; list them, don't trace them.
- Recursing deeper than one level on nested calcs. Bounded by Calc-Parsing Precedence.
- Skipping the Validation Gate. Every write must pass V1, V2, V3, V4.
- Chaining alternates past the first. Offer one alternate rendering at most.

## Known Limitations

- **Row counts on live connections may not equal true source count.**
- **Measured cardinality comes from the data (COUNTD/COUNT per key side), not from connector metadata.** Performance Options the author set on a relationship are reported separately, as recorded in the workbook XML. RI (referential integrity) is reported as Unknown unless the model explicitly records it; this skill never verifies orphan keys.
- **This skill reports cardinality as a fact, not a recommendation.** It does not advise join-vs-relationship model choice or diagnose fanning risk; route to `join-and-relationship-advisor` for that.
- **Cannot detect model changes over time** (`workbook-auditor`).
- **Cannot document field meaning beyond datatype and role** (`data-scribe`).
- **Sets, hierarchies, parameters labeled Not Extractable.** Not resolved.
- **Parameters in calcs listed as out-of-scope,** not traced.
- **Parameters created directly in Tableau Studios UI mid-session may not be visible to this skills tools** until the workbook is reloaded/refreshed at the tool layer. This is a known environment gap, not a scope decision — if a user-created parameter cant be found, say so plainly rather than reporting it as absent from the model.
- **Nested calcs resolved one level only.** Deeper nesting labeled (nested).
- **No publishing anywhere.** Desktop file write only.

## MCP Skill Mapping

No direct MCP equivalent. Desktop-agent-native model-export skill.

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

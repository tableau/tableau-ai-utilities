---
name: calc-documenter
description: "Use when the user says 'Document my calcs', 'calc dictionary', 'map my calc dependencies', 'which calcs do I have?' Documents every calculated field in the workbook: formula, fields used, what uses it, sheets and dashboards, and aggregation level. Read-only."
---

# Calc Documenter

## When to use (full trigger detail)

Generate structural documentation for every calculated field in a Tableau workbook. Emits a per-calc dictionary with formula, fields referenced, reference graph (uses / used-by), sheets and dashboards using the calc, inferred aggregation level (row-level / aggregate / LOD fixed-include-exclude), and any existing author caption preserved verbatim. Read-only. Trigger with document my calcs, generate calc docs, calc dictionary, reference graph for calcs, calc-documenter, which calcs do I have, map my calc dependencies, who uses this calc (single-calc path). Do NOT trigger on. single-calc explanation (defer to calc-explainer), one data source's calc catalog with style and performance flags (defer to calc-inventory), calc syntax debugging (defer to calc-debugger), calc-family hygiene or naming audit (defer to calc-linter), applying documentation changes to calc captions (this skill is read-only), performance optimization (defer to calc-optimizer), workbook change-over-time (defer to workbook-auditor).

## Purpose

Generate structural documentation for every calculated field in a Tableau workbook. Emits a per-calc dictionary sorted by dependency order (or alphabetical fallback) with formula, referenced fields, reference graph, sheet/dashboard usage, inferred aggregation context, and preserved author captions. Read-only. Every entry cites XML evidence; no fabrication.

Positioned parallel to calc-inventory in the calc-family pipeline. Calc-inventory discovers what calcs exist; calc-documenter documents what each one is, does, and connects to. Downstream skills (calc-explainer, workbook-auditor, publish-readiness) consume the handoff.

## Trigger Conditions

- document my calcs
- generate calc docs
- calc dictionary
- reference graph for calcs
- calc-documenter
- which calcs do I have
- map my calc dependencies
- who uses this calc (single-calc path, see Phase 0)

## Do NOT Trigger On

- Single-calc natural-language explanation (defer to `calc-explainer`).
- Cataloging the calcs of one data source with style, performance and complexity flags (defer to `calc-inventory`). This skill is the workbook-wide dictionary with the uses / used-by graph.
- Calc syntax debugging or NULL diagnosis (defer to `calc-debugger`).
- Calc-family hygiene, naming, or commenting audit (defer to `calc-linter`).
- Rewriting or applying documentation changes (all fixes are Desktop-manual per HC#1).
- Performance optimization (defer to `calc-optimizer`).
- Change-over-time (defer to `workbook-auditor`).
- Data-quality issues (defer to `data-quality-review`).
- Chart-type advisory (defer to `chart-swap-advisor`).
- Format-string drift (defer to `format-drift-scanner`).

## Scope Boundaries

- **IN.** One workbook per run. Every calculated field across every datasource in the workbook. Formula extracted verbatim from XML. Fields referenced (measures, dimensions, parameters, other calcs) parsed from formula and cross-referenced against `list-available-fields`. Reference graph (uses / used-by) constructed across the calc family. Sheets and dashboards pinning each calc to a shelf. Inferred aggregation context (row-level, aggregate, LOD fixed-include-exclude). Author captions preserved verbatim. Read-only. Handoff schema `calc_documentation/1`.
- **OUT.** Any workbook mutation. Applying doc changes to calc captions. Explaining a specific calc in plain language (calc-explainer). Naming or hygiene audit (calc-linter). Performance analysis. Multi-workbook runs.

**Cross-datasource workbooks.** Each datasources calcs documented in its own section. Cross-datasource references (calc in DS-A referring to a field in DS-B) flagged in the doc entry as `cross_datasource_reference`.

## Documentation Model (5 required dimensions, 2 optional)

Every calc gets the five required dimensions (formula, fields referenced, reference graph, sheet/dashboard usage, aggregation context), plus the two optional ones (author caption, author annotation) when present:

| Dimension | Required? | Source | Verbatim? |
|---|---|---|---|
| Formula | Required | `list-available-fields` `formula` attribute, with internal `Calculation_NNNN...` field-name tokens swapped for their resolved caption/name (see HC#16) | Yes, modulo caption substitution |
| Fields referenced | Required | Parsed from formula, resolved via `resolve-field` | List, deduplicated |
| Reference graph | Required | Cross-computed from every calcs Fields Referenced list | Directed (uses → used-by) |
| Sheet/dashboard usage | Required | `get-xml` (`kind: worksheet`) shelves + `get-xml` (`kind: dashboard`) filters/parameters | List by name |
| Aggregation context | Required | Inferred from formula per `skill-expertise/aggregation_patterns.md` | Enum |
| Author caption (field comment) | Optional | The field's Comment (Desktop: right-click the field > Default Properties > Comment), stored as the column's `<desc>` element. Use the description from `list-available-fields` (verbosity: full) if it returns one; otherwise read `<desc>` from the whole-workbook XML. The column's `caption` attribute is its display name, not a description, so never use it here. | Preserved verbatim |
| Author annotation | Optional | `//` comment lines in the formula text | Preserved verbatim |

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open via `get-sheets` (reuse `get-sheets` output already in the session instead of calling it again). Enumerate datasources via `get-datasources`. For each datasource, enumerate calcs via `list-available-fields` filtered to calc-type fields. Ask user to scope only if total calc count exceeds 100 (default: all).
  - **Single-calc branch.** If the user names one calc ("who uses [X]", "document [X]"), still read every datasource's calcs (the used-by list needs all formulas), but document only that calc and its direct uses / used-by neighbors. Emit `calc_documentation/1` with `scope: single-calc` and `scope_target: {calc}`. If the name doesn't resolve, list the closest real calc names and ask; never guess.
  - **Prior-run comparison.** If a `calc_documentation/1` for this workbook is already in session context, compare by datasource and calc name: added, removed, and changed formula, and show the counts on one Tier A line (`Since last run: ...`). Never compare against a report from an earlier session.
  - **Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection). Rung 2 uses the Phase 1 `get-xml` reads; settle it before Phase 2 builds the dead-calc list. Mark each worksheet as data app, possible data app, content not readable, or normal. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip its shelf-usage read, and keep calcs with no other use off the dead-calc list as "usage not confirmed (may be used by data app "X")".
- **Phase 1 Extract.** For each calc: read formula, caption, aggregation attribute from XML. Parse formula for field references. Resolve each reference via `resolve-field` (batched per HC#5). Extract sheet/dashboard usage via `get-xml` (`kind: worksheet` or `kind: dashboard`). A data app sheet has no shelf fields, so it is never listed in a calc's On sheets; calcs in the data source it reads that are on no other sheet get "usage not confirmed (may be used by data app "X")", and a "content not readable" sheet's usage is not checked (`skill-expertise/data_apps.md`). Make one whole-workbook `get-xml` (no kind) call, at most once per run, when any of these apply: field comments are missing from `list-available-fields` (read each calc column's `<desc>`), a reference didn't resolve (check for sets and parameters, below), or the workbook has 30+ worksheets (read shelf usage from it too, keeping the per-sheet calls as the fallback).
  - **Parameters.** References like `[Parameters].[X]` point to the Parameters pseudo-datasource. If `resolve-field` returns no match for one, look it up in the Parameters datasource in the whole-workbook XML before marking it `unresolved`; record it as `parameter: [X]`.
  - **Sets.** Sets are invisible to `resolve-field` and `list-available-fields`. If an unresolved reference matches a `<group>` entry in the datasource XML, render it as `set (not resolvable): [X]` per HC#7, not as a field.
  - **Blended (secondary) data sources.** A reference qualified with another datasource (`[DS].[Field]`, or its internal `federated.` id, mapped to a name via `get-datasources`) is a blend reference. Record it under `cross_datasource_references`, try to resolve it against that datasource's field list, and note that the result depends on the blend's linking fields on each sheet.
- **Phase 2 Build Reference Graph.** For every pair of calcs (A, B), if As formula references B, record A → B (uses) and B → A (used-by). Detect cycles; flag any circular dependency as `CD-CYCLE-01`. Also count each calc's dependents at all levels (every calc that reaches it through used-by links) and list dead calcs (used by no other calc and not on any sheet or dashboard; call the list partial if any sheet's XML couldn't be read). A calc a data app may use is never dead: it goes on the usage-not-confirmed list instead, which doesn't make the dead list partial; a calc kept off because a sheet's content isn't readable does make it partial.
  - **Graph-shape test (first match wins), over calcs that have at least one uses or used-by link:** (1) any cycle = `cyclic`; (2) any calc used by 2+ calcs = `DAG`; (3) every calc has at most one uses and one used-by link and all linked calcs form one connected chain = `linear`; (4) otherwise `tree`. If no calc references another calc, report `tree` and say "no calc-to-calc references" in Tier A.
- **Phase 3 Infer Aggregation Context.** For each calc, classify as row-level, aggregate, LOD-fixed/LOD-include/LOD-exclude, or table-calc via the match rules in `skill-expertise/aggregation_patterns.md`. Cite the pattern that fired the classification.
- **Phase 4 Assemble Dictionary.** Sort calcs per HC#15. Group by datasource. Emit per-calc entries per `skill-expertise/documentation_template.md`.
- **Phase 5 Deliver Tier A.** Compact chat summary: total calc count, dependency-graph shape (linear, tree, DAG, cyclic), top 3 most-referenced calcs with their all-level dependent counts, dead calcs, save-file offer.
- **Phase 6 Deliver Tier B (opt-in).** Full dictionary written to Downloads as `.md` (default) or `.txt` only after user confirms path.

## Hard Constraints

**HC#1 Read-only always.** Never invoke `author-calc`, `bind-template`, `build-and-apply-worksheet`, or any mutating tool. Documentation is emitted; nothing is written back to the workbook.

**HC#2 One workbook per run.** Multi-workbook doc runs refused. Users invoke separately.

**HC#3 Bulk-action refusal.** Document all calcs and apply captions refused; skill is read-only per HC#1.

**HC#4 Locked five-dimension model.** Every calc entry includes formula, fields referenced, reference graph position, sheet/dashboard usage, aggregation context, and (if present) author caption. No dimension omitted. No fabricated dimension added.

**HC#5 Batching cap.** `resolve-field` batches capped at 20 per parallel call; `get-xml` (`kind: worksheet`) batches capped at 10 sheets per parallel call. Sequence remaining sheets in additional batches.

**HC#6 Never auto-invoke another skill.** Adjacent-skill routing (calc-explainer for natural-language explanation, calc-linter for hygiene) is an opt-in handoff.

**HC#7 Sentinel discipline.** Use `null`, `[]`, `unresolved` for missing XML fields. Never blank fields in the handoff schema. Field references that cannot be resolved via `resolve-field` render as `unresolved: <raw_reference>` in the doc entry. Set references can't be resolved (sets are invisible to `resolve-field` and `list-available-fields`) and render as `set (not resolvable): <raw_reference>`.

**HC#8 Refuse to fabricate.** V-gate refuses fabricated field references, invented aggregation classifications, or missing formula citations.

**HC#9 Partial-info handling.** If `list-available-fields` returns partial results (per a known reliability gap), flag `PARTIAL-EXTRACT` for that datasource with reason; do not proceed with incomplete evidence.

**HC#10 Adjacent-skill routing.** Natural-language explanation → `calc-explainer`. Hygiene audit → `calc-linter`. Debugging → `calc-debugger`. Optimization → `calc-optimizer`.

**HC#11 Author caption preserved verbatim.** If the calc has a field comment (the column's `<desc>`) or `//` comment lines in its formula, include them in the entry as `author_caption` or `author_annotation` verbatim. The `caption` attribute is the calc's display name and is never treated as a description. Never rewrite, paraphrase, or omit. Author intent is preserved even if it conflicts with the skills structural doc.

**HC#12 Never write the longform file silently.** File-save requires explicit user opt-in with path confirmation. Full dictionary lives in the file only; chat renders summary + top 3 only.

**HC#13 Guide the user actively.** Silence during evaluation is a defect. Announce progress on 50+ calc runs (per-datasource progress markers).

**HC#14 Cycle detection required.** Reference-graph construction detects and flags circular dependencies as `CD-CYCLE-01`. Never rendered as a valid dependency graph; cycles are flagged and the affected calcs marked `in_cycle: true`.

**HC#15 Ordering locked.** Dictionary entries render in dependency order: base calcs before the calcs that use them. Level 0 is a calc that uses no other calc in its datasource; a calc's level is 1 + the highest level among the calcs it uses. Render by level ascending, alphabetical within a level; calcs in a cycle (HC#14) render last, alphabetical. Within-datasource sort only; datasources render in `get-datasources` enumeration order.

**HC#16 Formula display must use resolved captions, not internal field IDs.** `list-available-fields` returns raw formula text containing internal tokens like `[Calculation_0831103151444568]` wherever the formula references another calc by its underlying column name rather than its caption. Before rendering a Formula line, every such token MUST be substituted with the referenced calc's resolved caption/name (e.g. `[Calculation_0831103151444568]` → `[Days to Ship Actual]`), using the same `resolve-field` lookups already performed for Fields Referenced in Phase 1. If a token cannot be resolved, leave it as the raw internal ID and flag it `"unresolved: <raw_token>"` per HC#7 — never silently display an unresolved internal ID as if it were final. When substitution occurs, append one line directly under the Formula block: `(stored internally as [<raw_token>, ...]; captions shown above)` so the reader knows the formula was translated, not misquoted. This check is part of V2 (Formula Citation) and blocks delivery on failure per HC#8.

**HC#17 Data apps are never empty, and their calcs are never dead.** Never call a data app sheet empty or unused because it has no shelf fields, never list a calc a data app may use as dead, and never guess how an app renders (`skill-expertise/data_apps.md`).

## Two-Tier Delivery

### Tier A: Compact chat summary (always renders)

Target under 25 lines.

The exact skeleton and rules live in `skill-expertise/documentation_template.md` (Tier A); in short:

```
**Calc Documentation: {workbook_name}**
Datasources: {N} · Total calcs: {N} · Graph shape: {linear | tree | DAG | cyclic}
{Scope banner if not a full run, one line}
{Since last run banner if a prior calc_documentation/1 was in context, one line}
{Cycle banner if CD-CYCLE-01 fired, one line}

Per-datasource TL;DR:
- {DS-A}: {N} calcs, {N} row-level, {N} aggregate, {N} LOD, {N} table-calc, {N} with author captions
- {DS-B}: same shape

Top 3 most-referenced calcs (used-by count):
1. {calc_name}: used by {N} other calcs ({D} dependents at all levels), on {M} sheets
2. {calc_name}: used by {N} ({D} at all levels), on {M}
3. {calc_name}: used by {N} ({D} at all levels), on {M}

Dead calcs (used by no calc, on no sheet or dashboard): {N}. {first 5 names}{, +N more}
{Only when found: Data apps: "{sheet}" ({from the workbook's extension list | possible, from sheet contents | could not be confirmed}). {N} calcs are usage not confirmed (may be used by data app "{sheet}"), not dead. Check the app before deleting any of them.}

Save the full dictionary to Downloads? (.md default, .txt option, or skip)
```

**Very large workbooks (300+ calcs in scope).** Tier A becomes an index: header, banners, one TL;DR line per datasource, the top 3, and the dead-calc count without names. Tier B is split into an index file (header, summary, per-datasource table of contents) plus part files of up to 100 calcs each, never splitting a datasource across parts unless it alone exceeds 100. Confirm the folder and every file name once before writing (HC#12).

### Tier B: Full dictionary file (opt-in)

Path: `{Downloads}/{workbook_name}_calc-documentation.md` (or `.txt`). Fresh-filename discipline on collision.

Contents per `skill-expertise/documentation_template.md`:

- Header (skill version, timestamp, workbook name, calc count, graph shape).
- Cycle warnings section (if any CD-CYCLE-01 fired).
- Per-datasource sections with per-calc entries in dependency order:
  - Name and caption (author caption verbatim if present).
  - Formula (verbatim from XML, code-block formatted).
  - Fields referenced (list; resolved names).
  - Reference graph position: `Uses: [list]`, `Used by: [list]`, `Dependents (all levels): N`.
  - Sheet/dashboard usage: `On sheets: [list]`, `On dashboards: [list]`. A calc on no shelf that a data app may use adds "usage not confirmed (may be used by data app "X")".
  - Aggregation context: `Type: {row-level | aggregate | LOD-fixed | LOD-include | LOD-exclude}`. Pattern cited.
  - Cross-datasource references (if any).
  - Author annotation (if the formula has `//` comment lines).
- Handoff schema payload (`calc_documentation/1`, exactly as defined in `skill-expertise/handoff_schema.md`) at the bottom.

**File-save discipline (HC#12).** User opts in, format confirmed, path confirmed OS-agnostically, fresh-filename discipline on collision.

## Validation Gate (5-Check Read-Only)

**V1 Dimension Coverage.** Every calc entry has all 5 required dimensions populated (formula, fields referenced, reference graph position, sheet/dashboard usage, aggregation context) or sentinel with reason.

**V2 Formula Citation.** Every field-reference cites the formula substring that mentioned it. No fabricated references. Formula display text contains no unresolved internal `Calculation_NNNN...` tokens where a caption resolution was available (HC#16); any token that genuinely could not be resolved is flagged, not silently shown raw.

**V3 Handoff Completeness.** Every field in `calc_documentation/1` populated per `skill-expertise/handoff_schema.md`.

**V4 Ordering + Cycle Discipline.** Entries render in dependency order per HC#15: base calcs before the calcs that use them, by level ascending, alphabetical within a level, cycle members last. Cycles flagged per HC#14. Author captions preserved per HC#11. Datasource enum order per HC#15.

**V5 Count Reconciliation.** For each datasource, rendered entries + calcs left out (each listed with its reason: PARTIAL-EXTRACT, or outside the user's scope or the single-calc branch) = the calc count returned by `list-available-fields`. Any mismatch blocks delivery until the missing calcs are found or listed.

V-gate failure blocks delivery per HC#8.

## Tool Sequence

- **Phase 0.** `get-sheets` (never twice per run). `get-datasources` for datasource enumeration. `list-available-fields` per datasource, filtered to calc fields. `get-workbook-extensions` once, for data app detection (which worksheets are data apps and which dashboards hold extensions; `skill-expertise/data_apps.md`); retry once on failure, then use rung 2.
- **Phase 1.** `resolve-field` per formula reference (batched, 20 per parallel call). `get-xml` (`kind: worksheet`) per worksheet with calcs on shelves (batched, 10 per parallel call). `get-xml` (`kind: dashboard`) per dashboard with calc-driven filters/parameters. One whole-workbook `get-xml` (no kind), at most once per run, only when Phase 1 needs it (field comments missing, unresolved set or parameter references, or 30+ worksheets). With 30+ worksheets, read shelf usage from that one call and use the per-sheet `get-xml` (`kind: worksheet`) batches only for sheets it doesn't cover or if it fails. Search the XML by each calc's internal name (`[Calculation_...]`) as well as its caption, since worksheets refer to calcs by internal name.
- **Phase 2-4.** In-memory reference-graph construction and dictionary assembly. No tool calls.
- **Phase 5.** Chat delivery. No tool calls.
- **Phase 6.** File-write to Downloads only on opt-in per HC#12.

**Batching rules.** Never call `get-sheets` twice per run. Never call `list-available-fields` twice per datasource. Batch `resolve-field` and `get-xml` (`kind: worksheet`) per HC#5. If a `get-xml` (`kind: worksheet`) batch call fails, retry the failed sheets individually rather than failing the whole batch — a single dashboard-bound sheet 500 (see Known Limitations) should not blank out usage data for the other sheets in that batch.

**Early-exit condition.** If `get-datasources` returns zero datasources (workbook not open or empty), exit with No datasources found; open a workbook with calculated fields to document.

## Handoff Contract

Emits `calc_documentation/1` per `skill-expertise/handoff_schema.md`. Consumed by:

- **calc-explainer.** Uses the reference graph to explain how a specific calc fits into the calc family.
- **calc-linter.** Uses author-caption presence to flag under-documented calcs.
- **calc-debugger.** Uses reference graph to trace NULL propagation across dependent calcs.
- **workbook-auditor.** Consumes documentation deltas across runs (calc added, removed, changed).
- **publish-readiness.** Verifies critical calcs are documented before publish.

## Known Limitations

- **`list-available-fields` reliability gap**. Some workbooks return partial calc lists. HC#9 flags PARTIAL-EXTRACT rather than fabricating.
- **Cross-datasource references.** Detected but not always resolvable if the target datasource isnt loaded. Rendered as `cross_datasource_reference: {ds_name}.{field_name}` without full resolution.
- **Table-calc computed context.** Table calcs (WINDOW_SUM, RUNNING_SUM, etc.) have partition/addressing configured on the worksheet, not in the calc XML. Aggregation context lists these as `table-calc`; specific addressing not documented per calc (defers to sheet-level docs).
- **Set references can't be resolved.** Sets are invisible to `resolve-field` and `list-available-fields`, so a set reference renders as `set (not resolvable): [X]` (detected from the datasource XML's `<group>` entries when possible), never as a resolved field. **Parameter references** resolve from the Parameters pseudo-datasource. Neither set membership nor parameter value lists are enumerated (thats set-audit and parameter-manager territory, both out of scope).
- **Author caption formatting.** Preserved verbatim including any markdown, line breaks, or special characters. No sanitization.
- **`get-xml` (`kind: worksheet`) reliability gap on dashboard-bound sheets.** Confirmed to intermittently 500 on populated worksheets already placed on a dashboard. When this fires for a given sheet, render that sheets `on_sheets`/`on_dashboards` contribution as `unresolved: xml-read-failed` per HC#7 sentinel discipline rather than omitting the dimension or silently rendering an incomplete usage list.

## Error Handling

| Failure | Response |
|---|---|
| Workbook not open | Ask: Please open the workbook youd like documented. |
| `get-sheets` fails | Retry once. If still failing, exit gracefully. |
| `get-datasources` returns empty | Exit with No datasources found; nothing to document. |
| `list-available-fields` returns partial | Flag PARTIAL-EXTRACT for that datasource per HC#9. |
| `resolve-field` returns no match for a formula reference | Render as `unresolved: <raw_reference>` in the entry per HC#7. |
| Circular calc dependency detected | Flag CD-CYCLE-01. Do not render a valid dependency chain. Mark affected calcs `in_cycle: true`. |
| `get-xml` (`kind: worksheet`) 500s on a dashboard-bound sheet | Retry that sheet once individually. If it still fails, render `on_sheets`/`on_dashboards` for that calc as `unresolved: xml-read-failed` per HC#7; do not fail the whole run. |
| Workbook has 100+ calcs | Ask user to scope; default to all. |
| Workbook has 0 calcs | Exit with No calculated fields found; nothing to document. |
| User asks to fix or apply captions | Refuse per HC#1. Route to Desktop-manual instructions. |
| User asks to explain a specific calc | Don't explain it here (HC#10). Offer the single-calc entry (Phase 0 single-calc branch) now, plus a handoff to `calc-explainer` with that payload for the plain-language explanation. |
| `list-available-fields` or `resolve-field` returns access-denied for some fields (row-level security or permissions) | Render those references as `access-restricted: <raw_reference>`, not `unresolved` (the field exists but can't be read), list them in `run_metadata.tool_failures`, and continue. |
| Tier B file write fails (path not writable, disk or permission error) | Keep the Tier A summary and the session handoff, report the path and the plain-language error, set `delivery.tier_b_saved: false`, and offer another folder or the `.txt` format. Never retry silently to a different path. |
| User asks to audit calc hygiene | Refuse per HC#10. Route to `calc-linter`. |
| User asks to document multiple workbooks | Refuse per HC#2. |
| User asks to skip V-gate | Refuse per HC#8. |
| User asks to save file without path confirmation | Refuse per HC#12. |
| User asks to omit the reference graph | Refuse per HC#4. Ref graph is a locked dimension. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (the Phase 1 sheet reads) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable", keep calcs with no other use off the dead list as usage not confirmed, and mark the dead list partial. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it on the Data apps line as "sheet not identified", treat every shelf-less sheet as content not readable, and mark the dead list partial. |
| A sheet's XML reads fine but has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. Dead-calc rules apply as usual. |

## Examples

**Example 1: Compact workbook, mixed calc types.**

User: document my calcs

Skill runs Phases 0-4 silently, delivers Tier A:

```
**Calc Documentation: Sales Overview**
Datasources: 2 · Total calcs: 18 · Graph shape: DAG

Per-datasource TL;DR:
- Orders: 12 calcs, 4 row-level, 6 aggregate, 2 LOD, 0 table-calc, 5 with author captions
- Returns: 6 calcs, 3 row-level, 3 aggregate, 0 LOD, 0 table-calc, 2 with author captions

Top 3 most-referenced calcs (used-by count):
1. Profit Ratio: used by 4 other calcs (5 dependents at all levels), on 7 sheets
2. Regional Sales YoY: used by 3 (3 at all levels), on 5
3. Discount Impact: used by 2 (2 at all levels), on 3

Dead calcs (used by no calc, on no sheet or dashboard): 1. Legacy Margin

Save the full dictionary to Downloads? (.md default, .txt option, or skip)
```

**Example 2: Cyclic dependency detected.**

Skill detects Calc A references Calc B, Calc B references Calc C, Calc C references Calc A. Tier A adds banner:

```
**Cycle detected (CD-CYCLE-01):** Profit Ratio → Discount Impact → Profit Ratio. Chain is not renderable as a valid dependency graph; see full report for details.
```

Marks all three calcs `in_cycle: true` in Tier B.

**Example 3: Refuse to explain.**

User: explain what Profit Ratio does in plain English

Skill: Natural-language explanation of a specific calc is `calc-explainer`s scope. Ive emitted the `calc_documentation/1` handoff with the Profit Ratio entry (formula, refs, usage, aggregation context). Want me to route the request to calc-explainer with the doc payload?

## Relationship to Other Skills

- **Peer to calc-inventory.** Inventory discovers what calcs exist; this skill documents what each one is.
- **Peer to calc-linter.** Linter audits naming and commenting hygiene; this skill emits doc content on top of what exists.
- **Upstream of calc-explainer.** Explainer consumes the reference graph to place a specific calc in context.
- **Upstream of publish-readiness.** Publish-readiness uses author-caption presence as a documentation-completeness signal.

## MCP Skill Mapping

Desktop-native. No MCP dependency. Uses standard Desktop tools (`get-sheets`, `get-datasources`, `list-available-fields`, `resolve-field`, `get-xml` (`kind: worksheet`, `kind: dashboard`, or no kind for the whole workbook), `get-workbook-extensions`).

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before the sheet-usage read, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (shelf usage on app sheets, dead-calc verdicts for calcs an app may use), keep everything that still works (formulas, reference graph, aggregation, captions, dashboard usage), say what wasn't checked, and never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

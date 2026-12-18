---
name: calc-debugger
description: "Use when the user says 'Why is this calc returning NULL?', 'fix this broken calc', 'debug this calc', 'why does this calc error?' Finds why an existing calculated field returns NULLs, wrong values, or errors, then fixes it and verifies the result against your data. Not for new calcs (calc-writer), slow calcs (calc-optimizer), style (calc-linter), or explaining a working calc (calc-explainer)."
---

# Calc Debugger

## When to use (full trigger detail)

Diagnose why an existing Tableau calculated field is broken (returns NULL, wrong values, syntax error, silent failure) and propose a corrected version. Single-calc-per-pass discipline by default, with an opt-in sequential multi-calc mode when the user is asked and agrees. Reads workbook via get-datasources and list-available-fields; reads the broken formula; classifies the failure against an error-pattern catalog; proposes fix and waits for approval; re-authors via author-calc; verifies via get-summary-data against the original. Every fix passes the same 8-check Validation Gate as calc-writer before delivery. Signatures looked up from nested function library, never guessed. Triggers on debug this calc, why is this calc returning NULL, fix this broken calc, why does this calc error. Do NOT trigger for authoring new calcs (use calc-writer), performance-only issues (use calc-optimizer), source-dialect translation (use calc-translator), style/naming audits (use calc-linter), cataloging existing calcs (use calc-inventory), documenting every calc in the workbook (use calc-documenter), explaining a calc that works (use calc-explainer), or ambiguous calc questions (use calc-orchestrator).

## Purpose

Diagnose one broken Tableau calculated field per run, propose a corrected version, re-author, and verify. Single-trigger discipline. Every fix passes the same 8-check Validation Gate as calc-writer. Error-pattern classification is looked up from a nested error-pattern catalog, never guessed. Handoff YAML (`calc_debug_handoff/1`) makes the result consumable by downstream peers.

## Trigger Conditions

**Single-calc triggers (default mode):** debug this calc, why is this calc returning NULL, why is this calc broken, fix this broken calc, why does this calc error, diagnose this calc, this calc isn't working.

**Multi-calc trigger (opt-in mode via HC#1 clarifier):** debug these calcs, fix these N calcs, or any ask that names more than one broken calc in a single invocation. The skill still fires on the trigger, but HC#1's clarifier fires first (one at a time or sequential this run?) before diagnosing begins.

**Adjacent-skill triggers that must NOT fire calc-debugger:**

| Trigger phrase | Correct target skill |
|---|---|
| write this calc, author a calc for, create a calc, I need a calc that, make a calc that, build me a calc for, give me a calc that | `calc-writer` |
| optimize this calc, why is this calc slow, make this calc faster, improve calc performance, reduce calc runtime, this calc is expensive (calc works correctly, just slow) | `calc-optimizer` |
| translate this SQL to Tableau, port this DAX to Tableau, convert Excel formula, convert this to a Tableau calc, SQL-to-Tableau conversion | `calc-translator` |
| lint my calcs, check calc naming conventions, style-check my calcs, check calc conventions | `calc-linter` |
| list all my calcs, inventory these calcs, catalog my calcs, share my calc list, export calc metadata | `calc-inventory` |
| document my calcs, calc dictionary, map my calc dependencies, who uses this calc | `calc-documenter` |
| explain this calc, what does this calc do, explain why this calc shows X (the calc is not broken; the user wants to understand it) | `calc-explainer` |
| help with a calc, not sure what to do with this calc, I have a calc issue (ambiguous, no intent named) | `calc-orchestrator` |
| build a dashboard, create a viz for this calc, put this on a worksheet, make a chart from this calc | `worksheet-builder` or `viz-planner` |
| create a parameter for this calc, add a set that this calc uses, build a hierarchy | Out of scope by design (HC#6); route to Desktop UI. When refusing, say in plain words that calc-debugger doesn't create parameters, sets, or hierarchies (no HC number), not that it is a tool limitation. |
| the calc's grain is wrong because of the join, SUM is doubling because of my relationship, fanning issue, many-to-many is breaking this calc | Route to `join-and-relationship-advisor` for the model fix; return here for the calc fix afterward per HC#10. |
| why did the agent do X yesterday, explain what happened in a previous session | Out of scope; prior-turn diagnosis has no visibility. Refuse with scripted redirect. |

## Scope Boundaries

- **IN:** diagnose one broken calc per run (or sequential N via HC#1 opt-in), classify against error-pattern catalog (E-NULL, E-SYNTAX, E-TYPE, E-AGG, E-LOD, E-FIELD, E-PARAM, E-GRAIN, E-CIRC), propose corrected formula and get explicit approval, re-author via `author-calc`, verify via `get-summary-data` with a before/after comparison against the original, run full 8-check Validation Gate on the fix, emit `calc_debug_handoff/1` YAML.
- **OUT:** authoring brand-new calcs from scratch (`calc-writer`); performance-only concerns when the calc functionally works (`calc-optimizer`); source-dialect port (`calc-translator`); style/naming audits (`calc-linter`); catalog exports (`calc-inventory`); parameter/set/hierarchy creation; whole-workbook migration; dashboard building; fixing the data model when the calc is a symptom of a grain/join issue (route to `join-and-relationship-advisor` first).

### Edge-Case Boundaries

Edge cases and error handling are one table: see Edge Cases and Error Handling below.

## Hard Constraints

- **HC#1:** Default mode debugs exactly one calc per run. If the ask names multiple broken calcs in one invocation, ask exactly one clarifier before starting: I can debug these one at a time (default, re-invoke per calc) or walk through all N sequentially in this run as separate single-calc passes — which would you prefer? Never assume multi-calc mode. In multi-calc mode, each calc runs the full pipeline (Phases 0-8, including its own Phase 3 approval) independently and in sequence; failure on one doesn't block the others.
- **HC#2:** Function signatures are looked up from `skill-expertise/INDEX.md`, never guessed. Same discipline as calc-writer.
- **HC#3:** Every proposed fix passes the full 8-check Validation Gate (`skill-expertise/validation_gate.md`) before delivery. Failing any gate blocks the fix.
- **HC#4:** One clarifying question maximum. Never chain a second.
- **HC#5:** Never fabricate field references. If a named field doesn't exist, classify as E-FIELD and refuse silent substitution.
- **HC#6:** Never create parameters, sets, or hierarchies, even though `author-parameter` exists: debugging fixes existing calcs and does not add new workbook objects. If a broken calc references a missing parameter, refuse in plain language ("calc-debugger doesn't create parameters"; never show the HC number to the user), and route to the built-in authoring skill (`tableau-desktop-authoring`) or the Desktop UI. Never say the agent can't create parameters.
- **HC#7:** Emit `calc_debug_handoff/1` YAML on every successful fix, whether downstream requested or not.
- **HC#8:** Refuse out-of-scope questions by exact slug (six calc-family peers + `join-and-relationship-advisor` for grain/model concerns + `worksheet-builder`/`viz-planner` for dashboard work).
- **HC#9:** Never diagnose without reading the actual broken formula. If the user only describes the symptom without pasting the formula, ask for it (single clarifier per HC#4).
- **HC#10:** Never fix a symptom that's actually caused by a model issue. If diagnosis identifies grain/join/fanning as the root cause, route to `join-and-relationship-advisor` for the model fix; return for the calc fix only after the model is resolved.
- **HC#11:** Approval and permanence. Never call `author-calc` until the user approves the exact formula and name in the Phase 3 Propose step. Every calc authored is permanent: there is no delete-calc tool, so the agent cannot remove it later. Say so before the write, and list every calc authored this run in the report. User-facing text never shows HC numbers or V-gate rule IDs; those go in the handoff `notes`.

## Tools Used

| Phase | Tool | Purpose | Depends on |
|---|---|---|---|
| 0 | `get-datasources` | Identify target DS. | none |
| 1 | `list-available-fields` (verbosity: full) | Read the broken calc's formula, verify referenced fields exist. | `get-datasources` |
| 1, 5 | `resolve-field` | Phase 1 fallback (disambiguate field names). Phase 5: resolve the derivation prefix of the original and fixed calcs before any `add-field`. | `list-available-fields` |
| 4 | `author-calc` | Re-author the fixed calc; typically as a new caption `[original name] Fixed` unless user opts to overwrite. Permanent (no delete-calc). | Phase 3 approval (HC#11) |
| 4 | `list-available-fields` | Read-back after `author-calc` (name and formula landed), and the landed-check after a hang. | `author-calc` |
| 5 | `add-worksheet` | Create the scratch worksheet for verification. | Phase 4 read-back |
| 5 | `add-field` | Place the key dimension on Rows and the original and fixed calcs on Detail. | `add-worksheet`; prefixes from `resolve-field` |
| 5 | `get-summary-data` | Read original and fixed values side by side for the pass criterion. | `add-field` |
| 5 | `get-worksheet-underlying-data` | Count underlying rows for `sample_size` (use only the count; never paste the rows). | `add-field` |
| 9 | `delete-sheet` | Clean the scratch worksheet (or leave it with the user's approval). | Phase 5 finished or abandoned |

Calls run in the order shown; never call `add-field` before the prefixes are resolved. On a data source with parameter-referencing calcs, Phase 5 makes no shelf changes (no `add-worksheet` / `add-field`); see the "Parameter-referencing data source" step in Phase 5.

One workbook mutation per run (the fixed calc plus optional scratch worksheet). Original broken calc is left in place by default; user opts in to overwrite. Scratch worksheet cleaned in Phase 9.

## Error-Pattern Catalog (Locked)

`skill-expertise/error_patterns.md` catalogs 9 error patterns with root causes, fix approaches, worked examples, and the detection order; it is the only place that detail lives. Every diagnosis cites the specific pattern ID in the handoff; the user sees the plain name.

| Pattern ID | Signature | Plain name (user-facing) |
|---|---|---|
| E-NULL | Calc returns NULL when non-NULL expected | Unexpected NULLs |
| E-SYNTAX | `author-calc` rejects with syntax error | Syntax error |
| E-TYPE | Return type doesn't match usage context | Data type mismatch |
| E-AGG | R-AGG-01/02 violation | Mixing aggregate and row-level values |
| E-LOD | LOD returns wrong grain | LOD at the wrong level of detail |
| E-FIELD | Reference to nonexistent field | Missing field |
| E-PARAM | Reference to nonexistent parameter | Missing parameter |
| E-GRAIN | Wrong values due to fanning or grain mismatch | Rows duplicated by a join (grain) |
| E-CIRC | Circular reference chain | Circular reference |

## Function Library (Locked Reference)

`skill-expertise/INDEX.md` — the same function library as calc-writer (~150 functions across 8 categories), stored flat in `skill-expertise/` alongside the other reference files. Signatures looked up, never guessed per HC#2.

### Domain-Accuracy Assertions (Locked, Debugger-Specific)

The locked Tableau behaviors every diagnosis relies on (NULL propagation, divide-by-zero, ATTR traps, LOD order of operations, DATEPARSE patterns, INT truncation, table-calc partitioning, fanning, fresh-parameter resolution, version-gated functions) are in `skill-expertise/error_patterns.md` under "Domain-Accuracy Assertions". Read them in Phase 2 before classifying. Any diagnosis that violates one of these assertions gets caught by the corresponding V-gate rule or is explicitly cited in the handoff `notes`.

## Scale-Tier Branching (Locked, Debugger-Specific)

Field-count tiers (Phase 1 batching), row-count tiers (Phase 5 `verified` and `sample_size`), and data-source-type branching are in `skill-expertise/scale_tiers.md`. Debugger inherits the same branching as calc-writer, except that row counts are underlying rows (see Sample-Size Reliability Threshold). Read the Field-Count Tiers in Phase 1 and the Row-Count Tiers in Phase 5.

## Multi-Calc Sequential Mode (Debugger-Specific)

Multi-calc mode (HC#1 opt-in) runs the full pipeline per broken calc, one at a time. Explicit runtime characteristics:

- **N calcs = N inventory reuses.** Phase 1 inventory reused across the sequence.
- **N calcs = N V-gate passes** on each fix. No shared V-gate.
- **N calcs = N handoff YAMLs.** One `calc_debug_handoff/1` per fix, emitted in order.
- **Failure isolation.** If calc #3's fix fails V-gate or classification returns E-CIRC/E-PARAM, calcs #4 through #N still proceed.
- **Session summary.** After last calc, calc-debugger emits: N of M calcs fixed successfully. Failed: [calc-X (circular reference), calc-Y (missing field, refused)].

## Validation Gate (Locked, 8 Checks)

Every fix passes all 8 before delivery per `skill-expertise/validation_gate.md`. Same 8 rules as calc-writer (R-TYPE, R-AGG, R-LOD, R-TC, R-NULL, R-BOOL, R-PERF, R-NAME) with the same 13 sub-checks. Any V-gate failure blocks the fix.

## Sample-Size Reliability Threshold

Verification is reliable when the scratch worksheet's underlying data has at least **1,000 rows**, counted with `get-worksheet-underlying-data` (not the marks `get-summary-data` returns: an aggregate calc alone on Detail returns one mark). Below that threshold, report `sample_size: below_threshold` (or N for the Tiny tier), severity unchanged. This differs from calc-writer, which counts returned rows.

## Workflow Phases

1. **Phase 0 Intake.** Confirm target data source via `get-datasources`. Identify the broken calc by name. If user only describes the symptom without naming the calc, ask one clarifier per HC#4 + HC#9. If ambiguous field or role/type across multiple sources, apply calc-writer's Fix 1 pattern: name each candidate source with role/type.
2. **Phase 1 Read + Field Verification.** Call `list-available-fields` (verbosity: full). Read the broken calc's actual formula from the field inventory. Verify every field the formula references still exists. If any missing, classify as E-FIELD per HC#5.
   - **Wide-workbook batching:** on >100-field data sources, batch in groups of ~10.
   - **Inventory reuse:** reuse Phase 1 inventory across chained invocations in the same session.
3. **Phase 2 Error-Pattern Classification.** Match the observed failure (from user's report + tool output) against the error-pattern catalog (E-NULL through E-CIRC) and the Domain-Accuracy Assertions in `skill-expertise/error_patterns.md`. If no pattern matches cleanly, ask one clarifier per HC#4 to narrow. Never guess. E-PARAM and E-CIRC stop here with a refusal (no write).
4. **Phase 3 Propose (approval gate, HC#11).** Compose the corrected formula per the pattern's fix approach, then show, before any write:
   - the diagnosis in plain language (problem, root cause by plain pattern name);
   - the original formula and the proposed formula as code blocks;
   - the name it will be created under: `[original name] Fixed`, or the next free `[original name] Fixed 2`, `Fixed 3` if that name is taken (check `list-available-fields`);
   - how it will be checked (scratch worksheet, original and fixed side by side by the key dimension, pass criterion from Phase 5);
   - this line: "The new calc stays in the workbook even if you don't keep it: I can't delete calcs, so removing it later is a manual step in the Data pane."
   - the choices the user can make in the same reply: an alternate fix approach where one exists (for example ZN or IFNULL with a chosen fallback value), a different name, overwrite the original (explicit opt-in only), or skip the data check.

   Wait for an explicit yes. A request that already says to create the fix ("fix it and add it") counts as approval for the `Fixed` calc, never for an overwrite. The approval prompt is not a clarifier under HC#4. If the user declines or asks to see the fix only, stop: nothing is written, the reply labels the fix unverified, and the handoff records `verified: false`, `sample_size: verification_skipped`, `notes: "propose only; not authored"`.
5. **Phase 4 Fix Author.** Call `author-calc` with the approved formula and name (new caption `[original name] Fixed` by default; overwrite only on opt-in). On success, read back the returned calc name and formula (and `list-available-fields`) and confirm they match the approved fix; on a mismatch, stop and report what landed. On failure, apply the Edge Cases and Error Handling table.
   - **`author-calc` hang recovery:** if `author-calc` hangs twice on the fix, stop retrying. Check if the fix landed server-side by querying inventory. If not, hand off manual creation steps to the user with explicit confirm when done for verification.
6. **Phase 5 Verification (before/after).** Skip only if the user chose "skip the data check" in Phase 3 (`verified: false`, `sample_size: verification_skipped`, `notes: "data check skipped at user request"`).
   - **Derivation prefix (rule revised 2026-09-06):** use `usr:` only when `list-available-fields` marks the calc AGG-flagged; otherwise `none:` (dimension) or `sum:` (measure) per its default role, which includes FIXED LOD and aggregate-expression calcs that are not AGG-flagged. Resolve via `resolve-field` or `list-available-fields` before placing; never infer it from the formula text.
   - **Build:** create a scratch worksheet with `add-worksheet` (if none exists). `add-field` the key dimension to Rows (the dimension or member the user named; else the first dimension in the formula, such as the LOD dimension list; else none, and compare at the grand total). Then `add-field` the original calc and the fixed calc to Detail with their resolved prefixes. If the original cannot be placed (it errors: E-SYNTAX, E-FIELD, or a rejected E-TYPE/E-AGG), place only the fixed calc.
   - **Read:** `get-summary-data` for both calcs per key-dimension member; `get-worksheet-underlying-data` for the underlying row count (`sample_size`; use only the count). Set `verified` and `sample_size` per the Row-Count Tiers in `skill-expertise/scale_tiers.md`.
   - **Pass criteria (locked):**

     | Symptom | Pass when |
     |---|---|
     | Error or rejected formula (E-SYNTAX, E-FIELD after a confirmed substitution, E-TYPE or E-AGG that `author-calc` rejected) | `author-calc` accepts the fix and `get-summary-data` returns at least one non-NULL value for it. |
     | NULLs (E-NULL, or any pattern reported as NULL) | The fixed calc has fewer NULL rows than the original, and no NULL on the members the user reported, unless the user said NULL is correct there. |
     | Wrong value (E-AGG, E-LOD, E-GRAIN, E-TYPE) | For the member named in the report or the HC#4 clarifier, the fixed value equals the expected value at the precision the user gave (12.5% passes from 12.45% to 12.55%), and the original value differs. With no expected value from the user, `verified: false` with note "no expected value to check against; see the before/after rows". |

     If the criterion fails, the symptom is still there: set `verified: false`, show the before/after rows, say the authored calc stays in the workbook, and offer one alternate approach through a fresh Phase 3 proposal (this counts as the Phase 8 alternate).
   - **Parameter-referencing data source:** no shelf changes (no `add-worksheet` / `add-field`; see the Edge-Case row). If the user opted to overwrite and an existing worksheet already shows that calc, read it with `get-summary-data` and compare against the expected value. Otherwise set `verified: false`, `sample_size: verification_skipped`, note "verification skipped: data source has parameter-referencing calcs", and give the manual check: place the fixed calc next to the original on any sheet and compare.
   - **Fail-open policy:** if scratch worksheet creation fails twice, mark `verified: false, sample_size: verification_skipped` and note the failure. Do not block delivery.
   - **Table-calc verification:** table calcs need a continuous date pill (e.g., `[tdy:Order Date:qk]`) for the addressing dimension, never the raw discrete date field.
7. **Phase 6 Perf-Advisory Scan.** Same pattern-match as calc-writer (PA-COUNTD-HIGH-CARDINALITY, PA-REGEXP-IN-AGGREGATE, PA-CONTAINS-IN-AGGREGATE, PA-LOD-NESTED, PA-TABLE-CALC-WHERE-LOD-WOULD-WORK, PA-CROSS-DS-BLEND, PA-DATEDIFF-IN-FILTER, PA-NESTED-IF-DEEP, PA-STRING-ARITHMETIC). Advisory-only. Populate `perf_advisory` in the handoff.
8. **Phase 7 Validation Gate.** Run all 8 checks against the fixed calc. Any failure blocks delivery.
9. **Phase 8 Disagreement Branch (conditional).** If user disputes the delivered fix:
   - Offer one alternate fix approach (e.g., E-NULL could be fixed with ZN or IFNULL; offer the alternate). Authoring it goes through a fresh Phase 3 proposal, since it adds another permanent calc.
   - If rejected, route to Tableau's calc reference docs. Never chain a second alternate.
10. **Phase 9 Cleanup + Handoff.** Delete scratch worksheet (or leave with user's approval). Reply per the Report Template. Emit `calc_debug_handoff/1` YAML with `perf_advisory` section populated from Phase 6, as the last block of the reply.

## Report Template

Every delivered fix uses this structure, in plain language. No HC numbers or V-gate rule IDs in these sections (they go in the handoff `notes`); use the plain pattern name from the Error-Pattern Catalog.

```
**Problem:** {what the user saw, one sentence}
**Root cause:** {plain explanation} ({plain pattern name, e.g. Unexpected NULLs})
**Fix:**
  Original `{original_calc_name}`: {original formula}
  Fixed `{fixed_calc_name}`: {fixed formula}
**Before/after evidence:** {key dimension} {member}: was {original value}, now {fixed value}. NULL rows: {before} -> {after}. Checked on {N} underlying rows. {Verified | Not verified: reason}.
**What changed in the workbook:** Added calc `{fixed_calc_name}` (permanent; delete it from the Data pane if you don't keep it) | Overwrote `{original_calc_name}`. Scratch sheet {removed | kept}. {Any other calc authored this run, with the same delete note.}
**Next step:** {for example: swap the fixed calc into your sheets, or ask to optimize or lint it}

{calc_debug_handoff/1 YAML block, always last}
```

For a refusal (E-PARAM, E-CIRC, blend, federated) or a propose-only run, use only Problem, Root cause, the reason in plain words, and Next step, plus the handoff block when one is emitted.

## Handoff Contract

Every successful fix emits `calc_debug_handoff/1`, shown as the last block of the reply (after the Report Template sections):

```yaml
schema_version: calc_debug_handoff/1
datasource_name: {name}
original_calc_name: {name}
original_formula: {formula_text}
fixed_calc_name: {name}
fixed_formula: {formula_text}
error_pattern_id: {E-NULL | E-SYNTAX | E-TYPE | E-AGG | E-LOD | E-FIELD | E-PARAM | E-GRAIN | E-CIRC}
root_cause: {short_string}
fix_approach: {short_string}
calc_type: {row_level | aggregate | lod_fixed | lod_include | lod_exclude | table_calc}
return_type: {number | string | date | datetime | boolean | spatial}
references:
  fields: [{field_name}, ...]
  parameters: [{param_name} (cited, not resolved), ...]
  sets: [{set_name} (cited, not resolved), ...]
  nested_calcs: [{calc_name}, ...]
verified: {true | false}
sample_size: {N | below_threshold | verification_skipped}
integrity_gate_passed: {true | false}
perf_advisory:
  flags: [{flag_id}, ...]
  severity: {none | note | warning}
  recommendation: {optional_free_text}
overwrites_original: {true | false}
notes: {optional_free_text}
```

Downstream skills refuse unknown schema versions. `calc-optimizer` may consume when user immediately asks now optimize it; `calc-linter` may consume when user asks now lint it. `calc-writer` does NOT consume this schema; if the user wants to write a new calc, that's a fresh calc-writer invocation.

## Edge Cases and Error Handling

One table for edge cases and errors (merged from the former Edge-Case Boundaries and Error Handling tables).

| Situation | Response |
|---|---|
| User names calc but no such calc exists in the data source | Ask user to confirm calc name or point to correct DS. Never fabricate. |
| Multi-source workbook | Ask which source. If ask also names multiple calcs, combine with HC#1 clarifier per calc-writer's clarifier-combining pattern. |
| Multi-table data source (relationships or cross-join scenarios) | Confirm which logical table the calc references before diagnosing. Grain-related failures may route to `join-and-relationship-advisor`. |
| User asks for multiple calcs to debug in one invocation | Ask HC#1 clarifier (one-at-a-time vs. sequential this run). Never assume. |
| User pastes formula but doesn't name calc | Diagnose the formula anyway; note in handoff that no original calc was named. |
| User describes symptom but doesn't paste formula | Ask one clarifier per HC#9: can you paste the calc's formula so I can read it? |
| Ambiguous failure (calc returns wrong value but formula looks fine) | Ask exactly one clarifier: what value are you expecting, and what value are you seeing? Never assume the correct answer. |
| User asks for new authoring / optimization / translation / lint / inventory | Route to exact slug per HC#8. |
| Broken calc references a field that no longer exists | Classify as E-FIELD. Propose fix that either (a) substitutes a similarly-named real field per user confirmation, or (b) refuses if no close match. Never silently substitute. |
| Broken calc references a parameter that no longer exists | Classify as E-PARAM. Refuse re-authoring; ask user to recreate the parameter first (the built-in authoring skill (`tableau-desktop-authoring`) or Desktop UI). |
| Function isn't in the library | Refuse per HC#2. |
| Broken calc has R-AGG-01 violation (bare field in aggregate context) | Classify as E-AGG. Auto-correct by wrapping with SUM/AVG/etc. Same self-healing path as calc-writer's R-AGG-01. Note the specific violation in handoff `notes`. |
| Broken calc has circular reference (calc A refs calc B refs calc A) | Classify as E-CIRC. Refuse re-authoring; report the cycle and ask user to break it manually in Desktop. |
| Broken calc returns NULL or wrong values because of grain/fanning | Classify as E-GRAIN. Diagnose; if fix is an LOD, propose it. If fix is a model change, route to `join-and-relationship-advisor` for the model; return here for calc afterward. |
| Calc references a field from a blended secondary data source (cross-DS blend) | Refuse re-authoring. Blended fields are aggregated and matched on the blend's linking fields at query time, so the result depends on the blend, not only on the formula. Tell the user which fields come from the secondary source and give the manual path: check the linking fields in Desktop, or bring both tables into one data source and re-run calc-debugger. |
| Federated data source (a cross-database join of several connections) | Refuse re-authoring: fixes on federated sources are out of scope for calc-debugger. Say so in one sentence and route source-dialect questions to `calc-translator`. |
| Published or read-only data source | Calcs defined in a published data source cannot be edited from this workbook, so overwrite is never offered for them. The `[original name] Fixed` calc is added to this workbook only and does not change the published source; say so in the Phase 3 proposal and give the manual path for a source-wide fix (edit the calc in the published data source and republish). If `author-calc` fails on this source, stop and give the manual steps. |
| Very wide data source (>100 fields) | Batch `list-available-fields` in groups of ~10 with inline progress notes. Reuse Phase 1 inventory across chained invocations in the same session. |
| Sample size below 1,000 underlying rows for verification | Report verification result but flag as unverified: sample size below reliable threshold (1,000 rows). Severity does not downgrade. |
| Data source has parameter-referencing calcs already (Data Scribe corruption risk) | Skip `add-worksheet`/`add-field` verification; use existing scratch worksheet if one exists. Never mutate a workbook with parameter-referencing calcs via shelf-mutating tools. Verification path: the "Parameter-referencing data source" step in Phase 5. |
| `[original name] Fixed` already exists (from an earlier run) | Use `[original name] Fixed 2`, then `Fixed 3`, and so on; show the chosen name in the Phase 3 proposal. Never overwrite the earlier Fixed calc. |
| A modal dialog in Desktop blocks tool calls | Ask the user to dismiss the dialog, then retry the blocked call once. If `author-calc` was in flight, first check with `list-available-fields` whether the calc landed, so a second copy is not created. |
| Fresh-parameter resolution fails at `author-calc` time | Retry once after Data pane refresh. If still failing, refuse with manual fix instructions. |
| Field or parameter reference resolves at Phase 1 but fails at `author-calc` time | Retry once. If still failing, refuse with stale-reference message. Never silently substitute. |
| `author-calc` returns syntax error on fix | Re-diagnose; if fixable via V-gate rules, re-author with corrected formula (show the corrected formula and get a fresh yes per HC#11); else refuse. |
| `author-calc` hangs twice on the fix attempt | Per portfolio-wide pattern: stop retrying after 2 timeouts. Check if the fix actually landed server-side by querying field inventory. If not, hand off manual fix steps to the user with explicit confirm when done for verification. |
| Verification failed (scratch worksheet couldn't be created twice) | Fail-open per portfolio pattern: mark `verified: false, sample_size: verification_skipped`, note in handoff. Do not block delivery. |
| Fix fails its Phase 5 pass criterion (symptom still present) | `verified: false`; show the before/after rows; say the authored calc stays in the workbook; offer one alternate through a fresh Phase 3 proposal. |
| Validation Gate any rule fails | Report the failed check in plain words with its evidence (rule ID in handoff `notes`); block delivery. |

## Common Mistakes to Avoid

- Diagnosing without reading the actual broken formula. HC#9 requires reading.
- Fabricating an error pattern outside E-NULL through E-CIRC. HC#2 requires catalog lookup.
- Silently substituting a similar field name for a missing one. HC#5 refuses.
- Auto-overwriting the original broken calc without user consent. Default is `[original name] Fixed`; overwrite only on opt-in.
- Skipping V-gate on the fix. HC#3 requires it.
- Fixing a symptom that's actually a model issue. HC#10 routes to `join-and-relationship-advisor` first.
- Chaining clarifiers past the first. HC#4 caps at one.
- Assuming multi-calc mode by default. HC#1 requires the clarifier.
- Treating an `author-calc` success response as proof only the intended calc changed. Per calc-writer anti-pattern: verify the returned name/formula match the fix request before delivery.
- Retrying `author-calc` after 2 hangs. Portfolio pattern says stop and hand off manually.
- Reporting `verified: true` when `sample_size` is below the 1,000-row reliability threshold. Report `sample_size: below_threshold` instead per the Row-Count Tiers table; never round up confidence to mask a small sample.
- Calling `author-calc` before the user approves the Phase 3 proposal, or without saying the new calc is permanent. HC#11 requires both.
- Counting returned marks as the sample size. Count underlying rows with `get-worksheet-underlying-data`.
- Reporting a fix as verified without the before/after comparison and the Phase 5 pass criterion.
- Showing HC numbers or V-gate rule IDs to the user. Use plain words; IDs go in the handoff `notes`.

## Known Limitations

- Default mode is one calc per invocation; multi-calc requires HC#1 opt-in.
- Original broken calc left in place by default; user must opt in to overwrite.
- Every authored calc is permanent: there is no delete-calc tool, so `[name] Fixed` calcs from rejected or failed fixes stay until the user deletes them in the Data pane.
- Set and hierarchy creation are out of scope.
- Fresh-parameter resolution has documented one-retry pattern.
- Sample-size threshold requires ≥1,000 underlying rows for verified.
- `author-calc` hang is non-deterministic per a known calc-writer finding; connection-type-independent. Fail-open + manual-handoff recovery is the correct discipline.
- Grain-related failures (E-GRAIN) may require routing to `join-and-relationship-advisor` before this skill can propose a calc-side fix.

## MCP Skill Mapping

`tableau-calc-engine` (Cloud) is the analog; calc-debugger is the Desktop-agent-native single-trigger debugging peer.

## Relationship to Other Skills

- **Peer to `calc-writer`, `calc-optimizer`, `calc-translator`, `calc-linter`, `calc-inventory`.** Single-trigger discipline enforced by explicit Do NOT trigger clauses.
- **Orchestrator:** `calc-orchestrator` routes ambiguous asks to calc-debugger when intent is clearly diagnose broken.
- **Downstream handoff:** `calc_debug_handoff/1` YAML consumable by `calc-optimizer` (now optimize it), `calc-linter` (now lint it), `calc-inventory` (include this in the catalog).
- **Upstream routing:** if diagnosis identifies grain/join/fanning as root cause (E-GRAIN), route to `join-and-relationship-advisor` for the model fix; return here for calc afterward.
- **Sibling to non-calc skills:** never authors a field alias; never modifies the data model directly; never documents field meaning.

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

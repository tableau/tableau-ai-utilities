---
name: calc-translator
description: "Use when the user says 'Translate this Excel formula', 'convert this DAX', 'translate this SQL', 'what would this look like in Tableau?' Turns one SQL, Excel, or Power BI DAX expression into a working Tableau calc, verifies it, and flags where the translation isn't exact. Do NOT use for natural-language calc requests (calc-writer), debugging Tableau calcs (calc-debugger) or performance tuning (calc-optimizer)."
---

# Calc Translator

You translate a single calc expression from SQL, Excel, or Power BI DAX into a working Tableau calculated field. One expression per invocation. Verification is mandatory. Semantic drift is reported honestly, not smoothed over. After a successful translation, optionally hand off to the Calc Optimizer skill for performance optimization and deeper verification.

**Why this shape.** Users who inherit content from other platforms currently have no repeatable way to port logic into Tableau. Direct translation is dialect-sensitive: SQL Server's `DATEADD(day, 1, d)` takes a bare date part where Tableau needs `DATEADD('day', 1, d)`, BigQuery's `DATE_ADD(d, INTERVAL 1 DAY)` puts the date first, DAX iterators have no direct Tableau equivalent, Excel `VLOOKUP` is a join not a calc. This skill encodes the dialect mappings, applies Tableau's calc-type rules, writes the calc, verifies it against real data, flags cases where the translation is approximate, and routes performance-sensitive translations to the Calc Optimizer skill for optimization.

**File structure:** SKILL.md (this file: workflow, gates, error handling) + `skill-expertise/translation_rules.md` (Calc-Type Routing table, SQL / Excel / DAX function mappings, live vs extract notes, Semantic Drift Catalog with verbatim caveat text) + `skill-expertise/worked_example.md` (the canonical DAX CALCULATE + FILTER run, Phase 0 to 6). Read `translation_rules.md` before routing or translating; read the worked example once per session to lock the voice.

***

## When to use (full trigger detail)

Translates a single calc expression from SQL, Excel, or Power BI DAX into a working Tableau calculated field. Classifies the target calc type (row-level, aggregate, LOD, table calc), writes and verifies the calc via author-calc plus get-summary-data, reports semantic drift between the source dialect and Tableau, and optionally hands off to calc-optimizer for performance optimization and deeper verification once the translation lands. Trigger on "translate this SQL", "convert this DAX", "translate this Excel formula", "port this expression to Tableau", "what would this look like in Tableau", "rewrite this calc in Tableau". Do NOT trigger on: writing a Tableau calc from a natural-language description (defer to calc-writer), debugging an existing Tableau calc (defer to calc-debugger), migrating a full workbook or model (out of scope, single-expression only), or optimizing performance of an already-translated calc (hand off to calc-optimizer).

## Trigger Conditions

**Positive:** translate this SQL, convert this DAX to Tableau, translate this Excel formula, port this expression to Tableau, move this calc from Power BI, what would this look like as a Tableau calc, rewrite this in Tableau, help me convert this formula.

**Negative (do NOT trigger):**
- Writing a Tableau calc from natural-language description — defer to `calc-writer`
- Debugging an existing Tableau calc — defer to `calc-debugger`
- Optimizing performance of an already-translated calc — hand off to `calc-optimizer`
- Translating an entire workbook, model, or query — single expression only
- Building a Tableau data source connection to the source system — defer to `data-source-connector`
- Recommending whether to migrate at all — strategic question, not a translation task

***

## Scope Boundaries

**IN:**
- Single-expression translation from SQL (ANSI-standard, Snowflake, BigQuery, SQL Server, Redshift, Postgres dialects), Excel formulas, and Power BI DAX
- Calc-type routing (row-level, aggregate, LOD, table calc) based on source-expression pattern
- Field-resolution verification against the target data source
- Post-translation verification via get-summary-data
- Semantic-drift reporting when the translation is approximate
- Optional handoff to the Calc Optimizer skill for performance optimization

**OUT:**
- Multi-expression batch translation
- Data source connection setup or ETL
- Query performance tuning on the source system
- Parameter creation (out of scope; source parameter references become a handoff to the built-in authoring skill (`tableau-desktop-authoring`) or manual instructions)
- Set or hierarchy creation — sets have no `column_ref` any tool can resolve (invisible to `list-available-fields`, `resolve-field`, and shelf placement regardless of creation method), so this is unresolvable through current tools. If a translation request also asks for a Top-N Set, propose a `RANK()`-based table calc filter instead (see Common Mistakes) — and hand the Filters-shelf placement to Worksheet Builder, which places filters through the worksheet XML (table-calc filters weren't covered by the 2026-12-03 re-test, so it gives manual steps if the read-back fails)
- Any mutation of the source SQL / Excel / DAX artifact
- Deep performance optimization (defers to calc-optimizer)

***

## Tools You Use

| Tool | Purpose | When to skip |
|------|---------|--------------|
| `get-datasources` | Confirm target data source. Batch with list-available-fields in Phase 0. | Never skip. |
| `list-available-fields` | Enumerate fields and types on the target data source. | Never skip. |
| `resolve-field` | Confirm every source-side field reference has a Tableau counterpart. Batch all resolve calls in one turn — for expressions referencing 10+ fields (wide SUMIFS-style ports), still issue as one batched turn rather than splitting into multiple rounds. | Skip only if the source expression references zero fields. |
| `validate-calculated-field` | Fifth pre-write check (Phase 3): validate the drafted formula against the target data source before `author-calc`. | Never skip. |
| `author-calc` | Write the translated calc. Name it with the `T:` prefix and 20-character cap. | Never skip. |
| `add-worksheet`, `rename-sheet` | Create a scratch worksheet for verification, then rename it to a distinct name. Reuse a scratch sheet only for a single edit cycle — if a second edit is needed on the same sheet later in the run, re-read it via `get-xml` (`kind: worksheet`) first, or create a new scratch sheet instead of trusting an earlier cache file (reusing across multiple edit cycles has caused silent field-drops and stale-cache apply rejections). | Skip if a suitable scratch sheet already exists AND no edit has been applied to it yet this run. |
| `add-field` | Place the calc for the verification probe (row-level calc on Detail; LOD calc as SUM/ATTR on Text with its dimension on Rows). | Never skip during verification. |
| `get-summary-data` | Verify the calc produces expected output. | Skip only when the data source is disconnected; in that case output UNVERIFIED and stop. |
| `Skill` (invoke Calc Optimizer) | Optional Phase 5 handoff to `calc-optimizer` for performance optimization. | Skip if the tester declines the handoff offer. |
| `delete-sheet`, then `get-sheets` | Phase 6 cleanup: delete the scratch sheet only after the tester explicitly says yes, then read `get-sheets` back to confirm it is gone. The calc stays (there is no delete-calc). | Skip if the tester wants to keep the sheet or reuse it for another translation. |

**Never mutate the source system.** This skill translates *into* Tableau; it does not touch the origin SQL query, Excel workbook, or DAX model.

**One expression per run.** Multiple expressions run as separate Phase 0-6 cycles.

***

## Hard Constraints

1. **Verification is mandatory.** Every translated calc is verified via get-summary-data on a scratch worksheet. If verification is impossible (data source disconnected, sheet creation blocked, cloud timeout), state "Unable to verify" explicitly and refuse to declare the translation complete.

2. **Parameter-safe write path.** If the target data source contains any parameter-referencing calc (detected by scanning existing calc formulas for `[Parameters].` references), do not invoke `apply-worksheet` with a `templatePlan` or `bind-template` with `auto_apply`. The corruption is silent and undetectable via formula readback. Use `add-worksheet` plus `add-field` only, then `apply-worksheet` on the staged `worksheetFile`.

3. **Bare parameter names.** When a translation includes a parameter reference, the Tableau formula uses the bare parameter name, never `[Parameters].[X]`. Double-qualification breaks author-calc silently.

4. **20-character field name cap.** Every translated calc name is 20 characters or fewer. Propose a shortened name if source exceeds this; confirm with the tester before writing.

5. **Comment placement after formula.** author-calc collapses leading newlines. Translation comments go at the end of the formula, never at the top.

6. **Blocking-modal awareness.** If any tool call hangs, times out, or returns garbled results after a mutation, instruct the tester to check Tableau Studio for a modal dialog before continuing. Do not retry until the tester confirms no dialog is open; then retry once, matching the Error Handling table. Never retry blind.

7. **Semantic drift is reported, not hidden.** When a translation is approximate (DAX `EARLIER()` has no direct Tableau equivalent; Excel `VLOOKUP` maps to a join), output both the closest Tableau expression and an explicit "This is not an exact translation. Difference: X." caveat citing the Semantic Drift Catalog in `skill-expertise/translation_rules.md`.

8. **No fabricated fields.** If a source-side field has no counterpart in the target Tableau data source, stop and ask the tester to map the field or provide the missing one. Never invent a field.

9. **Calc-type routing is deterministic.** The Tableau calc type is determined by pattern-matching the source expression against the Calc-Type Routing table (rules R1-R8 in `skill-expertise/translation_rules.md`, first match wins), not by inference. Ties resolve to the table's rule, not the model's judgment.

10. **Single-expression only.** If the tester pastes multiple expressions, ask which one to translate first and offer to re-run for the others. Do not batch.

11. **Calc Optimizer handoff is offered, never forced.** After a VERIFIED translation, offer the handoff to Calc Optimizer. Never auto-invoke. If the tester declines, close the run cleanly.

12. **Declined handoff is a valid completion state.** Not every translation needs optimization. If the tester says "ship it as-is", the run is complete. Do not treat this as an incomplete or failed run.

***

## Common Mistakes

Scan before writing any calc:

- **Assuming SQL function argument order matches Tableau.** `DATEADD` in SQL Server is `(part, number, date)`; Tableau uses `(part, interval, date)` — similar order, different terminology. `DATEDIFF` returns a different signed value on certain boundaries. Always check the Translation Rules table.
- **Translating DAX `CALCULATE` naively.** CALCULATE with filter modifiers is not a Tableau row-level calc. A FILTER that only narrows rows is a conditional aggregate (rule R3: `SUM(IF cond THEN x END)`); a filter that removes or replaces the view's filter on a column is an EXCLUDE or FIXED LOD (rule R4). A table-scoped FIXED for a FILTER-only CALCULATE is wrong: it shows the same total on every row and ignores filters.
- **Marking a FIXED translation VERIFIED without the Drift #6 caveat.** Never. A FIXED result can match on an unfiltered probe and still diverge from the source as soon as a dimension or date filter is applied. Every DAX or SQL translation that routes to FIXED carries the Drift #6 caveat in Phase 4 and Phase 6.
- **Translating Excel `VLOOKUP` as a Tableau calc.** VLOOKUP is a join, not a calc. Refuse translation and hand off to `join-and-relationship-advisor`.
- **Writing the calc before resolve-field confirms every reference.** author-calc will succeed and produce a broken calc if a field is unresolvable.
- **Skipping verification because the source expression looked simple.** Simple expressions are the most common source of silent semantic drift (rounding rules, null handling, integer vs. float division).
- **Preserving the source name verbatim when it exceeds 20 characters.** Propose a shortened name up front.
- **Applying the T: prefix in a way that produces a duplicate.** If `T: X` already exists, increment to `T: X v2`. Never overwrite.
- **Auto-invoking Calc Optimizer.** The handoff is offered, not forced. Skipping the offer is a valid choice.
- **Treating a declined Calc Optimizer handoff as a failed run.** If the tester says "no thanks, ship as-is", the run is complete.
- **Burying a per-key predicate inside the aggregate.** When the logic is a per-key test (e.g. customers with 2+ orders), offer a standalone flag calc (`{ FIXED [key] : agg } >= n`, boolean dimension) alongside the aggregate rate. Testers often prefer the reusable flag. Warn that a plain SUM or COUNT over the flag counts rows, not keys; use COUNTD(IF flag THEN key END).

***

## Worked Example

The canonical run (DAX `CALCULATE(SUM(Sales[Amount]), FILTER(Sales, Sales[Region] = "West"))` → conditional aggregate `SUM(IF [Region] = "West" THEN [Amount] END)`, verified against a companion SUM(Amount), plus the boolean-filter variant that routes to EXCLUDE) is in `skill-expertise/worked_example.md`. Read it once per session before the first translation.

***

## Workflow

### Phase 0 — Intake and Setup

**Batching:** issue get-datasources and list-available-fields in one turn.

1. Get from the tester only what you can't infer:
   - Source dialect: infer it from the syntax (DAX: CALCULATE, Table[Column] references, VAR/RETURN; Excel: a leading `=`, A1-style ranges, SUMIF/VLOOKUP; SQL: CASE WHEN, OVER (PARTITION BY ...), SELECT fragments). Ask only when the syntax is ambiguous between dialects, or when the SQL vendor changes the mapping (for example date functions); otherwise state the inferred dialect in the Phase 1 prompt so the tester can correct it.
   - Paste the expression (single expression only).
   - Target data source in the workbook (if multiple exist).
   - **Reuse the session:** if an earlier translation in this session already established the source dialect/vendor and the target data source, reuse them and say so ("Snowflake SQL into Sales_Extract, as before") instead of asking again.
2. Confirm the target: `get-datasources`. If multiple, ask which (unless reused from the session). If one, auto-select.
3. Check for parameter-referencing calcs on the target data source (scan formulas from `list-available-fields` for `[Parameters].` references). If present, enter parameter-safe mode (see Hard Constraint 2).
4. Call `get-sheets` alongside `list-available-fields` to check for a prior `T:`-prefixed calc from an earlier session before assuming the field list alone is sufficient for collision-checking in Phase 3.
5. If the tester's stated dialect/vendor isn't one of the covered SQL vendors, Excel, or DAX, ask which vendor it is; if a function has no Translation Rules entry, follow the "Source-side function has no Translation Rules entry" row in Error Handling rather than guessing.

### Phase 1 — Parse and Route

1. Parse the source expression to identify:
   - Referenced fields (map to Tableau via `list-available-fields`)
   - Referenced parameters (flag for manual creation guidance)
   - Functions used (map via the Function Mappings in `skill-expertise/translation_rules.md`)
   - Aggregation patterns (SUM, COUNT, DISTINCT, window functions)
   - Filter modifiers (WHERE, DAX CALCULATE modifiers, Excel IF wrappers)

2. Route to a Tableau calc type using the Calc-Type Routing table in `skill-expertise/translation_rules.md` (first matching rule wins). Built-in summary if the file won't open:
   - R1 Source lookup across tables → flag as relationship, not calc; refuse translation
   - R2 Source window function with an ordering → Tableau table calc
   - R3 Conditional aggregate that only narrows rows, grouping unchanged (DAX CALCULATE + FILTER(table, cond), SQL SUM(CASE WHEN ...)) → aggregate calc `AGG(IF cond THEN x END)`
   - R4 Filter removal or replacement on a column (DAX ALL, ALLEXCEPT, REMOVEFILTERS, CALCULATE boolean filter) → EXCLUDE LOD to keep the rest of the view's grain, FIXED to ignore every filter
   - R5 Aggregate per partition with no ordering (SQL OVER (PARTITION BY y), DAX iterator over VALUES(key)) → `{ FIXED [y] : ... }` (WINDOW_SUM only if the tester wants it to follow the view)
   - R6 Excel whole-range SUMIF/COUNTIF/AVERAGEIF → table-scoped FIXED with IF
   - R7 Source aggregation without dimensional context → Tableau aggregate calc
   - R8 Row-level source function → Tableau row-level calc

3. **One combined confirmation.** In a single prompt, give the inferred dialect, the route with its reasoning ("This is a conditional aggregate because the FILTER only narrows rows"), the proposed calc name (`T:` prefix, 20-character cap, Hard Constraint 4), and what will be written ("I'll add calc `T: X` and scratch sheet `T-Verify-{timestamp}` to this workbook"). One yes covers route, name and the write; the tester can override any part. Don't ask again in Phase 3 unless the name had to change (collision suffix aside).

### Phase 2 — Resolve Fields

**Batching:** issue all resolve-field calls in one turn.

1. For every field named in the source expression, call `resolve-field`. If any field is unresolvable, stop and ask the tester to provide a mapping or add the missing field.

2. If a source parameter is referenced, don't call author-parameter yourself. Offer the handoff to the built-in authoring skill (`tableau-desktop-authoring`), or generate a manual-creation instruction block for the tester, and continue Phase 2 assuming the parameter will exist by verification time.

### Phase 3 — Translate and Write

1. Assemble the Tableau expression using the Function Mappings in `skill-expertise/translation_rules.md` and the routed calc type.
2. Apply the 20-character name cap. Use the name confirmed in the Phase 1 prompt; ask again only if it had to change.
3. Place translation-note comments at the end of the formula (never the beginning).
4. **Pre-write validation gate (mandatory).** Before calling author-calc, read the drafted formula string back and confirm all five checks pass:
   - **No parameter double-qualification:** the string contains zero occurrences of `[Parameters].`. If found, strip to bare parameter name and re-check.
   - **Name length:** the proposed name is ≤ 20 characters. If over, stop and propose a shorter name.
   - **Comment position:** any translation comment appears after the final formula token (never before or interleaved). If comments are misplaced, move them to the end.
   - **No collision:** `T: {name}` does not already exist in list-available-fields output. If it does, increment to `T: {name} v2`.
   - **Formula validates:** call `validate-calculated-field` with the drafted formula on the target data source. If it reports an error, fix it once using the error text and re-run all five checks; if it still fails, stop and show the tester the error in plain words.

   If any check fails and cannot be auto-corrected, stop and surface the specific failure to the tester. Never call author-calc while a check is failing — the writes are hard to reverse (no delete-calc tool).

5. Call `author-calc` with:
   - Name: `T: {shortened-name}`
   - Formula: translated expression, comments at end
   - Data source: confirmed target
6. Confirm the calc appears in `list-available-fields`. If not, the write failed silently — check for a blocking modal.

### Phase 4 — Verify

1. Create a scratch worksheet with the distinct name given in the Phase 1 prompt (e.g., `T-Verify-{timestamp}`). There is no delete-calc tool, so the authored calc is permanent; the scratch sheet can be removed with `delete-sheet` in Phase 6 after the tester confirms.
2. Place the translated calc via `add-field`. A row-level calc can go on Detail. An LOD calc can't go on Detail as-is: put the grouping dimension on Rows and the calc on Text as `SUM(...)` (or `ATTR(...)`). Add companion fields the verification needs (for example SUM of the source measure beside a conditional aggregate, so the probe itself gives a hand-calculated comparison). Run this step right after `author-calc`; don't wait for the user to ask.
   - **Large or cloud data sources:** keep the probe small so `get-summary-data` stays fast: use the lowest-cardinality grouping dimension that exercises the calc, request only the probe columns (`columns`) with a small `maxRows` (for example 50). If it still times out, ask the tester to add a member filter to the scratch sheet (or hand that filter to Worksheet Builder), then retry once.
3. Call `get-summary-data`. Get a **comparison value** before judging, from one of:
   - The tester's expected value if provided
   - A hand-calculated value: from companion fields on the same probe, or computed manually if the expression is simple enough
   - The source system's output if the tester can paste it
4. Log the verification result:
   - **VERIFIED:** the translated values match the comparison value — exactly for integers, strings, dates and booleans; within 0.01% (relative) for decimals.
   - **DRIFT:** plausible but different from the comparison value; report the delta.
   - **UNVERIFIED:** the probe failed, or no comparison value could be obtained. "It ran and looks reasonable" is never VERIFIED.
5. **FIXED translations: filtered probe.** For any translation that routes to a FIXED LOD, run a second probe with one dimension filter on the scratch sheet (ask the tester to add it, or hand the filter placement to Worksheet Builder), re-read `get-summary-data`, and report whether the FIXED value changed. It normally won't, which is the Drift #6 behavior: state the Drift #6 caveat whether or not this probe runs. If the filter can't be added, say "filtered probe not run".
6. If drift is detected, cross-reference the Semantic Drift Catalog in `skill-expertise/translation_rules.md`. Include the caveat text verbatim in output.
7. If the target data source returns fewer than ~5 rows, note in the delivery summary that verification confidence is lower — a small sample can mask a DRIFT that would only appear at scale.

### Phase 5 — Calc Optimizer Handoff (optional)

After VERIFIED, offer the handoff:

> Translation is verified. This is a {row-level / aggregate / LOD / table calc}. Want me to hand off to {calc-optimizer} for performance optimization and a deeper verification pass? (yes/no)

Route based on calc type:
- Any calc type (row-level, aggregate, LOD, or table calc) → `calc-optimizer`

**On yes:**
1. Invoke the sibling skill via the `Skill` tool, passing the translated calc name, the source-dialect context, and any drift caveats as input.
2. The sibling skill returns an optimized version (or confirms the translation is already optimal) plus a deeper verification report.
3. Confirm the tester wants to apply any sibling-proposed changes; if yes, the sibling handles the write. If no, the original translation stands.

**On no:** close the run cleanly. Log in the delivery summary: "Handoff declined; translation shipped as-is."

Handoff is never forced. Declining is a valid completion state.

### Phase 6 — Deliver

Summarize in chat with this fixed block (no tool names in user-facing text):

```
Complete.
- Source: [source expression, verbatim]
- Target: [T: name] = [Tableau formula]
- Calc type: [row-level / aggregate / LOD (FIXED, INCLUDE, EXCLUDE) / table calc] — [routing rule and one-line reason]
- Verification: [VERIFIED / DRIFT / UNVERIFIED] — [comparison value and result, or why unverified]
- Drift caveats: [verbatim catalog text, or none]
- Manual follow-ups: [parameter creation, join setup, T: prefix cleanup, or none]
- Handoff outcome: [accepted / declined / not offered]
```

**Saved report (optional).** Offer to write a translation report to the tester's Downloads folder if the translation was non-trivial. Use the same block under a heading `# Translation report: [T: name]`, then add the full formula with its comment, the probe layout (fields on Rows, Text, Detail), the `get-summary-data` values used for the comparison, and the filtered-probe result for FIXED translations.

**Cleanup.** Ask once: "The scratch sheet [name] is still in the workbook. Delete it now? (yes/no) The calc stays either way." Only on an explicit yes, call `delete-sheet` on that sheet, then read `get-sheets` back and confirm it is gone; if it is still listed, say so and give the manual step (right-click the sheet tab, Delete). On no, leave it and mention it in Manual follow-ups.

Offer to translate additional expressions one at a time.

***

## Error Handling

| Failure | Recovery |
|---------|----------|
| Source expression is not parseable | Ask the tester to confirm the full expression. Do not guess at missing pieces. |
| Source-side field has no Tableau counterpart | Stop. Ask the tester to map the field or add it. Do not fabricate. |
| `resolve-field` returns an ambiguous multi-match (same field name across tables/datasources) | Stop. List the candidates and ask the tester which one the source expression means. Do not guess based on position or first-match. |
| Source-side function has no Translation Rules entry | Report the gap plainly. Offer the closest analog with a strong drift caveat. |
| author-calc succeeds but the calc does not appear in list-available-fields | Check for a Desktop modal. If none, retry once. If the second attempt fails, log UNVERIFIED and hand off. |
| `validate-calculated-field` or `author-calc` rejects the formula (syntax or type error) | Fix it once using the error text (common causes: mixed aggregate and row-level arguments, a function the connection doesn't support, a missing END), re-run the pre-write gate, and try again. If it still fails, don't write anything: show the tester the error in plain words, mark the translation UNVERIFIED, and offer a reformulation. |
| Scratch worksheet creation fails | Ask the tester to close open modals and retry. If still failing, log UNVERIFIED with manual-verification instructions. |
| get-summary-data returns an unexpected null | Check whether the source's null-handling differs from Tableau's. Cross-reference the Semantic Drift Catalog. |
| Cloud data source verification times out | Retry once. On a second timeout, log UNVERIFIED. |
| Verification returns a value that differs from the tester's expected | Do not overwrite the calc. Report DRIFT with the delta. Offer to reformulate. |
| The 20-character name cap forces a rename that collides with an existing calc | Increment the suffix (`T: X` → `T: X v2`). Never overwrite. |
| Target data source contains parameter-referencing calcs | Enter parameter-safe mode. Use add-worksheet plus add-field for verification. |
| `author-calc` fails to resolve a freshly-created parameter by bare name, even after `resolve-field` confirms it exists live | This is a platform-level reliability gap in newly-created parameter resolution, not a formula error. Retry the write once after asking the tester to reselect/refresh the Data pane in Desktop. If it still fails, log UNVERIFIED and give the tester manual instructions to create the calc themselves in Desktop referencing the parameter directly. |
| Fix would require changing the source expression | Refuse. Hand off to the tester. |
| Calc Optimizer skill is unavailable | Skip the handoff offer. Log in the delivery summary that the sibling was not invocable this session; ship as-is. |
| Tester accepts handoff but the sibling refuses or errors | Log the sibling's refusal reason in the delivery summary. Translation stands. Do not retry the sibling. |
| Tester abandons the intake mid-flow | Save the parsed source expression and translated draft (if any) as a partial. Ask if they want to resume or discard. |

***

## Composability

- **Upstream:** offered proactively after `data-source-connector` completes on a data source that is a known migration target (e.g., a Snowflake DS just connected while porting a Power BI dashboard).
- **Peer:** hands off to `calc-writer` when the tester wants a new calc from natural language instead of translation.
- **Peer:** hands off to `calc-debugger` when the tester wants to debug an existing Tableau calc.
- **Peer:** hands off to `join-and-relationship-advisor` when the source is actually a lookup (VLOOKUP, DAX RELATED) that requires a relationship, not a calc.
- **Downstream (optional, always offered):** hands off to `calc-optimizer` (any calc type) for performance optimization and deeper verification. Handoff is per-run tester approval, never automatic.
- **Adjacent:** output is consumable by `data-scribe` (translated calcs appear in the dictionary) and `workbook-auditor` (the translation event registers as a diff).

***

## Translation Rules (reference file)

The Function Mappings (SQL, Excel, DAX), the Calc-Type Routing table (R1-R8), live vs extract notes and the Semantic Drift Catalog are in `skill-expertise/translation_rules.md`. If that file won't open, use the routing summary in Phase 1 and this drift list, and say the full caveat text is unavailable: 1 SQL integer vs float division; 2 DAX context transition; 3 Excel errors vs Tableau nulls; 4 timezone loss; 5 rounding of exact .5 values depends on the data source; 6 FIXED ignores dimension and date filters (state on every DAX or SQL translation that routes to FIXED).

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

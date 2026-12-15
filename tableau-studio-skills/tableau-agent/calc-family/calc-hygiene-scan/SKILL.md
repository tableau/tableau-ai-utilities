---
name: calc-hygiene-scan
description: "Use when the user says 'Audit my calcs', 'calc hygiene scan', 'check calc quality', 'find calc issues'. Checks every calculated field against 8 hygiene rules (naming drift, unused calcs, deep nesting, hard-coded values, deprecated functions, LOD overuse) with manual fix steps. Read-only. Not for one calc's style or meaning (use calc-linter or calc-explainer)."
---

# Calc Hygiene Scan

## When to use (full trigger detail)

Audit calc-family hygiene across a Tableau workbook against a locked 8-rule catalog (naming convention drift, missing author captions, unused calcs, excessive nesting depth, hardcoded values that should be parameters, deprecated function usage, cross-DS calcs without rationale, over-reliance on LOD when a simpler pattern works). Read-only. Every finding is a manual Desktop-fix instruction. Opportunistically consumes calc-documenters calc_documentation/1 handoff with V5 formula-hash staleness detection per portfolio-wide HC#15; local-extract fallback when handoff is missing or stale. Autofix candidates route to calc-linter via handoff signal but this skill never mutates. Trigger with calc hygiene scan, audit my calcs, check calc quality, calc-hygiene-scan, review my calcs, calc quality audit, find calc issues. Do NOT trigger on. explaining a single calc in plain language (route to calc-explainer), documenting every calc in detail (route to calc-documenter), calc performance rewrites (route to calc-optimizer), applying naming or hygiene fixes (route to calc-linter), authoring new calcs (route to calc-writer), diagnosing NULL returns (route to calc-debugger), or migrating a calc between datasources (route to calc-migrator).

## Purpose

Audit every calculated field in a Tableau workbook against a locked 8-rule hygiene catalog. Read-only. Every finding is a manual Desktop-fix instruction; autofix candidates (naming drift, deprecated functions, hardcoded values) route to `calc-linter` via handoff signal but this skill never mutates. Opportunistically consumes `calc_documentation/1` handoff from `calc-documenter` with V5 formula-hash staleness detection; local-extract fallback when handoff is missing or stale.

## Trigger Conditions

- calc hygiene scan
- audit my calcs
- check calc quality
- calc-hygiene-scan
- review my calcs
- calc quality audit
- find calc issues
- audit calculated fields

## Do NOT Trigger On

- Explaining a single calc in plain language → route to `calc-explainer`.
- Documenting every calc in detail (full dictionary) → route to `calc-documenter`.
- Listing, inventorying, or cataloging calcs (what calcs exist, reference graph, usage) → route to `calc-inventory`.
- Calc performance rewrites → route to `calc-optimizer`.
- Applying naming or hygiene fixes → route to `calc-linter`.
- Checking one named calc's naming or style ("lint this calc", "check my calc naming" for a single calc) → route to `calc-linter`. This skill sweeps every calc in the workbook.
- Generic or unclear calc asks ("help me with a calc", "I have a calc question") → route to `calc-orchestrator`.
- Authoring new calcs from scratch → route to `calc-writer`.
- Diagnosing NULL returns from a specific calc → route to `calc-debugger`.
- Migrating a calc between datasources → route to `calc-migrator`.
- Producing a summary onepager for stakeholders → route to `workbook-summary-onepager`.

## Scope Boundaries

- **IN.** One workbook per run. Read-only. 8-rule hygiene catalog. Opportunistic `calc_documentation/1` handoff consumption with V5 formula-hash staleness detection per portfolio-wide HC#15; local-extract fallback via `list-available-fields`, `resolve-field`, and formula pattern-matching. Autofix routing signal (`routing.calc_linter: true`) emitted for autofixable findings but never auto-invoked. Handoff schema `calc_hygiene_report/1`. Wide-workbook scale handling per HC#15.
- **OUT.** Any workbook mutation. Applying fixes (route to calc-linter). Explaining a single calc (route to calc-explainer). Bulk documentation (route to calc-documenter). Performance rewrites (route to calc-optimizer). Multi-workbook batch runs. Cross-workbook calc comparison.
- **Deleting calcs.** No tool can delete a calc (platform gap). Every CH-UNUSED-03 fix is the manual Data pane step (right-click the calc > Delete), and CH-UNUSED-03 findings are not routed to any skill.
- **Published-datasource calcs.** Calcs that belong to a published data source (its connection in the workbook XML points to Tableau Server or Tableau Cloud) are evaluated and reported, but flagged "defined in the published data source": the Desktop fix says to edit the published data source, not this workbook, and the finding is not routed to calc-linter.

## The 8-Rule Hygiene Catalog (Locked)

Every finding cites a rule ID. Multi-rule findings tier by highest severity. Full detection criteria, threshold defenses, and worked examples in `skill-expertise/rule_catalog.md`.

| # | Rule | ID | Severity | Signal source | Autofixable? |
|---|---|---|---|---|---|
| 1 | Naming convention drift | CH-NAMING-01 | Info | workbook XML | Yes (route to calc-linter) |
| 2 | Missing author captions | CH-CAPTION-02 | Info | workbook XML | No (author intent required) |
| 3 | Unused calcs (zero references) | CH-UNUSED-03 | Warning | reference graph (handoff) or local-extract usage scan (one `get-xml` kind: none read) | No (removal is destructive and no tool can delete a calc; manual Data pane delete only) |
| 4 | Excessive nesting depth | CH-NESTING-04 | Warning | formula parse | No (rewrite is out of scope for this skill; route to calc-optimizer) |
| 5 | Hardcoded values that should be parameters | CH-HARDCODED-05 | Warning | formula pattern-match against a locked hardcoded-value catalog | Yes (route to calc-linter) |
| 6 | Deprecated function usage | CH-DEPRECATED-06 | Warning | formula pattern-match against a locked deprecated-function list | Yes (route to calc-linter) |
| 7 | Cross-DS calcs without rationale | CH-CROSSDS-07 | Info | reference graph (handoff) with `cross_datasource_reference` flag | No (rationale is author intent; user acknowledges) |
| 8 | Over-reliance on LOD when a simpler pattern works | CH-LOD-OVERUSE-08 | Info | formula pattern-match against the pattern list in `skill-expertise/rule_catalog.md` | No (rewrite is out of scope for this skill; route to calc-optimizer) |

**Multi-rule tagging.** A calc can fire multiple rules simultaneously (common: CH-NAMING-01 + CH-CAPTION-02 both fire on a poorly-authored calc). Skill emits all triggered rule IDs in `rules_triggered[]`; severity tier set by highest match. Deterministic sort per HC#9: severity tier → rule ID ascending → calc name alphabetical.

**Fallback discipline (HC#5).** When rule detection depends on data thats unavailable (calc-documenter handoff missing, formula unreadable via both `list-available-fields` and the `get-xml` read), skill emits `unable to determine` sentinel per HC#5 for that specific rule on that specific calc. In chat this is shown as "not checked".

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open via `get-sheets`. If the call fails, returns no workbook, or the session is disconnected, stop and tell the user to confirm Tableau Studio is open with a workbook loaded — do not proceed to Phase 1 on an empty or failed inventory read. Ensure one workbook per run per HC#2. Enumerate calcs across all datasources via `list-available-fields` (one call; the result is reused in Phase 2). If zero calcs exist, exit cleanly per HC#7 with no calculated fields defined; hygiene scan not applicable.
  - **Override points (defaults unchanged when the user states none).** (a) *Scope to one data source:* evaluate only that data source's calcs; cross-calc checks (CH-NAMING-01 patterns, CH-HARDCODED-05 shared literals) compare within it, CH-UNUSED-03 still searches the whole workbook, and Tier A shows "Scope: {data source} only". (b) *Hide named rules from Tier A:* all 8 rules are still evaluated per HC#3 and stay in Tier B and the handoff; Tier A lists the hidden rule names. (c) *House naming convention:* if the user states one (for example "we use Title Case"), CH-NAMING-01 uses it as the reference pattern (see `rule_catalog.md`).
  - **Data app detection.** Call `get-workbook-extensions` once, with `list-available-fields`, and follow `skill-expertise/data_apps.md` (Detection). Rung 2 uses the worksheet sections of the Phase 2 step 2a `get-xml` read; settle it before the CH-UNUSED-03 usage scan. Mark each worksheet as data app, possible data app, content not readable, or normal. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, and report calcs with no reference as "usage not confirmed (may be used by data app "X")" instead of firing CH-UNUSED-03.
- **Phase 1 Handoff Discovery.** Check session context for `calc_documentation/1` handoff. If present, verify V5 formula-hash match per calc against current workbook state per HC#13. Populate `handoff_consumed` (true/false), `stale_handoff` (true/false), and per-calc `signal_source` flags. Stale handoff forces local-extract fallback per HC#13; skill does not render against stale data.
- **Phase 2 Rule Evaluation (numbered checklist).**
  1. For each calc in the workbook, apply each of the 8 rules from `skill-expertise/rule_catalog.md`.
  2. Formula text for parse-depth (CH-NESTING-04) and pattern-match rules (CH-HARDCODED-05, CH-DEPRECATED-06, CH-LOD-OVERUSE-08) comes from `list-available-fields`s formula field when populated for a calc. If a given calcs entry has no formula text, read that calc's formula from the `get-xml` (kind: none) read (step 2a); if `list-available-fields` returns no formula text for any calc, take every formula from that read. Only when neither source has the formula, treat that calc as formula-unreadable for those rules and emit the HC#5 sentinel for them specifically rather than assuming the tool always returns formula bodies.
  2a. Make one `get-xml` (kind: none) read per run. Use it for the formula fallback (step 2), the CH-UNUSED-03 usage scan (search every worksheet, dashboard and other calc for the calc's internal name, for example `[Calculation_123...]`, as well as its caption, per `rule_catalog.md`), the CH-HARDCODED-05 existing-parameter check, and the published-data-source flag. If the read fails, retry once; on a second failure emit the CH-UNUSED-03 sentinel for every calc not covered by a fresh handoff, and continue. **Data app exception:** a calc with no reference in a data source a data app reads is "usage not confirmed (may be used by data app "X")", never a CH-UNUSED-03 finding; if a shelf-less sheet is "content not readable", CH-UNUSED-03 is not checked for calcs with no reference (`skill-expertise/data_apps.md`).
  3. Batch `resolve-field` calls in groups of 20 per portfolio-wide HC batching cap (matches calc-migrators Phase 2 pattern). If a batch call fails outright (timeout, disconnect), retry that batch once; on a second failure, emit `unable to determine` sentinel for every calc/rule pair depending on that batchs resolution and continue with the remaining batches — do not abort the whole scan.
  4. For each rule fired, populate `rules_triggered[]` with the rule ID, calc name and evidence citation. Record `signal_source` once per calc, and on a rule only when that rule's source differs from the calc's (HC#10).
  5. For autofixable rules (CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06), set `autofixable: true` and populate `routing.calc_linter: true` at the finding level.
  6. For rules with unresolvable signals, emit `unable to determine` sentinel per HC#5 rather than skipping.
- **Phase 3 Severity Tiering + Deterministic Sort.** Sort per HC#9: severity tier (Warning → Info) → rule ID ascending → calc name alphabetical.
- **Phase 4 Validate.** Run the 6-check V-gate: rule coverage, per-calc signal-source attribution, ordering determinism, handoff completeness, autofix routing correctness, evidence and totals. If any check fails, do not discard the run: re-run only the failing checks underlying data pull once (e.g., re-fetch signal-source labels for V2, re-sort for V3), then re-validate that check. If it fails a second time, deliver Tier A with the specific V-check named as unresolved and the affected calcs/rules listed, rather than blocking delivery entirely or silently passing.
- **Phase 5 Deliver.** Two-tier: compact Tier A chat summary with counts and top 5 Warning-tier findings; opt-in Tier B file save requires user path confirmation per HC#11. **Save-failure branch:** if the Tier B write fails (path not found, no permission, file locked), do not retry silently: show the full Tier B report inline in chat, name the path that was tried and the reason in plain words, and offer a different path.

## Hard Constraints

**HC#1 Read-only always.** Never mutates the workbook. Every finding is a manual Desktop-fix instruction plus (for autofixable rules) a routing signal to calc-linter.

**HC#2 One workbook per run.** Multi-workbook runs refused.

**HC#3 8-rule catalog locked.** No rule omitted, no fabricated rule added. Detection follows the criteria in `skill-expertise/rule_catalog.md`.

**HC#4 Refuse to fabricate.** No inferred naming conventions, no guessed author intent, no invented deprecation timelines. Sentinels: `null`, `unable to determine`, empty-state prose.

**HC#5 Sentinel discipline per rule per calc.** When a rules detection fails on a specific calc (formula unreadable, handoff stale for that specific calc), emit `unable to determine` sentinel for that rule on that calc. Other rules on the same calc still evaluate; other calcs still get all 8 rules.

**HC#6 Author caption preserved verbatim.** If a calc has an author caption or in-formula `//` annotation, CH-CAPTION-02 correctly clears (not fires). Skill supplements around author intent per portfolio-wide discipline.

**HC#7 Sentinel discipline for zero-calc workbook.** If workbook has 0 calcs, exit cleanly with no calculated fields defined message. Zero-datasource workbooks also exit cleanly.

**HC#8 Diff-mode transparency** (portfolio-wide HC#13). Repeat invocations against unchanged workbook + handoff state record `diff_mode: reused_verbatim`. Fresh-scan / reused-verbatim / targeted-rescan enum, recorded in the handoff; Tier A shows it as the plain-language line "Compared with the last scan: first scan | unchanged, results reused | changed calcs rescanned".

**HC#9 Ordering determinism** (portfolio-wide HC#14). Sort key locked: severity tier → rule ID → calc name alphabetical. Same input produces byte-identical top-5 and full findings list across runs.

**HC#10 Handoff-or-local labeled per calc.** Every calc records one `signal_source: handoff | local_extract | unresolved` so downstream consumers know evidence origin. A rule evaluation carries its own `signal_source` only when it differs from the calc's (for example, CH-UNUSED-03 from the local usage scan when the calc's other rules used the handoff).

**HC#11 Never silent file write.** Tier B save requires user path confirmation.

**HC#12 Autofix routing, never autofix invocation.** For autofixable rules (CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06), emit `routing.calc_linter: true` on the finding. Skill never invokes calc-linter directly per HC#1; user opts in.

**HC#13 Handoff staleness detection required** (portfolio-wide HC#15). V5 formula-hash check per calc when consuming calc-documenter handoff. Per-calc mismatch forces local-extract fallback for that specific calc; other calcs with fresh hash-match still use handoff data.

**HC#14 Reference-file grounding.** All 8 rules cite detection criteria and worked examples in `skill-expertise/rule_catalog.md`. Threshold defenses (CH-NESTING-04 depth threshold, CH-HARDCODED-05 hardcoded-value catalog, CH-DEPRECATED-06 deprecated-function list, CH-LOD-OVERUSE-08 pattern list) all documented with empirical grounding.

**HC#15 Wide-workbook scale handling.** For workbooks with 50+ calcs, skill emits a wide-workbook-notice in Tier A (this workbook has N calcs; Tier A truncates to top 5 per severity tier, full findings list in Tier B). Per-calc evaluation still runs on every calc; only presentation truncates. For 300+ calcs: evaluate one data source at a time, post a one-line progress note after each (for example "Data source 2 of 5 done: 140 calcs"), and in Tier B put the summary table first, then per-calc detail with every Warning finding in full and Info findings as counts per rule (the full Info list on request). The handoff always keeps every finding.

**HC#16 resolve-field is case-sensitive.** `resolve-field` is case-sensitive (a known platform gap). CH-NAMING-01 detection uses handoff data preferentially when available; local-extract fallback exact-case matches per rule and does not attempt case-insensitive fuzzy matching.

## Validation Gate (6-Check)

- **V1 Rule Coverage.** All 8 rules evaluated against every calc in the workbook (or in the scoped data source, when the user scoped the run). A CH-UNUSED-03 "usage not confirmed (may be used by data app)" result counts as evaluated.
- **V2 Signal-Source Attribution.** Every calc has `signal_source` populated, and every rule evaluation whose source differs from its calc's carries its own.
- **V3 Ordering Determinism.** Findings sort key deterministic per HC#9.
- **V4 Handoff Completeness.** `handoff_consumed`, `stale_handoff`, and per-calc `signal_source` all populated.
- **V5 Autofix Routing Correctness.** Every autofixable finding (CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06) has `autofixable: true` and `routing.calc_linter: true` set, except findings on published-data-source calcs, which are never routed.
- **V6 Evidence and Totals.** For formula-based findings (CH-NESTING-04, CH-HARDCODED-05, CH-DEPRECATED-06, CH-LOD-OVERUSE-08), the cited literal, function or pattern appears verbatim in that calc's formula text. `totals.warning_count + totals.info_count` equals the number of `rules_triggered[]` entries across all calcs, and `totals.sentinel_count` equals the number of sentinels.

## Two-Tier Delivery

**Tier A (chat).** Compact summary: workbook name, calc count, findings by severity tier, top 5 Warning-tier findings with Desktop-fix instructions and autofix-routing flags where applicable.

Template:

```
**Calc Hygiene Scan: {workbook_name}**
Calcs evaluated: {N}{; Scope: {data source} only, when scoped}
Findings: {N_warning} Warning, {N_info} Info, {N_not_checked} not checked
{Only when found: Data apps: "{sheet}" ({from the workbook's extension list | possible, from sheet contents | could not be confirmed}). {N} calcs marked usage not confirmed (may be used by data app "{sheet}"); check the app before deleting any of them.}
Fixable with calc-linter: {N}
Earlier calc documentation used: {yes | no}{; outdated for N calcs, those were rescanned}
Compared with the last scan: {first scan | unchanged, results reused | changed calcs rescanned}
{Only when the user hid rules: Hidden from this list at your request: {rule names}}

Top 5 Warning-tier findings:
1. [{calc_name}] {rule_id} ({rule name}): {evidence}. Desktop fix: {manual_fix_instruction}. Fixable with calc-linter: {yes/no}.
2. ...
3. ...

Routing offered: calc-linter (for autofixable findings), calc-optimizer (for CH-NESTING-04 and CH-LOD-OVERUSE-08).
Save full hygiene report to file?
```

Tier A never shows raw enums (`unable to determine`, `diff_mode` values, `signal_source` values) or tool names; use the plain words above.

Calcs marked "usage not confirmed (may be used by data app)" are counted on the Data apps line, not in `N_not_checked`, and don't make the run partial. Calcs not checked because a sheet's content isn't readable count in `N_not_checked` as usual.

**Tier B (opt-in file save).** Full report `.md` written to user-confirmed path per HC#11. Includes per-calc detail, per-rule evidence citation, Desktop-fix instructions, autofix-routing flags, and handoff YAML block. Skeleton:

```
# Calc Hygiene Report: {workbook_name}
Calcs evaluated: {N} | Warning: {n} | Info: {n} | Not checked: {n} | Compared with the last scan: {plain line}

## Summary
| Rule | Warning | Info | Not checked | Cleared |
|---|---|---|---|---|
| CH-NAMING-01 Naming convention drift | ... | ... | ... | ... |
(one row per rule, all 8 rules)

## Data source: {name}
| Calc | Rules | Severity | Evidence | Desktop fix | Routing |
|---|---|---|---|---|---|
| {calc} | {rule ids} | {highest severity} | {cited substring or usage counts} | {manual step} | {calc-linter, calc-optimizer or none} |
(repeat per data source, rows in HC#9 order)

## Not checked
| Calc | Rule | Reason |
|---|---|---|

## Usage not confirmed (data apps)
| Calc | Data source | Data app |
|---|---|---|
(only when data apps were found)

## Handoff
{calc_hygiene_report/1 as one fenced YAML block}
```

**Worked mini-report (one result per rule).** A small Orders workbook, as Tier B detail rows:

| Calc | Rules | Severity | Evidence | Desktop fix | Routing |
|---|---|---|---|---|---|
| Legacy Discount Rate | CH-UNUSED-03 | Warning | 0 worksheets, 0 dashboards, 0 calcs reference it in the workbook XML | Confirm it is unused, then right-click it in the Data pane > Delete (no tool can delete a calc) | none |
| Segment Sales (k) | CH-NESTING-04 | Warning | depth 7: ROUND > ZN > SUM > IIF > CONTAINS > UPPER > TRIM | Split the inner string test into its own calc to bring depth to 5 or less | calc-optimizer |
| Volume Discount (same row for Enterprise Discount) | CH-HARDCODED-05 | Warning | literal `0.15`, also in Enterprise Discount; parameter Discount Rate already holds 0.15 | Replace `0.15` with the existing Discount Rate parameter in both calcs | calc-linter |
| profit_by_region | CH-NAMING-01 | Info | snake_case; every other calc uses Title Case | Rename to Profit by Region | calc-linter |
| Profit Ratio | CH-CAPTION-02 | Not checked | no `//` comment, and the Description field is not readable | Add a `//` comment or confirm a description exists | none |
| Cross-DS Sales Ratio | CH-CROSSDS-07 | Not checked | references `[Returns].[Return Rate]` through a blend | Add a `//` comment on why Returns is used | none |
| (all calcs) | CH-DEPRECATED-06 | Cleared | no function from the locked list found | none | none |
| Total Sales | CH-LOD-OVERUSE-08 | Cleared | `{FIXED : SUM([Sales])}` returns the table-wide total on every row, which `SUM([Sales])` does not | none | none |

## Handoff Schema

Emits `calc_hygiene_report/1`, defined as a YAML block in `skill-expertise/handoff_schema.md`. Downstream: `calc-linter` (autofix for CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06), `calc-optimizer` (rewrite for CH-NESTING-04, CH-LOD-OVERUSE-08), `workbook-auditor` (hygiene delta tracking).

Fields include: workbook (name, fingerprint), diff_mode, handoff_consumed, stale_handoff, calcs[] with per-calc rules_triggered / rules_cleared / sentinels / signal_source, totals (warning_count, info_count, sentinel_count, autofixable_count), routing_offered (calc_linter, calc_optimizer, workbook_auditor), v_gate results. Emitted at the end of the Tier B file, and as a fenced YAML block in chat when the user routes to a downstream skill or asks for it.

## Common Mistakes (Anti-Patterns)

- **Auto-invoking calc-linter.** HC#1 read-only + HC#12 routing-only. Skill emits `routing.calc_linter: true`; user opts in.
- **Silent stale-handoff rendering.** HC#13 requires per-calc V5 formula-hash check. Stale-per-calc forces local-extract fallback for that calc.
- **Rewriting author caption.** HC#6 preserves author intent. Skill supplements around it; never paraphrases.
- **Fabricating deprecation timelines.** HC#4. CH-DEPRECATED-06 uses the locked deprecated-function list in `skill-expertise/rule_catalog.md`; no inferred deprecation.
- **CH-NAMING-01 fuzzy matching around case-sensitive `resolve-field`.** HC#16 blocks. Exact-case per rule; no fuzzy matching to work around the shared-tool gap.
- **Silent file write on Tier B save.** HC#11 requires path confirmation.
- **Skipping a rule on a specific calc.** HC#5 requires all 8 rules evaluated per calc, with sentinel for unresolvable signals.
- **Implying a tool can delete a calc.** No tool deletes calcs; CH-UNUSED-03 fixes are always the manual Data pane delete.
- **Counting the calc's own definition as a use.** In the CH-UNUSED-03 usage scan, a match inside the calc's own definition or in data-source metadata (such as folders) is not a reference.
- **Treating a data app sheet as empty or its calcs as unused.** A data app has no shelf fields to scan. Calcs it may use are "usage not confirmed (may be used by data app "X")", never CH-UNUSED-03 findings, and the skill never guesses how an app renders (`skill-expertise/data_apps.md`).

## Adjacent-Skill Routing

- **Upstream opportunistic:** `calc-documenter` (produces `calc_documentation/1` handoff).
- **Downstream opt-in per rule:**
  - CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06 → `calc-linter` (autofix).
  - CH-NESTING-04, CH-LOD-OVERUSE-08 → `calc-optimizer` (rewrite).
  - CH-UNUSED-03 → no routing. No tool can delete a calc; the fix is the manual Data pane delete.
- **Downstream general:** `workbook-auditor` for hygiene delta across runs, `publish-readiness` for pre-publish hygiene sweep.
- **Refusal routes:** single-calc explanation → `calc-explainer`; performance rewrite → `calc-optimizer`; NULL diagnosis → `calc-debugger`; migration → `calc-migrator`; authoring → `calc-writer`.

## Known Limitations

- **Autofix out of scope.** Every autofixable finding emits routing signal; actual application is calc-linters job.
- **CH-LOD-OVERUSE-08 detection is heuristic.** Uses the pattern list in `skill-expertise/rule_catalog.md`; flags LOD-when-simpler-would-work but user acknowledges per finding.- **CH-NESTING-04 threshold is heuristic.** Documented in `skill-expertise/rule_catalog.md` with defense.
- **CH-DEPRECATED-06 list is snapshot.** Deprecated-function list documented in reference file.
- **`resolve-field` case-sensitivity concern**. CH-NAMING-01 exact-case matches; no fuzzy fallback.
- **Cross-datasource references** in CH-CROSSDS-07 rely on handoff `cross_datasource_reference` flag when available; local-extract fallback flags cross-DS references but cannot verify rationale (author intent required).

## Tool Sequence

| Phase | Tool | Calls | Depends on | Notes |
|---|---|---|---|---|
| 0 | `get-sheets` | 1 | none | Stop on failure or no workbook (Phase 0). |
| 0 | `list-available-fields` | 1 | `get-sheets` | Calc list and formula text; reused in Phase 2, never called twice. |
| 0 | `get-workbook-extensions` | 1 | `get-sheets` | Data app detection, rung 1: which worksheets are data apps and which dashboards hold extensions (`skill-expertise/data_apps.md`). Issued together with `list-available-fields`. Retry once on failure, then use rung 2. |
| 2 | `get-xml` (kind: none) | 1 | `get-sheets` | Can be issued together with `list-available-fields`. Formula fallback, CH-UNUSED-03 usage scan, existing parameters (CH-HARDCODED-05), published-data-source flag, data app detection rung 2 (worksheet sections). |
| 2 | `resolve-field` | batches of 20 | formula parse | Retry a failed batch once, then sentinel for the dependent calc/rule pairs. |
| 1, 3, 4 | none | 0 | | Handoff check, sort and V-gate run in memory. |
| 5 | file save (Tier B only) | 1 | user path confirmation (HC#11) | Save-failure branch in Phase 5. |

## Error Handling

| Failure | Response |
|---|---|
| A modal dialog in Desktop blocks tool calls (calls hang or fail while a dialog is open) | Ask the user to dismiss the dialog in Tableau Desktop, then retry the call once. |
| `get-xml` (kind: none) usage read fails twice | Emit the CH-UNUSED-03 sentinel ("not checked") for every calc not covered by a fresh handoff, skip the formula fallback and the existing-parameter check, say which step failed, and continue with the other rules. |
| `resolve-field` batch fails twice | Sentinel for every calc/rule pair that depended on the batch (Phase 2 step 3); continue. |
| Tier B save fails (path not found, no permission, file locked) | Show the full Tier B report inline, name the path tried and the reason in plain words, and offer a different path. Never report the file as saved. |
| Zero calcs or no workbook | Exit per HC#7 or Phase 0. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (worksheet sections of the `get-xml` read) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" and CH-UNUSED-03 not checked for calcs with no reference, never unused. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it on the Data apps line as "sheet not identified", treat every shelf-less sheet as content not readable, and mark CH-UNUSED-03 not checked for calcs with no reference. |
| A sheet has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. CH-UNUSED-03 applies as usual. |

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before the CH-UNUSED-03 usage scan, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (unused-calc verdicts for calcs a data app may use), keep every rule that still works (the other 7 rules read names and formulas only), say what wasn't checked, and never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

# Calc Optimizer

Optimizes one existing Tableau calculated field per run for performance, without changing what it returns. Runs the calc against a locked 5-tier Performance Hierarchy, proposes a rewrite (or delivers an "already optimal" verdict), verifies the rewrite returns identical values on a scratch worksheet, and passes an 8-check Validation Gate plus a runtime equivalence check before delivery.

**Example:** You have a first-order-date calc built as `{FIXED [Customer ID] : MIN({FIXED [Customer ID], [Order ID] : MIN([Order Date])})}` (tier 4: nested LOD). The earliest of each order's earliest date is the customer's earliest date, so the skill proposes `{FIXED [Customer ID] : MIN([Order Date])}` (tier 2: single-dimension FIXED LOD). Both are FIXED, so filter behavior does not change. After you approve, it creates `[original name] Fast`, checks that both return the same value per Customer ID on a scratch worksheet (sampled when there are more than ~500 customers), passes the V-gate, and reports the tier movement, trade-offs and the equivalence result.

## What it does

Consumes a `calc_debug_handoff/1` payload from calc-debugger, or fires standalone on a perf ask. Reads the original formula, ranks it against the Performance Hierarchy, generates rewrite candidates in decreasing-tier order, filters candidates through the V-gate, shows you the proposed rewrite, authors it via `author-calc` after you approve (or stops there if you only want the proposal), verifies runtime equivalence on a scratch worksheet, and builds `calc_optimize_handoff/1`. Authored calcs are permanent (there is no delete-calc), so the reply lists any that should be deleted by hand. Renders a locked Trade-offs block on every delivery.

## When to use it

Fires on "optimize this calc," "make this calc faster," "this calc is slow," "speed up this calculation," "why is this calc slow," "perf-tune this calc," or when a `calc_debug_handoff/1` arrives with a `perf_advisory` flag and the user says "now optimize it."

Do NOT invoke for writing new calcs (`calc-writer`), fixing broken/wrong-value calcs (`calc-debugger`), style/naming/house-style rewrites (`calc-linter`), cataloging calcs across a data source (`calc-inventory`), dashboard-level perf (`workbook-auditor`), or model/relationship perf (`join-and-relationship-advisor`).

## What makes this skill distinctive

- **Perf-only scope.** Never touches correctness bugs or style. Correctness routes to calc-debugger by exact slug; style routes to calc-linter by exact slug.
- **Value-preserving hard constraint.** Optimized formula must return identical values to the original for every group. Verified via mandatory runtime equivalence check, not static analysis.
- **"Already optimal" is a real verdict.** When no meaningful rewrite exists, the skill delivers an explicit verdict with rationale rather than fabricating an improvement. Handoff emits with `optimized_formula == original_formula` and `already_optimal: true`.
- **Locked Trade-offs block on every delivery.** Readability, maintainability, grain-sensitivity, and downstream impact each render even for pure wins ("None surfaced" is a valid body). Report shape is deterministic.
- **Fail-open equivalence verification.** If the runtime equivalence check fails twice (tool blip, scratch sheet issue), the skill marks `verified_equivalent: false, equivalence_sample_size: "verification_skipped"` and delivers with an explicit warning. User keeps control; skill never claims a pass it didn't earn.
- **Runtime-resolved derivation prefixes.** Uses the calc's actual AGG-flag via `list-available-fields`/`resolve-field`. Never string-matches the formula for aggregation functions (matches the corrected rule from calc-debugger session 2026-09-06).

## Handoff contract

Builds `calc_optimize_handoff/1` after every delivery, including "already optimal" verdicts, and shows it only when you chain to another calc skill or ask for it. Required non-blank fields (same list as SKILL.md "Handoff Contract"): `schema_version`, `datasource_name`, `original_calc_name`, `original_formula`, `optimized_calc_name`, `optimized_formula`, `optimization_tier_movement`, `trade_offs` (all four subsections), `verified_equivalent`, `equivalence_sample_size`, `perf_advisory`, `overwrites_original`, `already_optimal`.

Downstream consumers: calc-linter (style pass after optimization), calc-inventory (catalog inclusion), workbook-auditor (dashboard-level perf rollup).

## Hard constraints in force

- HC#1: single-calc-per-run default; multi-calc requires opt-in clarifier.
- HC#2: value-preserving; equivalence verified at runtime.
- HC#5: no field, parameter, set, or hierarchy fabrication.
- HC#8: 8-check V-gate plus R-EQUIV-01 equivalence check.
- HC#10: perf-only; model-level slowness routes to join-and-relationship-advisor.
- HC#11: Trade-offs block always renders.
- HC#12: overwrite discipline; default is new calc `[original name] Fast`, overwrite requires explicit opt-in that user pressure never waives.

Full spec in `SKILL.md`. Performance Hierarchy in `skill-expertise/performance_hierarchy.md`. Validation Gate in `skill-expertise/validation_gate.md`. Handoff schema in `skill-expertise/handoff_schema.md`. Function library in `skill-expertise/` (`INDEX.md` plus one file per function category).

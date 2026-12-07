# Tableau calculation guide

Read the sections relevant to the requested calculation. These are decision aids, not substitutes for inspecting the active workbook and Tableau version.

## Order of operations

The practical ordering that most often changes calculation behavior is:

1. extract and datasource filters;
2. context filters;
3. FIXED LOD expressions;
4. dimension filters;
5. INCLUDE and EXCLUDE LOD expressions;
6. measure filters;
7. table calculations.
8. table-calculation filters, which hide results after table calculations and do not remove their underlying inputs.

Use this ordering to explain why FIXED may ignore an ordinary dimension filter and why table calculations depend on marks surviving earlier filters, even when a later table-calculation filter hides some results. This is a simplified sequence, not an exhaustive treatment of Top N, conditional filters, totals, and densification. Verify the actual filter kind and relevant exceptions. See [Tableau order of operations](https://help.tableau.com/current/pro/desktop/en-us/order_of_operations.htm) and [filter behavior](https://help.tableau.com/current/pro/desktop/en-us/filtering.htm).

## Grain and aggregation

- Row-level expressions operate per record and cannot be mixed directly with aggregate expressions.
- Aggregate calculations consume aggregates or expressions valid at the aggregate level.
- A FIXED, INCLUDE, or EXCLUDE expression returns a value at its declared grain but may still require aggregation when used beside another aggregate.
- Do not wrap an already aggregate calculation in another aggregate merely to silence an error; inspect its dependency chain first.
- When using `MIN` or `MAX` to adapt a detail-level value beside an aggregate, verify it is invariant at that grain or that the business definition intentionally requests the minimum/maximum. Do not use an extremum just to silence an aggregation error. Use `ATTR` only when `*` is an acceptable signal of multiple values.

Record why an aggregation boundary preserves business meaning. A syntactically valid formula can still be wrong at the requested grain.

Do not sum a repeated per-customer target or LOD value without checking replication at the source/view grain. Distinguish COUNT, COUNTD, and row counts; joins/relationships can change multiplicity and unmatched-row behavior. Never replace COUNTD with SUM(1). Test grand totals independently for ratios, averages, and LODs. Field names and default aggregations are not business definitions.

## Choosing an LOD expression

- **FIXED:** use when the result must remain stable at a declared dimensional grain and should be computed before ordinary dimension filters.
- **INCLUDE:** use when a finer dimension is needed for calculation and the result must then aggregate to the view.
- **EXCLUDE:** use when a view dimension should be removed from the calculation grain.

Avoid nested FIXED expressions until the inner and outer grains have been written down explicitly. Context filters can change the records available to FIXED; sets and ordinary dimension filters may not interact the same way.

INCLUDE and EXCLUDE are relative to the view, not independent fixed grains. LOD values may be aggregated or replicated depending on their grain relative to the view; EXCLUDE commonly appears as ATTR on shelves. Distinguish the aggregate inside an LOD expression from how its result is used outside it. Match actual dimension expressions, not just aliases; Tableau may not match a named calculated dimension to an equivalent inline expression. See [Tableau LOD overview](https://help.tableau.com/current/pro/desktop/en-us/calculations_calculatedfields_lod_overview.htm).

## Table calculations

Table calculations depend on the marks in the view. Define:

- addressing dimensions: the direction in which the calculation advances;
- partitioning dimensions: where the calculation restarts;
- sorting and tie behavior;
- what should happen at partition edges.

For ranking, choose deliberately among competition, modified competition, dense, unique, and percentile behavior. For `LOOKUP`, decide whether missing offsets should remain null or use a fallback. A correct formula with incorrect addressing is not a correct result.

Capture compute-using settings rather than inferring them from a formula. Missing marks, domain completion/densification, sorting, and partition restarts can change results. A parameter-controlled calculation needs actual parameter-value tests; creation/readback alone does not prove switching behavior.

## Null and boolean behavior

Tableau's three-valued logic can propagate nulls through boolean expressions. Decide whether null means unknown, false, or a separate category. Use explicit null handling only when it matches the business definition.

For division, define zero and NULL denominator behavior explicitly; avoid using ZN as an automatic repair. Date differences require an explicit unit and calendar convention: boundary counts are not necessarily elapsed-duration calculations. Validate connector-specific functions and supported types in the active Tableau/runtime rather than inventing support.

When testing a boolean or categorical LOD in a worksheet, ensure it is treated as a discrete field if the intended display is categorical. Inspect the actual pill and resulting values rather than assuming the runtime chose the correct role.

## SQL translation

Translate semantics, not syntax:

| SQL construct | Tableau direction |
| --- | --- |
| row expression or `CASE` | row-level calculated field |
| grouped aggregate | aggregate calculation or LOD at the intended grain |
| window function | table calculation when it depends on the visible partition |
| correlated grain lookup | LOD plus an explicit aggregation boundary |

SQL ordering, null rules, and window frames may not map one-to-one. State any mismatch and test it against representative data.

## Performance review

Prefer simpler work at the earliest sensible layer while preserving meaning:

- reuse a clear existing calculation instead of duplicating it;
- avoid repeated expensive string or date expressions;
- reduce unnecessary nested LODs;
- avoid converting a stable row-level condition into a table calculation;
- treat datasource-side changes as a separate recommendation unless the user authorized them.

Never claim an optimization improved runtime without measuring it in the target environment.

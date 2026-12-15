# Calc Translator — Translation Rules

Reference for SKILL.md Phases 1, 3 and 4: the deterministic Calc-Type Routing table, function mappings for SQL, Excel and DAX, live vs extract notes, and the Semantic Drift Catalog. Caveat text in the catalog is quoted verbatim in the output.

***

## Calc-Type Routing (deterministic)

Match the source expression against the rows top to bottom; the first row that matches wins (Hard Constraint 9). Ties resolve to this table, not to judgment.

| Rule | Source pattern | Tableau calc type | Shape |
|---|---|---|---|
| R1 | Cross-table lookup (VLOOKUP, HLOOKUP, XLOOKUP, INDEX-MATCH, DAX RELATED) | Not a calc — relationship | Refuse; hand off to `join-and-relationship-advisor` |
| R2 | Window function with an ordering (ROW_NUMBER, RANK, LAG, LEAD, RANKX, SQL AGG(x) OVER (... ORDER BY ...), DATESYTD / TOTALYTD) | Table calc | INDEX(), RANK(), LOOKUP(), RUNNING_SUM() computed along the ordering dimension |
| R3 | Conditional aggregate that only narrows the rows, grouping unchanged (DAX CALCULATE with FILTER(table, condition) or KEEPFILTERS; SQL SUM(CASE WHEN cond THEN x END) and COUNT/AVG equivalents) | Aggregate calc | AGG(IF cond THEN x END). Follows the view and its filters, as the source does |
| R4 | Filter removal or replacement on a column (DAX ALL(col), ALLEXCEPT, REMOVEFILTERS, or a CALCULATE boolean filter such as Sales[Region] = "West", which replaces any filter on that column) | LOD | { EXCLUDE [col] : AGG(...) } when the rest of the view's grain should stay; { FIXED [kept dims] : AGG(...) } or table-scoped { FIXED : AGG(...) } when every filter should be ignored. Drift #2; add Drift #6 for FIXED |
| R5 | Aggregate per partition with no ordering, independent of the view (SQL AGG(x) OVER (PARTITION BY y); DAX SUMX/AVERAGEX/COUNTX over VALUES(key) with a measure; per-key VAR tables) | LOD | { FIXED [y] : AGG([x]) } with Drift #6. Use WINDOW_SUM(SUM([x])) partitioned by [y] instead only when the tester wants the result to follow the view and its filters |
| R6 | Excel whole-range conditional aggregate (SUMIF, COUNTIF, AVERAGEIF) | LOD | Table-scoped { FIXED : AGG(IF cond THEN x END) }; add a FIXED dimension only if the source sums per group (Excel ranges ignore sheet filters, so FIXED matches) |
| R7 | Aggregation with no dimensional context (SUM, AVG, COUNT; DAX SUMX/AVERAGEX/COUNTX over a table with a row-level expression) | Aggregate calc | Direct aggregate, e.g. SUMX(Sales, [Qty] * [Price]) → SUM([Qty] * [Price]) |
| R8 | Row-level function (LEN, LEFT, IIF, DATEADD without aggregation context) | Row-level calc | Direct |

***

## Function Mappings — SQL → Tableau (top 20)

| SQL | Tableau | Notes |
|---|---|---|
| DATEADD(part, n, date) | DATEADD(part, n, date) | Argument order same; part becomes a quoted string. BigQuery's DATE_ADD(date, INTERVAL n part) puts the date first |
| DATEDIFF(part, start, end) | DATEDIFF(part, start, end) | Signed value differs on certain boundaries — verify |
| DATE_TRUNC(part, date) | DATETRUNC(part, date) | Direct mapping |
| EXTRACT(part FROM date) | DATEPART(part, date) | Direct for year, month, day. Week numbers depend on week-start rules (see Live vs extract) |
| CASE WHEN x THEN y ELSE z END | IF x THEN y ELSE z END | Direct |
| COALESCE(a, b) | IFNULL(a, b) | Two-arg; nest IFNULL for 3+ |
| NULLIF(a, b) | IIF(a = b, NULL, a) | No direct Tableau NULLIF |
| LEFT(str, n) / RIGHT(str, n) | LEFT(str, n) / RIGHT(str, n) | Direct |
| SUBSTRING(str, start, len) | MID(str, start, len) | Function name differs |
| CONCAT(a, b) | a + b | Tableau uses + operator |
| REGEXP_REPLACE(str, pat, rep) | REGEXP_REPLACE(str, pat, rep) | Supported on extracts, text files and Excel, and on many live databases, but not on every live connection (see Live vs extract) |
| ROW_NUMBER() OVER (PARTITION BY x ORDER BY y) | INDEX() with partitioning | R2, table calc |
| RANK() OVER (...) | RANK() as table calc | R2, table calc |
| SUM(x) OVER (PARTITION BY y) | { FIXED [y] : SUM([x]) } | R5, LOD; Drift #6 |
| ROUND(x, n) | ROUND(x, n) | How exact .5 values round depends on where the calc runs — Drift #5 |
| CAST(x AS type) | INT/FLOAT/STR/DATE(x) | Different syntax |
| LEN(str) / LENGTH(str) | LEN(str) | Direct |
| UPPER(str) / LOWER(str) | UPPER(str) / LOWER(str) | Direct |
| TRIM(str) | TRIM(str) | Direct |
| ISNULL(x) | ISNULL(x) | Direct |

## Function Mappings — Excel → Tableau (top 15)

| Excel | Tableau | Notes |
|---|---|---|
| IF(cond, a, b) | IF cond THEN a ELSE b END | Direct |
| IFS(c1, v1, c2, v2, ...) | Nested IF | No direct IFS |
| IFERROR(expr, fallback) | IFNULL(expr, fallback) | **Drift:** IFERROR catches all errors; IFNULL only nulls |
| ISBLANK(x) | ISNULL(x) OR LEN(TRIM(x)) = 0 | **Drift:** blank ≠ null in Excel |
| TEXT(x, format) | STR(x) + field formatting | No inline formatting in Tableau expressions |
| CONCATENATE(a, b) | a + b | + operator |
| LEFT / RIGHT / MID | LEFT / RIGHT / MID | Direct |
| DATE(y, m, d) | MAKEDATE(y, m, d) | Function name differs |
| SUMIF(range, cond, sum_range) | { FIXED : SUM(IF cond THEN sum_range END) } | R6, LOD. Whole-range SUMIF is table-scoped; add a FIXED dimension only if the source sums per group. |
| COUNTIF(range, cond) | { FIXED : COUNT(IF cond THEN 1 END) } | R6, LOD (table-scoped, as SUMIF) |
| AVERAGEIF | { FIXED : AVG(IF cond THEN val END) } | R6, LOD (table-scoped, as SUMIF) |
| ROUND(x, n) | ROUND(x, n) | Excel rounds .5 away from zero; Tableau's result depends on the data source — Drift #5 |
| ABS(x) | ABS(x) | Direct |
| VLOOKUP / HLOOKUP / XLOOKUP | Not a calc — flag as relationship | **REFUSE, hand off** (R1) |
| INDEX-MATCH | Not a calc — flag as relationship | **REFUSE, hand off** (R1) |

## Function Mappings — DAX → Tableau (top 15)

| DAX | Tableau | Notes |
|---|---|---|
| CALCULATE(agg, FILTER(table, cond)) | AGG(IF cond THEN x END) | R3, aggregate calc: narrows rows, follows the view and filters |
| CALCULATE(agg, Table[col] = value) | { EXCLUDE [col] : AGG(IF [col] = value THEN x END) } | R4: a boolean filter replaces any filter on that column. Drift #2 |
| SUMX(table, row expression) | SUM(row expression) | R7, aggregate. SUMX over VALUES(key) with a measure is R5 ({ FIXED [key] : ... }) |
| AVERAGEX / COUNTX | AVG / COUNT(row expression) | R7, aggregate; over VALUES(key) with a measure, R5 |
| FILTER(table, cond) | IF cond THEN ... END inside the aggregate | Not standalone; see CALCULATE (R3) |
| ALL(column) | { EXCLUDE [column] : AGG(expr) } or { FIXED : AGG(expr) } | R4. **Drift #2**; Drift #6 for FIXED; partial-scope ALL needs care |
| RELATED(column) | Not a calc — flag as relationship | **REFUSE, hand off** (R1) |
| EARLIER(column) | Not directly translatable | **Reformulate as LOD; strong drift caveat** |
| RANKX | RANK() as table calc | R2, table calc |
| SAMEPERIODLASTYEAR | LOOKUP(SUM([Sales]), -12) or DATEADD-based | Route to table calc or LOD per grain |
| DATESYTD / TOTALYTD | RUNNING_SUM() with year partition | R2, table calc |
| DIVIDE(a, b, alt) | IIF(b = 0, alt, a / b) | No Tableau DIVIDE; explicit zero check |
| VAR t = ADDCOLUMNS(VALUES(key), "@m", CALCULATE(agg)) | { FIXED [key] : agg } | R5, LOD; Tableau has no table variables, the FIXED LOD stands in for the per-key table |
| COUNTROWS(FILTER(t, [@m] >= n)) | COUNTD(IF { FIXED [key] : agg } >= n THEN [key] END) | Counts keys, not rows; **Drift:** FIXED ignores dimension and date filters (see Semantic Drift Catalog #6) |
| COUNTROWS(t) over VALUES(key) | COUNTD([key]) | Direct |
| BLANK() | NULL | Direct |
| ISBLANK(x) | ISNULL(x) | Direct |
| NOT | NOT | Direct |
| SWITCH(expr, v1, r1, ...) | CASE expr WHEN v1 THEN r1 ... END | Direct |

***

## Live vs extract notes

Where a function's behavior depends on the target data source, check it on the target before VERIFIED:
- **REGEXP functions** (REGEXP_REPLACE, REGEXP_MATCH, REGEXP_EXTRACT): available on extracts, text files and Excel, and on many live databases, but not on every live connection. If `validate-calculated-field` or `author-calc` rejects the function, the connection doesn't support it: suggest an extract or a non-regex rewrite.
- **Week numbers** (DATEPART / DATETRUNC with 'week'): Tableau uses the data source's week start unless the optional start_of_week argument is given (e.g. DATEPART('week', [Date], 'monday')); ISO weeks need 'iso-week'. SQL dialects differ (session week-start settings, ISO weeks). Verify week-level results against the source.
- **ROUND**: on a live connection the database evaluates ROUND; on an extract, Hyper does. Exact .5 cases can differ from the source (Drift #5).

***

## Semantic Drift Catalog (top 6)

1. **SQL integer division vs. Tableau float division.** SQL `5 / 2` returns 2; Tableau returns 2.5. Caveat text: "SQL performed integer division; the Tableau translation uses float division. Wrap in INT() if integer semantics are required."

2. **DAX context transition.** CALCULATE modifies filter context in ways with no exact Tableau equivalent. Caveat text: "This DAX expression uses filter context transition, which has no exact Tableau equivalent. The LOD translation approximates the common case; verify against the source system for nested-filter scenarios."

3. **Excel error semantics vs. Tableau nulls.** IFERROR catches `#N/A`, `#DIV/0!`, `#VALUE!`, etc.; IFNULL catches only nulls. Caveat text: "IFERROR catches all Excel error types; the Tableau IFNULL translation catches only null. If the source column contains non-null errors, add explicit type checks."

4. **Timezone handling.** SQL date functions may include timezone offsets Tableau's DATE type does not preserve. Caveat text: "Timezone information may be lost in translation. If source data is UTC or timezone-aware, verify Tableau's DATE type behavior on your data."

5. **Rounding of exact .5 values.** Excel rounds .5 away from zero; SQL dialects differ; in Tableau, ROUND runs in the database on a live connection and in Hyper on an extract. Caveat text: "How exact .5 values round depends on where the calc runs (the database on a live connection, Hyper on an extract) and may differ from the source system. For financial or regulatory calculations, check .5 cases against the source."

6. **FIXED LOD ignores dimension and date filters.** DAX evaluates variables and iterators under every filter on the page; a Tableau FIXED LOD ignores regular dimension and date filters. Caveat text: "DAX respects every filter on the page, but a FIXED LOD in Tableau ignores regular dimension and date filters. If you filter to 2023, a customer's order count still spans all years, so a customer with one order in 2023 and one in 2021 counts as repeat in Tableau but not in DAX. To match DAX, right-click each filter and choose Add to Context (Worksheet Builder can promote them through the worksheet XML and confirm with a read-back; otherwise it's a manual Desktop step)." INCLUDE is usually a poor substitute because it returns a per-view-level value and cannot be nested inside COUNTD(IF ... THEN key END) without mixing aggregate and row-level fields. State this caveat in Phase 4 and Phase 6 whenever a DAX or SQL translation routes to a FIXED LOD.

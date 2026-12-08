# Function Reference

Every Tableau calculation function family, with its signature, output, one gotcha, and any version or connector limit. Use it to pick the right function and to flag limits in the formula's comments. Detailed patterns live in the other skill-expertise files; this file is the catalog.

Conventions: `[optional]` arguments are in brackets. "Connector-limited" means the function works only on some data sources (extracts and certain databases); flag it in the formula comment and suggest an extract when the user's source may not support it. When you are unsure whether a connector supports a function, say so and give a test the user can run in Tableau.

## Logical

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| IF / ELSEIF / ELSE | `IF test THEN value [ELSEIF test THEN value] [ELSE value] END` | Same type as values | All branches must return the same type. A test that is NULL falls to ELSE. |
| IIF | `IIF(test, then, else, [unknown])` | Same type as values | The fourth argument is returned when the test is NULL; without it a NULL test returns NULL. |
| CASE | `CASE expression WHEN value1 THEN result1 [WHEN …] [ELSE default] END` | Same type as results | `WHEN` takes values, not boolean expressions. Use IF for conditions such as `[Sales] > 100`. |
| IN | `expr IN (value1, value2, …)` or `expr IN [Set]` | Boolean | The right side can be a list of literals, a set, or a combined field. |
| AND / OR / NOT | `a AND b`, `a OR b`, `NOT a` | Boolean | Results depend on operand order. AND returns NULL if either side is NULL, but it short-circuits when the first side is FALSE: `FALSE AND NULL` is FALSE, while `NULL AND FALSE` is NULL. OR returns TRUE if either side is TRUE and short-circuits when the first side is TRUE (`TRUE OR NULL` is TRUE); two NULLs give NULL. Put the side that can't be NULL first, or test with ISNULL when NULLs matter. |
| ISNULL | `ISNULL(expression)` | Boolean | Returns a test, not a replacement value (see IFNULL). |
| IFNULL | `IFNULL(expr1, expr2)` | Type of expr1 | Two arguments only; nest for more fallbacks (SQL `COALESCE(a, b, c)` = `IFNULL(a, IFNULL(b, c))`). |
| ZN | `ZN(expression)` | Number | Numeric only; returns 0 for NULL. Wrapping table calc inputs (`ZN(SUM([Sales]))`) fills NULL marks with 0, but it doesn't stop LOOKUP returning NULL when the target row doesn't exist (the first mark), and a 0 denominator still gives NULL. NULL is not always the same as 0, so say when ZN changes the meaning. |
| ISDATE | `ISDATE(string)` | Boolean | Tests whether a string can be read as a date. |

## Number

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| ABS, SIGN, SQRT, SQUARE, EXP, LN, LOG, POWER, PI | e.g. `LOG(number, [base])`, `POWER(number, power)` | Number | LOG defaults to base 10. Also `^` works as the power operator. |
| ROUND | `ROUND(number, [decimals])` | Number | Negative decimals (round to tens) works only on some databases. Floating-point inputs can round unexpectedly; format the number instead of rounding when the goal is display. |
| CEILING / FLOOR | `CEILING(number)`, `FLOOR(number)` | Integer | Connector-limited (Excel, text, published data sources, and a listed set of databases). On others, use an extract, or for positive numbers `IF [x] = INT([x]) THEN [x] ELSE INT([x]) + 1 END` (CEILING) and `INT([x])` (FLOOR). |
| DIV | `DIV(integer1, integer2)` | Integer | Integer division. The `/` operator always returns a decimal. |
| `%` | `a % b` | Number | Modulo; used in the fiscal-year recipe. |
| Trig | `SIN, COS, TAN, COT, ASIN, ACOS, ATAN, ATAN2(y, x), DEGREES, RADIANS` | Number | Work in radians. |
| HEXBINX / HEXBINY | `HEXBINX(x, y)`, `HEXBINY(x, y)` | Number | Bins have side length 1, so scale the inputs. To plot on a map, divide the output by the same scale (see spatial-and-string-functions.md). |
| MIN / MAX (two arguments) | `MIN(a, b)`, `MAX(a, b)` | Same type | With two arguments these are row-level comparisons, not aggregates. |

## String

Core functions (LEFT, RIGHT, MID, LEN, FIND, CONTAINS, REPLACE, TRIM, LTRIM, RTRIM, UPPER, LOWER, SPLIT) are in `spatial-and-string-functions.md`. Additional functions:

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| PROPER | `PROPER(string)` | String | Requires Tableau 2022.4+. Connector-limited: some flat files and extracts only. |
| STARTSWITH / ENDSWITH | `STARTSWITH(string, substring)` | Boolean | Clearer than `LEFT(...) = ...` for prefixes. STARTSWITH ignores leading whitespace. |
| FINDNTH | `FINDNTH(string, substring, occurrence)` | Number | Connector-limited. Returns the position of the nth occurrence. |
| SPLIT | `SPLIT(string, delimiter, token)` | String | Connector-limited (extracts, Excel, text, and a listed set of databases). Negative token counts from the right. |
| ASCII / CHAR | `ASCII(string)`, `CHAR(number)` | Number / String | `CHAR(10)` is a line break in a label. |
| SPACE | `SPACE(number)` | String | Returns that many spaces. |
| String `+` | `[A] + " " + [B]` | String | If either side is NULL, the result is NULL. Use `IFNULL([B], "")`. Convert numbers with `STR()` first. |

## Regular Expressions

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| REGEXP_MATCH | `REGEXP_MATCH(string, pattern)` | Boolean | On extracts the pattern follows ICU syntax and must be a constant; on live connections the database's own regex syntax applies. Connector-limited (extracts and many databases). |
| REGEXP_EXTRACT | `REGEXP_EXTRACT(string, pattern)` | String | Returns the first capture group; the pattern must contain `( )`. |
| REGEXP_EXTRACT_NTH | `REGEXP_EXTRACT_NTH(string, pattern, index)` | String | Returns capture group number `index`. |
| REGEXP_REPLACE | `REGEXP_REPLACE(string, pattern, replacement)` | String | Replaces every match. |

## Date

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| DATEADD | `DATEADD(date_part, interval, date)` | Date/Datetime | `interval` must be an integer. |
| DATEDIFF | `DATEDIFF(date_part, date1, date2, [start_of_week])` | Integer | Counts boundaries crossed, not elapsed periods: Dec 31 to Jan 1 is 1 year. |
| DATETRUNC | `DATETRUNC(date_part, date, [start_of_week])` | Date | Rounds the value, not the display; to hide time, change the format instead. |
| DATEPART | `DATEPART(date_part, date, [start_of_week])` | Integer | Faster than DATENAME because it is numeric. |
| DATENAME | `DATENAME(date_part, date, [start_of_week])` | String | Returns names such as "January". |
| YEAR, QUARTER, MONTH, WEEK, DAY | `YEAR(date)` | Integer | Shorthand for DATEPART. |
| ISOYEAR, ISOQUARTER, ISOWEEK, ISOWEEKDAY | `ISOWEEK(date)` | Integer | ISO 8601: weeks start Monday; ISO years can differ from calendar years at year boundaries. Date parts `'iso-year'`, `'iso-week'` and so on also work in DATETRUNC and DATEPART. |
| DATEPARSE | `DATEPARSE(format, string)` | Date | Connector-limited. The format must match exactly (`'yyyy-MM-dd'`; `MM` is month, `mm` is minute). |
| DATE / DATETIME | `DATE(expression)`, `DATETIME(expression)` | Date / Datetime | Recognizes many standard formats; use DATEPARSE when it doesn't. |
| MAKEDATE | `MAKEDATE(year, month, day)` | Date | Available in extracts; check other sources. Out-of-range values roll over (`MAKEDATE(2020, 4, 31)` = May 1, 2020). |
| MAKEDATETIME / MAKETIME | `MAKEDATETIME(date, time)`, `MAKETIME(hour, minute, second)` | Datetime | MAKEDATETIME works only on MySQL-compatible connections (MySQL, Amazon Aurora). MAKETIME is connector-limited and its date portion is 1/1/1899 (Tableau has no time type). |
| TODAY / NOW | `TODAY()`, `NOW()` | Date / Datetime | Evaluated when the query runs, in the data source or server time zone. Recipes using TODAY() shift every day. |
| Date literal | `#2026-01-31#` | Date | Use ISO format in literals to avoid locale ambiguity. |

**Week start:** `start_of_week` accepts `'sunday'`, `'monday'`, and so on. When it is omitted, Tableau uses the data source's start of week. When this skill states a week-start default, pass it explicitly in every week-level DATETRUNC, DATEDIFF, and DATEPART.

## Type Conversion

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| STR | `STR(expression)` | String | Needed before concatenating a number. |
| INT | `INT(expression)` | Integer | Truncates toward zero (`INT(-9.7)` = -9). A string is converted to a float first, then rounded. |
| FLOAT | `FLOAT(expression)` | Decimal | Use before dividing integers if a database might do integer division in pass-through SQL. |
| DATE / DATETIME | see Date | | |

## Aggregate

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| SUM, AVG, MIN, MAX, COUNT | `SUM(expression)` | Number | COUNT counts non-NULL values, not rows. |
| COUNTD | `COUNTD(expression)` | Integer | The most expensive common aggregate on large data. |
| ATTR | `ATTR(expression)` | Value or `*` | Returns the value when all rows share it, otherwise `*`. Use it to satisfy aggregation rules only when the value really is single; explain it when you use it. |
| MEDIAN | `MEDIAN(expression)` | Number | Not available on some live sources (for example SQL Server, MySQL, Redshift, Teradata); use an extract. |
| PERCENTILE | `PERCENTILE(expression, number)` | Number | `number` is 0 to 1. Connector-limited (extracts, non-legacy Excel and text, and some databases). |
| STDEV, STDEVP, VAR, VARP | `STDEV(expression)` | Number | Sample (STDEV) vs population (STDEVP). |
| CORR, COVAR, COVARP | `CORR(expr1, expr2)` | Number | Connector-limited (extracts and a listed set of databases). |
| COLLECT | `COLLECT(spatial)` | Spatial | Spatial fields only; aggregates geometries. |

## Level of Detail

`{ FIXED [dims] : aggregate }`, `{ INCLUDE [dims] : aggregate }`, `{ EXCLUDE [dims] : aggregate }`, and table-scoped `{ aggregate }` (same as FIXED with no dimensions). Patterns and gotchas are in `lod-patterns.md`. LOD expressions can't reference fields from a blended secondary data source.

## Table Calculations

All table calcs run after aggregation, on the marks in the view, and depend on Compute Using (addressing and partitioning). They can't be tested through `query-datasource`.

| Function | Signature | Gotcha |
|---|---|---|
| INDEX, FIRST, LAST, SIZE | `INDEX()`, `FIRST()`, `LAST()`, `SIZE()` | FIRST and LAST return offsets (0 at the first or last mark, negative or positive elsewhere), useful with LOOKUP. SIZE is the partition length. |
| LOOKUP | `LOOKUP(expression, [offset])` | Offset can be relative (-1) or `FIRST()`/`LAST()`. Returns NULL at the edges. |
| PREVIOUS_VALUE | `PREVIOUS_VALUE(expression)` | Returns this calc's own value on the previous row, which allows running products or carry-forward logic. The argument is the starting value. |
| RUNNING_SUM / AVG / MIN / MAX / COUNT | `RUNNING_SUM(expression)` | Use "Restart every" in Compute Using to reset by year. |
| WINDOW_SUM / AVG / MIN / MAX / COUNT / MEDIAN / STDEV / STDEVP / VAR / VARP | `WINDOW_AVG(expression, [start, end])` | Without start and end the window is the whole partition. Offsets are relative to the current mark. |
| WINDOW_PERCENTILE | `WINDOW_PERCENTILE(expression, number, [start, end])` | `number` is 0 to 1. |
| WINDOW_CORR / COVAR / COVARP | `WINDOW_CORR(expr1, expr2, [start, end])` | Two expressions. |
| TOTAL | `TOTAL(expression)` | Recomputes the aggregate across the partition; differs from WINDOW_SUM for non-additive aggregates such as AVG or COUNTD. |
| RANK family | `RANK(expression, ['asc' \| 'desc'])` and RANK_DENSE, RANK_MODIFIED, RANK_UNIQUE, RANK_PERCENTILE | Default order is descending, except RANK_PERCENTILE, which defaults to ascending. Ties: RANK 1,2,2,4; RANK_DENSE 1,2,2,3; RANK_MODIFIED 1,3,3,4; RANK_UNIQUE 1,2,3,4. RANK_PERCENTILE returns 0 to 1. NULLs are ignored. |
| MODEL_PERCENTILE | `MODEL_PERCENTILE([model_specification], target_expression, predictor(s))` | Predictive model; returns where the actual value falls in the predicted distribution (0 to 1). Predictors are usually `ATTR(...)` dimensions. |
| MODEL_QUANTILE | `MODEL_QUANTILE([model_specification], quantile, target_expression, predictor(s))` | Returns the predicted value at a quantile (0.5 = median prediction). |

## User Functions

These evaluate against the signed-in Tableau Server or Cloud user, which makes them the basis of row-level security and personalization. They can't be tested through `query-datasource`.

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| USERNAME / FULLNAME | `USERNAME()`, `FULLNAME()` | String | In Desktop, returns the local or signed-in user. |
| ISUSERNAME / ISFULLNAME | `ISUSERNAME("name")` | Boolean | Compares with the current user. |
| ISMEMBEROF | `ISMEMBEROF("Group Name")` | Boolean or NULL | The group name must be a literal string, not a field. Returns TRUE for "All Users". Group names with special characters may need URL encoding. |
| USERDOMAIN | `USERDOMAIN()` | String | The user's domain on Server; may be empty elsewhere. |
| USERATTRIBUTE / USERATTRIBUTEINCLUDES | `USERATTRIBUTE('attribute')`, `USERATTRIBUTEINCLUDES('attribute', 'value')` | String / Boolean | For embedded content: attributes come from a JWT (Connected Apps) or SSO claims. Can't be previewed in Desktop or web authoring; returns NULL or FALSE when no attribute is passed. Also works for OIDC or SAML sign-in; can't be used with Tableau Bridge. Connected-app JWTs work on Tableau Cloud and on Tableau Server 2025.1+; unified access tokens on Cloud from December 2025. Check the Server version before recommending these on Server. Use USERATTRIBUTEINCLUDES when an attribute has several values. |

## Spatial

MAKEPOINT, MAKELINE, DISTANCE, BUFFER, AREA, and LENGTH patterns are in `spatial-and-string-functions.md`. Full list:

| Function | Signature | Output | Gotcha |
|---|---|---|---|
| MAKEPOINT | `MAKEPOINT(latitude, longitude, [SRID])` | Point | Requires 2019.2+. Can't use Tableau's generated latitude and longitude; the source must contain coordinates. |
| MAKELINE | `MAKELINE(point1, point2)` | Line | Requires 2019.2+. Long lines draw as geodesic curves. |
| DISTANCE | `DISTANCE(point1, point2, 'units')` | Number | Requires 2019.3+. Must be created on a live connection; keeps working after the source is extracted. |
| BUFFER | `BUFFER(geometry, distance, 'units')` | Polygon | Points from 2020.1; lines and polygons are supported in current versions (negative distance insets a polygon). |
| AREA | `AREA(polygon, 'units')` | Number | Requires 2021.2+. Returns square units. |
| LENGTH | `LENGTH(geometry, 'units')` | Number | Geodetic length of linestrings; NaN when there are none. |
| INTERSECTS | `INTERSECTS(geometry1, geometry2)` | Boolean | Point/polygon, line/polygon, and polygon/polygon. |
| OUTLINE | `OUTLINE(polygon)` | Linestrings | Draw a polygon's border as its own layer. |
| SHAPETYPE | `SHAPETYPE(geometry)` | String | "Point", "Polygon", "MultiPolygon", and so on. |
| VALIDATE | `VALIDATE(geometry)` | Geometry or NULL | NULL when the geometry is invalid (for example a self-intersecting polygon). |
| PARSE_WKT | `PARSE_WKT(string)` | Spatial | Reads well-known text, assumed WGS-84. |
| NO_CUTOUTS | `NO_CUTOUTS(polygon)` | Polygon | Fixes polygons drawn in reverse winding order. |
| UNION | `UNION(spatial)` or `UNION(spatial1, spatial2)` | Geometry | One argument aggregates across rows; two merges two geometries. |
| DIFFERENCE / INTERSECTION / SYMDIFFERENCE | `DIFFERENCE(polygon1, polygon2)` | Polygon | Polygons and multipolygons only. Introduced with spatial parameters in 2024.3 (confirm in the release notes). |
| HEXBINX / HEXBINY | see Number | | |

Units for spatial functions: `'meters'`/`'m'`, `'kilometers'`/`'km'`, `'miles'`/`'mi'`, `'feet'`/`'ft'`.

## Pass-Through (RAWSQL)

`RAWSQL_BOOL`, `RAWSQL_INT`, `RAWSQL_REAL`, `RAWSQL_STR`, `RAWSQL_DATE`, `RAWSQL_DATETIME`, `RAWSQL_SPATIAL` (row-level), and `RAWSQLAGG_*` (aggregate). Signature: `RAWSQL_INT("SQL with %1, %2", [Field1], [Field2])`. The SQL goes straight to the database, so it depends on that database's dialect. It may fail on published data sources and on federated (cross-database) sources, and in an extract it needs the logical tables storage option. Prefer native functions; use RAWSQL only when no native equivalent exists, and flag it.

## Analytics Extensions (SCRIPT)

`SCRIPT_BOOL`, `SCRIPT_INT`, `SCRIPT_REAL`, `SCRIPT_STR`. Signature: `SCRIPT_REAL("python or R code using _arg1", SUM([Sales]))`. Requires a configured analytics extension (TabPy, Rserve, or another) on Desktop and on the site. These are table calcs: arguments must be aggregated, and Compute Using matters. Flag the setup requirement every time.

## Analytics Extensions (Deployed Models)

`MODEL_EXTENSION_BOOL`, `MODEL_EXTENSION_INT`, `MODEL_EXTENSION_REAL`, `MODEL_EXTENSION_STR`. They call a model deployed to an analytics extension (for example TabPy), passing the model name, the argument names, and aggregated expressions. Like SCRIPT functions they are table calcs and need a configured extension; check the extension's documentation for the exact argument list, and flag the setup requirement.

## Data-Source-Specific

Some connectors expose extra functions (for example `GET_JSON_OBJECT` and `PARSE_URL` on Hadoop Hive, and `GROUP_CONCAT` on Google BigQuery). Use them only when the user's connector is known to support them, and say so.

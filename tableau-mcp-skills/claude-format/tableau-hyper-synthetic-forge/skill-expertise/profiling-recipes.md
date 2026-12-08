# Profiling Recipes

Query templates, classification and derivation tables, and correlation and time-series profiling procedures used during Phase 2.

## Step 2A: Field Classification Table

| Category | Detection Rule | Action |
|----------|---------------|--------|
| **Categorical Dimension** | dataType=STRING, columnClass=COLUMN, not geographic | Profile: distinct values + frequencies |
| **Geographic** | Field name contains City, State, Country, Region, Postal/ZIP, or dataCategory is geo | Profile: distinct values + frequencies |
| **Numeric Measure** | dataType=REAL or INTEGER, and role = MEASURE where metadata gives a role (otherwise any defaultAggregation), not ID/Key | Profile: min, median, max, avg, stdev, count |
| **Date/Time** | dataType=DATE or DATETIME | Profile: min, max date range |
| **ID/Key** | Name contains *_id, *_key, "Order ID", or appears in join conditions | Generate: sequential or formatted |
| **Calculated Field** | columnClass=CALCULATION or formula present | Row-level: compute per row after generation. Aggregate, table or LOD: don't write; list under "Recreate in Tableau" (SKILL.md Step 2D) |
| **Bin** | columnClass=BIN | Skip: recreate from base field in Tableau |

## Step 2C: Profiling Query Templates

**Categorical dimensions (low cardinality):**
```json
{
  "fields": [
    {"fieldCaption": "<field>"},
    {"fieldCaption": "<id_field>", "function": "COUNT", "fieldAlias": "freq", "sortDirection": "DESC", "sortPriority": 1}
  ]
}
```
Count a non-null ID field (not the dimension itself) so the dimension and its count do not collide. For medium cardinality pass `limit: 50` as a top-level argument beside `query` (not inside it).

**Numeric measures (full statistical profile; repeat the six entries for every measure in the same query, with aliases such as `sales_min`):**
```json
{
  "fields": [
    {"fieldCaption": "<field>", "function": "MIN", "fieldAlias": "min_val"},
    {"fieldCaption": "<field>", "function": "MAX", "fieldAlias": "max_val"},
    {"fieldCaption": "<field>", "function": "AVG", "fieldAlias": "avg_val"},
    {"fieldCaption": "<field>", "function": "MEDIAN", "fieldAlias": "median_val"},
    {"fieldCaption": "<field>", "function": "STDEV", "fieldAlias": "stdev_val"},
    {"fieldCaption": "<field>", "function": "COUNT", "fieldAlias": "row_count"}
  ]
}
```

**Date fields:**
```json
{
  "fields": [
    {"fieldCaption": "<field>", "function": "MIN", "fieldAlias": "earliest"},
    {"fieldCaption": "<field>", "function": "MAX", "fieldAlias": "latest"}
  ]
}
```

**Integer measures with 50 or fewer distinct values** (from the COUNTD pre-check): profile exact value frequencies with the categorical template (the integer field as the dimension, COUNT of an ID field) and sample from them.

**Sensitive measures (Privacy Rules in SKILL.md):** add percentile calculations to the numeric profile where the connector supports them:
```json
{"fieldCaption": "p01", "calculation": "PERCENTILE([<field>], 0.01)"},
{"fieldCaption": "p99", "calculation": "PERCENTILE([<field>], 0.99)"}
```
If the query fails, drop them and round MIN and MAX outward to 2 significant figures.

**Geographic combinations (clone mode):**
```json
{
  "fields": [
    {"fieldCaption": "<City>"}, {"fieldCaption": "<State>"}, {"fieldCaption": "<Postal Code>"},
    {"fieldCaption": "<id_field>", "function": "COUNT", "fieldAlias": "freq", "sortDirection": "DESC", "sortPriority": 1}
  ]
}
```
Pass `limit: 500`. Keep only combinations with freq of 5 or more and sample from them at their profiled shares.

**Row count and null counts (one query; split into batches of 25 fields on wide sources):**
```json
{
  "fields": [
    {"fieldCaption": "<any_non_nullable_id_field>", "function": "COUNT", "fieldAlias": "total_rows"},
    {"fieldCaption": "<field_1>", "function": "COUNT", "fieldAlias": "nn_<field_1>"},
    {"fieldCaption": "<field_2>", "function": "COUNT", "fieldAlias": "nn_<field_2>"}
  ]
}
```
Include every non-ID base field (not calcs or bins). `null_rate = 1 - nn_<field> / total_rows`.

## Step 2D: Calculated Field Handling

| Metadata Formula | Handling | Why |
|-----------------|-------------------|-------------|
| `[Sales] * (1 - [Discount])` | Column: `row.sales * (1 - row.discount)` | Row-level |
| `DATEDIFF('day', [Order Date], [Ship Date])` | Column: `(row.ship_date - row.order_date).days` | Row-level |
| `IF [Profit] > 0 THEN 'Profitable' ELSE 'Loss'` | Column: `'Profitable' if row.profit > 0 else 'Loss'` | Row-level |
| `SUM([Profit])/SUM([Sales])` | No column. Export Profit and Sales; list under "Recreate in Tableau" | A per-row ratio would be summed again in Tableau (a sum of ratios) |
| `{FIXED [Region] : AVG([Sales])}`, `RUNNING_SUM(SUM([Sales]))` | No column; list under "Recreate in Tableau" | LOD and table calcs depend on the view |

If a row-level formula divides by a base field that is 0 for a row, set the result to NULL for that row.

## Step 2E: Cross-Field Derivation Patterns

| Pattern | Rule |
|---------|------|
| ID contains `{YYYY}` pattern | Year in ID MUST match year of associated date field |
| Ship Date + Order Date | Ship Date MUST be ≥ Order Date |
| City + State + ZIP | Must be geographically valid combination |
| State + Region | Must match the profiled state→region mapping |
| Country + State | Must be valid (no US states in Canada, etc.) |
| Discount + Profit + Sales | If Discount > 0.3, Profit is more likely negative |

## Step 2F: Correlation Profiling Method and Generation

**Profiling method:**

For each pair of numeric measures, estimate their correlation direction and approximate strength using grouped averages. You cannot compute a raw Pearson r via the Tableau query API, so use this proxy approach:

1. Identify all numeric measure pairs (Sales↔Profit, Sales↔Discount, Profit↔Quantity, etc.). For N measures, there are N×(N-1)/2 pairs.
2. Set three band edges for field_A, which split it into four bands. Preferred: quartiles from one query with calculations `PERCENTILE([<field_A>], 0.25)`, `PERCENTILE([<field_A>], 0.5)`, `PERCENTILE([<field_A>], 0.75)`. If PERCENTILE isn't supported, use midpoints from the Step 2C profile: (min+median)/2, median, (median+max)/2. Then, for up to 6 pairs chosen by the SKILL.md Step 2F pair rule, run ONE query per pair, using a calculated band dimension so all four bands come back together:

```json
{
  "fields": [
    {"fieldCaption": "A_band", "calculation": "IF [<field_A>] < <edge1> THEN 'B1' ELSEIF [<field_A>] < <edge2> THEN 'B2' ELSEIF [<field_A>] < <edge3> THEN 'B3' ELSEIF [<field_A>] >= <edge3> THEN 'B4' END"},
    {"fieldCaption": "<field_B>", "function": "AVG", "fieldAlias": "avg_B"},
    {"fieldCaption": "<id_field>", "function": "COUNT", "fieldAlias": "row_count"}
  ]
}
```

Drop any band whose `row_count` is below 5 (Privacy Rules) and classify from the remaining bands. Verify this calculated-band query on the first pair. If the server rejects it, fall back to one query per band with a `QUANTITATIVE_NUMERICAL` `RANGE` filter (`"field": {"fieldCaption": "<field_A>"}`, `min`, `max`). Range bounds are inclusive, so set each band's `max` just below the next band's `min` to avoid counting edge rows twice.

Check whether field_B's average rises, falls, or stays flat across the four bands.

3. Classify each pair:

| Pattern Across Quartiles | Classification | Generation Strategy |
|---|---|---|
| B rises as A rises | Positive correlation (strong if monotonic, moderate if mostly) | Generate B as function of A + noise |
| B falls as A rises | Negative correlation | Generate B inversely from A + noise |
| B flat or erratic | No meaningful correlation | Generate independently |

**Recording correlations in schema proposal:**

```
Correlation Matrix (profiled):
- Sales ↔ Profit: positive (moderate) — B rises in 3 of 4 bands
- Sales ↔ Quantity: positive (weak) — B rises slightly, not in every band
- Discount ↔ Profit: negative (moderate) — B falls in 3 of 4 bands
- Quantity ↔ Discount: no correlation
```

**Generation with correlations (Phase 4):**

For positively correlated fields (e.g., Sales→Profit, moderate strength):
1. Generate Sales independently using its profiled distribution
2. Generate Profit as: `profit = correlation_factor * sales * profit_margin + noise`
   - Where `correlation_factor` controls tightness (stronger relationship = less noise; strengths are qualitative, not a measured r)
   - `profit_margin` calibrates to match profiled Profit avg
   - `noise = rng.normal(0, σ)` (the seeded generator) where σ controls scatter
3. Clamp Profit to its profiled [min, max] range
4. Verify: generated correlation direction matches profiled direction

For negatively correlated fields (e.g., Discount→Profit):
1. Generate Discount independently
2. Adjust Profit: rows with higher discount get a negative profit modifier
   - `profit_modifier = -1 * discount_value * scaling_factor + noise`

## Step 2G: Time-Series Profiling Method and Generation

**Profiling method:**

Run each query below once with every measure in it (one AVG entry per measure), not once per measure. Pass `limit: 500` and check `mcp.resultInfo.truncated`.

1. **Trend detection** — Quarterly aggregates to detect growth/decline:

```json
{
  "fields": [
    {"fieldCaption": "<date_field>", "function": "TRUNC_QUARTER", "sortDirection": "ASC", "sortPriority": 1},
    {"fieldCaption": "<measure_1>", "function": "AVG", "fieldAlias": "<measure_1>_avg"},
    {"fieldCaption": "<measure_2>", "function": "AVG", "fieldAlias": "<measure_2>_avg"}
  ]
}
```

Compare first-half average to second-half average:
- Annualized rate = `(second_half_avg / first_half_avg) ^ (1 / (span_years / 2)) − 1`, where span_years is the profiled date range in years
- If second_half > first_half × 1.10 → "growth trend detected (~X% annualized)"
- If second_half < first_half × 0.90 → "decline trend detected (~X% annualized)"
- Otherwise → "flat / no significant trend"

2. **Seasonality detection** — By month (use the quarterly result instead if under 2 years of data):

```json
{
  "fields": [
    {"fieldCaption": "<date_field>", "function": "TRUNC_MONTH", "sortDirection": "ASC", "sortPriority": 1},
    {"fieldCaption": "<measure_1>", "function": "AVG", "fieldAlias": "<measure_1>_monthly_avg"},
    {"fieldCaption": "<measure_2>", "function": "AVG", "fieldAlias": "<measure_2>_monthly_avg"}
  ]
}
```

Use monthly AVG (per-row value level), never SUM, which mixes volume and value. The seasonal index scales row values only; rows per month are not shaped by it (see Phase 4 Temporal Pattern Application).

Look for repeating patterns: if the same months consistently over/under-index relative to the annual average (e.g., Nov-Dec always 40%+ above average → holiday seasonality), record the seasonal curve.

3. **Day-of-week effect** — Query by weekday:

```json
{
  "fields": [
    {"fieldCaption": "weekday", "calculation": "DATENAME('weekday', [<date_field>])"},
    {"fieldCaption": "<id_field>", "function": "COUNT", "fieldAlias": "row_count"}
  ]
}
```

This returns 7 rows. Compute each weekday's share of the total (e.g., Monday=18%, Tuesday=17%, ..., Saturday=8%, Sunday=5%).

**Recording temporal patterns in schema proposal:**

```
Temporal Patterns (profiled):
- Trend: +12% YoY growth (Sales rising across quarters)
- Seasonality: Q4 spike (Nov +35%, Dec +42% above annual avg), Q1 dip (Jan -20%)
- Day-of-week: Weekdays 80% of volume (Mon-Fri 16% each), Weekends 20% (10% each)
```

**Generation with temporal patterns (Phase 4):**

When generating date-indexed rows:

1. **Apply trend:** Scale each row's numeric values by a time-position factor:
   - `trend_factor = (1 + annualized_growth_rate) ^ years_from_start` (compound, matching how the rate is computed)
   - Rows near the start of the date range get factor ≈1.0; rows near the end get factor ≈1.0 + total_growth

2. **Apply seasonality:** Multiply by a monthly seasonal index:
   - Construct a 12-element array of seasonal multipliers from profiling (e.g., `[0.80, 0.85, 0.95, 1.00, 1.05, 1.00, 0.95, 0.90, 1.00, 1.10, 1.35, 1.42]`)
   - Each row's value is multiplied by the seasonal index for its month

3. **Apply day-of-week weighting:** When distributing dates, use profiled weekday weights instead of uniform random. This means more rows fall on high-activity days.

4. **Combine multiplicatively:** `final_value = base_value × trend_factor × seasonal_index`

5. **Re-calibrate:** After applying temporal patterns, verify that the overall average still matches the profiled average (temporal shaping can drift the mean). Apply the same calibration algorithm from Phase 4's Numeric Calibration section.

**User options presented in schema proposal:**

```
Temporal options:
(a) Apply all detected patterns (trend + seasonality + day-of-week) [recommended]
(b) Apply seasonality only (no growth trend)
(c) Flat generation (ignore temporal patterns — dates uniform, values time-independent)
(d) Custom: specify your own growth rate or seasonal peaks
```

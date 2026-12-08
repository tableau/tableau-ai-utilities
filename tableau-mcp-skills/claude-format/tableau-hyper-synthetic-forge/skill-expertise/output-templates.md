# Output Templates

Schema proposal, validation summary, and saved-schema JSON templates used in Phases 3, 5, and 7.

## Phase 3: Schema Proposal Template

```
📋 Hyper Synthetic Forge — Schema: [datasource name]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Tables: [list with relationships]
Target rows: [n] (clone mode default: min(profiled total_rows, 10,000))
Date range: [user-specified or profiled]
Parameters: [name=value] (if any detected)

| # | Field | Type | Strategy | Profiled Stats | Null Rate |
|---|-------|------|----------|---------------|-----------|
| 1 | Order ID | STRING | Formatted: ORD-{YYYY}-{#####} (year from Order Date) | — | 0% |
| 2 | Order Date | DATE | Uniform across [date range], weekday-weighted | 2020-01-03 to 2023-12-30 | 0% |
| 3 | Sales | REAL | Log-normal, calibrated: μ=X, σ=Y → avg≈$228 | avg=$228, min=$0.44, max=$22,638 | 0% |
| ... | ... | ... | ... | ... | ... |

Calculated fields (row-level, written as columns):
- Net Sales = row.sales * (1 - row.discount) (from formula: [Sales] * (1 - [Discount]))

Recreate in Tableau (aggregate, table or LOD calcs; base columns are exported):
- Profit Ratio: SUM([Profit])/SUM([Sales])
- [none, or list each formula]

Other skipped fields: [bins, system fields on wide sources, or none]

Correlation Matrix (profiled):
- Sales ↔ Profit: positive (moderate) — B rises in 3 of 4 bands
- Discount ↔ Profit: negative (moderate) — B falls in 3 of 4 bands

Temporal Patterns:
- Trend: +12% YoY growth
- Seasonality: Q4 spike (Nov +35%, Dec +42%)
- Day-of-week: 80% weekday / 20% weekend

Null rates:
- [field]: [X]% null (or "all fields non-null" if none detected)

Choices (defaults shown; reply 'go' to accept all):
- Parameters: [name = default value] · RLS: profile reflects rows visible to your account
- High-cardinality fields: [field → strategy]
- Temporal option: (a) all detected patterns
- Anomaly injection: none · Imperfection mode: off
- Rows: [n] · Date range: [range] · Export: .hyper + CSV copy (SQL dialect: PostgreSQL, if SQL is chosen)

Preview (5 rows): [table]
```

## Phase 5: Validation Results Summary Template

```
✓ Forge complete — validation passed
- Sales avg: $231.04 (profiled: $228.23, variance: +1.2%)
- Profit avg: $27.95 (profiled: $28.67, variance: -2.5%)
- All categorical distributions within ±3pp
- Correlations preserved: Sales↔Profit (positive ✓), Discount↔Profit (negative ✓)
- Temporal patterns applied: Q4 spike visible, +12% YoY trend confirmed
- All cross-field rules enforced
- Null rates verified
- 10,000 rows across 3 tables, referential integrity confirmed
- Privacy: categories and geographic combinations under 5 rows suppressed; profiled from aggregates; not differentially private
- Recreate in Tableau: Profit Ratio = SUM([Profit])/SUM([Sales]) (or "none")

Source: <datasource or "description, unprofiled defaults"> · Parameters: <name = value, or none> · Profiled: <YYYY-MM-DD> · Seed: <n> · Rows: <n> · pantab <version>
```

## Phase 7: Saved Schema JSON Template

```json
{
  "schema_name": "<user-chosen name or datasource name>",
  "schema_version": 1,
  "seed": 42,
  "note": "Aggregate profile derived from <datasource>; values limited to cells of 5 or more rows. Treat as internal data.",
  "min_cell_count": 5,
  "library_versions": {"numpy": "<version>", "pantab": "<version>", "faker": "<version or none>"},
  "created_from": "<datasource LUID or 'description-based'>",
  "created_at": "<ISO timestamp>",
  "tables": [
    {
      "name": "<table_name>",
      "fields": [
        {
          "name": "Sales",
          "type": "REAL",
          "category": "numeric_measure",
          "distribution": "lognormal",
          "params": {"mu": 4.2, "sigma": 1.3},
          "profiled_stats": {"min": 0.44, "max": 22638, "avg": 228.23},
          "null_rate": 0.0
        },
        {
          "name": "Order Date",
          "type": "DATE",
          "category": "date",
          "range": {"start": "2020-01-03", "end": "2023-12-30"},
          "null_rate": 0.0
        },
        {
          "name": "Order ID",
          "type": "STRING",
          "category": "id",
          "format": "ORD-{YYYY}-{#####}",
          "date_source": "Order Date",
          "start": 1
        },
        {
          "name": "Category",
          "type": "STRING",
          "category": "categorical_dimension",
          "distribution": "weighted",
          "values": {"Office Supplies": 0.60, "Furniture": 0.22, "Technology": 0.18},
          "null_rate": 0.0
        }
      ],
      "correlations": [
        {"field_a": "Sales", "field_b": "Profit", "direction": "positive", "strength": "moderate"}
      ],
      "temporal_patterns": {
        "trend": {"type": "growth", "rate": 0.12},
        "seasonality": [0.80, 0.85, 0.95, 1.00, 1.05, 1.00, 0.95, 0.90, 1.00, 1.10, 1.35, 1.42],
        "day_of_week": [0.16, 0.16, 0.16, 0.16, 0.16, 0.10, 0.10]
      }
    }
  ],
  "row_count": 10000,
  "parameters": [{"name": "<parameter name>", "value": "<value used while profiling>"}],
  "foreign_keys": [
    {"child": "Returns.Order ID", "parent": "Orders.Order ID", "rate": 0.05}
  ],
  "imperfections": {"enabled": false, "severity": "light", "types": [], "answer_key": false},
  "injections": [],
  "cross_field_rules": [
    {"type": "date_ordering", "earlier": "Order Date", "later": "Ship Date"},
    {"type": "geographic_hierarchy", "fields": ["City", "State", "Region"]},
    {"type": "id_date_sync", "id_field": "Order ID", "date_field": "Order Date"}
  ],
  "calculated_fields": [
    {"name": "Net Sales", "formula": "row.sales * (1 - row.discount)", "depends_on": ["Sales", "Discount"]}
  ],
  "recreate_in_tableau": [
    {"name": "Profit Ratio", "formula": "SUM([Profit])/SUM([Sales])"}
  ]
}
```

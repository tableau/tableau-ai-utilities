# Blueprint and Recommendation Templates

Output templates for the Pulse Metric Blueprint and the Recommended Pulse Metrics list.

## Pulse Metric Blueprint Template

```
## Pulse Metric Blueprint: [Metric Name]

### Definition Spec

| Property | Value |
|----------|-------|
| Name | [Clear, concise metric name] |
| Description | [1-2 sentences explaining what this measures and why] |
| Datasource | [Name] (LUID: [id]) |
| Measure | [Field name] |
| Aggregation | [SUM / COUNT / COUNTD / AVG, plain names; confirm in the Pulse UI] |
| Time Dimension | [Field name] |
| Temporality | [Over time / Latest point in time] |
| Show Sparkline as Running Total (is_running_total) | [true/false] |
| Filters (definition-level) | [Any fixed filters, or "None"] |

### Configuration Spec

| Property | Value |
|----------|-------|
| Allowed Granularities | [e.g., GRANULARITY_BY_WEEK, GRANULARITY_BY_MONTH, GRANULARITY_BY_QUARTER] |
| Allowed Dimensions (adjustable metric filters) | [List of 5-10 field names by caption; mark any "cardinality unverified"; Pulse uses only the first 20 for insights] |
| Sentiment | [SENTIMENT_TYPE_UP_IS_GOOD / SENTIMENT_TYPE_DOWN_IS_GOOD / SENTIMENT_TYPE_NONE] |
| Number Format | [NUMBER_FORMAT_TYPE_NUMBER / NUMBER_FORMAT_TYPE_CURRENCY / NUMBER_FORMAT_TYPE_PERCENT] |
| Currency Code | [CURRENCY_CODE_USD / etc., or N/A] |
| Primary Comparison | [TIME_COMPARISON_PREVIOUS_PERIOD or TIME_COMPARISON_YEAR_AGO_PERIOD] |
| Secondary Comparison | [the other one, or None with a reason] |
| Date Offset | [None / Fixed N days (offset_from_today) / Dynamic (use_dynamic_offset)] |
| Minimum Granularity | [smallest granularity that has data] |
| Certification | [Recommend certifying once validated: Yes/No] |
| Required Site Role | Creator, Site Administrator Explorer, or Explorer (can publish) on Tableau Cloud |

### Insight Settings

| Insight Type | Enabled | Why |
|-------------|---------|-----|
| INSIGHT_TYPE_CURRENT_TREND | [Yes/No] | [reason] |
| INSIGHT_TYPE_NEW_TREND | [Yes/No] | [reason] |
| INSIGHT_TYPE_TOP_DRIVERS | [Yes/No] | [reason] |
| INSIGHT_TYPE_TOP_DETRACTORS | [Yes/No] | [reason] |
| INSIGHT_TYPE_BOTTOM_CONTRIBUTORS | [Yes/No] | [reason] |
| INSIGHT_TYPE_RISKY_MONOPOLY | [Yes/No] | [reason] |
| INSIGHT_TYPE_UNUSUAL_CHANGE | [Yes/No] | [reason] |
| INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS | [Yes/No] | [reason -- requires row_level_id_field.identifier_col] |
| INSIGHT_TYPE_BENCHMARK_BREAKDOWN | [Yes/No] | [reason -- needs a goal or threshold] |
| INSIGHT_TYPE_METRIC_FORECAST | [Yes/No] (requires Tableau+) | [reason] |
| INSIGHT_TYPE_PACE_TO_GOAL | [Yes/No] (requires Tableau+) | [reason -- needs Forecast on, a sum or count aggregation, and a goal] |
| INSIGHT_TYPE_CORRELATED_METRIC | [Yes/No] (requires Tableau+) | [reason -- list up to 5 candidate definitions] |

Fill every row from the Default Insight Matrix below and give a reason for any change. Always on (no setting): Period Over Period Change and Top Contributors. If the site lacks Tableau+, turn off the three Tableau+ rows.

### Suggested Filtered Metrics

Manual goals can't be set on metrics that use `RANGE_LAST_COMPLETE`; use `RANGE_CURRENT_PARTIAL` for any filtered metric that needs a manual goal.

| Metric Name | Filter | Granularity | Range | Use Case |
|-------------|--------|-------------|-------|----------|
| [Name] - [Segment] | [Field] = [Value] | GRANULARITY_BY_MONTH | RANGE_LAST_COMPLETE | [Who uses this view] |
| [Name] - [Region] | [Field] = [Value] | GRANULARITY_BY_WEEK | RANGE_CURRENT_PARTIAL | [Who uses this view] |

### Row-Level Settings (if applicable)

| Property | Value |
|----------|-------|
| row_level_id_field.identifier_col | [Field that uniquely identifies a record] |
| row_level_name_field.name_col | [Human-readable label field] |
| row_level_entity_names.entity_name_singular | [e.g., "Deal", "Customer", "Campaign"] |
| row_level_entity_names.entity_name_plural | [e.g., "Deals", "Customers", "Campaigns"] |

### Goals (if applicable)

| Property | Value |
|----------|-------|
| Type | [Data source goal / Data source threshold / Manual goal per metric] (a definition has a goal or a threshold, not both; manual goals can't be set on metrics that use the last complete period) |
| Target Value | [number, or "target needs a baseline"] |
| Baseline | [Required with any number: "Based on [agg(measure)] by [grain], [N] periods ending [period], filters: [list or none], source: [datasource], as of [date]"; add "partial" if truncated or a filter couldn't be reproduced] |
| Benchmark Sentiment | [Plain words: above target is good / below target is good / none; confirm in the Pulse UI] |

Source: [datasource] · metadata as of [date] · cardinality: [verified / N unverified] · baseline: [provenance line or none] · not checked: [list or none]
```

## Default Insight Matrix

Start from these defaults (house rules, not Pulse defaults); change a cell only with a stated reason.

| Insight | Sum or count (accumulating) | Rate, ratio, or average | Point-in-time snapshot |
|---|---|---|---|
| CURRENT_TREND, TOP_DRIVERS | Yes | Yes | Yes |
| NEW_TREND, UNUSUAL_CHANGE, TOP_DETRACTORS | Yes | Yes | Yes |
| BOTTOM_CONTRIBUTORS | No | No | No |
| RISKY_MONOPOLY | Yes | No | Yes |
| RECORD_LEVEL_OUTLIERS | Yes only with a record ID | Yes only with a record ID | Yes only with a record ID |
| BENCHMARK_BREAKDOWN | Yes only with a goal or threshold | same | same |
| METRIC_FORECAST (Tableau+) | Yes | Yes | No |
| PACE_TO_GOAL (Tableau+) | Yes only with Forecast and a goal | No (not a sum or count) | No |
| CORRELATED_METRIC (Tableau+) | Yes only with 1-5 candidate definitions | same | same |

All names carry the `INSIGHT_TYPE_` prefix in the blueprint (for example `INSIGHT_TYPE_METRIC_FORECAST`).

## Recommended Pulse Metrics Template

```
## Recommended Pulse Metrics for [Datasource Name]

### Priority 1: [Metric Name]
[One-line description of business value]
- Measure: [field] ([aggregation])
- Time Dimension: [field]
- Key Dimensions: [top 3-5]
- Sentiment: [SENTIMENT_TYPE_UP_IS_GOOD / DOWN_IS_GOOD]
- Filtered view idea: [one segment worth its own filtered metric, or "None"]
- Why first: [reasoning -- highest business impact, most complete data, etc.]

### Priority 2: [Metric Name]
...

### Not Recommended (and why)
- [Field that looks like a metric but isn't a good fit, or a metric that failed validation]: [reason or failed checklist item]

Source: [datasource] · metadata as of [date] · existing definitions checked: [N, or "not checked"] · cardinality: [verified / N unverified]
```

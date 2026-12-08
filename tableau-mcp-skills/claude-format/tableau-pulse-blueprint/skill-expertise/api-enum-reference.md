# API Enum Reference

Exact Tableau Pulse API values to use in all blueprints, recommendations, and audit checks. Values marked "observed" come from real `DEFINITION_VIEW_FULL` payloads. When you need a value that isn't listed here, copy it from an existing definition on the user's site (`list-pulse-metric-definitions-from-definition-ids` with `view: 'DEFINITION_VIEW_FULL'`) rather than guessing.

## Insight Types (`insights_options.settings[].type`)

| Enum (observed) | Pulse UI name | Notes |
|---|---|---|
| `INSIGHT_TYPE_CURRENT_TREND` | Current Trend | Rate, direction, and fluctuation of the current trend |
| `INSIGHT_TYPE_NEW_TREND` | Trend Change Alert | A new trend that differs significantly from the current one |
| `INSIGHT_TYPE_UNUSUAL_CHANGE` | Unexpected Values | Value outside the expected range; also used in insight summaries |
| `INSIGHT_TYPE_TOP_DRIVERS` | Top Drivers | Dimension members that moved most in the same direction as the metric |
| `INSIGHT_TYPE_TOP_DETRACTORS` | Top Detractors | Members that moved most in the opposite direction |
| `INSIGHT_TYPE_BOTTOM_CONTRIBUTORS` | Bottom Contributors | Lowest members in a dimension |
| `INSIGHT_TYPE_RISKY_MONOPOLY` | Concentrated Contribution Alert | A few members make up 50% or more of the value |
| `INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS` | Record-level Outliers | Off by default. Requires a record identifier (`row_level_id_field.identifier_col`) |
| `INSIGHT_TYPE_BENCHMARK_BREAKDOWN` | Goal and Threshold Breakdown | Progress to a goal or threshold on the breakdown chart; needs a goal or threshold |
| `INSIGHT_TYPE_METRIC_FORECAST` | Forecast | **Requires Tableau+.** Expected value for the rest of the period |
| `INSIGHT_TYPE_PACE_TO_GOAL` | Pace to Goal | **Requires Tableau+.** Needs Forecast turned on and a sum or count aggregation; turning Forecast off also turns this off |
| `INSIGHT_TYPE_CORRELATED_METRIC` | Correlated Metrics | **Requires Tableau+.** Needs up to 5 candidate definitions selected; appears only when the correlation is 0.7 or higher |

Always on and not configurable (no settings entry): Period Over Period Change and Top Contributors.

`insights_options.show_insights` (observed) is a master switch; when it is false, no insights show regardless of the settings.

**Tableau+ labeling:** in every blueprint, mark Forecast, Pace to Goal, and Correlated Metrics "requires Tableau+" and tell the user to turn them off if their site doesn't have Tableau+.

## Granularities (`extension_options.allowed_granularities`, `measurement_period.granularity`)

Observed: `GRANULARITY_BY_DAY`, `GRANULARITY_BY_WEEK`, `GRANULARITY_BY_MONTH`, `GRANULARITY_BY_QUARTER`, `GRANULARITY_BY_YEAR`.

**Fiscal calendars:** there is no separate fiscal granularity to set. If the time dimension uses a fiscal calendar in the data source, Pulse shows fiscal quarters and years automatically, and it can't be changed in Pulse; change it in the data source. Custom calendars must be defined in the data source (day of year, week of year, month of year, month name, quarter, year, and reference date fields, all from one table); the definition's calendar setting maps them.

## Comparisons (`comparisons.comparisons[].compare_config.comparison`, metric `specification.comparison.comparison`)

Observed: `TIME_COMPARISON_PREVIOUS_PERIOD`, `TIME_COMPARISON_YEAR_AGO_PERIOD`.

A definition has a primary comparison (shown in digests, insights, and the overview card) and an optional secondary comparison (`index` 0 and 1). A custom daily comparison (for events such as Black Friday) needs a reference date field and a custom comparison date field from the same table.

## Measurement Period Range (`measurement_period.range`)

Observed: `RANGE_CURRENT_PARTIAL` (period to date), `RANGE_LAST_COMPLETE` (last full period), `RANGE_BY_CONFIG` with `last_x_period` (rolling window: `period`, `period_type`, `include_current_period`).

## Sentiment (`representation_options.sentiment_type`)

`SENTIMENT_TYPE_UP_IS_GOOD` (observed), `SENTIMENT_TYPE_DOWN_IS_GOOD`, `SENTIMENT_TYPE_NONE`. UI: "Value going up is" favorable, unfavorable, or neutral.

## Number Format (`representation_options.type`)

`NUMBER_FORMAT_TYPE_NUMBER`, `NUMBER_FORMAT_TYPE_CURRENCY` (observed), `NUMBER_FORMAT_TYPE_PERCENT`. Custom units: `number_units.singular_noun` and `number_units.plural_noun`.

## Currency Codes (`representation_options.currency_code`)

`CURRENCY_CODE_USD` (observed), `CURRENCY_CODE_EUR`, `CURRENCY_CODE_GBP`, `CURRENCY_CODE_JPY`, and `CURRENCY_CODE_UNSPECIFIED` (flag as an issue when the format is currency).

## Aggregation (`basic_specification.measure.aggregation`)

Observed: `AGGREGATION_SUM`, and `AGGREGATION_USER` for a calculated field that does its own aggregation. Other aggregations (count, count distinct, average, and so on) follow the `AGGREGATION_` prefix; copy the exact value from an existing definition, or write the plain-language name in the blueprint and say to pick it in the Pulse UI. A dimension can be the measure only with a count or count distinct aggregation.

## Filters (`filters[]`)

Observed: `field`, `operator` (`OPERATOR_EQUAL`), `categorical_values[].string_value`.

## Row-Level Fields (`representation_options`)

Observed field names:
- `row_level_id_field.identifier_col`: the record identifier column (required for Record-level Outliers)
- `row_level_name_field.name_col`: the readable name column (optional)
- `row_level_entity_names.entity_name_singular` and `.entity_name_plural`: how records are named in insight text (optional)

## Time Settings (`extension_options`)

Observed: `offset_from_today` (fixed date offset in days) and `use_dynamic_offset` (true moves the end of the series to the most recent date with data). Use an offset when the data source refreshes late.

## Payload Facts

- `total_metrics` (observed, FULL view) is the true number of metrics under a definition; FULL returns at most 5 metric objects but reports the full count here.
- `is_running_total` is the "Show sparkline values to date as" running-total chart setting. For sums, the headline value is always period-to-date regardless.
- Temporality (Over time vs. Latest point in time) is a definition setting that isn't confirmed in the payload; give it in plain language in blueprints.
- Advanced definitions (built in the viz editor) may carry `viz_state_specification` instead of `basic_specification` (not confirmed in observed payloads). Calculated measures often appear as `AGGREGATION_USER` with an internal field name.
- Measures and dimensions are stored by internal field name. A calculated field can appear as a machine-generated name; map it to its caption by matching `fieldName` in the full `get-datasource-metadata` field list. If it can't be mapped, call it "calculated measure (internal name)" and never show the raw name.
- `datasource.id` is the datasource LUID. The insight-bundle tool schema also accepts `datasource.id_type: DATASOURCE_ID_TYPE_WORKBOOK_DATASOURCE` for a metric on an embedded workbook source (from the tool schema; not observed in definition payloads). Omitted means a published source.
- `datasource_goals` holds a data source goal or threshold (a definition has one or the other, not both). Manual goals set on a metric override it.

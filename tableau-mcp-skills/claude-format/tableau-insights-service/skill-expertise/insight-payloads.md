# Insight Request Payloads

Field values are sourced per `metric-context-mapping.md`.

## Computing `now`

**Brief:** omit `now` (optional in the schema). Each metric's `offset_from_today` travels in its `extension_options`, which is how the offset is applied; don't also shift `now` by it. Set `now` (`YYYY-MM-DD`) only when the user names an as-of date.

**Bundle:** the schema accepts an optional `options.now` (it anchors whole periods, makes `time_zone` ignored, and cannot be combined with `specific_period`). This skill does not use it: leave `now` out of every bundle and target past periods with **Named ranges** below, so two sessions build the same payload.

## Single metric — `generate-pulse-metric-value-insight-bundle`

Do not include `options.now` (see above). Populate `extension_options.allowed_dimensions`/`allowed_granularities` and `insights_options.settings` from the full definition — empty arrays here cause API errors even though they pass schema validation. If the metric is based on an embedded workbook datasource rather than a published one, add `id_type: 'DATASOURCE_ID_TYPE_WORKBOOK_DATASOURCE'` under `definition.datasource`. `id_type` is bundle-only: a brief's `datasource` allows only `id`, so route embedded-datasource metrics to the bundle.

```
bundleRequest:
  bundle_request:
    version: 1
    options:
      output_format: 'OUTPUT_FORMAT_HTML'
      time_zone: 'UTC'
      language: 'LANGUAGE_EN_US'
      locale: 'LOCALE_EN_US'
    input:
      metadata:
        name: <metric definition name>
        metric_id: <metric instance ID>
        definition_id: <metric definition ID>
      metric:
        definition: <from specification in full definition; must include datasource, basic_specification, is_running_total>
        metric_specification: <from metric instance>
        extension_options: <from full definition>
        representation_options: <from full definition>
        insights_options: <from full definition>
        goals: <from metric instance goals, if any; bundle takes goals.target.value>
bundleType: 'detail'
verbosity: 'slim'   # omit only when the question asks for a series across several periods
```

### Named ranges (bundle only)

For a named past period or a custom span, override the instance's `metric_specification.measurement_period`:
- Exact dates: `range: 'RANGE_BY_CONFIG'` with `specific_period: { date: 'YYYY-MM-DD', end_date: 'YYYY-MM-DD' }` (end_date optional; without it you get the single period containing `date` at the chosen `granularity`). Set `granularity` to match the span: `GRANULARITY_BY_DAY` for a day range, `GRANULARITY_BY_WEEK`, `GRANULARITY_BY_MONTH`, `GRANULARITY_BY_QUARTER`, or `GRANULARITY_BY_YEAR` for a named week, month, quarter, or year. Use this for every named past period ("March", "Q2", "last year").
- Rolling windows: `range: 'RANGE_BY_CONFIG'` with `last_x_period`, supported only as 7, 14, 30, 60, or 90 days (`period_type: 'GRANULARITY_BY_DAY'`, `include_current_period: true`, `granularity: 'GRANULARITY_BY_DAY'`) or trailing year by month (`period: 1`, `period_type: 'GRANULARITY_BY_YEAR'`, `include_current_period: false`, `granularity: 'GRANULARITY_BY_MONTH'`).
- If a supported rolling window is rejected, report it; never silently convert it into a fixed `specific_period`.
- Unsupported rolling counts ("last 45 days"): use exact dates (today minus the count through today) for this one answer, and say in the caveat that it is a fixed date range, not a rolling window.
- State the period covered in the lead line.

## Multiple metrics — `generate-pulse-insight-brief`

Build `metric_group_context` by pairing each metric instance with its full definition. Infer `action_type` from the question:

| Question intent | `action_type` |
|---|---|
| "why / what caused / what changed / what's driving / what are the top" | `ACTION_TYPE_ANSWER` |
| "should I / advise / what are the risks / are we on track / forecast" | `ACTION_TYPE_ADVISE` |
| "summarize / what is / what's happening / overview / how are we doing / what should I focus on (with no metric named)" | `ACTION_TYPE_SUMMARIZE` |

For compound questions, use `ACTION_TYPE_ADVISE` — it covers the broadest scope. Overviews over subscribed metrics use `ACTION_TYPE_SUMMARIZE`; use `ADVISE` only when the user asks what to do.

```
briefRequest:
  language: LANGUAGE_EN_US
  locale: LOCALE_EN_US
  # now: omitted unless the user names an as-of date (see Computing `now`)
  messages:
    - role: ROLE_USER
      action_type: <inferred above>
      content: <user's original question, verbatim>
      metric_group_context_resolved: true
      metric_group_context: <assembled from Step 3, one entry per metric>
```

Each `metric_group_context` entry nests like this:

```
- metadata: { name, metric_id, definition_id }
  metric:
    definition: { datasource, basic_specification, is_running_total }
    metric_specification: <from metric instance>
    extension_options: <from full definition>
    representation_options: <from full definition>
    insights_options: <from full definition>
    goals: { metric_goals: { target: { value } }, datasource_goals: [...] }
    # datasource_goals entries require minimum_granularity, benchmark_sentiment_type and name; pass them through as returned, never rebuild them
    # viz-state-only metrics (no basic_specification) cannot use the bundle
```

Group metrics by datasource and send one brief per datasource.

Do not call this tool without a populated `metric_group_context`.

For multi-turn follow-up, carry the previous answer as a `ROLE_ASSISTANT` message before the new `ROLE_USER` turn, and reuse `metric_group_context`. Every message, including the `ROLE_ASSISTANT` one, must carry `action_type`, `content`, `metric_group_context` and `metric_group_context_resolved`, or validation fails.

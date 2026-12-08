# Tableau Pulse Blueprint (Claude)

**A Claude skill that designs, audits, and optimizes Tableau Pulse metric definitions. Built for [Claude Desktop](https://claude.ai/download) and the [Tableau MCP](https://github.com/tableau/tableau-mcp).**

## How It Works

Describe what you want to track ("how are monthly sales trending?") and the skill finds the right datasource, picks the measure and time dimension, selects dimensions for slicing, configures insight types, and hands you an implementation-ready spec sheet. You configure it in the Tableau Pulse UI.

```
Pulse Metric Blueprint: Monthly Pipeline Coverage

Definition Spec

| Property | Value |
|----------|-------|
| Name | Pipeline Coverage |
| Datasource | [Opportunities datasource] |
| Measure | [Opportunity Amount] |
| Aggregation | Sum (pick in the Pulse UI) |
| Time Dimension | [Close Date] |
| Temporality | Over time |
| Show Sparkline as Running Total | false |

Configuration Spec

| Property | Value |
|----------|-------|
| Allowed Granularities | GRANULARITY_BY_WEEK, GRANULARITY_BY_MONTH, GRANULARITY_BY_QUARTER |
| Allowed Dimensions | [Region], [Segment], [Deal Size Band], [Owner], [Type] |
| Sentiment | SENTIMENT_TYPE_UP_IS_GOOD |
| Number Format | NUMBER_FORMAT_TYPE_CURRENCY |
| Currency Code | CURRENCY_CODE_USD |
| Primary Comparison | TIME_COMPARISON_PREVIOUS_PERIOD |
| Secondary Comparison | TIME_COMPARISON_YEAR_AGO_PERIOD |
| Date Offset | Dynamic (use_dynamic_offset) |

Insight Settings

| Insight Type | Enabled |
|-------------|---------|
| INSIGHT_TYPE_CURRENT_TREND | Yes |
| INSIGHT_TYPE_TOP_DRIVERS | Yes |
| INSIGHT_TYPE_TOP_DETRACTORS | Yes |
| INSIGHT_TYPE_UNUSUAL_CHANGE | Yes |
| INSIGHT_TYPE_RISKY_MONOPOLY | No |
| INSIGHT_TYPE_RECORD_LEVEL_OUTLIERS | Yes (record ID: [Opportunity ID]) |
| INSIGHT_TYPE_METRIC_FORECAST | Yes (requires Tableau+) |
| INSIGHT_TYPE_PACE_TO_GOAL | Yes (requires Tableau+; needs Forecast and a goal) |

Suggested Filtered Metrics

| Name | Filter | For |
|------|--------|-----|
| Pipeline - Enterprise | [Segment] = Enterprise | Enterprise sellers |
| Pipeline - APAC | [Region] = APAC | Regional leadership |

Source: [Opportunities datasource] · metadata as of [date] · cardinality: verified · baseline: none
```

## Four Entry Points

| Entry Point | What It Does |
|-------------|-------------|
| Business Questions | "How are sales trending?" -> finds datasource, designs full metric blueprint |
| From Datasource | Points at a datasource, recommends up to 5 prioritized metrics per pass |
| Audit Existing | Reviews all current Pulse definitions for configuration gaps, scores them |
| Optimize Existing | Compares definition config against available datasource fields, recommends improvements |

## Audit Checks

21 deterministic checks (4 HIGH, 12 MEDIUM, 5 LOW) on descriptions, dimensions, granularities, sentiment, insight settings, comparisons, goals, metric counts, row-level config, datasource freshness, naming, currency, and running totals. The full table with detection logic is in `SKILL.md` (Entry Point 3), so it lives in one place. Large sites are audited 25 definitions per batch, with datasource metadata fetched once per source.

## Design Principles

The skill is opinionated about what makes a good metric. Eight principles guide every recommendation:

1. Fewer, better metrics. 5 well-configured beats 20 half-baked.
2. Match granularity to decision cadence. Monthly for execs, weekly for ops.
3. Sentiment is mandatory for actionable metrics. Without it, Pulse can't tell you if a change is good or bad.
4. Dimensions should answer "why" questions. Each one explains movement.
5. Top Drivers + Current Trend = minimum viable insights. Always enable these two.
6. Row-level config unlocks outlier detection. If you have entities (deals, customers), configure them.
7. Year-over-year comparison reveals seasonality. Use prior period and prior year as the primary and secondary comparisons.
8. Running-total charts are for accumulating metrics only. Never for rates or averages; use Latest point in time for snapshots.

## Key Features

- **Zero-config execution.** Describe what you want to track in plain language. The skill infers the datasource, fields, and configuration.
- **Deduplication.** Checks existing definitions before recommending new ones. Won't create duplicates.
- **Validation gates.** Every blueprint passes a 10-item completeness checklist; recommendations and optimizations are checked against the datasource metadata. Every audit score gets arithmetic verification.
- **Provenance.** Every baseline, target, and cardinality states its window, filters, source, and as-of date, and every output ends with a source footer. Truncated queries are labeled partial.
- **Exact API enums.** Specs use the Pulse API values (INSIGHT_TYPE_*, GRANULARITY_BY_*, etc.) so you can configure directly from the blueprint. The enum list is checked against real Pulse payloads; anything not observed is labeled as a plain-language suggestion. Tableau+ insights (Forecast, Pace to Goal, Correlated Metrics) are always labeled.
- **Dimension selection heuristic.** Picks 5-10 dimensions based on cardinality (3-50 values, checked with a `COUNTD` query when permitted, otherwise labeled "cardinality unverified"), business relevance, and "why" explanatory power.
- **Memory caching.** Remembers prior audits for delta comparison and delivered blueprints for deduplication.
- **Opinionated insight settings.** Recommends which insights to enable/disable based on metric type, not blanket defaults.
- **Graceful degradation.** Handles 403s, timeouts, partial responses, and missing datasources without failing.

## Requirements

- Claude Desktop with the Tableau MCP connected
- Tableau Cloud (Pulse isn't available on Tableau Server)
- To implement blueprints: a Creator, Site Administrator Explorer, or Explorer (can publish) site role, and Connect, View, and Create Metric Definitions permissions on the data source
- Minimum permissions: `list-datasources` + `get-datasource-metadata` + `list-all-pulse-metric-definitions`
- Optional: `query-datasource` (cardinality checks and goal baselines); `list-pulse-metrics-from-metric-definition-id` is used only if `total_metrics` is missing

## Installation

1. Save the whole `tableau-pulse-blueprint` folder (`SKILL.md` plus the `skill-expertise/` files) to your Claude skills directory. Installing `SKILL.md` alone leaves out the templates and reference tables it reads.
2. Trigger with: "pulse blueprint", "recommend metrics", "what should I track?", "audit my pulse metrics", or "optimize my metrics"

## Important Limitation

**This Tableau MCP exposes no Pulse create, edit, or delete tool.** This skill cannot create, update, or delete metric definitions. It produces implementation-ready blueprints that you configure manually in the Tableau Pulse UI. The output gives you everything you need: field names, enum values, dimension lists, and insight settings.

## Companion Skills

| Skill | Handoff |
|-------|---------|
| `tableau-data-quality-sentinel` | Profile datasource quality before designing metrics on it |
| `tableau-governance-scanner` | Check if the datasource is stale or uncertified |
| `tableau-dashboard-blueprint`, or `tableau-dashboard-advisor` | Design a Tableau dashboard using the same datasources |
| `tableau-calc-engine` | Write calculated fields needed for custom measures |
| `tableau-scribe` | Document the metrics after they're configured |
| `tableau-insights-service` | Answer questions about current values once a metric exists |

Handoffs are offered only for skills you have installed.

## Limitations

- Cannot create or modify Pulse metric definitions (this MCP exposes no tool for it)
- Audit checks read definition metadata only; it uses small aggregate `query-datasource` calls (cardinality, baselines) but does not validate data values or null rates
- Dimension cardinality is checked with a `COUNTD` query only when `query-datasource` is permitted; otherwise it is labeled "cardinality unverified"
- Datasource freshness check depends on the `updatedAt` timestamp (last content change, not extract refresh; refresh schedules are not exposed)
- Can list only the current user's own Pulse subscriptions, so there is no site-wide subscriber or usage signal
- Defaults (severity weights, dimension cap, audit batch size, stale threshold, neutral-metric list) can be overridden per request; the override is stated in the output
- A definition on a data source embedded in a workbook can't be inspected (its metadata needs a workbook ID the definition doesn't carry); its datasource checks are "not checked"
- Checks that can't run (inaccessible datasource, unavailable metric count, unmappable calculated measure) are reported as "not checked" and the audit is labeled Partial

## Changelog

- 2026-12-07: Locked the goal-baseline query (LASTN date filter, TRUNC_ grain, sort, `limit: 8`) and required a provenance line on every derived number; truncation checks; audit batches of 25 with per-datasource metadata reuse and a single `updatedAt` stale-ID lookup; embedded-source handling; validation for From Datasource and Optimize; tool table, override points, neutral-metric list, and default insight matrix; output footers; audit table kept only in `SKILL.md`.

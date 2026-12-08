# Tableau Insights Service (Claude)

A Claude skill that steers agents to answer business questions using the **Tableau Insights Service** (Pulse metric insights) before falling back to raw data queries.

## What it does

When a user asks a business question — about metric performance, trends, changes, anomalies, drivers, contribution, goals, forecasts, or KPIs — this skill instructs the agent to reason over Tableau's pre-computed statistical insights for governed metrics rather than querying raw data rows or answering from general knowledge. Raw datasource querying is used only as a fallback when the insights service can't answer.

All tools it relies on are provided by the **tableau-mcp** server, called by their bare names, such as `query-datasource`, with whatever prefix your session shows.

## When it triggers

The skill activates whenever an agent receives a business question about metric performance, trends, changes, anomalies, goals, drivers, or KPIs. See [skill-expertise/question-patterns.md](skill-expertise/question-patterns.md) for the full matrix of answerable patterns and what the service cannot answer.

## What it won't do

It does not trigger for showing or opening a dashboard (use `tableau-content-viewer`), dashboard layout, content discovery (use `tableau-content-compass`), datasource metadata hygiene (use `tableau-data-quality-sentinel`), designing or auditing Pulse metric definitions (use `tableau-pulse-blueprint`), or Salesforce CRM pipeline and forecast questions. It never creates or edits Pulse metrics. Build requests go to `tableau-dashboard-advisor` or `tableau-workbook-authoring`; if neither is installed, it gives manual steps in Tableau.

## How it works

The workflow (defined in [SKILL.md](SKILL.md)) proceeds in five steps (plus a fallback and graceful-degradation rules for failures):

1. **Decide if the insights service applies** — match the question against known answerable patterns.
2. **Find the right metric(s)** — call `list-all-pulse-metric-definitions` and `list-pulse-metric-subscriptions` in parallel; subscribed metrics rank higher.
3. **Assemble full metric context** — fetch metric instances (`list-pulse-metrics-from-metric-definition-id`) and full definitions (`list-pulse-metric-definitions-from-definition-ids`, `DEFINITION_VIEW_FULL`).
4. **Choose the right tool:**
   - One metric, overview or range question → `generate-pulse-metric-value-insight-bundle` (`bundleType: 'detail'`, with an exact or rolling period for named ranges)
   - One metric, "why / what changed / on track" question, or multiple metrics (one call per datasource) → `generate-pulse-insight-brief`; if the brief is empty, errors, or is rejected twice for one metric, try the bundle once, then fall back. Viz-state-only metrics (no `basic_specification`) can't use the bundle.
   - Embedded-datasource metrics, and single-metric questions about a named past period, always use the bundle.
   - Same-name metrics are disclosed and resolved, or one clarifying question is asked when there is no basis to pick. Overviews with no metric named run a SUMMARIZE brief over up to 5 subscribed metrics.
5. **Present the answer** — lead with the direct answer, then 2–3 supporting signals (range questions use one compact table of completed periods instead of bullets).

**Fallback:** if the insights service can't answer (no matching metric, API error, empty result, or an unsupported question), the agent finds a datasource (`search-content` / `list-datasources`, asking once when several match), checks `queryability` for an embedded source, reads its schema (`get-datasource-metadata`, targeted with `fieldNames`/`search` when possible), queries it (`query-datasource`: aggregates by default, scope filters as `context` before a TOP filter, rows only on explicit request after a COUNT profile), interprets the results into a narrative answer, and always tells the user it fell back and why.

## Contents

| File | Purpose |
|---|---|
| [SKILL.md](SKILL.md) | The skill definition and step-by-step workflow. |
| [skill-expertise/question-patterns.md](skill-expertise/question-patterns.md) | Answerable question patterns mapped to insight types, plus what the service cannot answer. |
| [skill-expertise/metric-context-mapping.md](skill-expertise/metric-context-mapping.md) | Payload-field → source mapping for building insight requests from the Step 3 responses. |
| [skill-expertise/insight-payloads.md](skill-expertise/insight-payloads.md) | Request payload shapes for both insight tools and the `now` rule. |

## Notes

- Insight calls take **5–25 seconds** — this latency is expected; do not retry immediately.
- Never call `generate-pulse-insight-brief` without a populated `metric_group_context`.
- Never call `generate-pulse-metric-value-insight-bundle` without the full `DEFINITION_VIEW_FULL` definition.

## Changelog

- 2026-12-07: Rescore fixes: embedded `queryability` check with owner contact; 3 new error rows; `context` scope filters before TOP and inclusive bounds; explicit row-level rule; bounded workbook lookups, targeted metadata, `list-datasources` paging; datasource confirmation and named override points; brief `now` omitted (no double offset); unverified Correlated Metrics pattern removed; viewer/sentinel negatives; as-of caveat; fallback sanity check; authoring handoff deduped.

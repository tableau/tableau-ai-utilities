# Tableau content search strategy

Use the stages that the active Tableau MCP server supports. Tool names, parameters, permissions, and returned fields may vary.

## 1. Resolve project scope

When the user names a project, search or list projects to resolve the canonical project identity and hierarchy. Use descriptions and parent metadata as evidence. For a fuzzy or owner-based hint, present a small candidate set instead of silently selecting a project.

When the user asks to browse projects, prefer top-level results first and drill into children on request. Do not assume that wildcard, owner, or parent filters exist; inspect the active tool schema and post-filter returned metadata when necessary.

## 2. Choose search breadth

- **Small scoped project:** a bounded inventory of views/workbooks plus relevant datasources can maximize recall.
- **Large scoped project:** lead with server-side content search and supplement only when results are sparse or naming is opaque.
- **Full site:** use bounded server-side search with a few deliberate term sets. Do not download a complete site inventory by default.

If project size is unknown, start with a bounded search rather than making a separate expensive counting pass.

## 3. Search concepts

Extract:

- primary nouns and business concepts;
- implied measures and dimensions;
- time intent such as trend, monthly, YTD, or historical;
- conservative synonyms.

Useful starter relationships include:

| Concept | Related terms |
| --- | --- |
| sales | revenue, orders, bookings, ARR, MRR |
| customers | clients, accounts, users, subscribers |
| churn | attrition, retention, cancellation |
| profit | margin, earnings, net income, EBIT |
| pipeline | funnel, opportunities, deals, prospects |
| performance | KPI, metrics, scorecard, health |
| trend | time series, historical, monthly, weekly |
| region | geography, territory, market, location |
| product | SKU, item, catalog, offering, category |
| employee | headcount, staff, workforce, HR |

Do not treat every related term as equivalent. Add domain-specific synonyms supplied by the user or established in the current conversation.

## 4. Layer evidence

Start with content names, descriptions, tags, project context, and types. Add field metadata only for promising datasources or the datasources behind leading views. Add view/workbook detail when it provides a canonical URL, usage metadata, upstream datasource evidence, or companion views.

Pulse definitions are in scope only when the user asks about a metric/KPI or requests a broad sweep and the server exposes Pulse discovery.

For an embedded datasource, resolve the parent workbook first with the available workbook-detail operation and inspect its upstream datasource identities and queryability. When the connected provider exposes these parameters, pass the returned datasource LUID and parent workbookLuid to get-datasource-metadata. Keep Compass discovery read-only and metadata-only. Use the published datasource LUID alone for a published source. If the parent or source is ambiguous, record the gap before enrichment.

For Pulse, distinguish a definition’s sample of metric instances from the full set. If full metric coverage is requested, inspect the current provider’s definition-to-metrics listing and its pagination.

## 5. Handle degraded access

- Search unavailable: use bounded list operations if available.
- Datasource listing denied: use upstream datasource references returned with views.
- Field metadata unavailable: retain name/description evidence and lower the certainty of field-level claims.
- Pulse unavailable: omit it from searched counts and name it as unavailable only when it was requested or material.
- Canonical URL unavailable: omit the link instead of constructing one.

Separate an empty successful search from a permission or availability failure.

## 6. Evidence normalization

Build candidate records only from returned metadata. Deduplicate by server + site + type + canonical ID before ranking. Keep a Pulse definition distinct from a metric instance, and retain metric filters/time context when returned. If the same object appears through several searches, merge non-conflicting evidence from the same observation context and retain the server-returned canonical link.

Use an explicit `as_of` date in the ranking input when applying the 90-day recency signal. Without it, the ranker omits recency so repeated runs remain deterministic.

## Bounded search and recovery

For an unscoped default, use at most six deliberate term-search requests, collect at most 100 unique items per requested type, and retain the existing five datasource plus five view/workbook detail-call limits. These are search bounds, not claims of complete recall. Prefer supported batch enrichment within the same evidence scope. An explicit exhaustive or broader request overrides these defaults; do not silently truncate it.

Follow actual cursor/page schemas. Stop a bounded scan at the declared limit and record continuation and unsearched ranges. Continue across a duplicate-only page when its next cursor or page number advances. Deduplicate items separately from tracking visited cursor/page tokens. On a repeated token, a cycle, or a response that provides no safe way to advance despite reporting more results, stop and flag partial coverage. Stop normally at the provider’s end-of-results condition. Retry a plausibly transient read once, honor rate-limit guidance, and do not retry authorization failures. Never infer hidden object counts. An empty successful response differs from an incomplete or failed search.

Deduplicate before counting bounds. On conflicting observations, refresh the affected detail once if supported; otherwise retain the conflict and cap confidence. Do not silently combine stale name/owner data with a newer definition. Reuse query results only for the same scope, source observation, filters and semantics; a changed site/project invalidates the affected cache.

Keep a compact search ledger: server/site identities, project IDs and descendant choice, terms, selected types, filters, pages/continuations, counts before/after deduplication, enrichment coverage, failures, and observation time. This is session context unless the user requests a saved artifact. Do not set search.complete merely because the bounded request finished: it means the intended visible scope was enumerated without truncation or failures. Term search alone usually leaves content recall incomplete.

## Coverage is a separate conclusion

Before declaring coverage, make a requirement checklist: metric/business meaning, required dimensions, grain, filters/exclusions, historical period, timezone/fiscal calendar and requested content type. Mark each supported, contradicted, or unknown using returned metadata. Do not query underlying data merely to fill this checklist.

- Fully covered in metadata: all material requirements have explicit consistent metadata support; label that the content itself and underlying values have not been tested.
- Partially covered: some requirements have support and at least one is missing, contradicted or unavailable. Name the precise missing requirement.
- No match found in searched metadata: no suitable candidate after the stated search; report boundaries. This is not proof no relevant content exists.
- Unknown with current access: access, capabilities, incomplete results or missing definitions prevent a defensible conclusion.

The numeric tier cannot establish business equivalence, coverage or correctness. If a high lexical match says "excluding returns", do not recommend it for gross sales including returns. Retention and churn, bookings and revenue, headcount and FTE are related concepts, not automatic synonyms. Expand retrieval cautiously and explain the difference.

## Pulse evidence and safe handoff

A Pulse definition specifies metric metadata; a metric instance also has filter/time context. Do not label a returned definition as a ready-made matching metric, fabricate its URL, create a metric, or subscribe anyone. Keep definition and instance IDs separate and show absent filter/time context as unknown. Distinct returned definition text may earn the Pulse signal; a copied name/description is not extra evidence.

References checked 2026-12-07:
- [Pulse definitions and metrics](https://help.tableau.com/current/online/en-us/pulse_create_metrics.htm)
- [Pulse API methods](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_pulse.htm)
- [Tableau pagination](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_paging.htm)

For requested downstream building, querying, documentation or visual critique, pass selected qualified IDs, original user intent, scope, evidence references, missing requirements and existing authorization to an available workflow. Do not discard the remaining requested work or assume discovery itself authorizes a new action.

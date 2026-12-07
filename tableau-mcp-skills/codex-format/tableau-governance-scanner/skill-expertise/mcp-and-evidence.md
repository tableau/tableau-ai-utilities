# Tableau MCP and evidence mapping

## Capability discovery

Tableau MCP implementations differ. Inspect the live tool catalog and each relevant schema. Select read tools by described behavior, not guessed names. Record server identity when exposed, content types and stable identifiers, filters and page controls, field semantics, visibility limits, errors, and incomplete pages.

Use read operations for evidence collection. Use writes only in the entrypoint’s explicitly authorized remediation phase. If the catalog does not establish an operation’s effect, stop before calling it.

## Canonical internal fields

Normalize only observed properties:

| Internal field | Meaning |
|---|---|
| `id` | Stable Tableau identifier as returned |
| `type` | project, workbook, view, datasource, or other returned type |
| `name` | Display name |
| `project_id` | Stable containing-project identifier |
| `owner_id` | Stable owner identifier |
| `created_at` | Documented creation/publish timestamp |
| `modified_at` | Documented content modification timestamp |
| `usage` | Metric value plus metric name and exact time semantics |
| `certification` | Explicit returned certification status |
| `description` | Returned description; preserve absent versus empty |
| `tags` | Returned tags; preserve absent versus empty |
| `lineage` | Explicit upstream/downstream IDs and relation type |

Keep the raw source property name beside normalized fields when ambiguity is possible.

## Product-semantics guardrails

Current Tableau REST documentation exposes view/workbook modification timestamps and can optionally return a view's `totalViewCount`. The latter is a total count, not a recent time window. Tableau REST list methods can paginate, but limits differ by method; follow the live MCP schema and response rather than imposing one global page size.

Tableau Metadata API can support discovery and lineage analysis when exposed by the connected MCP server and permitted for the identity. Its existence in Tableau does not prove that a particular MCP server provides it.

Official references:

- [Workbooks and Views Methods](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_workbooks_and_views.htm)
- [Paginating Results](https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_concepts_paging.htm)
- [Tableau Metadata API](https://help.tableau.com/current/api/metadata_api/en-us/index.html)

## Degradation

| Failure | Response |
|---|---|
| Core inventory unavailable | Stop; state connection/access blocker |
| One content type unavailable | Continue only if useful; mark its domains not assessed |
| One page or batch fails | Retry only if safe and likely transient; otherwise preserve partial coverage |
| Rate limit | Honor server guidance; avoid fixed sleep claims |
| Missing property | Do not synthesize it; mark the affected rule not assessed |
| Unresolved join | Keep both records and report the join gap |

Do not repeatedly retry authorization failures. Do not translate API visibility into a claim about total site inventory.

## Pagination, identity, and consistent observations

Record scan start/end, active filters, included project descendants, content-type counts, page/cursor progress and failed ranges. Default project scope includes descendants when the connector can enumerate them; record that choice. A search result is not a complete site inventory unless its documented contract guarantees enumeration.

Detect repeated cursors, repeated pages with no new IDs, and changing totals. On those conditions stop that enumeration as partial instead of looping or claiming completeness. For a transient read failure, retry once using server guidance; never retry authorization failures blindly. If rate-limit delay exceeds the task budget, preserve progress as partial. Do not issue writes as connection probes.

Qualify identities by server/site/type/ID. REST LUIDs and Metadata API node IDs may use different namespaces: retain both plus a verified mapping. Never join on display names alone. Refresh only conflicting records when page drift is observed; report the scan as non-atomic if consistency cannot be established.

Lineage traversal must retain visited qualified IDs to stop cycles; deduplicate edges, state relation direction and depth, and label truncated or permission-filtered graphs. A missing edge in a partial graph cannot establish no downstream usage. Metadata timestamps and REST results can reflect different observation times; do not merge contradictory states into one asserted fact.

For a large scope, separate exhaustive inventory from bounded enrichment, report progress and preserve missing checks. Count enumeration failures separately from fully inventoried entities whose details failed. Do not infer the number of inaccessible objects or label an unknown total as zero.

Official API references above were checked on 2026-12-07. They establish product semantics, not support in a particular connected MCP deployment.

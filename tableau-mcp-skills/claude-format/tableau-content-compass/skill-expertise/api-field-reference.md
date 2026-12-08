# API Field Availability Reference

Fields returned by each Tableau tool used in the search and what each tool is best for.

**All `list-*` filters:** `field:operator:value`, comma = AND, values are case-sensitive, and a value can't contain `&` or `,` (even encoded). Wildcards (`*`) need a recent Tableau version.

### list-projects returns:
`id`, `name`, `description`, `parentProjectId`, `owner` (id), `contentPermissions`, `createdAt`, `updatedAt`. Verify the exact response shape on the first call.
 
**Best for:** Project discovery. Supports wildcard filters on `name` (e.g., `name:eq:Finance*`, case-sensitive), filtering by `ownerName`, `parentProjectId`, and `topLevelProject:eq:true`. Descriptions are especially valuable for identifying project purpose. The owner is an id only; show the owner name only if you have one (for example from `search-content` `ownerName`), and resolve the parent name from another project's `id`, or show "not shown".
 
### search-content returns:
`name`, `description`, `type` (view/workbook/datasource/project/etc.), `projectName`/`containerName`, `ownerName`, `tags`, usage (`hitsTotal`), `isCertified`, `hasExtracts`, `updatedAt`, `createdAt`
 
**Best for:** Broad term matching across all content types including projects. Supports `orderBy` (`hitsTotal` and the hitsSmall/Medium/LargeSpanTotal methods) and `limit` up to 2000. Filter takes only `contentTypes`, `ownerIds`, `modifiedTime`. Field names in results are unverified: check what comes back. When used with `contentTypes: ['project']`, returns projects whose names or descriptions match search terms. Returns `containerName` as the parent project name.
 
### list-views returns:
`id`, `name`, `contentUrl`, `viewUrlName`, `createdAt`, `updatedAt`, `workbook` (id + name), `owner` (id + name), `project` (id + name), `tags`, usage (`hitsTotal` if returned)
 
**Best for:** Project-scoped discovery. Has timestamps and usage counts. Server-side filter fields include `projectName`, `name`, `title`, `tags`, `workbookName`, `workbookDescription`, `fields`, `hitsTotal`, `sheetType`, `updatedAt`.
 
### list-datasources returns:
`id`, `name`, `updatedAt`, `isCertified`, `owner`, `description`, `hasExtracts`, `contentUrl`, `favoritesTotal`, `type`
 
**Note:** Published datasources only; embedded ones appear only as upstream datasources in `get-view` or `get-workbook`. May return 403 if the token scope is limited. If so, don't retry: use the upstream datasources from `get-view` on the top candidate views. A 401 means the session expired: stop. Server-side filters: `projectName`, `name`, `description`, `tags`, `isCertified`, `hasExtracts`, `updatedAt`.
 
### get-datasource-metadata returns:
Fields with `name` (caption), `fieldName`, `dataType`, and, for published datasources only, `description`, `dataCategory`, `role`. Selectors: `search` (case-insensitive literal substring of caption or description) and `fieldNames` (exact, case-sensitive captions); both together are AND. `mcp.resultInfo` gives matching counts. Embedded datasources need `workbookLuid`.
 
**Best for:** Deep matching — confirms whether a datasource can actually answer the question. Start with `search`; fetch all fields only when needed.
 
### get-view returns:
View detail including workbook info, project, owner, tags, usage, and a **`url`** if returned (direct link to the view, e.g., `https://[pod].online.tableau.com/#/site/[site]/views/[workbook]/[view]`). It also returns the view's upstream datasources, so use it to link a view to the datasource behind it; call `get-workbook` only for companion views or queryability.
 
**Best for:** Enrichment after initial matches. Provides the link for output when a `url` is returned.

### get-workbook returns:
The workbook's views and `upstreamDatasources`. Each entry may carry `queryability.isQueryable` (false comes with a `reason`; the owner says who to ask). `queryability` is omitted when it can't be determined.

**Best for:** Companion views and the datasources behind a workbook.
 
### list-all-pulse-metric-definitions returns:
Metric definition names, descriptions, datasource references, measure fields, time dimensions, allowed dimensions.
 
**Best for:** Finding pre-defined metrics that track what the user is asking about.

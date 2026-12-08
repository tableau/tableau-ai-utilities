# Error Recovery Playbook

Error causes and recovery actions for this skill.

## Error Recovery Table

| Error | Cause | Recovery |
|-------|-------|----------|
| 403 on get-datasource-metadata | No permission (do not retry) | Say access is denied; ask the user to request access from the owner or name a datasource they can access, or offer description mode. Never search other projects or content for a same-named substitute |
| 403 or auth error on query-datasource | No permission to query (do not retry) | Skip profiling for that datasource; offer description-based generation from the schema in the metadata |
| Field not found or wrong caption | Caption differs from the user's name, or duplicate captions | Re-fetch metadata with `search: "<partial name>"` (or `fieldNames`), then retry with the exact `fieldName` and `interpretFieldCaptionsAsFieldNames: true`; never guess a field |
| Embedded source not queryable | `get-workbook` `queryability.isQueryable` is false | Don't profile; give `queryability.reason` and the `owner` (or `publishedParent.owner`) to contact; offer description mode |
| Empty field list from metadata | Datasource type not supported | Explain limitation; offer description-based generation |
| Profiling query returns 0 rows | Empty datasource or query error | Retry once; if still empty, ask user for expected row count and use domain defaults, labeled "unprofiled defaults" in the proposal and validation summary |
| Profiling query timeout | Large datasource | Reduce profiling scope (top 20 instead of 50); skip low-priority fields |
| Calibration fails after 3 attempts | Distribution shape incompatible | Trigger escape hatch: present variance to user with options (accept, simplify distribution, adjust range) |
| Unique constraint impossible | Cardinality space < row count | Trigger the "Constraint Conflict Resolution" section in SKILL.md |
| Geographic validation failure | City/State mismatch in generated data | Use fallback: substitute state capital or largest city for that state; regenerate postal code to match |
| Row-level calculated field division by zero | Base field = 0 in denominator | Set calculated field to NULL for that row; note in validation summary |
| Parameter-dependent profiling seems incomplete | RLS or parameter filtering | Note in schema proposal; ask user if results look reasonable for their access level |
| pantab/hyper API not available | Package not installed | Attempt pip install; if fails, offer CSV with conversion instructions |
| Correlation profiling inconclusive | Insufficient data or no clear pattern | Default to independent generation; note in schema proposal |
| Temporal pattern detection fails | Date range too short or irregular | Default to flat/uniform generation; note limitation |
| 401 on any call | Session expired (do not retry) | Tell the user to reconnect; offer description mode meanwhile |
| Profile query fails on MEDIAN, STDEV, or PERCENTILE | Function not supported by the connector | Rerun without it; use the fallbacks; note it in the proposal |
| Profile result truncated | Server cap (`mcp.resultInfo.truncated`) | Narrow the query or reduce to top values; note it |
| Excel row limit exceeded | More than 1,048,575 data rows in a table | Split across sheets, or export CSV or .hyper |
| Memory or time limits | Very large row counts | Generate and write in chunks (pantab `table_mode="a"`); offer gzipped CSV |
| .hyper read-back shows `public` schema or wrong row count | Wrong table key | Rewrite with `("Extract", "<Table>")` keys and verify again |

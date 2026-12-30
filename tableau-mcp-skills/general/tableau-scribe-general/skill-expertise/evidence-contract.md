# Evidence ledger contract

Use schema 2.0 for new work. This illustrative fixture is not retrieved Tableau evidence:

```json
{
  "schema_version": "2.0",
  "artifact_type": "dashboard_documentation",
  "query_authorized": false,
  "query_authorizations": [],
  "target": {"id": "view-1", "name": "Sales Overview", "kind": "view", "site_id": "site-1", "server": "https://example.invalid"},
  "sources": [
    {"id": "image-1", "type": "view_image", "scope": "default rendered state", "locator": "fixture:dashboard-render", "retrieved_at": "2026-12-07T12:00:00Z", "revision": null,
     "target": {"id": "view-1", "kind": "view", "site_id": "site-1", "server": "https://example.invalid"}}
  ],
  "records": [
    {"id": "r1", "subject_id": "view-1", "subject": "dashboard", "attribute": "title", "value": "Sales Overview", "status": "observed", "sources": ["image-1"]},
    {"id": "r2", "subject_id": "view-1", "subject": "dashboard", "attribute": "audience", "value": "sales managers", "status": "inferred", "sources": ["image-1"], "note": "KPI and regional breakdown emphasis"},
    {"id": "r3", "subject_id": "view-1", "subject": "dashboard", "attribute": "refresh cadence", "value": null, "status": "unknown", "sources": [], "note": "not exposed by available metadata"}
  ],
  "coverage": {"inventory_complete": true, "expected_count": 1, "items": [{"id": "view-1", "label": "Sales Overview", "disposition": "documented", "identity_status": "resolved"}]}
}
```

`artifact_type` is `dashboard_documentation` or `datasource_dictionary`. Target kind is `view`, `workbook`, or `datasource`. Source types are `user_provided`, `view_image`, `view_metadata`, `workbook_metadata`, `datasource_metadata`, `lineage`, or `queried_data`.

Observed records require a non-null value and at least one source. Inferred records require a non-null value, sources, and a note explaining the inference. Unknown records require null value, no sources, and a note. Conflicted records require null value, at least two sources, and a note explaining the contradiction. Unknown/conflicted values must not be promoted to facts in the document.

Record IDs and source IDs must be unique. In version 2, a subject ID/attribute pair may appear only once. Use datasource-qualified field IDs; identical captions on distinct IDs are allowed. When no stable identity is available, use an explicit session-local label and disclose the uncertainty rather than inventing a server ID. Identity gaps keep completion partial. In legacy records without subject_id, duplicate checking uses the case-insensitive subject caption/attribute pair. IDs remain case-sensitive. Unknown keys, unreferenced sources, invalid types, non-finite numbers, and duplicate JSON object keys are rejected.

## Source provenance

Each version 2 source requires `locator`, `retrieved_at`, and `target`; optional `revision` is text or null. Locator points to the actual tool response, supplied file/page, or retained snapshot, not an invented source label. The timestamp must include a timezone. It records retrieval, not the source's business freshness; preserve actual render filters and grain in `scope` and query context. A source target contains exactly `id`, `kind`, `site_id`, and `server`. IDs/site/server may be null when unavailable, which is a provenance limitation. The primary target also requires `name`.

Different source targets can legitimately support one dashboard, such as a linked datasource. Verify that relationship independently: structural validation does not prove lineage or claim support. Do not embed credentials, raw sensitive rows, or unrestricted connection strings in locators or scope.

## Scoped value-query evidence

A queried source requires `query_authorized: true` and, in version 2, a matching `authorization_id`. `query_authorizations` contains objects with exactly:

- `id`: unique authorization reference;
- `target`: fully resolved server/site/kind/ID identity;
- `fields`: explicit allowed field IDs, non-empty and unique;
- `filters`: unique textual filter constraints, or an empty list for an explicitly unfiltered scope;
- `purpose`: enrichment requested;
- `approval_ref`: reference to the actual user instruction;
- `row_limit`: positive cap on returned result rows.

The queried source also requires `query` with `fields`, `filters`, `grain`, `aggregation`, `row_limit`, and `returned_rows`. Its target must match the authorization, fields must be a subset, filter constraints must match as sets, and returned rows must not exceed its cap or the authorized cap. Represent changed but equivalent filter syntax consistently only when semantics are established. Limits apply to returned rows, not scanned input rows. An empty result is valid evidence of that query, not proof of datasource emptiness.

These declarations do not grant permission or authenticate an approval reference. Confirm actual authorization, purpose, and query semantics independently. Do not manufacture entries to make a check pass. Legacy boolean-only authorization is accepted for reading old ledgers but never yields a complete version 2 result.

## Coverage and completion

`coverage` requires `inventory_complete`, `expected_count` (non-negative integer or null when unknown), and `items`. Each item has a unique stable/local `id`, `label`, required `identity_status` (`resolved`, `section`, or `local`), and `disposition`: `documented`, `excluded`, or `unresolved`. Excluded/unresolved items require a non-empty `reason`.

- Use fields for dictionary coverage; use requested views or agreed documentation sections for dashboard coverage. Keep one consistent counting unit and state it in document scope.
- `resolved` means an actual established object/field identity; `section` means an agreed documentation-section key (for dashboard_documentation only), not a Tableau field. `local` means an unresolved entity represented by a session-local/caption-only label. A section key can be complete when its parent target and evidence resolve; it must not disguise an unresolved datasource field.
- Every documented item must have a record, and every record's subject_id must belong to a documented or unresolved item. Excluded items cannot contain documentation records.
- Mark session-local/caption-only identities as `local`; these remain a completion blocker even when their parent datasource resolves. Do not claim a local label is a stable field ID.
- Complete inventory requires known expected_count equal to the item count. Partial known inventory may have fewer items; never invent IDs for objects not yet retrieved.
- A complete result requires version 2, complete inventory, resolved primary/source identities and resolved subject identities or explicitly agreed dashboard sections, no unresolved items, and no conflicted records. It may still explicitly document unknown business definitions; complete coverage is not complete knowledge.
- Exclusions must be legitimate scope/access decisions explained to the reader. The validator checks their shape, not whether the exclusion was authorized or sensible.

The derived `summary.completion_status` is `complete`, `partial`, `no_evidence`, or `legacy_unassessed`. A ledger with no sources, or no records and no linked inventory receipt, produces no_evidence. A scoped inventory receipt can document a verified empty response or an incomplete lookup as described below. Counts distinguish expected, inventoried, documented, excluded, and unresolved coverage. Source revision may be unavailable; a complete structural result is not proof of current freshness.

### Inventory receipts

In schema 2.0, coverage may include `"receipt":{"outcome":"success","source_id":"metadata-1"}`. Link the actual metadata response for the same target kind and identity. A successful, complete enumeration with expected_count 0 and no items can pass strict validation if identity and provenance resolve. This confirms zero matches in the recorded scope. A denied or indeterminate lookup uses outcome `denied` or `unknown`, inventory_complete false and ordinarily expected_count null. Both remain partial and preserve the receipt; that source cannot also support field claims. If there is no receipt at all, leave the count unknown and report no evidence. Never infer a receipt from a free-text source description.

## CLI and migration

Output contains normalized data and a derived summary. It can be validated again; supplied summary values are ignored and recomputed. `--pretty` indents output. Exit 0 means structure passed, exit 2 means invalid input/IO/encoding. With `--require-complete`, exit 1 means structurally valid but completion is not complete. Usage errors use argparse diagnostics. Other input errors are JSON on stderr.

An omitted schema_version means legacy 1.0. Preserve its actual evidence when migrating: add site identity, source locators/timestamps, subject IDs, coverage, and scoped query approvals from real observations. If any are unavailable, leave the work explicitly partial; never fabricate provenance. Read-only legacy validation remains available. Version 2 values permit finite JSON scalars or arrays of at most 20 non-null finite scalars; for longer calculation dependency lists, use one observed or inferred record with the attribute `inputs` or `dependencies` and a flat array of nonempty field names or qualified IDs in source order. This representation also works for 20 or fewer inputs. Preserve duplicates if they occur in the source. To migrate previously rejected chunks, combine them only if their order, claim and provenance are established. All other array-valued claims retain the 20-scalar limit.

The ledger is a drafting aid, not an authenticity or semantic validator. Independently inspect claims against sources and provide reader-appropriate citations. No live retrieval or external writes occur in the helper.

# Tableau Pulse capabilities

Tableau's product APIs and a connected Tableau MCP are different capability surfaces. Official Tableau REST documentation describes create, read, update, and delete operations for Pulse metric definitions and metrics, but a particular MCP may expose only a subset. Always inspect current tool schemas.

Official references:

- Pulse REST methods: <https://help.tableau.com/current/api/rest_api/en-us/REST/rest_api_ref_pulse.htm>
- Create Pulse metrics in Tableau: <https://help.tableau.com/current/online/en-us/pulse_create_metrics.htm>

## Capability routing

- Inventory/list capability: resolve accessible definitions and coverage.
- Definition/metric detail capability: retrieve current configuration for audit or optimization.
- Datasource inventory/metadata capability: verify fields, types, roles, and datasource identity.
- Insight capability: use only when the user requests current insights; it is not required for a blueprint.
- Mutation capability: use only for an explicitly authorized write, including authorization already given in the conversation.

Inspect schemas for pagination, IDs, supported view/detail modes, required access, product/server availability, and allowed values. Never copy tool names from examples into instructions as if universal.

## Enum handling

Use values declared by the active tool schema or returned configuration. Product enum sets evolve; for example, official Pulse documentation includes insight types beyond older fixed lists. If producing an offline blueprint without a live schema, show the user-facing setting plus `API value: verify in target environment` rather than inventing an exact enum.

## Errors and coverage

- Authentication failure on inventory: stop the live audit and explain the missing access.
- One inaccessible definition/datasource: continue and report it as failed coverage.
- Partial object: audit only observable properties and list unassessed checks.
- Transient/rate-limit response: follow server retry guidance or retry once with bounded backoff.
- A definition referencing an unseen datasource may reflect permissions rather than staleness; report both possibilities.


## Confirmed product boundaries and runtime checks

References above were checked on 2026-12-07. The documented Pulse create/read/update/delete methods are Tableau Cloud capabilities and are marked unavailable for Tableau Server. A supplied Server export can support conceptual planning; it does not establish a live Pulse destination.

A get-or-create metric operation can create content. Never use it for read-only discovery, duplicate checks, previews or audit enrichment. Similarly, generating insight bundles is a separate data-access operation, not a necessary configuration read.

Definition and metric IDs are different target identities; qualify both with server/site and retain returned links only. Map REST versus metadata identifiers explicitly. Inspect scopes, writable versus returned-only fields, omission-versus-null semantics, nested-object replacement and revision requirements in the actual tool schema. Unknown response fields must not be copied blindly into mutation payloads.

Follow real pagination until requested scope completes. Detect repeated cursors/pages, permission-filtered results and changing totals; report partial/non-atomic coverage rather than looping or guessing missing counts. Reuse fresh definition and datasource reads within the same scan. Batch independent details where supported, preserving exact target IDs. Retry transient reads once under server guidance; never retry an ambiguous write before reconciling its postconditions.

Before a shared-definition write, identify visible derived metrics and disclose affected scope. When changes or deletes would have material effects that cannot be established, prepare the exact change and resolve only that uncertainty. Do not claim an unavailable rollback; compensating changes use known prior values and existing or new authorization. Readback confirms configuration, not business-result correctness.

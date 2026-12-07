# Runtime safety and scratch lifecycle

Read before worksheet/shelf/template mutation or recovery from an ambiguous write. Tool availability is not evidence that the operation is safe on a particular host/version.

## Choose a verification path

1. Prefer existing read-only results or supported queries when they reproduce the required grain, filter order, and view partition. SQL/query-only results cannot establish Tableau table-calculation addressing or persistence.
2. Inspect the actual runtime's ability to create, read, update, and clean up the relevant object. Do not infer persistent authoring from an ad hoc calculated query field. Parameter/set creation, value changes, Filters placement, context promotion, and addressing controls are separate capabilities. Missing controls mean manual or untested cases.
3. Before worksheet/shelf mutation, inspect complete formula and parameter metadata on the selected datasource. Detect qualified parameter references and metadata-confirmed bare references. If metadata is incomplete or any calculation references a parameter, do not mutate worksheet shelves/templates unless a documented regression test for this specific host/version establishes safety. Use read-only/manual verification instead. This applies to scratch views as well as existing sheets; read-back alone does not establish safety.

The conservative parameter gate addresses historical July–August 2026 Desktop-agent reports of worksheet application corrupting parameter-referencing calculations while formula text remained unchanged. These reports are version/environment scoped, not a claim that all Tableau or current MCP runtimes have this defect. Record the host/version and evidence used to select or relax the gate. Do not trigger a potentially destructive regression test on the user's workbook just to unlock this task.

## Track and restore

- Track every temporary object by returned ID, datasource, creation result, and purpose. A name prefix is not ownership evidence. Preserve the original state of any user object that an authorized test must temporarily change; prefer a new scratch object when safe.
- Check cleanup support before creating scratch objects. Missing delete/update tools are not permission to edit XML or delete/recreate user fields. Prefer a non-mutating route; if an unavoidable test would leave an object behind, make that consequence explicit and stay within the user's authorization.
- After success or failure, remove only objects created for diagnostics by this run using supported operations. Preserve requested calculated fields and successful batch outputs. Restore temporary changes only if current state still matches this run's last observed write; do not overwrite intervening user edits.
- If cleanup or restoration fails, stop further mutation and report exact object IDs/names, current known state, and the manual step. Never claim a clean workbook without confirming cleanup.

## Ambiguous write, modal, or disconnect

- Timeout/garbled response immediately after mutation: stop document calls. Ask the user to check for a blocking Tableau dialog or use a supported non-mutating UI observation. Do not blindly retry or issue another worksheet command behind the dialog.
- After the dialog is resolved and connection health is established, read the exact target's state. If the intended object already exists and matches, continue verification. If absence is established, retry once within scope. If outcome remains unknown, report it and stop dependent writes.
- For a confirmed read-only transient error, retry at most once, then mark the observation unavailable. A permission denial is not transient.
- Syntax/type/aggregation errors: preserve Tableau's diagnostic and the original intended formula. Inspect the relevant dependency boundary and repair within scope; do not add arbitrary SUM/MIN/ATTR wrappers to force acceptance.
- Failed batch: retain the result journal, block dependents of the failed field, and continue independent authorized work only when runtime state is known safe. Report created, updated, failed, blocked, and remaining diagnostic objects separately.

## Completion

An object is stored only after identity and definition read-back. Behavior passes only for explicitly compared expected/observed cases. A stored but untested calculation is a partial execution result. An unverified draft can fully satisfy a formula-only request when labeled accurately.

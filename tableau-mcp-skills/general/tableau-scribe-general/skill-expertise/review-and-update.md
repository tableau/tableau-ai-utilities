# Review, update, and acceptance checks

## Resolve evidence conflicts

Use the source appropriate to each claim: user context for intended audience/business meaning; current metadata for stored formulas and descriptions; rendered evidence for visible labels and displayed state; authorized query results for the exact queried values. None universally outranks the others. A stored description can be obsolete; an image cannot validate formula semantics.

Compare capture time, target identity, revision, filter context, and provenance before choosing a source. Retrieval time is not source freshness. Preserve unresolved contradictions as a `conflicted` record with both sources, null canonical value, and an explanatory note. Describe competing interpretations near the claim; request owner clarification only if it changes the deliverable. Do not silently choose the newest timestamp or merge incompatible grain/filters.

Do not turn workbook modified time, extract refresh time, query retrieval time, or the latest visible date into one interchangeable freshness value. Record each according to its actual meaning. Schedule metadata does not prove a scheduled refresh succeeded.

## Update an existing document

1. Identify the exact document/version and target scope. Read the existing content before proposing edits.
2. Map existing claims to field/object IDs and evidence. Mark each retained, corrected, added, unresolved, or removed-with-evidence. Preserve useful structure, approved terminology, links, and content outside scope.
3. A missing object in a partial inventory or under changed permissions is unresolved, not deleted. Explain apparent renames by stable IDs when available. Reconcile field families without collapsing distinct IDs that share a caption.
4. Prefer a narrow patch using a version precondition. Stop on conflicting edits; re-read and reconcile only the affected content. Do not overwrite a user's newer document wholesale.
5. Verify the written artifact, compare requested scope with delivered records, and summarize material changes and unresolved claims. Record the source checkpoint used; do not imply continuous freshness.

## Write-back outcomes

Use exact site/object/field identities and a supported description-only operation. An explicit scoped write request provides authorization; do not add another blanket confirmation. Exclude publication, formulas, permissions, and distribution.

Keep a per-target journal of the site, object and field identity, original and proposed text, revision or precondition, operation, response and readback. Use a conditional update if supported. Stop on conflicting edits and reconcile ambiguous outcomes before retrying.

Record each description as planned, applied-and-read-back, failed, unknown-outcome, or unapplied-unsupported. A timeout after mutation is unknown until a safe read reconciles the exact target. If the runtime reports a blocking UI/modal, stop document calls until it is resolved. One confirmed transient retry is acceptable only after establishing that it cannot duplicate or overwrite an unknown write. Report original and applied text as needed for review without disclosing unrelated metadata. Never treat an automatic rollback as harmless after concurrent edits.

## Small acceptance scenarios

These synthetic scenarios guide testing; they do not claim actual live/API/artifact execution.

| Scenario | Expected behavior |
| --- | --- |
| Screenshot shows Sales = 100 and a Region dropdown; no metadata or business definition | Report the visible label/value/state with image scope; business definition and filter behavior remain unknown. No value query or inferred refresh schedule. |
| User requests all 120 fields; first page returns 50 with a next cursor | Follow pages; deduplicate by stable ID; reconcile all 120 before claiming full inventory. A repeated cursor or access failure yields partial coverage with exact counts. |
| Two tables contain a field captioned Status | Keep separate datasource-qualified field IDs and records; captions alone cannot merge them. |
| Existing guide says daily refresh; metadata only supplies workbook modified time | Preserve the distinction; cadence remains unconfirmed rather than rewritten from modification time. |
| Metadata description says net sales; a current visible subtitle says gross sales | Keep both sources, mark the definition conflicted, and ask only if resolving it is necessary; never invent reconciliation. |
| User asks for sample categories from field F on site A, filtered to East | Reuse that authorization; query only the allowed target/field/filter with a bounded cap. No site B, West, or unrelated customer identifiers. |
| Five description updates: first two read back, third times out | Record two verified changes and one unknown outcome; stop dependent writes, reconcile safely, and report remaining targets accurately. |
| Plain request for a detailed dictionary through MCP; helpers available only as `skill://` resources | Read validate_evidence.py together with the first metadata read (step 0), save it and the ledger (step 5), run it (step 6) before delivery, without the user asking; report the exit code and completion status. |
| The validator can't run (no Python runtime) | Quote the failing step's error, use the manual ledger checklist, record **Manually checked; Python validator not run**, and end with the one-line offer to run the validator. |
| No sources can be retrieved | Return a clearly labeled outline/partial result and `no_evidence`; never call a blank ledger complete documentation. |
| Source label begins with =, +, -, or @ in an XLSX dictionary | Store literal text through the artifact workflow; do not turn metadata into an executable spreadsheet formula. |

## Final acceptance

- Target identity, requested scope, source checkpoints, and access limits are stated.
- Coverage IDs and counts reconcile. The validator's complete status means declared inventory/provenance structure, not that all business definitions are known or true.
- Independently inspect each substantive claim against its actual evidence; observed labels are not observed metric semantics.
- Place unknown/conflicted/inferred qualifiers where readers use them. Deliver supported sections even if others remain blocked.
- Validate the requested artifact with the active workflow: content fidelity, file opening, layout/render, literal handling, and links. Do not claim rendering from a successful save alone.
- Report created/updated artifacts separately from Tableau metadata writes, with exact applied/unapplied outcomes and remaining manual work.

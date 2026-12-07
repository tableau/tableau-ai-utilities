# State and comparison

Use only when the user asks to save, compare, resume, or monitor Pulse audits.

## Baseline contents

Store the minimum necessary: methodology version, policy/selected-check contract, server/site IDs, scan timestamp/scope and visibility, stable definition IDs, normalized finding keys, scores, coverage and evidence references needed to reconstruct the assessment. Avoid raw definitions, owner details, datasource connection data, formulas, metric values, or sensitive row-level fields unless the user explicitly needs them.

Resolve the destination from the request; ask only if ambiguous. If no persistent capability exists, offer an exportable JSON baseline rather than claiming continuity.

## Delta

Re-inventory current definitions. Match server/site-qualified definition IDs and normalized finding keys. Report new, persistent, severity-changed, added, no-longer-visible and verified-deleted items. A finding is resolved only when the same selected rule/evidence key was reassessed and passed; absent checks or inaccessible definitions remain unverified. An inapplicable rule is a scope/policy change, not a repair. A removed item may be hidden by permissions; avoid declaring deletion without evidence. Do not calculate score deltas when methodology versions or assessed-property coverage differ materially.

## Recurring monitoring

Scheduling is a separate external mutation. Infer scope/site, cadence, timezone, notification threshold and baseline destination from the request/context; ask only for material missing choices. A request for a recurring scan already authorizes creating that schedule through the available automation tool. Verify scheduling succeeded; do not claim it from a prose plan. Scheduled instructions must be portable and must not embed credentials, machine-specific paths, or assumed tool names. In unattended runs, report missing access rather than prompting or mutating Pulse.


Compare scores only for compatible methodology, rule selections, scope, visibility and evidence semantics. Show like-for-like common-definition cohorts separately from inventory changes; a changed mix can move an average without any existing definition improving. Legacy 1.0 lacks the current evidence ledger and cannot be relabeled 2.0 without reassessment. Preserve the supplied baseline unless replacement was explicitly requested.

If evidence itself contains sensitive configuration, store redacted values or stable evidence references and state that a future run may need to reread them. Do not persist raw read responses merely to simplify comparison.

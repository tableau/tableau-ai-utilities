# Audit scoring contract — methodology 2.0

The helper validates structure and arithmetic, not source truth, completeness of policy selection, metric values or authorization. A separate ledger records every selected check. [example-audit.txt](example-audit.txt) is synthetic JSON with expected score 90/A- and readiness not_ready. Its .txt extension satisfies the uploader; it is not live evidence.

## Root and identity

Required root keys: methodology_version = "2.0", audit_metadata, coverage, definitions array, findings array. Unknown keys are rejected so misspelled evidence fields do not disappear silently. Each file represents one server/site. Multi-site comparisons use separate qualified inputs, never a flat list of site-relative IDs.

audit_metadata requires nonempty strings server_id, site_id, scope, observed_at, policy_id, visibility and rule_selection. observed_at is a timezone-aware ISO timestamp. scope includes filters and intended target IDs/content range in plain language. rule_selection describes the selected review scope and policy; a focused audit is not a full configuration assessment.

coverage requires inventory_complete (boolean) and limitations (string array). Incomplete inventory needs a reason even if every successfully read definition was fully assessed. Track unknown enumeration ranges in limitations; never infer the number of hidden objects.

## Definition/check ledger

Each definition requires id (canonical nonblank string), name (observed string; empty allowed), status, required_checks array and checks array. Optional reason is mandatory for partial/failed status. IDs, rule IDs, evidence keys and enum values must not have surrounding whitespace.

- required_checks: selected pairs of rule_id and evidence_key. Select before observing results; do not remove a missing property to improve the score.
- checks: each has rule_id, evidence_key and status = pass, fail, not_assessed or not_applicable. pass/fail requires evidence; other statuses require a reason.
- Every selected pair must appear exactly once in checks for assessed or partial definitions. Required pairs and checks cannot be duplicated.
- assessed: no not_assessed check; at least one pass/fail with evidence. An all-inapplicable or empty set cannot receive 100.
- partial: some selected checks cannot be completed; retain known findings. No numeric score or grade; known critical evidence still makes it not_ready.
- failed: no usable check evidence. No checks/findings permitted. Use partial when any check evidence exists.

Each evidence object requires source (result/export locator), property, observed_value (including explicit null), observed_at and presence. Optional complete_object is boolean. presence = returned means the source returned that property/value. presence = complete_object_absence requires complete_object = true and observed_value = null. A projected/listing response never supports this absence assertion. Missing or invalid date/time metadata is unknown, not a fabricated timestamp. Evidence cannot be later than the audit observation.

Only these evidence keys are accepted. For compound evidence, use a minimal structured observed_value plus a source reference that resolves all components; do not copy credentials or sensitive raw responses. The caller must verify that the source is sufficient and the acceptance condition is justified.

## Findings and observations

Required finding keys: definition_id, rule_id, evidence_key, severity (critical/high/medium/low), summary. observation is optional boolean, default false. Current-methodology findings must reference a known nonfailed definition.

For scored findings, rationale is required; the matching failed check owns the evidence. Do not duplicate evidence on the finding. Every failed check must have exactly one scored finding and vice versa. Duplicate/conflicting findings are rejected: reconcile observations before selecting a severity, rather than silently retaining the worst report.

For unscored observations, observation = true and an evidence object are required. They never alter scores/readiness. Duplicate observations or an observation on a failed check's identical key are rejected to avoid contradictory classifications. Optional rationale may explain significance.

## Output and scoring

Penalty weights remain 10/5/2/0.5 for critical/high/medium/low, bounded at zero. Only assessed definitions enter the composite; partial/failed definitions receive null score/grade. Output includes included/total counts, status counts, inventory coverage, warnings, definition results, findings/observations, metadata and the assessment ledger. Preserve the ledger for traceability in this task; persistent storage requires user intent and the baseline privacy contract.

Readiness precedes scores. A known critical finding on any assessed or partial definition makes overall not_ready. Otherwise incomplete inventory or any partial/failed definition makes not_assessed. An empty inventory has null composite and not_assessed. Fully assessed visible coverage with no critical findings returns no_critical_findings, never "safe", "ready", certified or numerically verified.

## Invocation and legacy compatibility

Run Python 3.10+ with absolute helper/input paths and --require-current; --pretty formats JSON. The helper does not write the input or contact Tableau. UTF-8/BOM inputs are supported. Duplicate JSON keys, nonfinite values, malformed enums/types, inconsistent ledgers and unsupported methodology versions produce JSON error output on stderr and exit 2. Success exits 0. If execution is unavailable, report findings/readiness limitations without an invented numeric score.

Methodology 1.0 remains accepted without --require-current for compatibility arithmetic. Its original finding deduplication and provisional partial scores remain, accompanied by a legacy warning. It lacks evidence/coverage validation and is unsuitable for current audit delivery. Reassess rather than relabel; do not calculate cross-methodology deltas. Current duplicate evidence handling differs deliberately from legacy highest-severity deduplication.

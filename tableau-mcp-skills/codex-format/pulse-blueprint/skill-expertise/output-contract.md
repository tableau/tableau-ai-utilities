# Output contract

## Metric blueprint

1. decision owner, question/action, and cadence;
2. definition name/description and datasource identity;
3. measure, aggregation, time dimension, grain, running-total behavior, and fixed filters;
4. granularities, comparisons, favorable direction, number format, and optional goal;
5. allowed dimensions with a one-line reason for each;
6. insight settings with applicability rationale and entitlement/schema caveats;
7. row-level settings only when a safe natural entity exists;
8. justified filtered variants;
9. evidence status, blockers, and implementation checklist.

Use exact enum/API values only when confirmed by the current tool schema; otherwise pair a plain-language recommendation with `verify in target environment`.

## Metric program

Rank recommendations by decision value, definitional clarity, data readiness, explainable dimensions, and overlap with existing definitions. Default to the top five for readability, but honor a request for more. Include “not recommended” candidates only when the exclusion prevents a likely mistake.

## Audit

Lead with scope and coverage: assessed, partial, failed, and unassessed properties. Lead with overall readiness and known critical issues before any numeric score. Then show composite and fully assessed per-definition scores, highest-severity findings, observations, and concrete UI/API-ready changes. A score is not a claim that the underlying data is correct.

## Optimization

Use columns for property, current, recommended, evidence, benefit/tradeoff, and change class (`required`, `optional`, `blocked`). Keep IDs internal unless needed for disambiguation or implementation.

## Final checks

- Every field reference is observed or labeled unverified.
- Aggregation, grain, time behavior, and favorable direction are explicit.
- No goal, cardinality, insight availability, entitlement, or metric value is invented.
- Existing overlap and audit coverage are represented honestly.
- No mutation is implied unless it actually ran under the user’s authorization.


## Evidence, execution and safe output

For each blueprint setting, identify target level (definition, metric or goal), user-provided/observed/proposed status, source reference, verification state and unresolved prerequisites. Show a minimal request payload only when the actual write schema is known; otherwise supply a concrete field-to-setting plan labeled unapplied. Keep namespace-qualified target IDs in the implementation appendix.

For each target report: requested change, prior value, observed postcondition, resulting IDs, and applied/verified, applied/unverified, outcome unknown, failed, already satisfied or not attempted. Applied/unverified requires a confirmed successful write response; an ambiguous timeout with no reliable reconciliation stays outcome unknown, with dependent writes and retries stopped. Preserve unrelated settings. Explain any partial completion or remaining blocker; never imply a written value was numerically tested.

Each audit finding must include definition identity, rule/evidence key, observed value or qualified absence, source/time, severity and rationale, plus next step. Show counts of assessed/partial/failed definitions and unknown inventory before scores. Critical findings outrank cosmetic quick wins even when the hygiene grade is high.

Escape metadata in Markdown/HTML. Use only returned http/https links with safe labels; encode spreadsheet metadata as literal text, not formulas. Keep personal identifiers, tokens and connection secrets out of public artifacts. Use the available artifact tooling for a requested format; report a supported fallback honestly if unavailable.

For downstream work, pass the original intent, exact site/datasource/definition/metric IDs, observed configuration, proposed settings, missing evidence and already granted authorization. Discover the destination workflow before invoking it; a handoff is not proof the requested write or query ran.

# Audit methodology

Audit relative to the metric's stated decision contract and the fields actually returned. A finding is scored only when the evidence establishes a concrete configuration risk. Otherwise record an observation or `not assessed`.

## Scored checks

| Rule ID | Condition | Default severity |
| --- | --- | --- |
| `identity.generic_name` | explicit name is empty, placeholder-like, or cannot distinguish the metric | MEDIUM |
| `identity.no_description` | description property is present and empty, leaving measure/scope ambiguous | MEDIUM |
| `data.missing_measure` | full definition explicitly lacks a measure | CRITICAL |
| `data.missing_time_dimension` | full definition explicitly lacks required time configuration | CRITICAL |
| `data.invalid_field_reference` | definition references a field absent from a complete, matched datasource schema | HIGH |
| `aggregation.incompatible` | aggregation contradicts the documented metric definition or data grain | HIGH |
| `aggregation.running_total_misuse` | running total is applied to a rate, average, or point-in-time measure without justification | HIGH |
| `format.currency_unspecified` | explicit currency format lacks required currency context | MEDIUM |
| `configuration.no_granularity` | full configuration exposes an empty supported-granularity set | HIGH |
| `configuration.invalid_enum` | stored value is rejected by the active tool/product schema | HIGH |
| `insights.none_for_required_use` | all applicable insights are explicitly disabled despite a stated alert/explanation requirement | MEDIUM |
| `privacy.unsafe_row_label` | row-level display exposes sensitive/raw identifiers to the intended audience | HIGH |

Adjust severity only with explicit impact evidence. Deduplicate identical rule/evidence pairs.

## Contextual observations

These are not automatically defects:

- count of allowed dimensions or filtered metrics;
- neutral favorable direction;
- one/no comparison;
- absent goals;
- absent row-level configuration;
- disabled individual insight types;
- datasource update timestamp as a freshness proxy;
- lack of a year-over-year comparison;
- metric definition with zero accessible metrics.

Promote an observation to a scored finding only when the metric's decision contract shows a concrete failure—for example, no comparison on a metric explicitly intended to report period-over-period change. Document that rationale.

## Scoring

Start at 100 per fully assessed definition. Subtract 10/5/2/0.5 for CRITICAL/HIGH/MEDIUM/LOW and bound to 0–100. Partial and failed definitions receive no score under methodology 2.0; retain their known findings and readiness warnings. Legacy 1.0 provisional arithmetic is not current delivery output. The composite is the mean of fully assessed definition scores.

Grade bands (lower inclusive, next threshold exclusive): A+ 97; A 93; A- 90; B+ 87; B 83; B- 80; C+ 77; C 73; C- 70; D+ 67; D 63; D- 60; F below 60. Average without intermediate rounding, round displayed composite to two decimals (ties to even), and grade that displayed value.


## Readiness is separate from the hygiene score

Output includes per-definition `readiness` and `overall_readiness`. Any scored critical finding makes readiness `not_ready`, even if the numeric grade is high. Incomplete/failed coverage produces `not_assessed` unless a known critical finding already makes the result not ready. Fully assessed results with no critical findings return `no_critical_findings`, not a guarantee of readiness. Present this status before scores and prioritize critical repairs.

## Deterministic evidence decisions

Before inspection, record the selected rule/evidence-key pairs for each definition. A full audit uses the rules above; a user-requested focused audit may select fewer checks and must label its limited scope. Required checks may become not_applicable only for a documented business/configuration reason; unavailable fields become not_assessed. The helper enforces that every selected pair has a result, but cannot prove rule selection is adequate.

- Name: trim for matching, preserve the observed value. Empty or a case-insensitive full match of ^(metric|new metric|untitled|test)(\s+\d+)?$ is a candidate. Score MEDIUM only when the name fails to distinguish the intended metric; a legitimate domain-specific name is an explained exception.
- Description: returned empty/whitespace text is a finding only when meaning/scope remains ambiguous. Description is optional in the product; empty alone does not establish a defect. Absent response properties are unknown.
- Missing measure/time/granularity: require an explicitly complete definition/configuration, not a listing projection. Model an absent property as complete_object_absence only with a complete-object evidence assertion; otherwise not assessed.
- Invalid reference: compare stable datasource/field identity against a complete matched schema. Missing permissions or a truncated field list cannot establish invalidity.
- Aggregation: compare the saved configuration to the authoritative business definition and grain. Include numerator/denominator, units, deduplication and null/zero assumptions in the rationale. No generic sum-versus-average rule replaces that contract.
- Enums: an unfamiliar returned value may be a newer supported value. Score only when the actual target schema rejects it, not when an old list omits it.
- Currency: score only when the explicit format and intended amount leave currency interpretation unresolved; locale or an authoritative definition may supply context.
- Privacy: require observed row-label configuration, the relevant audience/data classification and a concrete exposure concern. Metadata alone is not a permissions assurance.
- Severity: use default table severity unless observed impact supports a different level. Record the reason; no arithmetic escalation from issue count. One underlying defect should have one primary scored rule/evidence pair, with related symptoms in its rationale.
- Contextual failure: use a stable custom.<rule-name> ID for a documented requirement absent from the catalog (e.g. a required comparison). Retain its acceptance condition and severity rationale; do not reuse an existing ID for different semantics.

Every scored finding must match a failed check with source, property, value/absence, observation time and rationale. A passing result needs evidence too. All-inapplicable or empty check sets cannot earn a clean score. Repeated conflicting findings must be reconciled before current scoring; do not automatically select the most severe report.

## Interpretation

The additive hygiene index intentionally preserves prior penalty weights; one CRITICAL issue can coexist with 90/A-. Always lead with not_ready and the critical issue in that case. No critical findings is not certification, security assurance, fitness for the decision, or numeric correctness. Score comparisons require the same selected rules, visibility and cohorts. A partial inventory forces overall not_assessed unless a known critical issue already establishes not_ready.

# Metric design

## Decision contract

A useful metric has an owner, a question, an action, a cadence, and an interpretation. Define:

| Property | Evidence needed |
| --- | --- |
| Measure | field/calculation and business definition |
| Aggregation | sum, count, distinct count, average, ratio, or supported custom behavior |
| Time dimension | field, timezone/calendar context, and grain |
| Favorable direction | up, down, neutral, or context-dependent |
| Comparison | previous period, prior year/fiscal period, target, or none |
| Dimensions | breakdowns that plausibly explain movement |
| Fixed filters | scope intrinsic to the definition |
| Goal | authoritative target, owner, period, and effective date |

Confirm numerator/denominator behavior for rates, deduplication for counts, null/zero treatment, and additive versus non-additive measures. Running totals fit accumulating measures, not rates, averages, or point-in-time balances without special justification.

## Datasource evidence

Verify measure/time/dimension fields against metadata when available. A numeric type does not prove a useful measure; a string may be an ID, label, or encoded value. Do not infer distinct counts or value sets unless the tool returns them or an authorized query measures them.

Choose breakdown dimensions because they explain actionably different drivers. IDs, free text, sensitive attributes, and extremely granular fields are usually poor breakdowns, but use observed semantics rather than a universal numeric threshold.

## Granularity and comparisons

Match the primary grain to decision cadence and data latency. Offer additional grains only when interpretation remains valid. Previous-period and prior-year comparisons answer different questions; seasonality may justify year-over-year, but it is not mandatory for every metric.

## Insights and row-level settings

Select insight types from the live schema based on measure behavior, history, breakdown dimensions, entitlements, and the decision. Driver/detractor insights need meaningful dimensions; forecast/pace features need suitable history and may require specific entitlements or configurations; row-level outliers need a stable entity ID and safe display name.

Do not enable unsupported or irrelevant insights. Do not expose sensitive row-level identifiers or names without considering audience and permissions.

## Filtered metrics

Recommend filtered variants only for durable, owned cohorts that merit separate following or goals. Avoid duplicating every dimension member. State the filter, owner/audience, cadence, and why a saved variant is better than ad hoc exploration.


## Measure patterns and configuration ownership

Distinguish additive flows (e.g. transactions), point-in-time balances (e.g. inventory snapshots), rates and distinct entities. For snapshots, specify the latest observation and missing-day behavior; summing daily balances is not automatically the intended monthly result. Pulse offers over-time and latest-point-in-time temporality in supported configurations. Sparkline running-total behavior is a separate setting: do not assume changing it changes every displayed aggregate. Verify actual available settings before producing payloads.

For ratios, document ratio of sums versus average of row ratios and denominator-zero handling. For counts, document the entity key and duplicate grain. For currency, specify units, scale and conversion basis; formatting does not convert amounts. For temporal comparisons, state timezone, fiscal calendar, incomplete-period treatment, late arrivals and data latency without inventing freshness measurements.

Separate these targets:
- Definition: shared measure/time configuration, intrinsic filters, supported adjustable dimensions and shared interpretation.
- Metric instance: selected filter values and time context; record the definition ID and metric ID separately.
- Goal: distinguish a datasource-backed goal measure in a definition from a manual goal for a metric. Confirm authoritative target, units, scope, period and target object; never write a goal merely because historical values exist.

Changing intrinsic definition filters can change the meaning of every derived metric. An adjustable region filter is not interchangeable with fixing a region in the shared definition. Creating a definition can produce an initial metric; record all returned objects and verify actual side effects rather than assuming only one object exists.

## Duplicate and recommendation discipline

Compare datasource identity, measure/calculation semantics, aggregation, time dimension, temporality, intrinsic filters, units and calendar when assessing overlap. Equivalent names are insufficient. Preserve filter grouping/negation and do not normalize expressions into claimed equivalence without evidence. An already suitable definition may serve a new filtered metric without a duplicate definition.

For a ranked program, prioritize: essential decision with verified data and distinct purpose; useful extension with manageable blockers; exploratory candidate with unresolved semantics. Break ties by the user's stated decision priority, then fewer unresolved prerequisites, then overlap/reuse opportunity. Explain the rank instead of inventing precise business-value or effort scores.

If only a draft is possible, distinguish user-provided facts, observed configuration, design assumptions and implementation blockers per setting. Missing live schemas should not prevent useful plain-language design.

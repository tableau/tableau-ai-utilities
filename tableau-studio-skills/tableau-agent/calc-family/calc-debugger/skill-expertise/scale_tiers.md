# Scale Tiers (Locked, Debugger-Specific)

Moved here from SKILL.md "Scale-Tier Branching". Debugger inherits the same field-count, row-count, and data-source-type branching as calc-writer, except that row counts here are underlying rows, not returned marks.

## Field-Count Tiers (Phase 1)

| Tier | Field Count | Phase 1 Strategy |
|---|---|---|
| Narrow | <10 fields | Single `list-available-fields` call. Skip batching. |
| Typical | 10-50 fields | Single call. No batching. |
| Wide | 51-100 fields | Single call. No batching; batching starts above 100 fields. |
| Very Wide | 101-200 fields | Batch in groups of ~10 with inline progress notes. Reuse inventory across chained invocations. |
| Massive | 201+ fields | Batch in groups of ~10. Recommend user narrow scope before proceeding. |

## Row-Count Tiers (Phase 5 Verification Confidence)

Row count is the underlying row count from `get-worksheet-underlying-data` on the scratch worksheet (never the number of marks `get-summary-data` returns; an aggregate calc alone on Detail returns one mark). `verified: true` always also requires the Phase 5 pass criterion to be met.

| Tier | Underlying rows | `verified` | `sample_size` | Required note |
|---|---|---|---|---|
| Tiny | <100 | `false` | N | "Very small dataset (N rows); verification is directional only." |
| Small | 100-999 | `false` | `below_threshold` | "Checked on N rows, below the 1,000-row reliability threshold." |
| Standard | 1,000-999,999 | `true` if the pass criterion is met, else `false` | N | None, unless the pass criterion failed. |
| Large | 1M-100M | `true` if the pass criterion is met, else `false` | N, or the returned count if the result was limited | If the row count was limited: "At least N underlying rows (the tool limited the count)." |
| Very Large | 100M+ | `true` only if the pass criterion is met and the compared values were not truncated | N, the returned count, or `verification_skipped` | See truncation rule below. |

**How to detect truncation.** A result is truncated when the tool response says the rows were limited or truncated, or when the call times out or returns an error after returning part of the data. A limited underlying-row count does not affect the compared values, because `get-summary-data` aggregates over all rows; only the count becomes a lower bound. If the count is a lower bound, use the highest tier it proves.

**Truncated compared values (Large or Very Large).** If `get-summary-data` itself is truncated or times out, retry once with the key dimension removed (compare at the grand total). If that succeeds, note "Compared at the grand total only; the per-{dimension} comparison was truncated." If it also fails, set `verified: false`, `sample_size: verification_skipped`, and note "Verification timed out on a very large data source; place `[name] Fixed` next to the original on a filtered sheet to check it manually."

## Data Source Type Branching

| Data Source Type | Handling |
|---|---|
| Extract (.hyper) | Full verification supported. |
| Live connection | Verification runs; note connection latency may reflect in sample size. |
| Cross-DS blend | Refuse per the "blended secondary data source" row in SKILL.md Edge Cases and Error Handling; blends use query-time joins, calc semantics differ. |
| Federated multi-source | Refuse per the "federated data source" row in SKILL.md Edge Cases and Error Handling; route to `calc-translator` for source-dialect concerns. |
| Multi-table (relationships) | Confirm target logical table before diagnosis; E-GRAIN routing may apply. |
| Published or read-only | Per the "published or read-only data source" row in SKILL.md Edge Cases and Error Handling. |

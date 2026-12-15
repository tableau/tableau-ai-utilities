# Scale Tiers, Multi-Calc Mode, and Data Source Types (Locked)

Moved from SKILL.md on 2026-11-03 to keep the always-loaded skill lean. Read this for very wide (100+ field) or very large data sources, multi-calc runs, and blended, federated, live, or multi-table sources.

calc-writer adapts Phase 1 field-inventory strategy and Phase 4 verification behavior based on data source size. Every scale tier has explicit handling.

## Field-Count Tiers

| Tier | Field Count | Phase 1 Strategy |
|---|---|---|
| Narrow | <10 fields | Single `list-available-fields` call. Skip batching. Full inventory in one call. |
| Typical | 10-50 fields | Single `list-available-fields` call. No batching required. |
| Wide | 50-100 fields | Single call still viable; consider batching if response payload approaches token cap. |
| Very Wide | 100-200 fields | Batch in groups of ~10 with inline progress notes. Reuse inventory across chained invocations in-session. |
| Massive | 200+ fields | Batch in groups of ~10. Recommend user narrow scope to a specific logical table before proceeding. If user refuses, batch anyway with a note about likely token pressure. |

## Row-Count Tiers (Verification Confidence)

Row counts here are the rows the Phase 4 scratch worksheet returns, the same measure as the SKILL.md "Sample-Size Reliability Threshold".

| Tier | Row Count | Verification Behavior |
|---|---|---|
| Tiny | <100 rows | Verification runs; mark `sample_size: "below_threshold"` per Sample-Size Reliability rule, label "unverified: sample size below reliable threshold (1,000 rows)", and note "very small result; verification is directional." |
| Small | 100-999 rows | Verification runs; mark `sample_size: "below_threshold"` per Sample-Size Reliability rule, with the same "unverified" label. |
| Standard | 1,000+ rows | Verification runs; mark `verified: true, sample_size: N`. |

Large sources (1M+ source rows): `get-summary-data` returns the aggregated rows of the scratch view, not a sample of the source, so `sample_size` is the number of rows returned and the tiers above still apply. On very large sources (100M+ rows) the read can be slow or come back truncated; if fewer rows return than the grouping should produce, note the truncation in handoff `notes` and in the reply.

## Multi-Calc Sequential Mode

Multi-calc mode (HC#1 opt-in) runs the full pipeline per calc, one at a time, in the order the user named them. Explicit runtime characteristics:

- **N calcs = N inventory reuses.** Phase 1 inventory from calc #1 is reused for calcs #2 through #N in the same invocation.
- **N calcs = N V-gate passes.** Every calc runs all 8 checks independently. No shared V-gate.
- **N calcs = N handoff YAMLs, only when HC#7 applies.** One `calc_write_handoff/1` per calc, emitted in order, when a downstream calc skill requested it.
- **Failure isolation.** If calc #3 fails V-gate, calcs #4 through #N still proceed. Failed calcs report the specific V-gate rule failure; downstream peers see the failure count in a session summary at the end.
- **Session summary.** After the last calc, calc-writer emits a summary: "N of M calcs shipped successfully. Failed: [calc-X (R-gate-fail), calc-Y (field-missing)]."

## Data Source Type Branching

| Data Source Type | Handling |
|---|---|
| Extract (.hyper) | Full verification supported. Preferred for verified-tier confidence. |
| Live connection | Verification runs but sample may reflect connection latency; note in handoff. |
| Cross-DS blend | Author the calc on the primary data source. Fields from the secondary source must be aggregated in the formula (for example `SUM([Secondary].[Target])`, `ATTR` for a secondary dimension), and the result depends on the blend's linking fields in each view, so say so in the reply and handoff `notes` and flag PA-CROSS-DS-BLEND. If `author-calc` rejects the cross-source reference, refuse with manual Create Calculated Field steps on the primary source. |
| Federated multi-source (cross-database join) | Treat it as one data source: author and verify as usual. If `author-calc` rejects a function on this source, refuse per HC#2 with the reason. Do not route to `calc-translator`, which ports formulas from SQL, Excel or DAX and does not handle federation. |
| Multi-table (relationships) | Confirm which logical table before authoring; document grain in handoff notes.

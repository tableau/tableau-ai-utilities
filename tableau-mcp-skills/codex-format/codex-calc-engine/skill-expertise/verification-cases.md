# Calculation verification cases

These are small synthetic, hand-calculated fixtures, not results observed in Tableau. Use relevant cases as expected-value oracles; adapt to the user's definition and collect actual results separately. Never upload these fixtures or alter a workbook merely to grade this skill. Live testing requires a permitted, safe target.

## Evidence contract

For each material case record:

| Field | Required content |
| --- | --- |
| Target | Workbook/session, datasource, calculated-field ID/name, and revision/checkpoint |
| Definition | Original intended text and stored text; lexical comparison and Tableau diagnostic |
| Semantics | Source grain, view grain, joins/relationships, filters/context, aggregation, null policy |
| View-dependent setup | Addressing, partitioning, sort/ties, totals, densification where applicable |
| Expected | Independent arithmetic or trusted baseline; absolute/relative tolerance chosen before observing results |
| Observed | Actual returned values, rows/marks covered, filters, source evidence |
| Outcome | pass/fail/untested; explanation and remaining action |

Use exact equality for counts, strings, booleans, and dates. For floating ratios, select tolerance from business precision (for these fixtures, absolute error <= 1e-9 is sufficient). Do not silently change tolerances to pass. Compare edge cases, not only typical values. A query must reproduce the same data and semantics; totals are a separate case, not necessarily the sum of displayed ratios.

## Fixture: transactions

| Row ID | Customer | Region | Sales | Customer Target |
| --- | --- | --- | ---: | ---: |
| 1 | A | East | 10 | 100 |
| 2 | A | West | 20 | 100 |
| 3 | B | East | 30 | 200 |
| 4 | B | West | 40 | 200 |

### Mixed aggregation and repeated targets

At one mark per Customer, `SUM([Sales]) / MIN([Customer Target])` yields A = 0.30 and B = 0.35. Before choosing MIN, verify target is invariant per Customer; a conflicting target must be surfaced as ambiguity. Summing the repeated target yields incorrect A = 0.15 and B = 0.175 for this definition. A grand-total ratio, if requested, uses total sales 100 and one target per customer totaling 300, giving 1/3. The customer-level formula alone does not establish that grand-total result: design and test a separate correct denominator/grain or query.

### FIXED and filter response

`{ FIXED [Customer] : SUM([Sales]) }` gives A = 30 and B = 70. An ordinary dimension filter keeping Region = East leaves the FIXED values 30 and 70 for the remaining customers. Making that filter a context filter changes the values to 10 and 30. Record which filter mechanism was actually used; if context promotion is unavailable, that branch is untested.

### Table-calculation partition and filter behavior

At Customer grain, `SUM([Sales]) / TOTAL(SUM([Sales]))`, addressing Customer in one partition with A then B, gives 0.30 and 0.70. A dimension filter retaining only B changes B to 1.0. A table-calculation filter `LOOKUP(ATTR([Customer]), 0) = 'B'`, with the same addressing, hides A after evaluation and leaves B at 0.70. Testing only the formula string or an unrelated SQL result cannot establish these outcomes.

## Fixture: null and zero denominator

For aggregate inputs (Numerator, Denominator) = (10, 2), (10, 0), (10, NULL), and (NULL, 2), suppose the definition requires NULL for an absent numerator or an absent/zero denominator. A candidate is:

```text
IF ISNULL(SUM([Numerator])) OR ISNULL(SUM([Denominator])) OR SUM([Denominator]) = 0
THEN NULL
ELSE SUM([Numerator]) / SUM([Denominator])
END
```

Treat each pair as its own partition/case. Expected results are 5, NULL, NULL, NULL. Do not replace NULL with zero unless the business definition requests it. Also test mixed null/non-null underlying rows when relevant because aggregate functions can ignore null values.

## Fixture: rank ties and edges

At one mark per Category, values A = 100, B = 100, C = 50, D = 20, descending by value in one partition:

- `RANK(SUM([Value]), 'desc')`: 1, 1, 3, 4.
- `RANK_DENSE(SUM([Value]), 'desc')`: 1, 1, 2, 3.
- `RANK_UNIQUE` requires an explicit, tested tie-order policy; do not promise which tied category comes first from the value alone.
- `LOOKUP(SUM([Value]), -1)` in A/B/C/D order: NULL, 100, 100, 50. Verify partition restart separately.

## Other mode-specific cases

- SQL translation: name the dialect, grouping, window frame, partition/order, ties, NULL ordering, and output grain. Compare one ordinary group, one tie, one empty/null group, and a partition edge. If the frame has no equivalent supported Tableau semantics, deliver the partial translation with the mismatch rather than silently approximating.
- Date calculations: specify calendar versus elapsed intervals, fiscal week/start, timezone, and date versus timestamp. Include month/year boundaries and leap day when relevant. Do not add UTC assumptions to local business dates.
- Optimization: compare old and new outputs on identical scope and edge cases before timing. Report measured environment, repeated timings, and variability; otherwise label it a structural suggestion with performance unmeasured.
- Batch: create a dependency and dependent, verify in order, simulate a blocked dependency in a read-only planning exercise, and ensure dependent writes stop while completed outputs remain recorded. A fixture exercise is not proof of live authoring recovery.

## Evidence limits

No live Tableau execution is bundled. The Python test suite verifies the local checker, not these Tableau semantics. Passing sample cases supports only the tested scope; it does not prove correctness for all production data, connector behaviors, or runtimes.

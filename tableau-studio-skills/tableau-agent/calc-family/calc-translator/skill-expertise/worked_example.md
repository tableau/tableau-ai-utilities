# Calc Translator — Worked Example (DAX CALCULATE + FILTER)

Demonstrates the highest-value routing decision this skill makes. Quoted lines (>) are what the tester sees; plain lines describe what the agent does. User-facing text never names tools.

**Input from tester:**

> Translate this DAX to Tableau: CALCULATE(SUM(Sales[Amount]), FILTER(Sales, Sales[Region] = "West"))

**Without the skill (baseline agent behavior):**

The agent would likely write `IF [Region] = "West" THEN SUM([Amount]) END`, which mixes aggregate and row-level arguments and is rejected by Tableau, or a table-scoped `{ FIXED : SUM(IF [Region] = "West" THEN [Amount] END) }`, which shows the West total on every row and ignores the view's filters. The DAX measure does neither: it narrows the rows to West and still respects the visual and its slicers.

**With the skill (Phase 0 → Phase 6):**

**Phase 0.** Dialect inferred as DAX from the syntax (CALCULATE, FILTER, Table[Column] references), so no dialect question. Target data source Sales_Extract (only one connected, auto-selected). No parameter-referencing calcs. Standard write mode.

**Phase 1.** Parse, route, and confirm route and name in one prompt.

> This is DAX. CALCULATE with FILTER(Sales, Region = "West") narrows the rows being summed but doesn't change the grouping, so it becomes a conditional aggregate, not an LOD. It will follow your view and filters the same way the DAX measure does.
>
> Fields: Amount, Region. Proposed calc name: `T: West Sales` (13 of 20 characters). I'll add this calc and a scratch sheet `T-Verify-2026-09-01-1247` to the workbook to check it. Go ahead, or change the route or name?

Tester: go ahead.

**Phase 2.** Batched resolve-field calls for Amount and Region. Both resolve. No parameters referenced.

**Phase 3.** Translate, gate, write.

> Translation:
>
> ```
> SUM(IF [Region] = "West" THEN [Amount] END)
> // Translated from DAX CALCULATE(SUM([Amount]), FILTER(Sales, [Region] = "West")).
> ```
>
> Pre-write checks:
> - No parameter double-qualification: PASS
> - Name length: PASS (13/20)
> - Comment position: PASS (at end)
> - No collision: PASS (no existing `T: West Sales`)
> - Formula validates on Sales_Extract: PASS
>
> Writing the calc now.

The agent calls author-calc; the calc appears in the field list on re-read.

**Phase 4.** Verify against a comparison value.

> On the scratch sheet `T-Verify-2026-09-01-1247`, Region is on Rows, with the new calc and SUM(Amount) side by side for comparison.
>
> - West: 145,230 (SUM(Amount) for West: 145,230, match)
> - Central, East, South: empty, as in the DAX measure (no West rows in those regions)
>
> Status: VERIFIED against the West row's own total. No drift caveat: this is a plain aggregate, so it follows the view and filters like the DAX measure.

**Phase 5.** Handoff offer.

> Translation is verified. This is an aggregate calc. Want me to hand off to Calc Optimizer for a performance pass and a deeper verification? (yes/no)

Tester: no thanks, ship as-is.

**Phase 6.** Deliver, then offer cleanup.

> Complete.
>
> - Source: `CALCULATE(SUM(Sales[Amount]), FILTER(Sales, Sales[Region] = "West"))`
> - Target: `T: West Sales` = `SUM(IF [Region] = "West" THEN [Amount] END)`
> - Calc type: Aggregate (conditional aggregate; the FILTER narrows rows, grouping unchanged)
> - Verification: VERIFIED (matches SUM(Amount) for West: 145,230)
> - Drift caveats: none
> - Manual follow-ups: drop the `T:` prefix once you approve final placement
> - Handoff outcome: declined; shipped as-is
>
> The scratch sheet `T-Verify-2026-09-01-1247` is still in the workbook. Delete it now? (yes/no) The calc stays either way.
>
> Translate another expression?

**What the skill prevented:**

- A mixed-aggregation row-level calc that Tableau rejects
- A table-scoped FIXED LOD that would show the West total on every row and ignore filters
- Shipping without a data check against a comparison value
- Double-qualification if the source expression had referenced `[Parameters].[Region]` instead of a literal
- Name overflow if the source calc name had been `West Region Sales Aggregate`

**Variant: boolean filter.** `CALCULATE(SUM(Sales[Amount]), Sales[Region] = "West")` uses a boolean filter, which replaces any filter on Region, so in a visual by Region every row shows the West total. That is routing rule R4: `{ EXCLUDE [Region] : SUM(IF [Region] = "West" THEN [Amount] END) }` with the Drift #2 caveat (a Region filter that removes West still empties the result in Tableau, while DAX overrides that filter).

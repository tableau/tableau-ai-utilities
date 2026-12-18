# Filter Shelf, Context Filter & Set Verification

Re-tested 2026-12-03 on Desktop 2026.3.1 (Windows, Superstore). Filters and context filters now have a working tool route, confirmed by reading the workbook back. Sets are still invisible to every field-inspection tool (see below).

***

## Filters shelf and context filters: the worksheet XML route

`add-field` still has no Filters shelf target. Its `target` only accepts `rows`, `cols`, or `encoding` (color/size/lod/detail/text/tooltip/path/angle). Place a filter by editing the worksheet XML instead:

1. **Confirm the specifics.** If the user hasn't given them, confirm the sheet, the field, the member values, keep or exclude, and whether the filter goes in context. If the sheet is one the user built (not one this skill just created), get a yes before editing it, because a filter changes what every viewer sees.
2. **Get exact member values.** Use values exactly as they appear in the data (for example from `get-summary-data` on a sheet with the field placed). Never guess member syntax: an invalid member value puts up a blocking "filter will be removed" dialog that hangs every later tool call (see Error Handling in SKILL.md).
3. **Read.** `get-xml` (`kind: worksheet`) on the target sheet.
4. **Edit only the filter.** Add one categorical `<filter>` for the field with its member selection, plus the matching `<slices>` entry. For a context filter, set `context='true'` on that filter. To promote an existing filter, change only its `context` attribute. Leave every other element unchanged.
5. **Apply once.** `apply-worksheet` with the edited XML. If the call hangs, check Desktop for a blocking dialog before anything else.
6. **Read back.** `get-xml` (`kind: worksheet`) again. The filter, its `<slices>` entry and, for context, `context='true'` must all be present.
7. **Check the data.** `get-summary-data` on the sheet. The rows must reflect the filter (a West-only filter returns only West rows). For a context filter meant to make a FIXED LOD respect it, confirm the LOD values changed as expected.
8. **Report.** Say what was applied and what the read-back showed. If step 6 or 7 doesn't match, say so plainly and give the manual steps below. Don't re-send the apply blindly.

**What was confirmed:** one categorical member-list filter applied to a worksheet, and promotion of that filter to context. Range, relative-date, top-N and wildcard filters, and quick-filter card settings (Only Relevant Values, Show Apply Button) were not re-tested. For those, use only patterns already documented in this skill (for example the per-partition rank range filter in `calc_templates.md` → TOP N Per Group); otherwise give the manual steps. Don't experiment: a malformed filter can put up a dialog that blocks Desktop.

### Manual steps (fallback)

1. "Drag [field] onto the Filters shelf for [worksheet]."
2. "Right-click the filter card (on the shelf or in the worksheet view) → **Add to Context**."

When the user says they've made the change, offer to confirm it with `get-xml` (`kind: worksheet`) rather than taking it on trust.

## Reading filter and context state

`get-xml` (`kind: worksheet`) shows each filter and its `context` attribute, so filter and context state can be read back. `get-summary-data` can't substitute: it only returns fields placed on the view (Rows/Columns/Marks), not what's on the Filters shelf.

The earlier 500/`operation-failed` error on populated, dashboard-bound sheets ("Product Detail Sheet") did not recur in the 2026-12-03 re-test. If it does, retry once, then give the manual steps and say the filter state couldn't be checked.

## FIXED LOD not responding to a dimension filter

The likely cause is that the filter isn't in context. Offer to promote it with the route above, then confirm with `get-summary-data` that the LOD now respects it. If the user declines or the read-back fails, give the manual Add to Context step. Don't work around it with calc-level tricks.

***


## Sets are not resolvable or inspectable via any available tool

**Confirmed 2026-08-04.** `author-set` (mode `empty`) reports success and returns a `setName`, but the resulting set:
- Does **not** appear in `list-available-fields`' output (checked full verbosity — dimensions and measures both, across all datasources in the workbook).
- Is **not** resolvable via `resolve-field` — it returns `not_found` with a message asserting the field "genuinely does not exist," even immediately after a fresh live refresh.
- **Cannot be placed on a shelf** via `bind-template` or `apply-worksheet` — the field gets silently dropped with "All requested fields were dropped."

**This holds true regardless of set membership state.** Confirmed by testing at two different points: immediately after creation (empty, `mode: "empty"`, no members assigned) and again after the user manually populated it in Desktop via Create Set → Condition → Custom Value List, adding "California" as an explicit IN member. The set was equally unresolvable both times — this is not a timing/staleness issue or a membership-state issue, it's a category-level exclusion: **sets as a field type are not surfaced by `list-available-fields`, `resolve-field`, or shelf-placement tools in this environment**, independent of how they were created (via `author-set` or natively in Desktop) or how they're configured (empty, fixed member list, condition-based, wildcard).

**What this means:**
- **Cannot verify a set was created correctly, has the expected membership, or is usable on a shelf** — not through any read tool available here.
- **Cannot place a set on Color/Filter/Detail via `add-field`** either, for the same resolution reason — the set has no `column_ref` that any tool can produce.
- **Never claim a set exists, has specific membership, or is usable** based on `author-set`'s success response alone — that response only confirms the internal call didn't error, not that the object is inspectable or correct.

### Default behavior: give instructions, don't call `author-set`, for any set that needs to actually work

Since `author-set`'s output is unusable and unverifiable regardless of outcome, calling it adds no real value when the user needs a working set — it just produces an object that looks created but can't be placed on a shelf or confirmed by either of us. **Default to giving the user manual build instructions instead of calling `author-set`:**

1. "Right-click **[dimension]** in the Data pane → **Create → Set...**"
2. For a simple explicit list: "In the **General** tab, check the member(s) you want IN the set (e.g. California), then name it and click OK."
3. For a pattern match instead of listing members: "Switch to the **Condition** tab → By formula → enter a wildcard/condition (e.g. `[State/Province] = "California"`), then click OK."
4. "Drag the new set from the Data pane onto Color, Filter, or Detail to use it — it'll show as two values, **In** and **Out**."

State plainly, before giving these steps, that you can't build or verify the set yourself in this environment — this isn't a "try the manual route as backup," it's the actual recommended path since the tool path produces nothing usable.

**Only call `author-set` when the user explicitly wants a placeholder/staged object despite knowing it won't be usable via tools** (e.g. they're fine configuring it further themselves in Desktop and just want the object to exist as a starting point) — and say so explicitly when you do: "I've created a set object, but I can't verify it or use it on a shelf from here — you'll need to configure and confirm it in Desktop."

**Prefer a calculated field over a Set whenever the split is a simple IN/OUT that doesn't need native Set semantics** (`IF [field] = "X" THEN "X" ELSE "Other" END`) — it behaves identically for filtering/coloring and is fully verifiable via `list-available-fields`, `resolve-field`, and every shelf-placement tool, unlike a Set. Reserve an actual Set recommendation for when the user specifically needs set actions, "Show/Hide members in Set," or set-combination operations that a calc can't replicate.

### `author-set` mode `top-n` with `orderBy` is not just unverifiable — it can produce a genuinely broken set

**User-confirmed, 2026-08-07** (`skills/Bug report/bug-report-agent-set-creation.md`): calling `author-set` with `mode: "top-n"` and an `orderBy` measure (e.g. Top 10 customers by Sales) created a set that showed a red `!` invalid-field indicator **in the Desktop Data pane itself** — this is a step worse than the general tool-invisibility above, because it fails natively in Tableau's own UI, not just in agent-side tooling. The set could not be dragged to any shelf (failed or produced no marks). Opening **Edit Set → Top tab** showed the correct-looking field (`Sales` / `Sum`) in the dropdown, but the underlying reference didn't resolve. Deleting the set and re-calling `author-set` with identical arguments reproduced the same broken state — this is consistent, not a one-off flake.

**Do not use `author-set` mode `top-n` at all when the set needs to actually work.** Instead:
- **Preferred:** author a `RANK(SUM([measure]), 'desc')` table calc, place it on the Filters shelf, filter to `<= N`, and set "Compute Using" to the target dimension. This reliably replaces a Top-N set and is fully agent-buildable.
- **If the user specifically needs Set semantics** (set actions, Show/Hide members): give manual instructions — Data pane → right-click dimension → **Create → Set... → Top tab → By field** — and warn explicitly that this exact configuration is known to produce a broken set even when built manually by some accounts, so verify in Desktop that the Data pane shows no red `!` before relying on it.
- Condition-based and General-tab (fixed member list) sets are not implicated by this bug report — the tool-invisibility limitation above still applies to them, but they have not been reported as natively broken in Desktop.

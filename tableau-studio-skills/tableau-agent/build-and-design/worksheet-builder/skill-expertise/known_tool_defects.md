# Known Tool Defects: Full Evidence and Reasoning

The SKILL.md Error Handling table keeps one short detection and recovery rule per failure. This file keeps the full text those rows were shortened from: the evidence, dates and reasoning behind each rule. Sections are in the same order as the table. Read a section only when the short row does not settle the case. If this file and SKILL.md disagree, SKILL.md wins.

***

## 1. COUNTD / CNT kind-mismatch on fast-path templates

**Failure:** `bind-template` fast-path template (`kpi-text`, `magnitude-simple-bar`, and others) rejects a `cntd`/`cnt` derivation on a dimension field as a kind-mismatch

**Detection:** Confirmed platform gap — the templates slot validation doesnt accept a COUNT/COUNTD derivation on a dimension, even though `COUNTD(field)` is valid Tableau

**Recovery:** Dont retry the template with a different slot arrangement. Author a trivial helper calc via `author-calc` whose formula is just the literal `1` (caption e.g. `Row Count Helper`), then bind the template using `SUM()` of that helper as the measure instead of `CNT`/`CNTD` directly — `SUM` derivations work reliably where `CNT`/`CNTD` dont. This gives an identical result (row count per dimension member) without hitting the kind-mismatch gate. See `data-quality-review`s row-count-helper pattern for the confirmed working version of this workaround.

***

## 2. Auto-applied Top-N fails with a partition dimension

**Failure:** `bind-template`s auto-applied Top-N fails with Top-N over calcs is out of scope for this refinement (or similar) when the ask also has a `facet_row`/partition dimension (e.g. top 5 products per region)

**Detection:** The server-side Top-N splice only handles a single flat ranking — it cant express a rank that restarts per partition

**Recovery:** Dont retry the templates `top_n` param. Build the base chart without `top_n` first, then add a per-partition rank manually: `author-calc` a `RANK(SUM([Measure]))` field, set its Compute Using (`ordering-type=Field`, `ordering-field=`) to the RANKED dimension (not the partition dimension — whatevers on the shelf but unaddressed becomes the automatic partition), then add a quantitative range filter (`included-values=in-range`, `min`/`max`) on that rank CI. See `calc_templates.md` → TOP N Per Group / Facet.

***

## 3. "Silently dropped" warning is a false negative

**Failure:** `add-field`/`apply-worksheet` reports silently dropped a column, but the field looks like it should be valid

**Detection:** Some apply-time validation messages are false negatives — the field can still have landed

**Recovery:** Before rebuilding or troubleshooting further, verify the real state with `get-xml` (`kind: worksheet`; readback) or `get-summary-data` (actual rows). Only treat it as broken if the readback confirms the field is actually missing. **Observed as a false negative repeatedly (funnel sort, VizExtension encodings, region/time chart edits) — treat this specific warning as noise-by-default and always verify, rather than re-litigating whether to trust it each time.**

***

## 4. Optional color/series slot also lands on rows/cols

**Failure:** `bind-template`s `color_series` (or similar optional dimension slot) lands the field on BOTH color AND the rows/cols shelf (via a `*` nesting with the axis field), producing unwanted side-by-side/stacked small-multiple panels instead of one shared axis with overlaid colored lines

**Detection:** The templates slot placement doesnt distinguish split into separate panels from color-encode on one shared panel — both can produce the same slot binding

**Recovery:** After binding a chart with an optional color/series dimension, read back the worksheet XML and check whether that dimension appears on `rows`/`cols` (as `dimA * dimB`) in addition to the color encoding. If the ask wanted ONE overlaid chart (not faceted small multiples), strip the dimension off rows/cols by hand, leaving only the `<color>` encoding.

***

## 5. Two measures on one shelf joined with `+`

**Failure:** `add-field` places two measures on the same shelf (e.g. Rows) joined with `+` instead of proper multi-measure nesting, and the shelf reads as one invalid combined expression

**Detection:** Confirmed tool defect — `add-field` doesnt reliably generate the correct multi-measure shelf syntax when called twice against the same shelf

**Recovery:** Dont retry `add-field` a second time on the same shelf hoping for correct nesting. Redesign instead: put one measure on Rows and encode the second via Color/a dimension split (e.g. a single Sales measure colored by a This Year/Last Year label dimension) so only one measure ever lands on a given shelf. Never hand-patch the shelfs multi-measure XML syntax by guessing the operator — verify via `get-xml` (`kind: worksheet`) after any two-measure-same-shelf attempt before applying.

***

## 6. Dimension and measure on one shelf joined with `*`

**Failure:** `add-field` places a dimension and a measure together on the same shelf joined with `*` (cross-join) instead of properly nesting them, and Tableau flags the field red/invalid

**Detection:** Confirmed tool defect — `add-field` mis-generates the join operator for a dimension+measure pair

**Recovery:** After any `add-field` call placing a dimension and measure on the same shelf, read back `get-xml` (`kind: worksheet`) and confirm the join is a proper nest (`/`), not `*`, before applying or reporting success. If you see a red field in the Data pane after scratch-sheet testing, check your own scratch sheets for this pattern before assuming the calc itself is broken — clear/delete every scratch sheet used during the session once verification is done (see the scratch-sheet cleanup rule in `calc-writer`), since a leftover contaminated scratch sheet is indistinguishable from a real broken calc to the user.

***

## 7. Invalid filter member value raises a blocking dialog

**Failure:** Adding a filter with an invalid member-value syntax triggers a blocking Warning: filter will be removed dialog in Desktop that hard-hangs any further tool call, not just the one that added the filter

**Detection:** Distinct trigger from the general apply-worksheet-hangs-on-dialog case — here the filter add itself is what puts up the dialog, before any apply call

**Recovery:** Dont guess at member-value syntax for a filter add — a wrong guess can leave Desktop blocked, not just fail the call. If a dialog does appear, stop immediately, tell the user exactly what to dismiss (a Warning dialog says the filter will be removed — please click through it), and dont retry until they confirm its closed. Once closed, re-check shelf state via `get-xml` (`kind: worksheet`) before retrying — the rejected filter typically never lands, so rows/cols/color should be untouched.

***

## 8. `apply-worksheet` hangs on a blocking dialog

**Failure:** `apply-worksheet` hangs the full ~60s timeout with a message about a blocking dialog

**Detection:** Distinct from ordinary transient apply failure — this is Desktop itself stuck on a dialog, not a flaky call

**Recovery:** Do not retry immediately, and do not treat this the same as the fast-failing transient case (retry-once-then-stop). Ask the user to check Desktop for and dismiss any open dialog first — a retry against a still-blocked dialog will just hang again for the same duration. Optionally confirm with `list-instances` that the session is still reachable before resuming. Confirmed 2026-08-06 immediately following a users manual in-Desktop edit to another sheet in the same session.

***

## 9. Auto-classify binds a coarser grain or a dirty field

**Failure:** `bind-template`s plain-ask auto-classify (no explicit proposal) binds a scatter/correlation or colored by X ask to a coarser grain than intended — e.g. collapses row-level marks to one dot per color-dimension member, or picks a raw/dirty field over the cleaned one

**Detection:** The no-LLM classifier optimizes for *a* valid binding, not necessarily the grain the user meant; color-by-dimension is a color encoding, not an aggregation key, but auto-bind can still aggregate to it

**Recovery:** After any `bind-template` auto_apply for scatter/correlation charts or any ask with colored by X, verify actual mark count via `get-xml` (`kind: worksheet`) or `get-summary-data` before reporting success. If marks collapsed to just the color dimensions cardinality, rebuild manually with a row-level identifier (e.g. Order ID) added to Detail so marks dont collapse. Confirmed 2026-08-06 on Orders Dirty (pie-by-Category bound the raw string field; scatter-by-Category collapsed ~1000 orders into 5 dots).

***

## 10. `refine-worksheet` errors on calc-backed measures

**Failure:** `refine-worksheet` (`top_n`, `sort_direction`, `sort_by_field`) errors out whenever the measure on the shelf is a calculated field — including a plain `SUM()` cleanup wrapper, not just LOD/FIXED calcs

**Detection:** The refinement tools splice logic only handles native-field computed-sort/top-N XML shapes; any calc-backed measure trips the guard regardless of what the calc does

**Recovery:** Dont retry the refinement tool a second time on a calc-backed measure. Go straight to manual Desktop steps: right-click the axis pill → Sort, or drag the dimension to Filters → Top tab → By Field. This is common on dirty datasources where every usable measure is a cleanup calc. Confirmed 2026-08-06 (Top 10 customers by a cleaned revenue calc; histogram bin sort).

***

## 11. Sets (IN/OUT)

**Failure:** User asks for a Set (IN/OUT)

**Detection:** Sets are not resolvable via `resolve-field`/`list-available-fields` and get silently dropped by `build-and-apply-worksheet`, regardless of how they were created or configured (see `skill-expertise/filter_context_gaps.md`)

**Recovery:** Default: give manual Desktop instructions for creating the set (Data pane → Create → Set, General tab for a member list or Condition tab for a formula/wildcard) rather than calling `author-set` — the tools output is equally unusable either way, so calling it adds no value when the set needs to actually work. Prefer a calculated field (`IF [field] = "X" THEN "X" ELSE "Other" END`) instead when native Set semantics (set actions, Show/Hide members) arent specifically needed — its fully verifiable. Only call `author-set` if the user explicitly wants a placeholder object despite the limitation, and say so plainly when you do.

***

## 12. Top-N sets

**Failure:** User asks for a **Top-N set** specifically

**Detection:** **Confirmed broken, not just unverifiable.** `author-set` mode `top-n` with `orderBy` creates a set that shows a red `!` invalid-field indicator natively in the Desktop Data pane — it fails in Tableaus own UI, not just in agent tooling. User-confirmed 2026-08-07 (`skills/Bug report/bug-report-agent-set-creation.md`); deleting and recreating with identical args reproduces the same broken state every time.

**Recovery:** **Never call `author-set` mode `top-n` at all**, even as a placeholder — it doesnt just fail to verify, it produces a genuinely broken object. Build a `RANK(SUM([measure]), desc)` table calc instead, place it on Filters, filter `<= N`, Compute Using the target dimension — fully agent-buildable and verifiable. Only fall back to manual Top-N set instructions if the user specifically needs Set semantics (set actions, Show/Hide), and warn them this exact configuration is known to break even built manually by some accounts — tell them to check the Data pane for a red `!` before relying on it.

***

## 13. Same preflight error list on every apply

**Failure:** Every `bind-template`/`build-and-apply-worksheet` apply fails with the SAME long list of preflight errors (undeclared calcs, malformed qualified names, invalid column-instance pivots, date fields bound as raw strings) regardless of chart type, fields, or build path tried

**Detection:** Two possible causes, and they require different responses — do NOT assume its workbook corruption without testing first

**Recovery:** **Test before concluding anything:** bind one trivial, unrelated build (e.g. a KPI on a single native field) against a DIFFERENT datasource than the one that just failed. If the error text comes back byte-for-byte identical — including references to fields/datasources that have nothing to do with the new build — thats not real per-build validation; its a strong signal the validator itself is returning a static/cached error list (a tool bug), not that the workbook has broken calcs. Confirmed this pattern once (2026-08-05, Superstore workbook) after initially misreporting it as confirmed corruption — the user correctly pushed back (there are no broken calcs) and the cross-datasource test proved the error was static. If the error output DOES vary meaningfully by datasource/build, then its genuinely workbook-wide corruption from existing broken sheets. Either way: dont keep retrying different chart types/templates hoping one clears it — theyll all hit the same gate. Report plainly to the user which case it looks like (suspected tool bug vs. confirmed corruption) and ask how to proceed — investigate/fix broken calcs (if confirmed real), or note the tool is unreliable right now and suggest the user make the change manually in Desktop UI instead (which doesnt route through this validator). Do not attempt to bypass via raw XML patching as a workaround for the validation gate itself.

***

## 14. Hard cap after 2 identical failures

**Failure:** **Hard cap: after 2 total identical failed attempts on the SAME requested change (whether via direct tool call, delegated skill invocation, or user re-asking the same thing), stop retrying entirely** — even if the user asks try again or invokes a different skill/route to request the identical change

**Detection:** The apply failure is deterministic, not transient, once confirmed to repeat verbatim across attempts (see the static-error-list test above) — a 3rd, 4th, 5th identical call wastes turns and cannot succeed where the same call already failed twice

**Recovery:** Do not re-attempt a 3rd time just because the user asks again or phrases it differently (try, please do, worksheet-builder, do X) — re-explain plainly, in one short message, that this exact build has already failed N times with identical output and a repeat attempt will fail the same way, then go straight to giving manual Desktop UI instructions (see the Manual Instructions Format note below) — dont wait to be asked for them a second time.

***

## 15. Manual instructions after a blocked build

**Failure:** User asks for manual instructions after a blocked build (mark-type change, field swap, or similar simple edit)

**Detection:** Any point where the tool path is confirmed non-functional for the current request

**Recovery:** Give a numbered, step-by-step instruction block that names the exact worksheet, the exact Desktop UI control (card name, dropdown, shelf), and the exact target state — not a vague change it in Desktop gesture. Format: **1)** which sheet to open, **2)** which card/shelf/dropdown to find and where it is on screen, **3)** the exact option/value to select, **4)** what the sheet should look like once done. Keep it to 3-5 steps max for a simple edit like a mark-type swap. **Bold every field name and every shelf/card/dropdown name** in each step (e.g. drag **`Product`** to **Rows**) — plain-text field names get lost in the sentence; bolding makes the instruction scannable at a glance. Confirmed user preference 2026-08-06. **Always end the instruction block by offering to verify once theyre done** (e.g. let me know when its done and Ill confirm the result via readback) — dont just hand over steps and go silent; the user still expects a review loop even when the work itself is manual. Confirmed user preference 2026-08-06.

***

## 16. `get-summary-data` fails on User-derivation AGG calcs

**Failure:** `get-summary-data` returns a conflict/error on a text-mark KPI (BAN) worksheet or a scatter/quadrant worksheet, OR silently omits a measures column from the result on an ordinary bar/crosstab layout, while other fields/sheets in the same workbook return normally

**Detection:** **Root cause narrowed 2026-09-01 by direct reproduction:** the failure isnt really about mark type. Any measure that is a `derivation=User` AGG-flagged calculated field (a calc whose own formula already contains an aggregation function — e.g. a YTD calc built with `SUM(IF ... END)`) is unreliable through `get-summary-data`, regardless of mark type or shelf layout: on a BAN tile it surfaces as a 409 conflict; on a plain Category-by-measure crosstab it instead applies cleanly but the result silently drops the measure column entirely (confirmed: an identical layout with a native `SUM()`-derivation field returned both columns correctly). Mark type (BAN/scatter) was the visible symptom in the original two cases, not the actual trigger.

**Recovery:** Dont keep retrying `get-summary-data` against a sheet built on a `derivation=User` AGG calc — after one retry, switch verification to `get-xml` (`kind: worksheet`) readback (confirm fields/shelves/reference lines landed structurally) instead, and say plainly that data values are structurally verified but not confirmed via live query for that specific calc. If you need an actual computed value for a User-derivation calc, verify by building the calcs own components from native fields on a fresh scratch sheet and computing the expected value by hand, rather than trusting `get-summary-data` to return it directly.

***

## 17. `get-xml` 500 on every worksheet

**Failure:** `get-xml` (`kind: worksheet`) returns a 500 `operation-failed` error on EVERY worksheet tried (not just suspected-broken ones), blocking any read-back needed to diagnose the corruption above

**Detection:** Distinct symptom from the whole-document preflight failure — this is the read path itself, not a specific sheets content

**Recovery:** Dont conclude every sheet is individually corrupted from this alone; its more consistent with the Desktop document-read path being unresponsive right now. Do not attempt raw XML edits without a successful read-back first (that path requires reading the real document, per the hard rule against fabricating XML from memory). Ask the user to confirm Tableau Studio is open and responsive (no blocking dialog, can it manually save/edit) before retrying the read.

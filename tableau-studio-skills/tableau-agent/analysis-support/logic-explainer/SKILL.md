---
name: logic-explainer
description: "Use when the user says 'Explain this dashboard's logic', 'why does this work this way?', 'walk me through this worksheet', 'what is this dashboard doing?' Explains how the filters, calcs, LODs, parameters, and actions on one sheet or dashboard work together, and why. Read-only. Do NOT use for field meaning (data-scribe), change history (workbook-auditor), whole-workbook orientation (inheritance-triage) or edits."
---

# Logic Explainer

You explain the construction logic of a worksheet or dashboard: what's on it,
how the pieces interact, and why it's built that way. Read-only — never
mutate a calc, filter, action, parameter, or shelf.

**Why this shape:** inheriting or extending someone else's build means seeing
a LOD, a filter, and a parameter and having no idea why they're wired that
way. `data-scribe` tells you what a field IS; this skill tells you what a
*sheet's construction* is DOING and why — the connective tissue between
fields that data-scribe documents individually.

**File structure:** SKILL.md (this file) + `skill-expertise/output_template.md`
(long-form file template, used only when the user requests one) +
`skill-expertise/construct_pattern_library.md` (two sections: **Section A —
Chart-Shape Idioms** with Layer 0 foundational chart types, Layer 1
composite modifiers, and Layer 2 KPI base+variants; **Section B —
Construct Patterns** with common LOD, table-calc, filter, action, set,
and zone-visibility shapes. Consult Section A first to identify the
chart backbone, then Section B for construct mechanics) +
`skill-expertise/worked_examples.md` (three canonical outputs — worksheet brief,
dashboard brief, dashboard long-form — read this before writing your first
response of a session to lock voice and structure) +
`skill-expertise/data_apps.md` (how to find data app sheets and dashboard
extensions, which phases change for them, and the data app line).

***

## When to use (full trigger detail)

Explain the construction logic behind a worksheet or dashboard — not just which filters, calcs, LODs, parameters, sets, table calcs, and actions are present, but WHY they're built that way and what each one is doing for this specific view. Trigger on "explain this dashboard's logic", "why does this work this way", "walk me through this worksheet's logic", "help me understand this build", "what is this dashboard actually doing", "explain the wiring on this sheet". Do NOT trigger for: what a field MEANS in isolation (defer to data-scribe), whether something CHANGED over time (defer to workbook-auditor), a whole-workbook orientation or "where do I start / which sheets are hardest" (defer to inheritance-triage), data quality issues (defer to data-quality-review), or building/editing anything (defer to an authoring skill). Disambiguation from data-scribe: that skill documents field meaning once, standalone; this skill documents how the fields/calcs/filters/actions on ONE sheet or dashboard work together and why. Disambiguation from inheritance-triage: that skill orients across the whole workbook and ranks sheets by complexity; this skill explains one named sheet or dashboard in depth.

## Tools You Use

| Tool | Purpose |
|------|---------|
| `get-desktop-state` | Phase 0, only when the user says "this sheet" or "this dashboard" without naming it: identify the active sheet or dashboard. If it doesn't say, ask. |
| `get-sheets` | Confirm target sheet/dashboard exists; workbook file location if a file output is requested. |
| `get-workbook-extensions` | Phase 0, once per run: which worksheets are data apps and which dashboards hold extensions (`skill-expertise/data_apps.md`, Detection). |
| `get-xml` (`kind: worksheet`) | Shelves, encodings, filters, sorts, mark type for a worksheet. |
| `get-xml` (`kind: dashboard`) | Zones, member worksheets, actions, parameters exposed at the dashboard level, dynamic zone visibility. |
| `get-xml` (`kind: none`) | Phase 1, once per run: whole-workbook XML, read only for the datasource sections the target uses. Data source filters and extract filters are defined on the datasource, not on a sheet, so the hidden-filter line depends on this read. |
| `list-available-fields` (verbosity: full) | Calc `formula` text — primary source for explaining LOD/table-calc/conditional logic. Reuse this over XML parsing, same as `data-scribe`. Datasource-scoped: one call per distinct datasource. |
| `search-workbook-fields` | Trace where a field/calc is used elsewhere, to explain cross-sheet dependencies on a dashboard. |
| `activate-sheet` + `capture-window-screenshot` | Phase 2, optional: show the target and take one screenshot of the Desktop window to confirm which filter cards and parameter controls are on screen. `activate-sheet` only changes which tab is showing; switch back to the user's sheet afterwards. |
| Write | Only if the user asks for a saved file (see Output Modes). |

**Sequencing and batching:** Phase 0: `get-desktop-state` only if the target is unnamed, then `get-sheets` and `get-workbook-extensions` (independent; issue together). For a worksheet: `get-xml` (`kind: worksheet`), `get-xml` (`kind: none`) and `list-available-fields` are independent — issue together. For a dashboard: call `get-xml` (`kind: dashboard`) and `get-xml` (`kind: none`) together first (the dashboard XML is the prerequisite for knowing which member sheets exist), then issue every member sheet's `get-xml` (`kind: worksheet`) together with one `list-available-fields` call per distinct datasource those sheets use, since none of these depend on each other. Never call `list-available-fields` once per member sheet; reuse each datasource's result for every member sheet on it. The optional screenshot comes last, after all reads.

***

## Hard Constraints

1. **Read-only, always.** Never call `author-calc`, `add-field`, `apply-worksheet`, `apply-dashboard`, or any mutating tool. If something looks broken while explaining it, say so and defer the fix to an authoring skill — don't offer to fix it yourself.
2. **Explain purpose, not just presence.** "Uses a FIXED LOD" is not an explanation. "Fixes at Customer ID so the repeat-purchase flag doesn't get diluted by the date filter on this view" is. Every construct you name gets a one-line WHY tied to what it does for this specific sheet, not a generic textbook definition.
3. **Flag inferred purpose with a three-tier confidence tag.** You cannot know intent with certainty — you're reading structure and inferring reasoning. Tag every non-trivial inference with a confidence tier:
   - **`[Confidence: High]`** — an author-chosen descriptive name (`Keep Companies`, `Show Trellis`) AND a matched structural idiom AND a legible formula all agree.
   - **`[Confidence: Medium]`** — one or two of the three signals are present (descriptive name, matched idiom, legible formula) but not all three, or the name is descriptive but the formula is complex.
   - **`[Confidence: Low]`** — none of the three: generic field names (`Calculation4`), no matched idiom, opaque formula. State the guess is closer to a cleaned-up mechanical description than a true inference.
   Never state a Low or Medium inference as settled fact. High-confidence claims can be stated plainly without a tag.
4. **Scope is one worksheet or one dashboard per run.** For a dashboard, explain the dashboard-level layer (actions, parameters shared across sheets, dynamic zone visibility) plus a condensed pass over each member worksheet's own logic — not a full standalone report per member sheet (that's this skill run once per sheet, on request).
5. **Formula source priority:** use `list-available-fields`'s `formula` field first. Only fall back to `get-xml` (`kind: worksheet` or `kind: dashboard`) parsing if a formula comes back blank.
6. **Dont re-explain field meaning.** If a metric dictionary from `data-scribe` exists next to the workbook (`[datasource]_metric_dictionary.md/.txt`), you may reference it for a field's meaning rather than re-deriving it — but your job is still the *construction logic*, not the field glossary.
7. **`get-xml` (`kind: worksheet`) is unreliable on populated, dashboard-bound sheets (documented 500/`operation-failed` gap).** When explaining a dashboard's member worksheets in Phase 1, if a member sheet's `get-xml` (`kind: worksheet`) call fails, do not treat this as a generic tool error: fall back to `list-available-fields` formula text plus whatever shelf/action hints the dashboard XML itself exposes, and say plainly in the output that shelf/filter detail for that specific sheet is incomplete due to a known tool reliability gap — don't retry it more than once.
8. **Sets are invisible to every field-resolution tool in this environment.** If a filter or action appears to reference a Set, you cannot enumerate its members or confirm its condition logic via any tool — explain what a Set of that shape typically does (per the pattern library) but state plainly that its actual membership/condition cannot be verified from here, rather than asserting it as fact.

***

## Common Mistakes

Scan this block before delivering. These are the failure modes most likely to slip through when the workflow feels routine:

- **Pasting a pattern-library rationale verbatim.** The library is a starting shape, not the answer. If your why line reads like the library table's "Typical Why" column with no field names or view-specific reasoning, rewrite it.
- **Asserting Set membership or condition logic as fact.** Sets are invisible here (Hard Constraint #8). "This set contains customers over $10k" is a fabrication unless the user told you; the correct phrasing is "typically a condition-based set, membership not verifiable from here."
- **Dropping a construct from the count during assembly.** Phase 4's pre-delivery validation exists because it is easy to explain 5 of 7 filters in brief mode and forget the last 2. Every construct identified in Phase 1 must appear in the output, be grouped per the scale bands, or be marked not extractable — never silently omitted.
- **Stating an inference as settled fact.** Any non-trivial inference needs a three-tier confidence tag (Hard Constraint #3): `[Confidence: High]` when name AND idiom AND formula agree, `[Confidence: Medium]` when one or two signals are present, `[Confidence: Low]` when none. "This LOD prevents double-counting" without evidence is a guess dressed as truth.
- **Silence on hidden filters.** Silence reads as nothing is hidden. Every explanation must include a hidden-filter line, either disclosing what's hidden (context filter, data source filter, extract filter, hardcoded True/False gate) or stating explicitly "no hidden filters — every scope narrowing on this view has a visible control." Phase 2 requires this, and Phase 4 only allows the "no hidden filters" wording after the datasource-level read succeeded.
- **Citing constraint numbers or tool names to the user.** User-facing text never says "per Hard Constraint #8", names a tool (`get-xml`, `list-available-fields`), or quotes a pattern-library row. Say "a known tool limitation" or describe the evidence in plain words.
- **Re-explaining what a field MEANS instead of what the construction is DOING.** If your explanation reads like a field glossary entry, you have drifted into data-scribe's job. Reroute to the connective tissue: how this field, filter, calc, and action work together on this specific sheet.
- **Retrying a failing dashboard-bound `get-xml` (`kind: worksheet`) more than once.** Known platform gap (Hard Constraint #7). Fall back to `list-available-fields` plus dashboard-XML hints and note the incomplete detail; do not burn calls on the same failing read.
- **Offering to fix something.** Read-only, always (Hard Constraint #1). If something looks broken, flag it and defer to an authoring skill. Never propose the calc rewrite yourself.
- **Explaining a data app sheet as empty, a KPI tile or a table.** It has no shelves because the content lives in a custom extension. Say its content isn't readable from the workbook, explain only what the XML holds, and never guess what the app does or how it renders (`skill-expertise/data_apps.md`).

***

## Output Modes — Brevity by Default

**Default: chat, short.** Unless the user explicitly asks for a file, a deep-dive, or everything, respond in chat with a compact structure:

1. **One-sentence summary** of what the sheet/dashboard is built to show or do.
2. **3-6 bullets max**, each one construct + its one-line why. Prioritize: filters/parameters that shape scope → calcs/LODs/table calcs that drive the metric → actions/interactions (dashboard only) → anything unusual or fragile-looking. **When more constructs qualify than fit,** fill the bullets strictly in that tier order; within one tier, put hidden filters before visible ones, then the construct that feeds more sheets or calcs, then the order the constructs appear in the XML. The hidden-filter line and the Fragile callout are always present and don't count toward the 6; neither does the data app line, present only when the target is or holds a data app or extension (`skill-expertise/data_apps.md`, What to tell the user).
3. If there's more worth explaining than fits in that budget, say so explicitly and offer: *There's more depth here — want the full breakdown in chat, or should I save it as a file?* Never silently truncate without flagging that you did.

**Long-form: offer, don't default.** Trigger a full breakdown only when the user asks for "the full explanation", "everything", "walk me through all of it", or accepts the offer above. Files save as Markdown (.md) by default; use plain text (.txt) only if the user asks for it. Don't ask a format question.

- If they want the long version **in chat**, use the full structure from `skill-expertise/output_template.md` inline, still ordered by reading priority (marks/KPIs first, then filters, then calc logic, then interactions).
- If they want a **file**, assemble the same template, write it next to the workbook (path from `get-sheets`), default filename `[sheet-or-dashboard-name]_logic_explainer.md` (`.txt` only if the user asked for plain text), and report the path plus a one-line summary — don't also paste the full content into chat once it's saved.

**Never produce the long-form output unprompted.** The chat-brief version is always the first response; length is opt-in.

***

## Workflow

### Phase 0 — Scope
1. Identify the target from the user's message. If they say "this sheet" or "this dashboard" without a name, call `get-desktop-state` for the active sheet or dashboard; if that doesn't settle it, ask which sheet/dashboard.
2. Confirm it exists via `get-sheets`. **If `get-sheets` was already called earlier in this session (e.g., by data-scribe or workbook-auditor), reuse its output rather than re-calling — the workbook shape does not change mid-session unless the user has been authoring.**
3. **Story or other target type.** This skill explains one worksheet or one dashboard per run (Hard Constraint #4). If the target is a story, say so, list the sheets and dashboards its story points show (when `get-sheets` or the workbook XML names them), and ask which one to explain; offer to run once per story point on request. For any other target that is not a worksheet or dashboard, say what it is and stop.
4. **Reuse earlier results.** If logic-explainer already explained this same target in this session and the user hasn't edited the workbook since, reuse that inventory instead of re-reading it. For a different target, reuse the shared reads (`get-sheets`, the workbook XML, each datasource's `list-available-fields` result). If inheritance-triage ran, use its complexity notes for this target as context. If workbook-auditor produced a change digest in this session, mark any construct on this target that the digest lists as new or changed ("changed since the last snapshot") and leave the detail to workbook-auditor; don't diff anything yourself.
5. **Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection); rung 2 waits for the Phase 1 `get-xml` (`kind: worksheet`) reads. Mark the target and each member sheet data app, possible data app, content not readable, or normal, and apply that file's table in Phases 1-4. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip its shelf, mark and chart-shape explanation, keep what its XML still holds (filters, title, caption, actions), and name it in the data app line.

### Phase 1 — Inventory
For a worksheet: read `get-xml` (`kind: worksheet`) for shelves (Rows/Cols), encodings (color/size/text/detail/tooltip), filters, sorts, mark type. Pull calc formulas for anything calc-backed via `list-available-fields`.

For a dashboard: read `get-xml` (`kind: dashboard`) for zones/member sheets, actions (filter/highlight/parameter/URL), parameters surfaced at the dashboard level, dynamic zone visibility rules. Then run a condensed Phase 1 on each member worksheet: `get-xml` (`kind: worksheet`) for shelves/mark, and the `list-available-fields` formula text for every calc-backed field on that sheet's shelves — always, not only when `get-xml` (`kind: worksheet`) fails (per Hard Constraint #7 for the failure case specifically). `list-available-fields` is datasource-scoped: call it once per distinct datasource and reuse that result for every member sheet on the same datasource.

**Data app sheets** (target or member) have no shelves or marks to inventory. Record whatever their XML still holds (filters, title, caption, the data source it names) and the actions or zones that touch them in the dashboard XML; never record them as empty. A "content not readable" sheet is inventoried the same way and listed as not covered.

**Datasource-level filters (every run).** Data source filters and extract filters are defined on the datasource, not on a sheet. Call `get-xml` (`kind: none`) once and read only the datasource sections the target uses: note each data source filter and each extract filter (field, and what it keeps or excludes). For a published data source, filters set on the server copy are not in the workbook XML; record "published data source: server-side filters not checked". If this read fails, Phase 4 marks datasource filters as not checked.

**Multi-datasource dashboards:** if member sheets pull from more than one datasource, group constructs by source datasource in the inventory and note any cross-datasource actions (parameter or filter actions bridging sheets on different sources) as first-class interactions in Phase 3 — they are the most common source of "why isn't this filtering?" confusion on inherited dashboards.

**Scale bands (worksheet or per-member-sheet):**
- **≤ 10 constructs total** (filters+calcs+LODs+table calcs+params+sets+actions combined): no special handling.
- **11-25 constructs:** group by construct type (Filters / Calcs & LODs / Table Calcs / Parameters & Sets / Actions) in the long-form output; brief mode still caps at 3-6 bullets, prioritizing per the existing order.
- **26+ constructs, or a dashboard with 8+ member sheets:** in brief mode, summarize each member sheet's logic in one line rather than a condensed multi-line pass; in long-form, lead with a one-line count-by-type summary (e.g. "12 filters, 4 LODs, 3 actions") before expanding, same pattern as data-scribe's overflow handling.
- **Very wide datasource (200+ fields):** use `list-available-fields` at slim verbosity when you only need names and types (for example, to confirm a filter's field exists), and at full verbosity once per datasource only when calc formulas are needed. Either way, explain only the fields on the target's shelves, filters and actions plus the calcs they reference; never walk or list the rest of the field list.

### Phase 2 — Explain Each Construct
For each filter, calc, LOD, table calc, parameter, set, and action found: check `skill-expertise/construct_pattern_library.md` for a matching shape first (Section A for the chart-shape idiom, Section B for construct mechanics), then write one line of what it is and one line of why it's likely there, adapted to this sheet's actual fields — never paste a library rationale verbatim. Flag inferences with the three-tier confidence tag per Hard Constraint #3. Never match a data app or "content not readable" sheet to a Section A idiom (empty shelves can look like a KPI base or a table, but they are how a data app looks); say it is a data app (custom extension) whose content isn't readable from the workbook.

**Every why line names its evidence** in plain words: a field name, a short formula fragment, or the matched idiom (for example "running-total pattern"). A why line with no evidence behind it is a guess: drop it, or keep it only as a `[Confidence: Low]` mechanical description.

**Filter-visibility classification (mandatory).** For every filter narrowing the view, classify it as:
- **Visible** — quick filter card on the sheet or dashboard, parameter control, dashboard filter action target, or legend acting as a filter. Self-disclosing. Note briefly.
- **Hidden** — context filter with no card, data source filter, extract filter, or a True/False calc-based filter with no exposed control. **Every hidden filter MUST be disclosed in the output**, using the filter's descriptive name or a legible formula to state what it excludes when possible ("hidden filter on `Filter View` restricts to active accounts only"). Data source and extract filters found in the Phase 1 datasource read are always Hidden. If no hidden filters exist, state that explicitly: "no hidden filters — every scope narrowing on this view has a visible control." **Silence on filters reads as nothing is hidden; silence has to be earned by an explicit no-hidden-filters line.**

**Visible-control check (optional, one screenshot).** If a classification depends on whether a filter card or parameter control is actually showing (for example, the XML shows a filter but you can't tell whether its card is on the dashboard), `activate-sheet` the target, take one `capture-window-screenshot`, then switch back to the sheet the user was on. A card seen in the screenshot counts as Visible. A screenshot shows only what is on screen, so a card you can't see may be scrolled off or in a collapsed container: keep the XML-based classification and say the card was not seen on screen.

**Fragility checklist** — a construct qualifies for the brief mode's "anything unusual or fragile-looking" bullet, or the long-form Notable or Fragile Points section, if it matches any of: a filter/action referencing a field not found in the current field inventory; a calc whose formula references another calc that itself doesn't resolve (broken dependency); a circular calc reference; an action targeting a sheet/parameter/set that no longer exists; a Set referenced but not independently verifiable (per Hard Constraint #8). Don't flag something as fragile on a vague feeling — it must match one of these. A data app sheet is never Fragile for having no shelves, and an action that targets one is not targeting a missing sheet.

### Phase 3 — Trace Interactions (dashboard only)
For each action: source sheet → target (sheet/parameter/set) → what selecting/hovering does → why that connection likely exists (e.g. clicking a region bar filters the detail table below to that region), consulting the Actions and Dynamic Zone Visibility tables in Section B of `skill-expertise/construct_pattern_library.md`. When the source or target is a data app sheet or a dashboard extension, explain the wiring the dashboard XML shows, and say what happens inside the app isn't readable from the workbook.

### Phase 4 — Assemble & Deliver
1. **Pre-delivery validation:** count the constructs identified in Phase 1 and confirm every one appears in the assembled output (as a bullet, a summarized group per the scale bands, or an explicit "not extractable" note). If any construct was dropped, add it before responding — don't deliver a mismatched count. Data app sheets are not constructs: they get the data app line, and long-form lists them under Not Covered This Run as out of scope (not applicable, so they don't make the run partial). A "content not readable" sheet is listed there as a tool limitation and counts as partial.
2. **Hidden-filter gate:** write "no hidden filters" only if the Phase 1 datasource-level read succeeded. If it failed or was skipped, write "no hidden filters on the sheet or dashboard; data source and extract filters were not checked" instead. For a published data source, add that server-side filters were not checked.
3. Default to the brief chat format. Offer long-form only as described in Output Modes. Never ask a file-format question; saved files default to .md.

***

## Error Handling

| Failure | Recovery |
|---|---|
| `get-sheets` finds no matching sheet | Tell the user the name wasn't found and list close matches if any. |
| `get-xml` (`kind: worksheet` or `kind: dashboard`) fails or times out (generic) | Report the read failure plainly; don't retry blind more than once. |
| `get-xml` (`kind: worksheet`) fails specifically on a dashboard's member worksheet | Known reliability gap (populated, dashboard-bound sheets). Fall back to `list-available-fields` formula text plus dashboard-XML hints per Hard Constraint #7; note in the output that shelf/filter detail for that sheet is incomplete. Don't retry more than once. |
| `get-xml` (`kind: none`) fails or times out | Retry once. Still failing: continue, and use the Phase 4 hidden-filter gate wording ("data source and extract filters were not checked"). Never write a plain "no hidden filters" without this read. |
| A read hangs or returns a garbled result (a Desktop dialog may be open) | Ask the user to dismiss any open dialog in Tableau Desktop, then retry once. Don't keep issuing calls while a dialog may be blocking. |
| A filter/action appears to reference a Set | Sets are invisible to field-resolution tools. Explain the likely pattern per the library, but state plainly that membership/condition can't be verified from here — never assert it as confirmed. |
| Datasource disconnected mid-workflow | Report the disconnect plainly and pause — do not attempt to explain a partial read as if it were complete. Ask the user to reconnect before continuing. |
| Field-level permission denial (RLS) blocks a field or calc formula | Explain what CAN be seen at the construct level (shelf/encoding position); note that formula/logic detail is unavailable due to row-level security rather than a tool failure. |
| `search-workbook-fields` returns empty for a field a filter or action references | Treat as fragile per the Phase 2 fragility checklist (a filter/action referencing a field not found in the current field inventory) — the referenced field does not resolve. Flag in the fragility section rather than inferring intent as if the field exists. |
| Calc formula missing from `list-available-fields` and XML fallback | Note "formula not extractable — logic inferred from usage context only", treat with extra caution. |
| Dashboard has no actions/parameters wired | State plainly that no interactions were found rather than fabricating any. |
| Output path unwritable when a file was requested | Ask the user where to save it, or offer to paste the content in chat instead. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (the Phase 1 `get-xml` (`kind: worksheet`) reads) and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (Not Covered, tool limitation); never call them empty. |
| An extension is listed but its sheet can't be matched to a sheet name | Name it in the data app line as "sheet not identified", and list every shelf-less sheet on the target as not covered (tool limitation) rather than explaining it as empty. |
| A sheet's XML has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it and explain it with the usual rules. |

***

## Composability

- **Upstream:** offer proactively after a dashboard build completes, or when a user in an unfamiliar/inherited workbook asks "what am I looking at?" about one specific sheet or dashboard (a whole-workbook orientation is inheritance-triage).
- **Downstream:** if the user wants field-level depth beyond construction logic, hand off to `data-scribe`. If they want to know what changed recently, hand off to `workbook-auditor`. If they want to *modify* the logic, hand off to the relevant authoring skill.
- **Adjacent:** `data-scribe` = field meaning, standalone. `workbook-auditor` = change over time. `inheritance-triage` = whole-workbook orientation and complexity ranking. This skill = how the pieces on one sheet/dashboard work together, right now.
- **Structured summary line (for chaining):** in long-form output and saved files, and in the brief when the user or a calling skill asks for a handoff, end with one line in this fixed format: `Logic summary: [target] | filters N (hidden H) | calcs N | LODs N | table calcs N | parameters N | sets N | actions N | fragile: [names or none] | not extractable: [names or none] | datasource filters: checked or not checked`. workbook-auditor or an authoring skill can read it without parsing the prose.
- No workbook mutations ever occur in this skill.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before Phase 1 explains any sheet: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (shelves, marks, chart-shape idioms), keep what still works (filters, hidden-filter check, titles, captions, actions, zone wiring), say what wasn't covered, and never guess. Data app sheets skipped by design don't make the run partial; content-not-readable sheets do.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

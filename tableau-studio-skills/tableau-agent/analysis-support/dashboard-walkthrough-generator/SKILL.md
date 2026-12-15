---
name: dashboard-walkthrough-generator
description: "Use when the user says 'Walkthrough script', 'presenter notes', 'how do I present this?', 'talking points for this dashboard'. Writes a presenter script for a dashboard: walkthrough order, speaker notes per sheet, a 30-second version, and likely questions. Read-only. Do NOT use for scoring the design (viz-critique-pro-studio) or a handoff one-pager (workbook-summary-onepager)."
---

# Tableau Dashboard Walkthrough Generator

Reads an open Tableau dashboard and produces a presenter script: numbered walkthrough order, per-sheet speaker notes, a 30-second elevator version, and likely stakeholder questions with the data points that answer each. Audience-shaped tone. Read-only text output.

## When to use (full trigger detail)

Generate a presenter script for a Tableau dashboard. numbered walkthrough order, per-sheet speaker notes, a 30-second elevator version, and likely stakeholder questions. Reads the open dashboard (sheets, titles, captions, filters, spatial layout) and produces an audience-shaped script the author can paste into meeting notes. Read-only. Trigger on "walkthrough script", "presenter notes", "how do I present this", "talking points for this dashboard", "elevator pitch for this viz", "notes for my meeting". Do NOT trigger for. designing a dashboard (route to viz-planner), scoring an existing dashboard (route to viz-critique-pro-studio), metric dictionary (route to data-scribe), stakeholder handoff onepager (route to workbook-summary-onepager), authoring or editing anything in Desktop (out of scope).

## Reference files

- **`skill-expertise/audience-voice-guide.md`.** Four locked audience profiles (executive, analyst, operations, external) with tone rules, length targets, and question-anticipation patterns per audience.
- **`skill-expertise/script-templates.md`.** Narration scaffolding for the walkthrough: opener patterns, sheet-transition patterns, pause-and-check patterns, closer patterns.
- **`skill-expertise/data_apps.md`.** How to find data app sheets and dashboard extensions, which rules change for them, and the lines to add.

## When to use

Author has a dashboard built and needs to present it to a stakeholder. Wants presenter notes they can paste into meeting prep, not a design critique.

## Scope Boundaries

- **IN.** One dashboard per run. Script text only: walkthrough order, speaker notes, 30-second elevator, likely questions, closer. Voice from the four locked audience profiles.
- **OUT.** Live delivery during the meeting. Interpretation or conclusions (HC-3; the author owns them). Any workbook edit (HC-1). Stories and story points. Design scoring (`viz-critique-pro-studio`), metric dictionaries (`data-scribe`), handoff one-pagers (`workbook-summary-onepager`), new dashboard design (`viz-planner`).
- **Edge cases.** Single-sheet dashboards (talking points, HC-4), no title or captions, 9+ and 20+ sheet dashboards, non-standard or declined audience, mid-run voice change, unreadable XML or sheets: see Error Handling and Output format.

## Hard Constraints

- **HC-1 Read-only.** No mutation.
- **HC-2 Author declares audience before output.** Executive, analyst, operations, or external. Locked taxonomy from audience-voice-guide.md.
- **HC-3 Walkthrough names structure, not conclusions.** "This chart shows revenue by region sorted descending" is fine. "Revenue is strongest in the Northeast" is not; that is interpretation the author owns.
- **HC-4 Honest single-view verdict.** If the dashboard has only one sheet, say so and offer a short talking-points list rather than fabricating a multi-sheet walkthrough.
- **HC-5 No pasted URLs to community resources.**
- **HC-6 Standalone-safe routing.** Handoffs to viz-critique-pro-studio, data-scribe, workbook-summary-onepager carry manual fallbacks.
- **HC-7 Audience taxonomy locked.** No ad-hoc audience types ("my boss's boss," "a mixed group") outside the four locked profiles.

## Workflow

**Tools used.** `get-sheets` (`kind: dashboard`; to enumerate dashboards and confirm which is the target), `get-workbook-extensions` (once, right after `get-sheets` (`kind: dashboard`) in step 1; to find which worksheets are data apps and which dashboards hold extensions, per `skill-expertise/data_apps.md`), `get-sheets` (`kind: worksheet`; to resolve zone-to-sheet mapping and identify sheets that may be hidden-on-phone or deprecated), `list-available-fields` (to identify KPI candidates by data type and to resolve field names for the Analyst voice), `get-xml` (`kind: dashboard`; load-bearing read for zones and their positions (spatial order), the dashboard title, text zones, filter cards and container settings; everything the walkthrough's order depends on this), `get-xml` (`kind: worksheet`; once per contained sheet for that sheet's title, caption, tooltip template and filters, which live in worksheet XML, not dashboard XML), `activate-sheet` (only to retry a failed worksheet read, or to show the dashboard before an optional screenshot; not a mutation), `capture-window-screenshot` (optional, to confirm on-canvas order; shows only what is on screen), `get-sheets` (to pull data-source names and refresh-date metadata for the Analyst voice's "sourced from X, extract from Y" opener; skip this call when the audience is Executive or External, which don't surface data-source detail).

Steps:

1. Call `get-sheets` (`kind: dashboard`). If more than one, ask which is the target. If `get-sheets` (`kind: dashboard`) returns empty or errors, state that no workbook or dashboard was found. Do not proceed, but offer to walk through the audience-voice guide so the author can preview how the output will shape once a workbook is open.
1a. **Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection); rung 2 waits for the step 3 worksheet reads. Mark each sheet on the target data app, possible data app, content not readable, or normal, and apply that file's table in steps 4-6. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, keep its walkthrough beat but skip its KPI, headline and structural-statement rules, and name it in the first line.
2. Ask the author to declare the audience from the locked taxonomy (executive, analyst, operations, external). If the author describes a non-standard audience ("my team," "my VP"), map to the closest locked profile and state the mapping.
3. Call `get-xml` (`kind: dashboard`) on the target dashboard to read zones and positions, the dashboard title, text zones, filter cards and container settings. Then call `get-xml` (`kind: worksheet`) once per contained sheet for its title, caption, tooltip template and filters. If a worksheet read fails, `activate-sheet` that sheet and retry once; `activate-sheet` back to the dashboard when done.
4. Call `get-sheets` (`kind: worksheet`) and `list-available-fields` to resolve zone-to-sheet mapping and identify KPI sheets. A data app or content-not-readable sheet is never identified as a KPI sheet.
5. Build the walkthrough using audience-voice-guide.md tone rules and script-templates.md scaffolding. **Spatial order (locked):** sort the worksheet zones from the dashboard XML by their y position, then x position (top to bottom, then left to right). **KPI band:** worksheet zones whose y position is in the top 20% of the dashboard's height. **Headline chart:** the largest KPI-band zone by area (width × height); if the KPI band is empty, the first zone in spatial order. Data app, dashboard extension and content-not-readable zones keep their place in spatial order but are never the headline chart; skip to the next candidate, and if none is left, the elevator leaves an author placeholder for the headline. Use `capture-window-screenshot` (after `activate-sheet` on the dashboard) only if floating zones overlap or the XML positions are missing; say when the order came from the screenshot.
   - **Context already in hand.** If a `viz-critique-pro-studio` result for the same dashboard is in the conversation, reuse its dashboard name, genre and layout notes and do not contradict its findings.
   - **Device layouts.** If the author will present on a phone or tablet and the dashboard XML has that device layout, order by that layout's zones and list the sheets it hides. Otherwise use the default layout and say so.
   - **Show/hide containers and sheet swaps.** Sheets in a show/hide container, or whose zone is shown by a field or parameter (dynamic zone visibility or a sheet-swap layout), get a beat that says how to reveal them ("click the show/hide button to open the filter panel") and are walked after the visible zones. No tool reads which swapped sheet is visible at runtime; mark those beats "may be hidden".
   - **Talk-length override.** If the author names a length ("5-minute version"), size the walkthrough and speaker notes to about 150 spoken words per minute (the same pace as the 75-word elevator). The elevator stays at or under 75 words.
6. Emit the output in the template below.
7. **Opt-in file save.** Offer `.md` (default) or `.txt`, or chat only. On yes: confirm the path (Windows `%USERPROFILE%\Downloads\`, macOS `$HOME/Downloads/`, or the path the author names), append `_v2`, `_v3` before the extension if the file exists, write it, and report the path. Never write without the author's yes.

## Audience taxonomy (locked)

Full detail in `skill-expertise/audience-voice-guide.md`.

- **Executive.** Terse. Headline first. One number per sentence. 30 seconds max. Follow-ups anticipated are strategic ("what should we do about this").
- **Analyst.** Technical. Named fields, aggregations, filters. Longer walkthrough tolerated. Follow-ups are methodological ("how is this computed," "what does the extract cover").
- **Operations.** Action-focused. What to do next, by when, by whom. Follow-ups are tactical ("which account should I call first").
- **External.** Context-first. Define jargon. No internal acronyms. Follow-ups are clarifying ("what does ARR mean in this context").

## Error Handling

| Failure | Cause | Recovery |
|---|---|---|
| `get-sheets` (`kind: dashboard`) returns empty or errors | No workbook open, or workbook has zero dashboards | State plainly that no workbook or dashboard was found. Offer to walk through the audience-voice guide as reading reference until a workbook is open. Do not proceed on an assumed dashboard. |
| Single-sheet dashboard | Target dashboard has exactly one worksheet | Per HC-4, emit a talking-points list rather than a numbered walkthrough. Keep the elevator, speaker notes for the one sheet, and the three likely questions. Skip the numbered walkthrough-order section explicitly. State the mode switch plainly. |
| Dashboard has no title or captions | Dashboard is auto-generated or title/caption zones removed | Proceed with the walkthrough using sheet names and field names in place of the dashboard title. Flag in the output: "This dashboard has no title or captions. The walkthrough uses sheet names as structural anchors." Do not fabricate a dashboard title. |
| `get-xml` (`kind: dashboard`) returns empty, errors, or missing spatial layout data | Dashboard XML corrupted, Studio tool failure, or dashboard was never saved after last change | Fall back to `get-sheets` (`kind: worksheet`) for sheet enumeration only. If an `activate-sheet` + `capture-window-screenshot` of the dashboard is readable, use its top-to-bottom, left-to-right order and say so; otherwise state plainly in the output: "Spatial order could not be read; walkthrough uses workbook-tab order instead of dashboard-canvas order." Do not fabricate spatial positions. |
| `get-xml` (`kind: worksheet`) fails on one or more sheets while others succeed | Dashboard-bound-sheet read failure or tool timeout | Retry once after `activate-sheet` on that sheet. If it still fails, build the walkthrough from the dashboard XML and sheet names for that sheet, and list the unread sheets in the output ("Captions and tooltips not read for: ..."). Do not invent their captions or filters. |
| A modal dialog is open and tool calls stall | A Desktop dialog is waiting for input | Ask the author to dismiss the dialog, then retry the call once. |
| Author declares non-standard audience ("my boss's boss", "a mixed group") | Audience outside the four locked profiles | Map to the closest locked profile per audience-voice-guide.md mapping rules. State the mapping in the output ("Mapping 'mixed group' to External voice because that's the lowest-context audience likely present"). Let the author correct the mapping if wrong. |
| `get-sheets` (`kind: worksheet`) or `list-available-fields` returns empty or errors | Workbook has no worksheets enumerated, or field metadata call fails | Fall back to the sheet names and fields already read from `get-xml` (`kind: dashboard`). State plainly: "Zone-to-sheet mapping and KPI-candidate detection used dashboard XML only; worksheet/field metadata was unavailable." Do not fabricate sheet or field names. |
| Author declines to pick an audience ("just pick one", silence, "whatever is fine") | Author wants the output but does not want to answer the audience question | Default to **Analyst** voice (middle of the four profiles for voice-mixing risk, safest fallback). State the default plainly in the opening line: "Defaulting to Analyst voice because you did not declare one. Say 'use executive voice' or any other profile and I will re-emit." Deliver the full output; do not loop on the audience question. |
| Author changes the audience mid-run | Author declared one audience, received partial output, then asks for a different voice | Do not force a full rerun. Re-emit only the sections affected by voice (elevator, speaker notes, likely-questions, closer). The numbered walkthrough-order and the dashboard-structural facts stay. State plainly: "Rewriting elevator, speaker notes, questions, and closer in [new audience] voice. Walkthrough order and structural facts unchanged." |
| Opt-in file save fails (`.md` / `.txt` write errors) | Filesystem permissions, path collision, disk full, or user cancels the save | Emit the full walkthrough content inline in chat regardless of save status. State the save failure plainly: "File save to [path] failed with [error]. Full walkthrough is in this response; copy and paste into your notes." Never gate the walkthrough itself on the save succeeding. |
| Dashboard has 20+ sheets (scalability edge) | Large dashboard with more sheets than fit in a reasonable walkthrough length | Apply the 20+ tier of the sheet-count rule (Output format): walk the first 7 sheets by spatial priority (KPI band first, then the rest in spatial order). State plainly: "This dashboard has [N] sheets. Walkthrough covers the 7 primary ones. [N-7] additional sheets are not shown; say 'extend to all sheets' or name specific ones to add." Do not emit a 20-section walkthrough; it exceeds a reasonable meeting-prep length regardless of audience. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Tool missing on this build, tool error, or output without sheet names | Use rung 2 of data app detection (the step 3 `get-xml` (`kind: worksheet`) reads) and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (Partial line); never call them empty. |
| An extension is listed but its sheet can't be matched to a sheet name | Extension list names an object this run can't find | Name it in the data app line as "sheet not identified", and treat every shelf-less sheet on the dashboard as not checked for the KPI, headline and structural-statement rules (Partial line). |
| A sheet's XML has no fields on any shelf, and the extension list was available and doesn't name it | Ordinary sheet with nothing on it | Treat it as a normal sheet with nothing on it; the usual KPI, headline and speaker-note rules apply. |

## Output format

1. **Dashboard and audience confirmed.** One sentence. When data apps or extensions were found, add the data app line (`skill-expertise/data_apps.md`, What to tell the user).
2. **30-second elevator.** One paragraph. The headline a stakeholder would remember if they heard nothing else. Names the headline chart (Workflow step 5).
3. **Numbered walkthrough order.** In spatial order (Workflow step 5). Each entry: what to point at, what question it answers, where to pause. **Sheet-count rule (locked):**
   - 1 sheet: talking points instead of a walkthrough (HC-4).
   - 2-8 sheets: one beat per sheet.
   - 9-19 sheets: 2-3 clusters by dashboard zone proximity in spatial order (or by topic when zones are mixed); name each cluster and summarize it as one beat.
   - 20+ sheets: the first 7 sheets by spatial priority (KPI band first, then spatial order), then offer to extend.
   Audience caps still apply on top of this rule (Executive: the headline chart plus at most 3 supporting sheets).
4. **Speaker notes per sheet.** What the data shows structurally (not interpretively, per HC-3), what to say, what to anticipate. A data app sheet gets no structural statement (no chart type, fields or mark type): say it is a data app (custom extension) whose content isn't readable from the workbook, and leave an author placeholder for what to say.
5. **Likely stakeholder questions.** Three, each tied to the data point that answers it, on a named sheet. A data app sheet is never named as the sheet that answers a question.
6. **Closer.** One audience-appropriate closer from `script-templates.md` (Closer patterns), with the author placeholders left for the author to fill.
7. **Opt-in file save.** Offer `.md` or `.txt` save of the full script (Workflow step 7). Default save location is the user's Downloads folder unless the author names a different path. Two-tier delivery per portfolio convention.

**Chat skeleton** (the saved file uses the same sections, per `script-templates.md`):

```
Dashboard and audience: {dashboard_name}, {profile} voice{ (mapped from "...")}.

30-second elevator ({N} words). {elevator paragraph naming the headline chart}

Walkthrough order:
1. {Sheet or cluster name}. {what to point at}. Answers: {structural question}. Pause: {yes/no}.
2. ...
{9-19 sheets: "Cluster: {cluster name} ({sheet_a}, {sheet_b}, {sheet_c}). {one beat}"}
{20+ sheets: "Covers 7 of {N} sheets. Say 'extend to all sheets' to add the rest."}

Speaker notes:
- {Sheet name}: {structural statement}. Say: {...}. Anticipate: {...}.

Likely stakeholder questions:
1. Q: {question} → {sheet name}. Data point: {data point}.
2. ...
3. ...

Closer. {audience closer with author placeholders}

File save: .md, .txt, or chat only?
```

**Compact outline (optional).** When the author or a downstream skill (for example `workbook-summary-onepager`) asks for machine-readable output, add this block after the script. Consumers are not confirmed; offer it as-is.

```yaml
schema: walkthrough_outline/1
dashboard: "{dashboard_name}"
audience: "{profile}"
headline_chart: "{sheet_name}"
sheet_order: ["{sheet_1}", "{sheet_2}"]
questions:
  - question: "{question}"
    sheet: "{sheet_name}"
    data_point: "{data point}"
```

## Validation Gate

- **V1.** Audience is one of the four locked profiles.
- **V2.** Dashboard is named explicitly.
- **V3.** Walkthrough names structure, not conclusions (HC-3).
- **V4.** 30-second elevator is actually at or under 30 seconds spoken (roughly 75 words).
- **V5.** Three stakeholder questions, each tied to a specific data point.
- **V6.** No URLs pasted.
- **V7.** If dashboard has one sheet, verdict is a talking-points list, not a walkthrough (HC-4).
- **V8.** Voice consistency across the entire output. Every section (elevator, walkthrough order, speaker notes, likely-questions, closer) uses the declared audience voice. No sentence in an executive-voice run contains analyst-level jargon (e.g., named LODs, aggregation syntax). No sentence in an external-voice run assumes internal product knowledge. If any section drifts from the declared voice, revise before shipping.
- **V9.** Every sheet named in the walkthrough, speaker notes or questions exists on the target dashboard (check against the zone-to-sheet mapping).
- **V10.** Every likely question names a sheet on the dashboard. A question the dashboard cannot answer says so plainly instead of naming a sheet.

## Anti-patterns

- Fabricating what the data shows ("revenue is strong"). Only name structure.
- Walking through sheets in XML order rather than spatial order on the dashboard.
- Running audience voice on an ad-hoc audience ("the people in the room") rather than the locked four.
- Generating a walkthrough for a one-sheet dashboard. Say so and give talking points instead.
- Mixing audience voices in a single run.
- Calling a data app sheet empty or simple, writing a chart-type statement for it, or guessing what it shows or how it renders (`skill-expertise/data_apps.md`).

## Composability

Standalone-safe. Every route optional.

| Situation | Route target (if installed) | Manual fallback |
|---|---|---|
| Author wants a metric dictionary alongside | `data-scribe` | Author documents field meanings in the appendix of their notes manually |
| Author wants the handoff onepager | `workbook-summary-onepager` | Author composes a one-page summary from the walkthrough's elevator + section headlines |
| Author wants design critique first | `viz-critique-pro-studio` | Author reviews the dashboard against their team's design standard before presenting |

## Standalone use

If no downstream skill is available, the walkthrough script is self-contained. The author can present with just this skill's output.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before any rule judges a sheet: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (KPI, headline and structural-statement rules), keep what still works (names, titles, captions, spatial order, clusters), say what wasn't checked, and never guess. Data app sheets skipped by design don't make the run Partial; content-not-readable sheets do.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

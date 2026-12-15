# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the C1-C6 rubric, a data app sheet looks empty: no pills, no filters, no calcs, so it would score as Simple or be skipped as an empty sheet and routed to cleanup. This file says how to find these sheets, what changes in each section and in the scoring, and what to tell the author. The rule behind all of it: describe a data app sheet as "a data app (custom extension); its content isn't readable from the workbook", never as empty or simple, and never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Workflow step 1. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the step 4 `get-xml` (`kind: worksheet`) reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the HC-3 short-circuit fires (step 2), only rung 1 is used: the short-circuit counts sheets and makes no judgment about their content.

***

## What changes for these sheets

| Step or check | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| HC-3 short-circuit (sheet and calc counts) | Still counted as a sheet. | Still counted. |
| Section 1 Headline | Still done. | Still done. |
| Section 2 Primary dashboards | Still done. The dashboard's sheet count includes the app sheet; the "Answers X" phrase comes from the other sheets' shelves and never from the app. A dashboard with a dashboard extension adds "has a dashboard extension". | Still done; the sheet is described as content not readable, not empty. |
| Section 3 Data sources, Section 4 Calc complexity tiers | Still done (field list and calc text). | Still done. |
| C1-C6 scoring (Section 5 top-10, Complexity-score mode, buckets) | Not applicable: excluded from scores, the top-10, tie-breaks and buckets. Don't call `get-summary-data` on a sheet rung 1 named. In Complexity-score mode, listed as not scored. | Unscored ("content not readable"), counted with the unscored sheets. |
| Section 6 Where to start reading | Never named as a simple sheet or as the place to read calcs, since its logic isn't readable. | Same. |
| Section 7 Known issues | Default names and hidden flags still checked. Not flagged as an orphan, empty sheet or broken reference; the Data apps line names it instead. | Not flagged as empty; named on the Data apps line. |
| Empty sheets edge case (N/A, worksheet-cleanup route) | Never empty, never N/A, never routed to worksheet-cleanup. | Same. |
| Section 8 Optional handoffs | Still done. A worksheet-cleanup handoff never includes these sheets. | Same. |

Sheet names, hidden status and dashboard membership are unaffected.

**Counting.** Data app sheets are skipped by design: they are not unscored, don't make the run partial, and are left out of "[N] of [M] sheets scored". In Complexity-score mode they get their own count in the header, and V10 adds them: ranked + unscored + N/A (empty) + data app sheets = worksheet count. "Content not readable" sheets are unscored and do count toward "[N] of [M] sheets scored".

***

## What to tell the author

One line, placed under the Section 5 top-10 in Orient mode, and under the header in Complexity-score mode, when the run found data apps, dashboard extensions or content-not-readable sheets:

`Not scored: "{sheet}", "{sheet}" ({from the workbook's extension list | possible, from sheet contents}). Each is a data app (custom extension); its content isn't readable from the workbook.`

Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` An extension whose sheet can't be matched is named as "sheet not identified". When detection couldn't tell: `Unscored: "{sheet}" has no fields on any shelf (content not readable); it may be a data app.` In the HC-3 short-circuit, add the same line after the summary.

In Complexity-score mode, each data app sheet gets one list line after the scored sheets: `- {Sheet name}, not scored: a data app (custom extension); its content isn't readable from the workbook`.

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields.
- Never give a data app sheet a complexity score, a tier or a chart-type judgment, and never route it to worksheet-cleanup.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

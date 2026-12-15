# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the rules that read sheets, a data app looks like an empty sheet, so a walkthrough could call it blank, pick it as a KPI tile, or invent a chart-type statement for it. This file says how to find these sheets, which rules change for them, and what to tell the author. The rule behind all of it: present what the workbook holds, and never guess what an app shows or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Workflow step 1a. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the step 3 `get-xml` (`kind: worksheet`) reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. A dashboard zone whose XML refers to an extension in the same way is a **possible dashboard extension**.
3. **Can't tell.** If neither rung settles it, a sheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty. (A sheet whose read failed is handled by the existing "`get-xml` (`kind: worksheet`) fails" row in Error Handling.)

***

## What changes for these sheets

| Step or rule | Data app sheet, dashboard extension, or possible one | Content not readable |
|---|---|---|
| Step 3 reads: title, caption, tooltip template, filters | Still done. Use whatever the worksheet XML holds. | Still done. |
| Step 4: KPI sheet detection | Not applicable: data app. Never a KPI sheet. | Not checked. Never a KPI sheet. |
| Step 5: spatial order, KPI band, clusters (9-19 sheets), show/hide and sheet-swap beats | Still done. Zone positions are in the dashboard XML; the app keeps its beat in order. | Still done. |
| Step 5: headline chart | Not a candidate. Skip to the next zone; if none is left, the elevator leaves an author placeholder for the headline. | Not checked. Not a candidate. |
| Sheet-count rule and HC-4 single-view verdict | Still done. Data app sheets count as sheets. A one-sheet dashboard whose sheet is a data app gets talking points with the data app note. | Still done. |
| Section 4: speaker notes (per-sheet structural statement; Analyst methodology beat) | Not applicable: no chart type, fields, aggregation or mark type is stated. The note says it is a data app (custom extension) whose content isn't readable from the workbook, then `Say: [author: what this app shows]`. | Same, with "content not readable" in place of "data app". |
| Section 5: likely questions (V5, V10) | The app is never the sheet that answers a question. A question only the app might answer says "not confirmed from the workbook; check data app "{sheet}" before the meeting". | Same. |
| `capture-window-screenshot` | Still used only to confirm on-canvas order. It may show the app, but it is never used to describe what the app shows. | Same. |
| V9 sheet names | Still done. The app is named by its sheet name. | Still done. |

Rules skipped on data app sheets are not applicable by design, so they don't make the run Partial. "Content not readable" sheets go on the Partial line, because the skill genuinely couldn't evaluate them.

***

## What to tell the author

One plain sentence after the first line (Dashboard and audience), only when data apps or extensions were found on the target:

`Data app "{sheet}" is a custom extension; its content isn't readable from the workbook, so its speaker notes leave a placeholder for you.`

List several as `Data apps "{sheet}", "{sheet}" are custom extensions; ...`. Use "possible data app" when it was found from sheet contents. Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` Add an unmatched extension as `"{extension}" (sheet not identified)`. A content-not-readable sheet reads `"{sheet}": content not readable (may be a data app or an unfinished sheet).`

Only if the author says they will present from Tableau Server or Cloud, add one line: open the published dashboard in a browser before the meeting and confirm each app shows (thumbnails don't show apps). As of 2026-12-15, packaged extensions are a Tableau Cloud beta and don't work on Tableau Server. Never say how an app will look there; for full publish checks, route to `publish-readiness`.

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields.
- Never write a chart-type, field or mark-type statement for a data app, or make it the headline chart or a KPI sheet.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

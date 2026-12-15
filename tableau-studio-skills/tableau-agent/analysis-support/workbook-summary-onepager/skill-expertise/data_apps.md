# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To a summary that counts fields on worksheets, a data app sheet looks empty and the metrics it uses look unused. This file says how to find these sheets, which parts of the onepager change for them, and what to tell the reader. The rule behind all of it: describe what the workbook holds, and never guess what an app shows or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0a, right after `get-sheets`. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet entries in the Phase 2 `get-xml` (`kind: none`) read. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. On the tiny-workbook fast path there is no such read, so skip this rung.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty. On the tiny-workbook fast path with rung 1 failed, list the sheet by name and say nothing about its content.

In technical wording, the data app line says how they were found: "from the workbook's extension list", "from sheet contents", or "could not be confirmed".

***

## What changes for these sheets

| Part of the onepager | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Workbook fingerprint (Phase 1) | Still done. A data app sheet is a sheet; its name is in the fingerprint. | Still done. |
| Section 1: What this workbook shows | Still done. About text zones and dashboard titles live in the dashboard XML. Text inside an app or dashboard extension isn't read. | Still done. |
| Section 2: ranking by worksheet usage, and the primary-datasource pick | Not applicable: data app (no shelf fields to read). The sheet isn't counted, and the data app line says the ranking doesn't count metrics the app uses. A `calc_documentation/1` handoff ranking is used as given. A metric is never called unused or minor because only an app may use it. | Not checked. Not counted; the sheet goes on the Partial line. |
| Section 2: review-before-handoff note (dashboard calc with no `//` comment) | Still done for calcs found on other sheets. Use inside the app can't be confirmed, so the app sheet adds nothing to this note. | Same, and the sheet goes on the Partial line. |
| Section 3: Data sources used | Still done. The data source an app reads is listed like any other. | Still done. |
| Section 4: Dashboards included (titles, captions, placeholder flags, hidden) | Still done, including dashboard membership. A dashboard with a dashboard extension gets "has a dashboard extension" in its notes. In a worksheet-only list, the sheet reads "{name} (data app)". | Still done. In a worksheet-only list, the sheet reads "{name} (content not readable)". |
| Section 5: Known limitations | Still done for worksheet captions and dashboard text zones the XML holds. Text inside the app isn't read. | Still done. |
| V5 Inventory Match | Still done. Data app sheets and extension dashboards count like any other sheet or dashboard. | Still done. |

Parts skipped on data app sheets are not applicable by design, so they don't make the run Partial. "Content not readable" sheets go on the Partial line, because the skill genuinely couldn't evaluate them.

***

## What to tell the user

One plain line in Tier A, right after Section 4 (and in Tier B under the Section 4 table), only when data apps or extensions were found:

`Data apps: "{sheet}", "{sheet}" are custom extensions; their content isn't readable from the workbook, so Section 2 doesn't count metrics they use.`

Use "possible data apps" when they were found from sheet contents. Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` Add an unmatched extension as `"{extension}" (sheet not identified)`. A content-not-readable sheet reads `"{sheet}": content not readable (may be a data app or an unfinished sheet).`

How an app looks on Tableau Server or Cloud is out of scope for this summary. If the reader asks, route to `publish-readiness` (manual: publish, then open the workbook in a browser; thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields.
- Never say an app or extension will be blank, broken or fine after publish.
- Never describe what an app shows beyond its sheet name, title and caption.
- Never open, read or edit extension or package files. This skill is read-only.

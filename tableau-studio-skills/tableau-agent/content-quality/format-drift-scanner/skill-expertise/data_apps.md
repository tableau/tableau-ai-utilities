# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The numbers, dates and fonts a viewer sees inside an app are drawn by the app from its own files, so they are not in the workbook XML this skill reads, and a data app sheet has no measure placements or date pills to compare. Its worksheet title and the dashboard's own text objects are still in the XML and are still checked. This file says how to find these sheets, what changes for them, and what to tell the user. The rule behind all of it: never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0a. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use each worksheet's `get-xml` (`kind: worksheet`) read from Phase 1. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Rule or step | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Phase 1 inventory, `placement_counts` | Any measure placement or date pill the XML shows on the sheet is left out of the inventory, comparisons and HC#11 baselines (the app may not use the workbook's formats). Its title and text elements are inventoried. | Title and text elements inventoried. |
| F-CURRENCY-01, F-DECIMAL-02, F-SEPARATOR-04, F-NEGATIVE-07 | Not applicable: data app. | Not checked. |
| F-DATE-03 Date-Format Mismatch | Not applicable: data app. | Not checked. |
| F-FONT-FAMILY-05, F-FONT-SIZE-06 | Still checked on the worksheet title and any text element the XML holds. Fonts inside the app are not scanned. | Still checked on what the XML holds. |
| Dashboard text objects (on a dashboard with a dashboard extension or a data app sheet) | Still checked. The extension zone is not a text object. | Still checked. |
| HC#12 rationale text | Captions and titles the XML holds still count. Text inside an app never counts. | Same. |
| Early-exit ("no formattable elements") | A workbook whose only content is data apps is not "no formattable elements": say the formats live inside the apps. | Same. |
| Verdict, `unscanned_placements`, V1 | Not applicable by design: not in `unscanned_placements`, doesn't make the run Partial. | The run is Partial. The sheet is named in the report and the handoff `notes` (no placement is invented for it). |

***

## What to tell the user

- **Mode A**, one line after the Findings line (the one line allowed past the 9-line ceiling; omit when there are none):
  `Not scanned: formats inside data app "{sheet}", "{sheet}" (they live in the app, not the workbook). Their titles were checked.`
  Add `dashboard extension on "{dashboard}"`, `"{sheet}" (content not readable)`, or `extension "{name}" (sheet not identified)` the same way. If found from sheet contents, add `(found from sheet contents)`.
- **Mode B**, the same text as a `**Data apps:**` line under the header, and in the handoff's top-level `notes`.
- **Verdict:** `Ready to publish` covers the workbook's own formats only. When data apps exist, the Next line says how an app renders after publishing isn't checked here: suggest publish-readiness, or, if it isn't installed, open the published workbook in a browser and check each app (thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never compare a data app's numbers, dates or fonts, or use them as a baseline.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files.

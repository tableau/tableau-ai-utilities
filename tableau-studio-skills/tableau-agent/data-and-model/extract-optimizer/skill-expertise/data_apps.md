# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To this skill's sheet reads, a data app sheet looks empty: it places no fields and uses no filters. So D3 would call the fields the app uses "never placed" and suggest hiding them, and D2 and D4 would compare it with the other sheets as if it had nothing on it. Hiding fields, aggregating or filtering the extract can then take data away from the app. This file says how to find these sheets first, how each dimension changes, and what to tell the user. The rule behind all of it: never guess what an app uses or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in the Phase 1 batch. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 1 `get-xml` (`kind: worksheet`) reads. Include any sheet whose data source can't be told from `get-sheets`, so a data app sheet isn't skipped. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. Handle it exactly like a data app sheet.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the extension list was available and doesn't name a shelf-less sheet, that sheet is a normal sheet with nothing on it, and the usual rules apply.

**Which data source an app reads.** If the extension list or the sheet's XML names the data source the app reads, apply the data app line below to that data source only. If it doesn't, apply it to every data source this run audits. A dashboard extension can read data from the sheets on its dashboard, so apply the same line, naming the dashboard, to those sheets' data sources.

***

## What changes for these sheets

| Check | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Phase 1b Extract Settings | Still read. | Still read. |
| D1 Incremental Refresh Key | Still done. It reads the extract settings and the key field, not shelves. | Still done. |
| D2 Aggregation | Not applicable to the sheet itself: left out of the every-sheet dimension comparison. If the app reads this data source, the finding adds the data app line ("check the app before aggregating"). | Counts as a sheet not read: D2 partial. |
| D3 Hidden-Field Pruning | Not applicable to the sheet itself: it adds no placements. If the app reads this data source, every candidate carries the data app line ("check the app before hiding"), never just "unused". | Counts as a sheet not read: D3 partial, and no field is called unused on the strength of the other sheets. |
| D4 Filter-at-Extract | Not applicable to the sheet itself: left out of the every-sheet filter comparison. If the app reads this data source, the finding adds the data app line ("check the app before filtering"): an extract filter removes rows for the app too. | Counts as a sheet not read: D4 partial. |
| V4 Evidence re-check | "Every sheet" means every sheet except data app sheets. | Partial, as above. |

Still done for every sheet: sheet names and the data source each sheet uses.

**Coverage.** Leaving a data app sheet out of D2 and D4 is by design. It doesn't make a dimension partial and isn't listed under Not Quantified. A "content not readable" sheet is handled like a sheet whose read failed (SKILL.md Error Handling): the dimensions that needed it are partial and go under Not Quantified with the reason "content of sheet "{sheet}" not readable".

***

## What to tell the user

Summary, one line, only when data apps or extensions are found:

`- **Data apps:** "{sheet}", "{sheet}" ({from the workbook's extension list | possible, from sheet contents}). They were left out of the every-sheet checks. Changes to {data source | every data source} may affect them.`

Add `"{dashboard}" has a dashboard extension.` when one is found, and name an extension whose sheet can't be matched as "sheet not identified".

The data app line, on each D2, D3 or D4 finding for a data source an app reads:

`- Data app: may be used by data app "{sheet}"; check the app before {aggregating | hiding | filtering}.`

For D3, the fix also says: "Check which fields the app uses before using Hide All Unused Fields; otherwise hide fields one by one (right-click the field > Hide)."

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never call a field unused, or recommend hiding it, aggregating or filtering the extract, for a data source a data app may read without the data app line.
- Never say an app or extension will be blank, broken or fine after publish or after an extract change.
- Never open, read or edit extension or package files. This skill is advisory only.

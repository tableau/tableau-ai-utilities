# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The app reads its data through the extension, so a calc it uses can sit on no shelf anywhere in the workbook XML. To the sheet-usage read, that calc looks like it is on no sheet, and it could land on the dead-calc list. This file says how to find these sheets, what changes for the documentation, and what to tell the user. The rule behind all of it: never call a calc dead when a data app may use it, and never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address and which data source it reads. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 1 `get-xml` (`kind: worksheet`) reads (or the whole-workbook `get-xml` read, on 30+ worksheets). A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

**Which data source.** If the extension list or the app sheet's XML names the data source the app reads, the usage change below applies to that data source only. If not, it applies to every data source in the workbook.

***

## What changes for these sheets

| Dimension or output | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Formula, Fields referenced | Still done (formula only). | Still done. |
| Reference graph (uses, used by, dependents, graph shape, CD-CYCLE-01) | Still done (formula only). | Still done. |
| Aggregation context | Still done. | Still done. |
| Author caption, author annotation | Still done. | Still done. |
| Sheet usage (On sheets) | Not applicable: the app sheet has no shelf fields, so it is never listed as a sheet the calc is on. A calc in the app's data source that is on no other sheet shows "not on any shelf; usage not confirmed (may be used by data app "X")". | Not checked for that sheet. A calc with no other sheet adds "usage not confirmed ("X" content not readable)". |
| Dashboard usage (On dashboards) | Still done (dashboard filters and parameters). | Still done. |
| Dead calcs | A calc in the app's data source, used by no calc and on no sheet or dashboard, is not dead. It goes on the usage-not-confirmed list. | Not dead. It goes on the usage-not-confirmed list, and the dead-calc line is marked partial. |
| Top 3 most-referenced | Still done. The sheet count counts shelf use only. | Still done. |

Sheet names, dashboard membership and the calc count are unaffected. A calc that is on another sheet's shelf, on a dashboard or used by another calc is documented as usual.

**Counting.** Usage-not-confirmed calcs because of a data app don't make the dead-calc list partial, because the skill skipped them by design. Usage-not-confirmed calcs because a sheet's content isn't readable do: the dead-calc line shows "(partial: some sheets unreadable)".

***

## What to tell the user

One line in Tier A, right under the Dead calcs line, when the run found data apps, dashboard extensions or content-not-readable sheets:

`Data apps: "{sheet}", "{sheet}" ({from the workbook's extension list | possible, from sheet contents}). Their content isn't readable from the workbook, so {N} calcs are usage not confirmed (may be used by data app "{sheet}"), not dead. Check the app before deleting any of them.`

Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` An extension whose sheet can't be matched is named as "sheet not identified". When detection couldn't tell: `Data apps: could not be confirmed. "{sheet}" has no fields on any shelf, so {N} calcs are usage not confirmed.`

In Tier B, the header carries the same Data apps line, and each affected calc's On sheets line carries its "usage not confirmed" note.

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never put a calc a data app may use on the dead-calc list.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

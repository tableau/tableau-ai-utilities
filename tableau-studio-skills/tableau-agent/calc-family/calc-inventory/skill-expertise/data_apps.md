# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. An app or extension can read calcs from its data source without placing them on any shelf, so `search-workbook-fields` finds no placement and the Phase 3 checks would call those calcs `unused` and list them as cleanup candidates. Deleting one could break the app. This file says how to find data apps before any calc is flagged, how the usage flag changes, and what to tell the user. The rule behind all of it: a calc a data app may use is never called unused, and never guessed about.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 2b, before Phase 3. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 3c whole-workbook `get-xml` (`kind: none`) read, which holds every worksheet's XML. Make that read whenever any calc is still an unused candidate, as Phase 3c already does. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. Handle it exactly like a data app sheet.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the extension list was available and doesn't name a shelf-less sheet, that sheet is a normal sheet with nothing on it, and the usual rules apply.

**Which data source an app reads.** If the extension list or the sheet's XML names the data source the app reads, the rule below applies only when that is this run's data source. If it doesn't, apply it to this run's data source. A dashboard extension can read data from the sheets on its dashboard, so apply the same rule, naming the dashboard, when any of those sheets uses this run's data source (or when that can't be told).

***

## What changes

| Check | Data app found (data app sheet, possible data app sheet, or dashboard extension) | Content not readable |
|---|---|---|
| Phases 1-2: enumeration, type, formula, reference graph | Still done. Calcs come from the data source, not from sheets. | Still done. |
| Phase 3a `usage.shelf_placements` | Still done. A data app sheet adds no placements, and none are guessed. | Still done. |
| Phase 3b `usage.dashboards` | Still done. | Still done. |
| Phase 3c workbook XML check | Still done. A hit still makes the calc `low_usage` with a note naming where it was found. | Still done. |
| `usage.flag: unused` | Not applicable. A calc that would otherwise be `unused` is `low_usage` with `notes: "usage not confirmed (may be used by data app "X")"`. It is not in `unused_calcs` or the Unused list. The locked schema has no "not confirmed" value, so `low_usage` plus the note is the record. | The calc stays `unused`, with `notes: "usage by sheet "X" not checked (content not readable)"`. Title the chat list "Possibly unused (content of sheet "X" not readable)". |
| Phases 4-5: style and perf flags, complexity | Still done (formula-based). | Still done. |

**Coverage.** Data apps are not a gap in this run. They don't add a Partial line and don't set `usage_metadata_available: false`. A "content not readable" sheet does add the Partial line: `not checked: usage by sheet "{sheet}" (content not readable)`.

***

## What to tell the user

One line under the Summary, only when data apps or extensions are found:

`Data apps: "{sheet}", "{sheet}". {K} calcs with no other use are shown as "Usage not confirmed" instead of unused, because a data app may use them.`

Add `"{dashboard}" has a dashboard extension.` when one is found, and name an extension whose sheet can't be matched as "sheet not identified".

In the table, those calcs' Usage column reads `Usage not confirmed (data app "{sheet}")`. In Summary mode's count-by-usage table, count them on their own "usage not confirmed" row. In the handoff `notes`, add one line naming the data apps and how they were found (extension list, sheet contents, or could not be confirmed).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never flag a calc `unused`, or list it as a cleanup candidate, when a data app may read its data source.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

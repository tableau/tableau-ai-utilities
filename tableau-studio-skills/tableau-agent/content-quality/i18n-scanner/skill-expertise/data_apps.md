# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The text a viewer sees inside an app (headings, labels, buttons, hover text) and the way it formats numbers and dates come from the app's own files, not the workbook XML, so this skill can't inventory or translate them. What the workbook does hold for these sheets (sheet title, caption, any tooltip text in the XML, and every field, alias, parameter, calc and format string in the data source) is still scanned. This file says how to find these sheets, what changes for them, and what to tell the user. The rule behind all of it: never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in the Phase 0 batch. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet XML this skill already reads (the Phase 0 `get-xml` (`kind: none`) read, or `get-xml` (`kind: worksheet`) in Phase 1). A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Check | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Phase 1: worksheet titles and captions | Still inventoried. | Still inventoried. |
| Phase 1: worksheet tooltips | Inventoried for any tooltip text the XML holds. Hover text the app draws itself is not scanned, and that is not a reason for UNSCANNED-TOOLTIPS. | Inventoried for what the XML holds. |
| Phase 1: dashboard titles and text objects | Still inventoried, including on a dashboard with a dashboard extension. Text inside the extension zone is not scanned. | Still inventoried. |
| Phase 1: field captions, member aliases, parameter names and labels, calc string literals, custom number and date format strings | Still inventoried and matched. They live in the data source, not the sheet. | Still inventoried and matched. |
| Text, number formats and date formats inside the app | Not applicable: "not scanned: text inside data app X". | Not checked: listed under UNSCANNED. |
| Phase 2: Critical and Warning patterns | Run on the inventoried strings above only. | Same. |
| Phase 2 Info: English-only text in a scratch-sheet title | Not applied. A data app sheet is often published as its own tab; it is never a scratch sheet. Other title patterns still apply; if none match, the default Info tier. | Not applied (it may be a data app). Default Info tier. |
| Phase 2: Workbook Locale check | Still checked. Never say whether an app follows the Workbook Locale. | Still checked. |
| Hard Constraint 6: Blank-workbook floor | App text isn't counted. If the floor would decline, say the count may be low because the apps' text lives in the apps, and offer scan anyway. | Same. |
| Phase 3.5 coverage check, `unscanned` and `partial` in the handoff YAML | Covered by its CSV rows or by the Data apps line, never by "No user-facing text". Not UNSCANNED; doesn't make the run partial. | Listed under UNSCANNED; the run is partial. |

***

## What to tell the user

- **Findings report Summary and the Phase 5 chat summary**, one line (omit when there are none):
  `Data apps: not scanned: text inside data app "{sheet}", "{sheet}" (it lives in the app, not the workbook). Found from {the workbook's extension list | sheet contents}.`
  Add a dashboard extension the same way: `text inside the dashboard extension on "{dashboard}"`. An extension whose sheet can't be matched: `extension "{name}": sheet not identified`. If detection couldn't confirm: `Data apps: could not be confirmed; sheets with no shelf fields are listed under UNSCANNED.`
- **UNSCANNED Sections**, for each content not readable sheet: `"{sheet}": content not readable (no fields on its shelves, and data apps could not be confirmed). Title and caption inventoried; any text inside it was not.`
- **Translator handoff:** strings shown inside an app aren't in the CSV. The app's own text has to be localized where the app is built.

This skill doesn't judge publishing or rendering, so it adds no Tableau Cloud notes for apps. If the user asks whether an app will work after publishing, suggest publish-readiness; if it isn't installed, the manual step is to open the published workbook in a browser and check each app (thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields, and never list it under "No user-facing text".
- Never say an app or extension will be blank, broken or fine after publish, or that its text or formats will follow the Workbook Locale.
- Never put guessed app strings in the CSV (Hard Constraint 9).
- Never open, read or edit extension or package files.

# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The words a viewer sees inside an app (headings, labels, buttons, hover text) are drawn by the app from its own files, so they are not in the workbook XML this skill reads. What the XML does hold for these sheets (the sheet name, title and caption, and the dashboard's own title and text objects) is still checked. This file says how to find these sheets, what changes for them, and what to tell the user. The rule behind all of it: never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Step 2.5 with `get-sheets`. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet XML this skill already reads in Step 3 (the whole-workbook `get-xml` (`kind: none`) read, or `get-xml` (`kind: worksheet`) per sheet in Tier 1). A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Step 1 category or Step 4 check | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Worksheet titles and captions | Still checked. | Still checked. |
| Dashboard titles, captions and text objects (including a dashboard with a dashboard extension or a data app sheet on it) | Still checked. Text inside the extension zone is not scanned. | Still checked. |
| Tooltip markup, annotations | Checked for any tooltip or annotation text the XML holds. Hover text the app draws itself is not scanned. | Checked for what the XML holds. |
| Field aliases, member aliases, calc names, parameter names and labels | Still checked. They live in the data source, not the sheet. | Still checked. |
| Text inside the app or extension | Not applicable: "not scanned: text inside data app X". | Not checked: listed in Not Scanned as content not readable. |
| Dictionary, capitalization drift, typography and whitespace | Run on the extracted strings above only. App text never counts toward a capitalization baseline. | Same. |
| Sheets scanned count, Mandatory verification item 3 | Counts as scanned (its title and caption were read). Its "text inside data app" line is not applicable and doesn't make the run partial. | Counts as scanned for its title and caption. Its Not Scanned line is a real gap: the run is partial. |

***

## What to tell the user

- **Header** (only when apps or extensions were found, or detection couldn't confirm): `Data apps: {N} (from the workbook's extension list)`, `Data apps: {N} possible (from sheet contents)`, or `Data apps: could not be confirmed`.
- **Not Scanned**, one line per app or extension:
  - `- Text inside data app "{sheet}": not scanned (it lives in the app, not the workbook). Title and caption scanned.`
  - `- Text inside the dashboard extension on "{dashboard}": not scanned (it lives in the extension, not the workbook).`
  - `- "{sheet}": content not readable. Title and caption scanned; any text inside it was not.`
  - `- Extension "{name}": sheet not identified. Text inside it not scanned.`
- **Compact chat summary:** one line, `Not scanned: text inside data app "{sheet}", "{sheet}".`

This skill doesn't judge publishing or rendering, so it adds no Tableau Cloud notes for apps. If the user asks whether an app will work after publishing, suggest publish-readiness; if it isn't installed, the manual step is to open the published workbook in a browser and check each app (thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. In a Tier 2 disk parse, read only the `.twb`.
- Never spellcheck app text read from a screenshot or guessed. Screenshots are never a text source in this skill.

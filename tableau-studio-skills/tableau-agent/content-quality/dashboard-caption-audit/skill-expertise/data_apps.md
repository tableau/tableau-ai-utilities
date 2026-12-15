# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. Any heading, label or other text a viewer sees inside an app is drawn by the app from its own files, not stored in the workbook XML, so this skill can't read it. The sheet's name, title and caption, and the dashboard's own title and text objects, are still in the XML and are still audited. The risk is treating an app or extension zone as a blank or empty text object. This file says how to find these sheets, what changes for them, and what to tell the user. The rule behind all of it: never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet XML this skill already reads in Phase 1 (the whole-workbook `get-xml` (`kind: none`) read, or `get-xml` (`kind: worksheet`) per placed worksheet). A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Rule or step | Data app sheet, possible data app sheet, or dashboard with a dashboard extension | Content not readable |
|---|---|---|
| DC-TITLE-01 Dashboard-Title-Missing | Still checked. | Still checked. |
| DC-CAPTION-02 Dashboard-Caption-Missing | Still checked on text zones only. An extension zone or a zone holding a data app sheet is not a text zone: it neither satisfies nor fires this rule. | Same. |
| DC-WS-TITLE-03 Worksheet-Title-Missing | Still checked. If it fires, add "(data app; any heading inside the app isn't readable)" to the finding. | Still checked. |
| DC-WS-CAPTION-04 Worksheet-Caption-Missing | Still checked. | Still checked. |
| DC-TEXT-EMPTY-05 Text-Object-Empty | Not applicable to an extension zone or a zone holding a data app sheet. They are valid zones, never empty text objects. Text objects elsewhere on the dashboard are still checked. | Same. |
| DC-DEFAULT-NAME-06 Default-Name | Still checked. A data app sheet named "Sheet 4" still has a default name. | Still checked. |
| DC-DEVICE-07 Device-Layout-Inheritance-Duplicate | Still checked. | Still checked. |
| DC-TITLE-08 Placeholder-Title-Text | Still checked. | Still checked. |
| Text inside the app or extension | Not applicable: "not scanned: text inside data app X". | Not checked: "content not readable". |
| V5 Count Reconciliation (b), UNSCANNED | Counts as walked: its title and caption were read. Never UNSCANNED for being a data app; doesn't make the run partial. | Counts as walked. None of the 8 rules reads shelf content, so it is not UNSCANNED either; it is named on the Data apps line. |

***

## What to tell the user

- **Tier A**, one line after the "Dashboards audited" line (omit when there are none):
  `Data apps: "{sheet}" on {Dashboard}; dashboard extension on {Dashboard}. Their titles and captions were checked; text inside them was not.`
  Add `"{sheet}" (content not readable)` for rung 3 sheets, and `extension "{name}" (sheet not identified)` when an extension can't be matched. If apps were found from sheet contents, end the line with `(found from sheet contents)`.
- **Tier B**, the same line in the header block as `**Data apps:** {...}`, and in the handoff `notes` field.

This skill doesn't judge publishing or rendering, so it adds no Tableau Cloud notes for apps. If the user asks whether an app will work after publishing, suggest publish-readiness; if it isn't installed, the manual step is to open the published workbook in a browser and check each app (thumbnails don't show apps).

***

## Never

- Never call a data app sheet or an extension zone empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields or no text in the XML.
- Never say an app or extension will be blank, broken or fine after publish.
- Never use a screenshot of an app's own heading as a title or caption. Findings stay XML-only (V2).
- Never open, read or edit extension or package files.

# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The text a viewer sees inside an app, including its own hover text, is drawn by the app from its own files, not stored in the workbook XML. Rules that compare tooltips or captions with shelf fields (T4 pill count, T5 tooltip-field mismatch) would see a data app sheet as an empty view and misfire. The sheet's title and caption, and the dashboard's own title and text zones, are still in the XML and are still reviewed. This file says how to find these sheets, what changes for them, and what to tell the author. The rule behind all of it: never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Workflow step 1. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the `get-xml` (`kind: worksheet`) read from Workflow step 2. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Rule or step | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| T1 Uninformative measure labels | Checked on the title, caption and any tooltip or axis text the XML holds. | Same. |
| T2 Raw field names in tooltips | Checked on any tooltip template text the XML holds. Hover text the app draws itself is not scanned. | Same. |
| T3 Missing dashboard-level context caption | Still checked. An extension zone or a zone holding a data app sheet is not a caption or text zone: it neither satisfies nor fires T3. | Same. |
| T4 Missing worksheet caption on complex views | Not applicable: there are no Rows or Columns pills to count, so complexity can't be judged. | Not checked. |
| T5 Tooltip-field mismatch | Not applicable: with no shelf fields, every tooltip field reference would look stale, and the app may use fields this skill can't see. | Not checked. |
| T6 Placeholder text | Still checked on the title, caption and default sheet name ("Sheet 4" is still a default name). | Still checked. |
| Text inside the app or extension | Not applicable: "not scanned: text inside data app X". | Not checked. |
| "Dashboard has zero tooltip/caption surfaces" (Error Handling) | A data app sheet with no title or caption text doesn't make the dashboard empty. Say its text lives inside the app; don't treat the dashboard as having nothing written. | Same. |
| Verdict and Partial line | Skipped T4 and T5 are not applicable by design: they don't make the run partial and don't block "Reads well". | T4 and T5 not checked: the run is partial (no "Reads well"). |

***

## What to tell the author

- **Audit mode**, one line right after `Dashboard and audience:` (omit when there are none):
  `Data apps: "{sheet}", "{sheet}"{; dashboard extension on this dashboard}. Titles and captions reviewed; T4 and T5 don't apply; text inside the apps not scanned.`
  If found from sheet contents, add `(found from sheet contents)`. An extension whose sheet can't be matched: `extension "{name}" (sheet not identified)`.
- **Partial line** for content not readable sheets: `— Partial: {N} of {M} sheets read; not checked: T4, T5 on "{sheet}" (content not readable)`.
- **Rewrite-suggestions-only mode:** the same Data apps line once, at the top.

This skill doesn't judge publishing or rendering, so it adds no Tableau Cloud notes for apps. If the author asks whether an app will work after publishing, suggest publish-readiness; if it isn't installed, the manual step is to open the published workbook in a browser and check each app (thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never flag a data app's tooltip field references as stale, or judge its complexity, from empty shelves.
- Never propose rewrites for text inside an app, or say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files.

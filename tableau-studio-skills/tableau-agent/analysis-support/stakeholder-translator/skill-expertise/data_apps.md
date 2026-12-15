# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the rules that read sheets, a data app looks like an empty sheet: it has nothing on Rows and Columns, so it can pass for a KPI tile, and a dashboard built from apps can pass for a cover page. This file says how to find these sheets, which rules change for them, and what to tell the author. The rule behind all of it: translate what the workbook holds, and never guess what an app shows or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Workflow step 1a. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, read the worksheet XML: the worksheet entries in the `get-xml` (`kind: none`) read (make that read now if this run hasn't), or the `get-xml` (`kind: worksheet`) read for a worksheet target. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. A dashboard zone whose XML refers to an extension in the same way is a **possible dashboard extension**.
3. **Can't tell.** If neither rung settles it, a sheet whose XML shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Step or rule | Data app sheet, dashboard extension, or possible one | Content not readable |
|---|---|---|
| Step 1 target confirmation and Scope edge cases | Still done. A data app worksheet can be a worksheet target; translate its name, title and caption only. | Still done. |
| Detection rule: Jargon present (HC-4 already-plain verdict, V10) | Still done on the title, caption, label and tooltip text the XML holds. Text inside the app isn't in the workbook XML and isn't scanned; the verdict covers workbook text only. | Same. |
| Detection rule: Spatial priority | Still done. Zone positions are in the dashboard XML. | Still done. |
| Detection rule: KPI/BAN tile | Not applicable: data app. Nothing on Rows and Columns is how a data app looks, not a sign of a tile. | Not checked. Never counted as a tile. |
| Error Handling: splash / navigation page | Counted as a content zone, never as a text, image or placeholder zone. A dashboard built from data apps is not a cover page for that reason. | Not checked. Not counted either way; if the verdict depends on it, translate and say which sheet couldn't be read. |
| Error Handling: 15+ sheets | Still done. Data app sheets count as sheets. | Still done. |
| Section 2: What this answers | Describe it as a data app (custom extension) whose content isn't readable from the workbook. Its name, title and caption may be used. | Describe it by name only, as content not readable. |
| Section 3: What this does NOT answer | Still done from what the XML holds. A boundary never rests on the app being empty. | Same. |
| Section 4: follow-up questions (V5, V9) | The app is never cited as the sheet + data point. A question only the app might answer is marked not confirmed. | Same. |
| Section 5: headline chart and its tie-break | Not a candidate. If no other sheet is, say the headline chart can't be chosen from the workbook. | Not checked. Not a candidate. |
| Step 5 screenshot (`capture-window-screenshot`) | May show the app, but it is never used as data or to describe what the app shows. | Same. |
| Section 6: Desktop steps | Still done for titles, captions and tooltips the XML holds. Text inside the app isn't addressed. | Same. |

Rules skipped on data app sheets are not applicable by design, so they don't make the run Partial. "Content not readable" sheets go on the Partial line, because the skill genuinely couldn't evaluate them.

***

## What to tell the author

One plain sentence at the end of section 1, only when data apps or extensions were found on the target:

`Data app "{sheet}" is a custom extension; its content isn't readable from the workbook, so this translation doesn't describe what it shows.`

List several as `Data apps "{sheet}", "{sheet}" are custom extensions; ...`. Use "possible data app" when it was found from sheet contents. Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` Add an unmatched extension as `"{extension}" (sheet not identified)`. A content-not-readable sheet reads `"{sheet}": content not readable (may be a data app or an unfinished sheet).`

This skill doesn't discuss publishing. If the author asks how an app will look on Tableau Server or Cloud, don't guess: route to `publish-readiness` (manual: publish, then open the workbook in a browser; thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields.
- Never treat a data app sheet as a KPI tile, the headline chart, or cover-page filler.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

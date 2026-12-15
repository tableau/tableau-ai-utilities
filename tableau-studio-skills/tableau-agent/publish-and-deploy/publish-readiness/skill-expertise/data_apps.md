# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the shelf-based checks, a data app sheet looks empty. This file says how to find these sheets, which checks to skip, and what to tell the user. The rule behind all of it: never guess how an app or extension will render.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Workflow Step 1. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use each worksheet's `get-xml` (`kind: worksheet`) read from Step 3. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

The report header says how data apps were found, in plain words: "2 data apps (from the workbook's extension list)", "2 possible data apps (from sheet contents)", or "data apps could not be confirmed".

***

## What changes for these sheets

| Check | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| 1. Unused / Hidden Fields | Fields in the data source the app reads are "usage not confirmed (may be used by data app "X")", never unused. If the app's data source isn't known, apply this to every data source in the workbook. | Same, naming the sheet. |
| 2. Default / Unclear Names | Still checked. A data app sheet named "Sheet 4" still has a default name. | Still checked. |
| 3. Missing Titles | Still checked. | Still checked. |
| 4. Orphaned Scratch Sheets | Not a candidate. Data app sheets are often published as their own tab. | Not a candidate from emptiness. Only a scratch-pattern name makes it a candidate, at Low confidence, with "(content not readable)". |
| 5. Performance Risks (mark count, COUNTD placement) | Not applicable: data app. | Not checked. |
| 6. Calculation Hygiene (FIXED LOD context) | Not applicable: data app (no shelves to read). | Not checked. |
| 7. Naming Consistency | Still checked. | Still checked. |

Skipped checks on data app sheets go on the report's "Not applicable" line, not the Partial line, so they don't block a ready verdict. "Content not readable" sheets go on the Partial line, because the skill genuinely couldn't evaluate them.

***

## What to tell the user

One Note per workbook that has data apps or extensions, at the top of the findings:

`Note - Data apps: "{sheet}", "{sheet}" ({packaged in the workbook | loaded from a web address | source not known}). Shelf-based checks don't apply to them. Check them after publishing (see Data Apps and Extensions under Items for Manual Verification).`

Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.`

The manual checklist items live in SKILL.md (User-Verified Reminder Checklist, Data Apps and Extensions), so they still appear if this file won't open.

***

## Never

- Never say an app or extension will be blank, broken or fine on Tableau Server or Cloud. Give the facts in the checklist and the browser check.
- Never call a data app sheet empty, bare or unused, or list it as scratch because it has no shelf fields.
- Never open, read or edit extension or package files. This skill is read-only.

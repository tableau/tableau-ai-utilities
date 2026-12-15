# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To an explanation built from shelves and marks, a data app sheet looks empty, and its bare shelves can even match the KPI base or table idioms. This file says how to find these sheets, which phases change for them, and what to tell the user. The rule behind all of it: explain what the workbook holds, and never guess what an app does or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0 step 5 (issued with `get-sheets`). Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 1 `get-xml` (`kind: worksheet`) reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. A dashboard zone whose XML refers to an extension in the same way is a **possible dashboard extension**.
3. **Can't tell.** If neither rung settles it, a sheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty. (A sheet whose read failed is handled by Hard Constraint #7 and Error Handling.)

***

## What changes for these sheets

| Phase or rule | Data app sheet, dashboard extension, or possible one | Content not readable |
|---|---|---|
| Phase 1: shelves, encodings, sorts, mark type | Not applicable: data app. | Not covered: tool limitation (partial). |
| Phase 1: filters, title, caption the sheet XML holds; calc formulas from `list-available-fields` for any field it does reference | Still done. | Still done. |
| Phase 1: datasource-level filters (hidden-filter check) | Still done for the data source the sheet's XML names. If it names none, the hidden-filter line says data source and extract filters were not checked for that app (Phase 4 gate wording). | Same. |
| Phase 2: Section A chart-shape idiom | Not applicable: never matched to an idiom (no KPI base, no table). | Not checked. Never matched. |
| Phase 2: Section B constructs, filter-visibility classification, confidence tags | Still done for constructs the XML holds. | Same. |
| Phase 2: fragility checklist | Not Fragile for having no shelves. An action targeting a data app sheet targets a sheet that exists. | Not Fragile for that reason either; listed under Not Covered instead. |
| Phase 2: visible-control screenshot | Still used only for filter cards and parameter controls. It may show the app, but it is never used to explain what the app does. | Same. |
| Phase 3: actions and dynamic zone visibility | Still done from the dashboard XML (source, target, trigger). What happens inside the app isn't readable from the workbook; say so instead of describing an effect. | Same. |
| Phase 4: pre-delivery validation and scale bands | Data app sheets are not constructs and add nothing to the count. Long-form lists each under Not Covered This Run as out of scope. | Listed under Not Covered This Run as a tool limitation (partial). |
| Logic summary line | Unchanged format. Data app sheets don't appear in its counts. | Unchanged format. |

Parts skipped on data app sheets are not applicable by design, so they don't make the run partial. "Content not readable" sheets count as partial, because the skill genuinely couldn't evaluate them.

***

## What to tell the user

**Brief mode:** one plain line near the end, next to the hidden-filter line and the Fragile callout (it doesn't count toward the 6 bullets), only when the target is or holds a data app or extension:

`**Data app:** "{sheet}" is a data app (custom extension); its content isn't readable from the workbook, so its shelves, marks and chart shape aren't explained.`

List several as `**Data apps:** "{sheet}", "{sheet}" are data apps (custom extensions); ...`. Use "possible data app" when it was found from sheet contents. Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` Add an unmatched extension as `"{extension}" (sheet not identified)`. A content-not-readable sheet reads `"{sheet}": content not readable (may be a data app or an unfinished sheet).`

When the target itself is a data app sheet, the one-sentence summary says so, followed by bullets only for what its XML holds and the hidden-filter line.

**Long form:** in Not Covered This Run, using the template's existing format:
- `"{sheet}" (data app) — not covered: out of scope. Its content lives in a custom extension, not the workbook.`
- `"{sheet}" — not covered: tool limitation. Content not readable (may be a data app or an unfinished sheet).`

This skill doesn't discuss publishing. If the user asks how an app will look on Tableau Server or Cloud, don't guess: route to `publish-readiness` (manual: publish, then open the workbook in a browser; thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields.
- Never match a data app sheet to a chart-shape idiom or flag it Fragile for having no shelves.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

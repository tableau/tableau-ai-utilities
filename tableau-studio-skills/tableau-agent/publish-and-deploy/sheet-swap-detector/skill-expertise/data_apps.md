# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the field-signature reads, a data app sheet looks empty, and two empty signatures look identical: two data apps would be clustered as Cluster E duplicates, or as an "old version" if one name has a version marker. This file says how to find these sheets before any signature is built, how each part of the scan changes, and what to tell the user. The rule behind all of it: a data app sheet is never compared by field signature, and never guessed about.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, right after the step 1 `get-sheets` call. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the step 2 `get-xml` (`kind: worksheet`) reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. Handle it exactly like a data app sheet.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the extension list was available and doesn't name a shelf-less sheet, that sheet is a normal sheet with nothing on it, and the usual rules apply.

***

## What changes for these sheets

| Part of the scan | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Step 1 enumeration and the V9 count | Still done. Counted as "not compared (data app)". | Still done. Counted as not checked. |
| Step 2 `get-xml` (`kind: worksheet`) read | Read as usual (rung 2 needs it), but nothing from it becomes a signature. | Read as usual (that is how rung 3 is reached). |
| Step 3 signature and Clusters A-D | Not applicable: no signature is built and the sheet is never a cluster member. Two shelf-less sheets are not a match. | Not checked: left out of every cluster. |
| Cluster E (full match plus naming) | Not applicable, even when the names carry version markers ("v1", "old", "backup"). | Not checked. |
| Degraded name-and-field-list mode (Error Handling) | Still left out. If the extension list was unavailable too, the degraded-scan line also says "data apps could not be confirmed". | Not checked. |
| Spot-check mode | If the author names a data app sheet, report it as not compared, with the reason. Never pick one as a default target. | Report it as not checked, with the reason. |
| "Not on any dashboard" flag | Not applicable: the sheet isn't scanned. Never call it hidden, scratch or retired. | Not applicable. |
| Step 4a keep default | Not affected (the sheet is in no cluster). | Not affected. |

Still done for every sheet: sheet names, dashboard placement and the worksheet count.

**Dashboard extensions.** Dashboards are not compared as objects (Scope OUT), so a dashboard extension changes nothing. Name the dashboard in the Not compared line only.

**Coverage.** Data app sheets are not compared by design. They are their own bucket in V9, never make the report Partial, and don't block a "No near-duplicates found" verdict for the sheets that were compared. "Content not readable" sheets are not checked: they make the report Partial (V9) and go in the handoff's `not_checked` list.

***

## What to tell the user

One line under "Workbook scanned", only when data apps or extensions are found:

`Not compared: "{sheet}", "{sheet}" (data apps; their content isn't readable from the workbook, so they can't be compared by field signature).`

Add `"{dashboard}" has a dashboard extension.` when one is found, and name an extension whose sheet can't be matched as "sheet not identified". A "content not readable" sheet goes in the existing Partial note: `not checked: "{sheet}" (content not readable)`.

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never put a data app sheet in a cluster, a `delete_candidates` list, or the deletion steps.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The app reads its data through the extension, so a field it uses can sit on no shelf anywhere in the workbook XML. To the usage map, that field looks "defined but never placed", and the app sheet itself looks like an empty sheet that could be reused for sampling. This file says how to find these sheets, what changes in each phase, and what to tell the user. The rule behind all of it: never call a field unused when a data app may use it, never touch an app sheet, and never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0 (step 1a). Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address and which data source it reads. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet sections of the Phase 1 `get-xml` (`kind: none`) read, or the Phase 5 `get-xml` (`kind: worksheet`) reads if that read failed. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

Rung 1 is known in Phase 0; rungs 2 and 3 settle in Phase 1, before Phase 4 picks a sampling sheet and Phase 5 maps usage.

**Which data source.** If the extension list or the app sheet's XML names the data source the app reads and it isn't the datasource being documented, the usage change below doesn't apply. If it is, or the app's data source isn't known, it applies to the datasource being documented.

***

## What changes for these sheets

| Step | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Phase 0 step 2, tool-health probe | A sheet named by the extension list is not used as the probe sheet; pick another. | Not known yet in Phase 0. An empty result from any sheet is not an outage. |
| Phase 1 field inventory and author descriptions | Still done. | Still done. |
| Phase 2 calc extraction | Still done (formula fallback uses a sheet that places the calc, never an app sheet). | Still done. |
| Phase 3 parameters | Still done. | Still done. |
| Phase 4 sampling | Never used as the "existing empty sheet": no fields added to it or removed from it. Sampling runs on a new scratch sheet as usual. | Same: never reused. |
| Phase 5 usage map (Used In) | Not applicable: the app sheet has no shelf fields, so it is never listed in Used In. A field with no shelf use shows "usage not confirmed (may be used by data app "X")". | Usage not checked for that sheet. A field with no other shelf use shows "usage not confirmed ("X" content not readable)". |
| Most-Used Fields (5+ sheets) | Still done. Counts shelf use only. | Still done. |
| Unused Fields (defined but never placed) | Never lists a field a data app may use. It goes under "Usage Not Confirmed" instead. | Same, and the Notes line says usage wasn't checked for that sheet. |
| Notes, Field Index, header counts, pre-write and read-back checks | Still done. | Still done. |

Sheet names and every field's own entry (type, role, formula, samples, description) are unaffected. A field that is on another sheet's shelf is documented as usual.

**Counting.** Fields marked usage not confirmed because of a data app don't make the run partial, because the skill skipped them by design. Fields marked usage not confirmed because a sheet's content isn't readable do: say so on the Partial line (Partial: N of M checked; not checked: [sheet] (content not readable)).

***

## What to tell the user

One line in the file's Notes section, repeated under Notes in the chat summary, when the run found data apps, dashboard extensions or content-not-readable sheets:

`Data apps: "{sheet}", "{sheet}" ({from the workbook's extension list | possible, from sheet contents}). Their content isn't readable from the workbook, so {N} fields with no shelf use are listed as usage not confirmed (may be used by data app "{sheet}"), not unused. Check the app before removing any of them.`

Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` An extension whose sheet can't be matched is named as "sheet not identified". When detection couldn't tell: `Data apps: could not be confirmed. "{sheet}" has no fields on any shelf, so its usage wasn't mapped and {N} fields are usage not confirmed.`

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never list a field a data app may use under Unused Fields or as a cleanup candidate.
- Never add fields to, remove fields from, or sample on a data app sheet or a content-not-readable sheet.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files.

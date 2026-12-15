# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in its own dashboard zone. The colors and text the app draws live in the extension, not in the workbook XML this skill reads. To DPC-COLORSAFE-05, a data app sheet looks like a worksheet with nothing on Color, so it would "clear" as safe in black and white, which is a guess. This file says how to find these zones, which checks change, and what to tell the user. The rule behind all of it: skip what doesn't apply, keep what still works, say what wasn't checked, never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in the Phase 1 batch. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**, and a zone holding it is a **data app zone**. A dashboard listed here **has a dashboard extension**, and the zone holding it is an **extension zone**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 1 `get-xml` (`kind: worksheet`) reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. A zone in the `get-xml` (`kind: dashboard`) read that refers to an extension the same way is a **possible extension zone**.
3. **Can't tell.** If neither rung settles it, a worksheet on the dashboard whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these zones

| Check or step | Data app zone or extension zone (including possible ones) | Content not readable |
|---|---|---|
| DPC-SIZE-02 Size mode and shape | Still checked (dashboard `<size>` element). | Still checked. |
| DPC-OVERFLOW-04 Fits the page | Still checked: dashboard size, and zone bounds for a floating app or extension zone past the canvas. | Still checked. |
| DPC-COLORSAFE-05 Black-and-white safety | Not applicable: the app has no Color, Shape, Size or Label shelves to read, and its colors live in the extension. Leave it out of the worksheet list; evaluate the other worksheets as usual. | Not checked: `"unresolved"` for that worksheet (sentinel `unresolved-other`); the run is partial. |
| DPC-TEXTLEGIBLE-08 Text size | Still checked for the sheet's title and caption and for dashboard text objects (the XML holds them). Text drawn inside the app is not applicable. | Title and caption still checked. |
| Phase 1.5 screenshot | If it was taken (a check fired or the user asked) and shows the app, it may be cited as visual evidence, for example colors inside the app that look alike or very small text. Such a finding is Info with basis "screenshot" (HC#12 condition 4), never Warning. | Same. |
| HC#9 empty dashboard | A dashboard whose only content is a data app or extension is not a blank canvas. Run the checks. | Not a blank canvas. |

**Coverage and gates.** Not-applicable skips never make the run partial and never fail V1. Record each in the handoff's `not_applicable` list (`id`, `target`, `reason`). A check whose only targets are data apps (for example DPC-COLORSAFE-05 on a dashboard whose only worksheet is an app) is covered for V1 by its `not_applicable` entry. Content-not-readable worksheets use the existing `"unresolved"` sentinel and the Partial template. They don't change V6: `not_applicable` entries are not findings.

***

## What to tell the user

Tier A, one line after the Findings line (or after the all-clear line), only when a data app or extension (or a possible one) was found:

`Not applicable: black-and-white safety and in-app text size for data app "{sheet}"{, dashboard extension in "{dashboard}"} ({packaged in the workbook | loaded from a web address | source not known}). Their colors and text aren't in the workbook; check them on a test print.`

Say how they were found when it wasn't the extension list: "(possible, from sheet contents)" or "data apps could not be confirmed". An extension that couldn't be matched to a zone is named with "sheet not identified".

On an all-clear run with data apps, "safe in black and white" covers only the worksheets checked; the Not applicable line says what wasn't.

Whether an app prints the way it looks on screen isn't checked: no tool renders a print preview (HC#8). The existing advice stands: print one test page before a large print run.

***

## Never

- Never call a data app sheet or extension zone empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields, and never exit with "no print-relevant content found" because of it.
- Never clear DPC-COLORSAFE-05 for a data app because its Color shelf is empty, and never say the app is safe in black and white.
- Never say an app or extension will print, or render after publish, blank, broken or fine.
- Never open, read or edit extension or package files. This skill is read-only.

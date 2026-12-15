# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To the shelf-based rules, a data app sheet looks empty, so WC-EMPTY-03 and WC-DEFAULT-NAME-06 would offer a working app for removal and WC-DUPE-04 would match two apps as duplicates. This file says how to find these sheets before any rule is evaluated, which rules to skip, and what to tell the user. The rule behind all of it: never guess what an app holds, and never remove a data app sheet as empty.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, at the start of Phase 1, alongside the `get-sheets` enumeration. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use each worksheet's XML from the Phase 1 evidence reads (the whole-workbook `get-xml` (`kind: none`) read, or the `get-xml` (`kind: worksheet`) fallback). No extra calls. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. Handle it exactly like a data app sheet.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the extension list was available and doesn't name a shelf-less sheet, that sheet is a normal sheet with nothing on it, and the usual rules apply, WC-EMPTY-03 included.

Record how data apps were found, in plain words, for the report: "2 data apps (from the workbook's extension list)", "2 possible data apps (from sheet contents)", or "data apps could not be confirmed".

***

## What changes for these sheets

| Rule | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| WC-ORPHAN-01 Orphaned scratch sheet | Still checked: placement comes from dashboard zones and stories, not shelves. If it fires, `recommended_action: investigate`, never `remove`, with the line "Data app; it may be viewed as its own tab." Never describe it as scratch. | Still checked on placement. If it fires, `investigate`, never `remove`, with "(content not readable)". |
| WC-HIDDEN-02 Hidden worksheet with no dashboard use | Still checked. | Still checked. |
| WC-EMPTY-03 Empty shelves | Not applicable: data app. Never fires. | `"unable to determine"` (HC#5). Never fires, never `remove`. |
| WC-DUPE-04 Duplicate near-identical worksheet | Not applicable: not compared. Two shelf-less sheets are not a match. | Not compared: `"unable to determine"`. |
| WC-DEAD-FIELD-05 Bound to deleted fields | Not applicable: no shelf fields to resolve. | `"unable to determine"`. |
| WC-DEFAULT-NAME-06 Default name + no shelf content | Not applicable: it depends on WC-EMPTY-03. A data app named "Sheet 4" is not a removal candidate. | `"unable to determine"`, because WC-EMPTY-03 is. |
| WC-FORMULA-ONLY-07 Formula-only worksheet | Not applicable: no shelf fields (an empty field list never counts as "every field is a calc"). | `"unable to determine"`. |
| WC-DZV-ONLY-08 Dynamic zone visibility target only | Still checked. | Still checked. |

**Other sheets.** For WC-FORMULA-ONLY-07 on any other worksheet, a calc in a data source a data app reads is "usage not confirmed (may be used by data app "X")", so the third condition (calcs unused elsewhere) is `"unable to determine"` and the rule doesn't fire. If the app's data source isn't known, apply this to every data source in the workbook.

**Still done for every sheet:** the `get-sheets` enumeration, sheet names, `hidden` status, dashboard and story placements, action-config verifiability, HC#6 refusals and HC#7.

**Dashboard extensions.** This skill doesn't clean dashboards, so a dashboard extension changes no rule. A zone holding an extension is not a worksheet placement and is never removed. Name the dashboard in the Data apps line only.

**Coverage.** Rules skipped on data app sheets by design are "not applicable": they go on the Tier B Not applicable line, count as evaluated for V1, and never make coverage Partial. "Content not readable" sheets go in Coverage Detail as "unable to determine (content not readable)" and make coverage Partial.

***

## Before the consent step (Phase 2)

- A data app sheet is offered only on placement grounds (WC-ORPHAN-01), always as `investigate`. If every rule it triggered is one marked not applicable above, it is not a candidate at all.
- With that candidate, before asking yes / no / skip, show: "Data app: its content isn't readable from the workbook. Removing this sheet removes the app."
- A batch confirmation ("remove all Warning-tier") never covers a data app sheet or a "content not readable" sheet. Ask for each one on its own.

***

## What to tell the user

Tier A, one line after the Candidates line, only when data apps or extensions are found:

`Data apps: "{sheet}", "{sheet}" ({packaged in the workbook | loaded from a web address | source not known}). The checks that read shelves don't apply to them, and they are never removed as empty.`

Add, when they apply: `"{dashboard}" has a dashboard extension.` and `Not checked: "{sheet}" (content not readable).` An extension whose sheet can't be matched is named as "sheet not identified".

Tier B header: the Data apps line (how they were found) and the Not applicable line (`shelf rules for data app "{sheet}"`).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never offer a data app sheet for removal under WC-EMPTY-03 or WC-DEFAULT-NAME-06, and never recommend `remove` for a data app sheet or a "content not readable" sheet.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. Removing a whole sheet with the user's consent is the only write this skill makes.

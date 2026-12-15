# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. The app reads its data through the extension, so a calc it uses can sit on no shelf anywhere in the workbook XML, and the CH-UNUSED-03 usage scan sees it as unused. This file says how to find these sheets, what changes for the 8 rules, and what to tell the user. The rule behind all of it: never call a calc unused when a data app may use it, and never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address and which data source it reads. A worksheet listed here is a **data app sheet**. A dashboard listed here **has a dashboard extension**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the worksheet sections of the run's one `get-xml` (kind: none) read (Phase 2 step 2a). That read already holds every worksheet, so this skill makes no extra per-sheet reads. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a worksheet whose XML shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

**Which data source.** If the extension list or the app sheet's XML names the data source the app reads, the CH-UNUSED-03 change below applies to that data source only. If not, it applies to every data source in the workbook.

***

## What changes for these sheets

| Rule | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| CH-NAMING-01 Naming convention drift | Still checked (calc names only). | Still checked. |
| CH-CAPTION-02 Missing author captions | Still checked. | Still checked. |
| CH-UNUSED-03 Unused calcs | A calc in the app's data source with no reference on any other worksheet, dashboard or calc does not fire. It is "usage not confirmed (may be used by data app "X")". A reference anywhere else still clears the rule as usual. | A calc with no reference elsewhere is not checked (HC#5 sentinel, naming the sheet), in every data source. |
| CH-NESTING-04, CH-HARDCODED-05, CH-DEPRECATED-06, CH-LOD-OVERUSE-08 | Still checked (formula text only). | Still checked. |
| CH-CROSSDS-07 Cross-DS calcs without rationale | Still checked. | Still checked. |

The CH-UNUSED-03 change applies whether the reference graph comes from the calc-documenter handoff or from the local usage scan. Calc names, formulas, the published-data-source flag and the existing-parameter check are unaffected.

**Counting.** A "usage not confirmed (may be used by data app)" result is recorded in the handoff as a CH-UNUSED-03 sentinel with reason `may_be_used_by_data_app`. In chat it goes on the Data apps line, not in the "not checked" count. It counts as evaluated for V1 and doesn't make the run partial, because the skill skipped it by design. A "content not readable" result is an ordinary "not checked" sentinel (reason `sheet_content_not_readable`) and does make the run partial.

***

## What to tell the user

One line in Tier A, right under the Findings line, when the run found data apps, dashboard extensions or content-not-readable sheets:

`Data apps: "{sheet}", "{sheet}" ({from the workbook's extension list | possible, from sheet contents}). The unused-calc check can't see inside them: {N} calcs marked usage not confirmed (may be used by data app "{sheet}"). Check the app before deleting any of them.`

Add a dashboard extension the same way: `"{dashboard}" has a dashboard extension.` An extension whose sheet can't be matched is named as "sheet not identified". When detection couldn't tell: `Data apps: could not be confirmed. "{sheet}" has no fields on any shelf, so the unused-calc check was not checked for {N} calcs.`

In Tier B, list the usage-not-confirmed calcs in a "Usage not confirmed (data apps)" table (Calc | Data source | Data app), not in the Not checked table.

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields.
- Never fire CH-UNUSED-03 on, or suggest deleting, a calc a data app may use.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

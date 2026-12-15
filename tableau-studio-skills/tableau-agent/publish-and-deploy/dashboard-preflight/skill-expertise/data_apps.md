# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in its own dashboard zone. To a check that reads marks, a data app sheet looks empty, and an extension zone can look like a zone with no sheet mapped to it. Both are valid zones. This file says how to find them, which of the 8 checks change, and what to tell the user. The rule behind all of it: skip what doesn't apply, keep what still works, say what wasn't checked, never guess.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in the Phase 0 batch. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**, and a zone holding it is a **data app zone**. A dashboard listed here **has a dashboard extension**, and the zone holding it is an **extension zone**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the `get-xml` (`kind: worksheet`) reads Phase 1 already makes for P-FIT-07 and P-TITLE-05. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**. A zone in the `get-xml` (`kind: dashboard`) read that refers to an extension the same way is a **possible extension zone**.
3. **Can't tell.** If neither rung settles it, a worksheet zone whose sheet XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

If the run is scoped (HC#5, HC#9) to checks that don't read sheet XML, rung 2 has nothing to read. That's fine: those checks don't change for data apps.

***

## What changes for these zones

| Check | Data app zone or extension zone (including possible ones) | Content not readable |
|---|---|---|
| P-ZONE-01 Zone Alignment | Still checked. Coordinates come from the dashboard XML. | Still checked. |
| P-SHEET-02 Sheet-to-Zone Mapping | Still checked. A data app zone's name resolves to a live worksheet, so it's valid with no shelf fields. An extension zone is not a worksheet zone: skip it like a text or image zone, never a dead or unmapped reference. | Still checked. |
| P-FILTER-03 Filter-Action Wiring | Still checked (source, target and field exist). Whether the app responds to the action isn't checked (HC#6). | Still checked. |
| P-PARAM-04 Parameter Linkage | Still checked. On a dashboard that holds a data app or extension, a parameter with no calc, filter or dynamic-zone reference is "linkage not confirmed (may be used by data app "X")", not an orphaned-parameter Warning, because an app can read parameters. | Same, naming the sheet: "linkage not confirmed ("X" content not readable)". |
| P-TITLE-05 Title and Caption Presence | Still checked. Titles and captions live in the workbook XML. | Still checked. |
| P-CANVAS-06 Canvas-Size Sanity | Still checked (dashboard-level). | Still checked. |
| P-FIT-07 View-Fit Legality | Not applicable: no mark type to read. | Not checked: UNSCANNED, `reason: fallback_unavailable`, notes "content not readable". |
| P-CONTAINER-08 Container-Nesting Soundness | Still checked. | Still checked. |

**Coverage and gates.** Not-applicable skips never go in `unscanned_checks` and never make the verdict partial. Record them in the handoff's top-level `notes` (for example `Not applicable: P-FIT-07 for data app zone "Forecast App"`). For V2, a data app or extension zone is accounted for by its P-ZONE-01, P-SHEET-02 and P-CONTAINER-08 evaluations. A content-not-readable P-FIT-07 does go in `unscanned_checks`, so that run is `Ready with warnings (partial)`. When rung 2 or 3 was used, add `get-workbook-extensions` to `run_metadata.tool_failures` (if it failed) and `data-app-detection-from-sheet-xml` to `run_metadata.fallback_paths_used`.

***

## What to tell the user

Compact summary, one line under the Findings line, only when a data app or extension (or a possible one) was found:

`Data apps: "{sheet}", "{dashboard}" extension zone ({packaged in the workbook | loaded from a web address | source not known}). P-FIT-07 doesn't apply to them; how they render after publish isn't checked here.`

Say how they were found when it wasn't the extension list: "(possible, from sheet contents)" or "data apps could not be confirmed". An extension that couldn't be matched to a zone is named with "sheet not identified".

Full report file: the same line under `## Data Apps and Extensions`, followed by the `Not applicable:` and `Linkage not confirmed:` lines (see `report_template.md`).

**Publish facts (give them when the verdict points toward publishing or the user asks):**

- Packaged data apps go to Tableau Cloud in a packaged workbook (.twbx), which carries the app files. As of 2026-12-15, packaged extensions are a Tableau Cloud beta and don't work on Tableau Server.
- If the site doesn't support them, Cloud replaces each app with a text box reading "Embedded extension removed when workbook was downgraded."
- Check by opening the published workbook in a browser. Thumbnails don't show apps.
- If an app doesn't render, the site admin may need to allow the extension package.
- Viewers need access to the data source each app queries.
- Extensions loaded from a web address must be allowed in the site's extension settings.
- For packaged apps, use the publish-packaged-extension skill if it's installed. For the rest of the pre-publish check, run publish-readiness.

***

## Never

- Never call a data app sheet or extension zone empty, bare, blank, unused, broken, duplicate or scratch because it has no shelf fields, and never report it as a dead or unmapped zone (P-SHEET-02).
- Never guess a mark type or a recommended fit for a data app zone (P-FIT-07).
- Never call a parameter orphaned when a data app or extension on the dashboard may read it (P-PARAM-04).
- Never say an app or extension will be blank, broken or fine after publish. Give the facts above and the browser check.
- Never open, read or edit extension or package files. This skill is read-only.

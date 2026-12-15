# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in its own dashboard zone. The marks, text, colors and controls the app draws live in the extension, not in the workbook XML or field list this skill reads. A data app sheet can look like a spacer or an empty sheet, and an extension zone can look like a zone with no sheet mapped to it. Both are valid zones. This file says how to find them, which P-rules change, and what to tell the author. The rule behind all of it: skip what doesn't apply, keep what still works, say what wasn't checked, never guess.

***

## Detection (Blueprint and Audit; stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in the step 2 parallel batch. Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**, and a zone holding it is a **data app zone**. A dashboard listed here **has a dashboard extension**, and the zone holding it is an **extension zone**.
2. **Dashboard XML.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the step 2 `get-xml` (`kind: dashboard`) read. A zone whose XML refers to an extension (a manifest, extension id or package name) is a **possible extension zone**, or a **possible data app zone** when it holds a worksheet. This skill doesn't read worksheet XML, so this rung can't see a sheet's own shelves.
3. **Can't tell.** If neither rung settles it, say "data apps could not be confirmed". A sheet on the layout that shows nothing in the Phone preview screenshot (or that the author says is blank) is **content not readable**: it may be a data app that didn't load, an extension or an unfinished sheet. Never call it empty, a spacer or design-only.

Preference-flag mode reads no layout, so detection doesn't run there.

***

## What changes for these zones

| Rule | Data app zone or extension zone (including possible ones) | Content not readable |
|---|---|---|
| P1 Fixed sizing, P2 Vertical stack, P7 Show/hide container, P10 Scroll length, P15 Container swap | Still checked. Size, containers and height come from the dashboard XML. | Still checked. |
| P3 KPI band | Still checked, but whether an app at the top is a KPI comes from the screenshot or the author, never from its XML or fields. | Not checked for that sheet (`no_evidence`). |
| P4 Sheet count | Still checked. A data app sheet counts as one sheet. An extension zone is not a sheet. | Still checked; counts as one sheet. |
| P5 Hidden-on-phone flags | Still checked for titles, secondary KPIs and legends the XML holds. | Still checked. |
| P6 Filter count, P9 Parameter actions | Still checked for filter cards and parameter controls in the XML. Controls drawn inside the app aren't filter cards: not applicable. | Still checked. |
| P8 Tap targets | Still checked for zone-level filters, buttons and parameter controls. Clickable marks and controls inside the app: not applicable from the XML; if the step 2b screenshot shows them, cite it as approximate visual evidence (source: screenshot). | Marks inside it: not checked. |
| P11 Text size | Still checked for text objects and the sheet's title. Text inside the app: judged from the screenshot only, if taken; otherwise not applicable. Its fix is made in the app. | Text inside it: not checked. |
| P12 Color-only encoding | Not applicable to the app: no color legend or color field in the workbook. If the screenshot shows a color-only distinction inside the app, cite it (source: screenshot); the fix is made in the app. | Not checked for that sheet. |
| P13 Preference-flag check | Still checked (conversation). | Still checked. |
| P14 Sheet inclusion | Still checked, but never call an app design-only or a spacer because it has no shelf fields. Whether Mobile users need it is the author's call: phrase it as a question. | Not checked for that sheet (`no_evidence`). |
| Zone-to-sheet mapping (step 2) | A data app zone maps to a live worksheet. An extension zone is a valid zone, never unmapped or blank. | Valid zone. |

**Coverage and gates.** A rule's status (PASS, NEEDS ATTENTION, FAIL) is based on the parts it can check; the app's excluded parts are named in that rule's `evidence` as not applicable. Not-applicable parts never make the verdict partial and don't change the V11 count of 15. A content-not-readable sheet whose rule couldn't be judged is "not checked" (`unscanned_rules` reason `no_evidence`), so the verdict is partial.

In Blueprint mode, never propose hiding a data app on phone because it looks empty, never list it as a KPI candidate from fields, and don't list tap targets inside it. Zone-level recommendations (Keep or Hide on phone by the author's choice, container swap, size) still apply.

***

## What to tell the author

Audit output, one line after the `Not checked:` line, only when a data app or extension (or a possible one) was found:

`Not applicable: marks, text, colors and controls inside data app "{sheet}"{, dashboard extension in "{dashboard}"} ({packaged in the workbook | loaded from a web address | source not known}). Zone size, position and Hidden-on-phone checks still ran.`

Blueprint output: the same line after the `Source:` line. Say how they were found when it wasn't the extension list: "(possible, from dashboard XML)" or "data apps could not be confirmed". An extension that couldn't be matched to a zone is named with "sheet not identified".

How an app or extension shows on Tableau Mobile isn't checked here. The author confirms by opening the published dashboard on a phone.

**Publish facts (only when the author reports an app missing or broken after publishing, or asks):**

- Packaged data apps go to Tableau Cloud in a packaged workbook (.twbx), which carries the app files. As of 2026-12-15, packaged extensions are a Tableau Cloud beta and don't work on Tableau Server.
- If the site doesn't support them, Cloud replaces each app with a text box reading "Embedded extension removed when workbook was downgraded."
- Check by opening the published workbook in a browser. Thumbnails don't show apps.
- If an app doesn't render, the site admin may need to allow the extension package. Viewers need access to the data source each app queries. Extensions loaded from a web address must be allowed in the site's extension settings.
- For packaged apps, use the publish-packaged-extension skill if it's installed; otherwise publish the .twbx and do the browser check (HC-7: always give the manual path).

***

## Never

- Never call a data app sheet or extension zone empty, bare, blank, unused, broken, duplicate, scratch, a spacer or design-only because it has no shelf fields, and never treat an extension zone as unmapped.
- Never judge an app's marks, colors or text from its XML or fields.
- Never say an app or extension will be blank, broken or fine on Tableau Mobile or after publish.
- Never open, read or edit extension or package files. This skill is read-only.

# Data Apps and Extensions

A data app (a worksheet app built on the Extensions API) or a viz extension stores an extension on the worksheet instead of normal Rows, Columns and Marks content. A dashboard extension sits in a dashboard zone. To this skill, a data app sheet looks like an empty shell: no mark type to read, no fields to classify, so the early-exit rule would send it to worksheet-builder as if nothing were built. This file says how to find these sheets, what the skill does instead, and what to tell the user. The rule behind all of it: the chart lives in the extension, so the skill never judges its chart type or guesses what it draws or how it renders.

***

## Detection (stop at the first rung that works)

1. **Extension list.** Call `get-workbook-extensions` once, in Phase 0a (same parallel batch as `get-sheets`). Record each extension, the worksheet or dashboard it belongs to, and, if the output says so, whether it is packaged in the workbook or loaded from a web address. A worksheet listed here is a **data app sheet**.
2. **Sheet contents.** If that tool is unavailable, fails twice, or returns nothing that names a sheet, use the Phase 1 `get-xml` (`kind: worksheet`) read of the target. A worksheet whose XML refers to an extension (a manifest, extension id or package name) and has none of its own fields on Rows, Columns or the Marks card is a **possible data app sheet**.
3. **Can't tell.** If neither rung settles it, a target whose XML read succeeded but shows no fields on any shelf is **content not readable**. It may be a data app, an extension or an unfinished sheet. Never call it empty.

***

## What changes for these sheets

| Phase or rule | Data app sheet, or possible data app sheet | Content not readable |
|---|---|---|
| Phase 0 target confirmation | Still done. | Still done. |
| Phase 0 prior-report reuse (diff mode) | Not applicable: a prior `chart_swap_recommendation/1` for this sheet isn't reused. | Not reused. |
| Phase 1 inventory (mark type, shelves, view fit) | Not applicable: data app. Name and caption are still read. | Not checked (UNSCANNED). |
| Early-exit "empty shell" rule and its worksheet-builder route | Not applicable: a data app is not an empty shell. | Not applied: never reported as empty. Offer worksheet-builder only if the user says the sheet is unfinished. |
| Phase 1b data check (slice count, scale ratio, mark count) | Not applicable. | Not checked (UNSCANNED). |
| Phase 2 classification (9-type taxonomy, confidence tag) | Not applicable. | Not checked (UNSCANNED). |
| Phase 3 anti-pattern gate (AB-1 to AB-6, W-1 to W-7, I-1, I-2), including AB-1's extension path | Not applicable: nothing fires and nothing clears. | Not checked (UNSCANNED). |
| Phase 4 recommendation and `chart_swap_recommendation/1` handoff | Not applicable: no verdict, no rebuild payload, no handoff emitted. | No verdict and no handoff; reported UNSCANNED. |
| Validation Gate V1-V4 | Not applicable; doesn't block the note. | Not run; the run is partial. |
| Next-sheet suggestion (many-worksheet workbooks) | Left out of the suggestion. | Listed with "(content not readable)". |

A data app sheet skipped by design is not a partial run and not a V-gate fail. A "content not readable" sheet is UNSCANNED and the run is partial, because the skill genuinely couldn't evaluate it.

***

## What to tell the user

Instead of the Mode A summary, one short note:

```
**Chart Swap Advisor: {worksheet_name}**
"{worksheet_name}" is a data app (custom extension); its content isn't readable from the workbook, so its chart type wasn't evaluated. No verdict, anti-pattern check or rebuild payload. Want me to check another worksheet? {up to 3 non-app worksheets, dashboard sheets first}
```

Use "a possible data app" when it was found from sheet contents. If an extension was listed but its sheet couldn't be matched, add `Extension "{extension}" (sheet not identified).` A content-not-readable target reads: `"{worksheet_name}": content not readable (may be a data app or an unfinished sheet), so its chart type wasn't evaluated (not checked). If it's unfinished, I can hand it to worksheet-builder.`

This skill doesn't discuss publishing. If the user asks how an app will look on Tableau Server or Cloud, don't guess: route to `publish-readiness` (manual: publish, then open the workbook in a browser; thumbnails don't show apps).

***

## Never

- Never call a data app sheet empty, bare, blank, unused, broken, duplicate, scratch or simple because it has no shelf fields, and never route it to worksheet-builder as an empty shell.
- Never classify, score or recommend a swap for a data app sheet, or fire or clear an anti-pattern on it.
- Never say an app or extension will be blank, broken or fine after publish.
- Never open, read or edit extension or package files. This skill is read-only.

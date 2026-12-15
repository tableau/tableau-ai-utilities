---
name: dashboard-caption-audit
description: "Use when the user says 'Check my titles', 'audit captions', 'are my dashboards labeled?', 'missing titles'. Finds missing or default titles and captions across dashboards, worksheets, text objects, and phone or tablet layouts, with fix steps. Read-only. Do NOT use for spelling (desktop-spellcheck) or tooltip and caption wording (caption-and-tooltip-advisor)."
---


# Dashboard Caption Audit

## When to use (full trigger detail)

Audit a Tableau workbook for missing or default titles and captions across dashboards, worksheets, dashboard text objects, and phone/tablet device-layout variants. Runs a locked completeness catalog (dashboard-title-missing, dashboard-caption-missing, worksheet-title-missing, worksheet-caption-missing, text-object-empty, default-name, device-layout-inheritance-duplicate, placeholder-title-text) per dashboard, groups findings by severity, and produces a Desktop-fix report. Read-only. Title and caption completeness only, no tooltip content, no position sanity, no spellcheck (defers to desktop-spellcheck). Trigger with audit captions, check my titles, are my dashboards labeled, caption audit, missing titles, dashboard-caption-audit. Do NOT trigger on: text-copy correctness or spelling (defer to desktop-spellcheck), tooltip content quality (defer to viz-critique-pro-studio), localization or hard-coded strings (defer to i18n-scanner), format-string drift on numbers/dates/fonts (defer to format-drift-scanner), chart-type-only advisory (defer to chart-swap-advisor), pre-publish assembly hygiene (defer to dashboard-preflight), calc issues (defer to calc-orchestrator).

## Purpose

Scan a Tableau workbook for missing or default titles and captions across every dashboard, every worksheet on those dashboards, and every dashboard text object. Read-only. Every finding cites a locked completeness rule and produces a Desktop-fix instruction, never a mutation.

Positioned parallel to desktop-spellcheck and format-drift-scanner in the pipeline. Spellcheck owns text-copy correctness. Format-drift-scanner owns cross-worksheet format-string consistency. Dashboard-caption-audit owns title and caption completeness (are the labels there at all, and did the author actually set them).

**Scope note.** Covers caption and title completeness only. Tooltip content is a viz-critique-pro-studio concern, and position sanity needs pixel-level rendering, which the agent can't do.

## Trigger Conditions

- audit captions
- check my titles
- are my dashboards labeled
- caption audit
- missing titles
- dashboard-caption-audit
- title completeness
- check labels on my workbook

## Do NOT Trigger On

- Text-copy correctness or spelling (defer to `desktop-spellcheck`).
- Tooltip content quality (defer to `viz-critique-pro-studio`).
- Rewriting weak tooltip, caption or label text that already exists (defer to `caption-and-tooltip-advisor`).
- Localization fragility or hard-coded strings (defer to `i18n-scanner`).
- Format-string drift on numbers, dates, or fonts (defer to `format-drift-scanner`).
- Chart-type advisory (defer to `chart-swap-advisor`).
- Pre-publish assembly hygiene (defer to `dashboard-preflight`).
- Calc issues (defer to `calc-orchestrator`).
- Applying caption changes (all fixes are Desktop-manual per HC#1).
- Whole-workbook pre-publish hygiene (defer to `publish-readiness`).
- Change-over-time (defer to `workbook-auditor`).

## Scope Boundaries

- **IN.** One workbook per run. Every dashboard, worksheet on those dashboards, and dashboard text object audited for title + caption completeness. Default-name detection (`Dashboard 1`, `Sheet 1`, and locale variants). Locked severity tiers per completeness catalog. Read-only. Per-dashboard TL;DR banner in chat, full findings in opt-in Downloads file. Handoff schema `caption_audit_report/1`.
- **OUT.** Any workbook mutation. Applying caption or title changes. Tooltip content evaluation. Spellcheck of caption text. Format-drift on caption fonts. Position sanity or overlap detection.

**Text objects on the dashboard canvas.** In scope for completeness (empty text object with no content fires `text-object-empty`). Text object content quality is out of scope (defers to viz-critique-pro-studio for design and desktop-spellcheck for spelling).

**Cross-dashboard workbooks.** Each dashboard audited independently. Default naming on one dashboard does not affect scoring of another. TL;DR renders one line per dashboard.

## The 8-Rule Completeness Catalog

Full detail lives in `skill-expertise/completeness_catalog.md`. **Source of truth:** if this summary and `completeness_catalog.md` ever differ on a rule definition, signal or severity, the catalog wins; for rendering (layout, thresholds, collapse), `skill-expertise/report_template.md` wins. Summary:

| Rule ID | Trigger | Severity |
|---|---|---|
| DC-TITLE-01 Dashboard-Title-Missing | Dashboard has no `<title>` element, OR title is hidden, OR title text is empty after trim | Warning |
| DC-CAPTION-02 Dashboard-Caption-Missing | Dashboard has no text object with non-empty content (dashboards have no native caption; a text object is the caption equivalent) | Info |
| DC-WS-TITLE-03 Worksheet-Title-Missing | Worksheet on a dashboard has its title hidden, OR its `<title>` text is empty after trim. An absent `<title>` element is the default title (it shows the sheet name) and does not fire | Warning |
| DC-WS-CAPTION-04 Worksheet-Caption-Missing | Worksheet on a dashboard has no caption text | Info |
| DC-TEXT-EMPTY-05 Text-Object-Empty | Dashboard text object has no content | Warning |
| DC-DEFAULT-NAME-06 Default-Name | Dashboard or worksheet name matches auto-generated pattern (`Dashboard \d+`, `Sheet \d+`, and locale variants) | Warning |
| DC-DEVICE-07 Device-Layout-Inheritance-Duplicate | Desktop parent has missing title or caption AND phone/tablet variant inherits (no device-specific override) | Warning |
| DC-TITLE-08 Placeholder-Title-Text | Dashboard or worksheet title text is Tableau's unedited literal boilerplate (e.g. `<Sheet Name>`, `<Dashboard Name>`) | Warning |

**Warning severity** for missing titles, empty text objects, default names, and device-layout inheritance defects because these reach the end user on Desktop or on phone/tablet. **Info severity** for missing captions because captions are optional in most published workbooks and their absence is a design choice more often than a defect.

Default names are Warning-tier because they signal the author never set an intentional label; the audience sees `Dashboard 1` and reads it as unfinished work.

Device-layout inheritance duplicates are reported **once on the Desktop parent**, with affected variants (phone, tablet) listed in the same finding record. One Desktop-fix path resolves all inherited variants.

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open via `get-sheets`. If not open, ask user to open it. Enumerate every dashboard via `get-sheets` (`kind: dashboard`); enumerate every worksheet on each dashboard via `get-xml` (`kind: dashboard`). Call `get-workbook-extensions` once for Phase 1a. Ask which dashboard(s) to audit only if the workbook has 10+ dashboards (default: all).
  - **Reuse session context.** If a `get-sheets` result for the same, unchanged workbook is already in the session, reuse it instead of calling again. If a prior `caption_audit_report/1` for this workbook is in the session, offer a delta run (see Phase 6 for the shape) instead of a fresh full report; the XML is still re-read, since fixes can only be confirmed from current XML.
  - **Override points (no follow-up question needed).** The user may say up front: a dashboard subset ("only Sales Overview"), "skip caption rules" (DC-CAPTION-02 and DC-WS-CAPTION-04 are not evaluated; DC-DEVICE-07 then checks only the title arm; the report header says "Caption rules skipped at your request"), or "full re-scan" (ignore a prior report). Honor these as stated.
  - **No dashboards.** If the workbook has worksheets but zero dashboards, stop after Phase 0: say no dashboards were found, give the worksheet count, explain that this audit covers dashboards and the worksheets placed on them, and point to `publish-readiness` for default sheet names and missing titles across the workbook. Emit `caption_audit_report/1` with `dashboards_audited: 0` and `findings: []`.
- **Phase 1 Inventory.** **Default: one whole-workbook read.** Call `get-xml` (`kind: none`) once and take every dashboard's title, text objects, zones and device layouts, and every placed worksheet's title and caption, from it. If it fails, times out or is truncated, fall back to the per-item reads: for each dashboard, read `get-xml` (`kind: dashboard`) for title/caption XML and text-object elements; for each worksheet on the dashboard, read `get-xml` (`kind: worksheet`) for title/caption XML. Batch by dashboard per HC#5 (10 sheets per parallel `get-xml` (`kind: worksheet`) call, sequence remaining). **Dedupe:** a worksheet placed on several dashboards is read once; its XML is reused for every placement, and findings are still reported per dashboard placement.
- **Phase 1a Data app detection.** Follow `skill-expertise/data_apps.md` (Detection). Rung 1 uses the `get-workbook-extensions` result from Phase 0; rung 2 uses the Phase 1 worksheet XML. Mark each placed worksheet as data app, possible data app, content not readable, or normal, and each dashboard that has a dashboard extension, then apply that file's table in Phases 2 to 5. If the file won't open: treat any sheet or dashboard named by `get-workbook-extensions` as a data app or extension, never fire DC-TEXT-EMPTY-05 on its zone, keep the title, caption and name rules, and say "not scanned: text inside data app X".
- **Phase 2 Detect Completeness.** Apply the 8-rule catalog to every dashboard, worksheet, and text object. A zone holding a data app sheet or a dashboard extension is a valid zone, not a text object: it never fires DC-TEXT-EMPTY-05 and never counts as the caption for DC-CAPTION-02, while the title, caption and name rules still apply to the sheet. Every failing element gets its own finding record (do not collapse multiple worksheet-level failures under one rule into a single finding) — a dashboard with 3 worksheets missing titles reports 3 DC-WS-TITLE-03 findings, one per worksheet, matching the per-element counts shown in the Tier A/B templates. Do not fabricate findings; every rule fire cites specific XML evidence.
- **Phase 3 Assemble Report.** Group findings by dashboard (primary) then by severity (Warning → Info). Every finding includes a Desktop-fix instruction. Report shape follows `skill-expertise/report_template.md`.
- **Phase 4 Deliver Tier A.** Compact chat summary: one-line TL;DR per dashboard, then top 3 recommendations across the workbook, then file-save offer. If the workbook has 10 or more dashboards, render TL;DR lines for the first 8 in enumeration order and collapse the remainder into a single `+ {N} more (see full report)` line (same threshold as `skill-expertise/report_template.md`); Tier B always renders every dashboard regardless of this collapse. Top-3 selection is locked (HC#14): sort all findings by severity (Warning before Info), then by dashboard enumeration order (as returned by `get-sheets` (`kind: dashboard`)), then by rule ID ascending (`DC-TITLE-01` before `DC-DEFAULT-NAME-06`, etc.); take the first 3. Ties never depend on judgment.
- **Phase 5 Deliver Tier B (opt-in).** Full findings written to Downloads as `.md` (default) or `.txt` only after user confirms path.
- **Phase 6 Re-scan offer.** After delivery, offer once: "After you fix labels in Desktop, ask me to check again and I'll show what changed." Do not re-run automatically. On a re-scan (or a Phase 0 delta run), re-read the XML, re-apply the catalog, and render the normal Tier A with a "Since last check" block inserted before Top 3, three lines in this order: **Fixed: {n}** (in the prior report, no longer firing), **Remaining: {n}** (still firing), **New: {n}** (firing now, not in the prior report), each followed by up to 3 element names. Match findings on rule ID + dashboard + element name. Tier B adds a matching "Since Last Check" section listing every Fixed, Remaining and New finding; the handoff describes the current state only.

## Hard Constraints

**HC#1 Read-only always.** Never invoke `bind-template`, `build-and-apply-worksheet`, `author-calc`, or any mutating tool. Every recommendation is Desktop-manual.

**HC#2 One workbook per run.** Multi-workbook audits refused. Users invoke separately.

**HC#3 Bulk-action refusal.** Fix all missing captions refused; skill is read-only per HC#1.

**HC#4 Locked catalog.** Every finding cites one of the 8 rule IDs. No fabricated rules. No severity reassignment mid-run.

**HC#5 Batching cap.** `get-xml` (`kind: worksheet`) batches capped at 10 sheets per parallel call regardless of workbook size; sequence remaining sheets in additional batches.

**HC#6 Never auto-invoke another skill.** Adjacent-skill routing (desktop-spellcheck for spelling, viz-critique-pro-studio for tooltip content) is an opt-in handoff. Skill emits the payload; user invokes downstream.

**HC#7 Sentinel discipline.** Use `null`, `[]`, `not_present` for missing XML fields. Never blank fields in handoff schema.

**HC#8 Refuse to fabricate.** V-gate refuses fabricated findings or missing rule citations.

**HC#9 Partial-info handling.** If `get-xml` (`kind: dashboard`) returns partial results (per a known reliability gap), flag UNSCANNED for that dashboard with reason; do not proceed with incomplete evidence.

**HC#10 Adjacent-skill routing.** Text-copy quality → `desktop-spellcheck`. Tooltip content → `viz-critique-pro-studio`. Localization → `i18n-scanner`. Format drift on caption fonts → `format-drift-scanner`.

**HC#11 Default-name treatment locked.** Auto-generated names (`Dashboard \d+`, `Sheet \d+`, and locale variants) fire DC-DEFAULT-NAME-06 as Warning. Never Info. Never demoted under user pressure.

**HC#12 Never write the longform file silently.** File-save requires explicit user opt-in with path confirmation. Improvement plan lives in the file only; chat renders TL;DR + top 3 only.

**HC#13 Guide the user actively.** Silence during evaluation is a defect. Announce per-dashboard progress on 5+ dashboard runs (on 50+ dashboards, one progress note every 10 dashboards per `skill-expertise/report_template.md` Overflow Handling).

**HC#14 Top-3 selection locked.** Sort by severity (Warning → Info), then dashboard enumeration order (as returned by `get-sheets` (`kind: dashboard`)), then rule ID ascending. Never pick top 3 by subjective importance.

**HC#15 Per-dashboard TL;DR ordering locked.** Per-dashboard TL;DR lines render in `get-sheets` (`kind: dashboard`) enumeration order. Never sorted by finding count, severity mix, or judgment. Fully-labeled dashboards render inline in their enumeration slot as `{Dashboard}: fully labeled`.

## Common Mistakes

Behaviors this skill must never exhibit:

1. **Flagging a default worksheet title as missing.** A worksheet with no `<title>` element shows its sheet name as the title. That is not DC-WS-TITLE-03. If the sheet name itself is auto-generated (`Sheet 3`), DC-DEFAULT-NAME-06 covers it.
2. **Looking for a native dashboard caption.** Dashboards have no caption feature (worksheets do). DC-CAPTION-02 checks for a non-empty text object on the dashboard, never for a `<caption>` element on the dashboard.
3. **Citing rule numbers to the user.** Never write "per HC#1" or similar in chat. Explain in plain words ("I only review labels"). Rule IDs (DC-...) appear only in Tier B and the handoff, never in Tier A.
4. **Reading a worksheet once per dashboard placement.** Read it once and reuse the XML for every placement (Phase 1 dedupe).
5. **Treating a screenshot as evidence.** Findings cite XML only (V2).
6. **Collapsing per-element findings.** Three worksheets missing titles on one dashboard are three findings (Phase 2).
7. **Treating a data app or extension zone as empty.** Never call a data app sheet or extension zone an empty text object, blank, unused or scratch because it has no shelf fields, and never guess what it shows or how it renders (`skill-expertise/data_apps.md`).

## Two-Tier Delivery

### Tier A: Compact chat summary (always renders)

Target under 25 lines. One-line TL;DR per dashboard, then workbook-wide top 3, then save-file offer. The locked template and its rules live in `skill-expertise/report_template.md` (Tier A); render it from there.

### Tier B: Full findings file (opt-in file)

Written to Downloads only when user confirms. File format .md (default) or .txt. Contents per `skill-expertise/report_template.md`:

- Header (skill version, timestamp, workbook name).
- Per-dashboard sections with every finding, rule ID cited, XML evidence quoted, and Desktop-fix instruction.
- Handoff schema payload (`caption_audit_report/1`).

File-save discipline: user opts in, format confirmed, path confirmed (Windows: `%USERPROFILE%\Downloads\`; macOS: `$HOME/Downloads/`), fresh-filename discipline on collision.

## Validation Gate (5-Check Read-Only)

**V1 Rule Coverage.** Every rule ID (DC-TITLE-01 through DC-TITLE-08) evaluated on every applicable element. Empty findings list is a legitimate outcome (workbook fully labeled). Rules the user asked to skip (Phase 0 override) count as covered only when the report header names them as skipped.

**V2 Evidence Citation.** Every finding cites specific XML evidence from `get-xml` (`kind: none`, `kind: dashboard` or `kind: worksheet`). No fabricated findings.

**V3 Handoff Completeness.** Every field in `caption_audit_report/1` populated per `skill-expertise/handoff_schema.md`.

**V4 Ordering Determinism.** Top-3 recommendations rendered in the HC#14 sort order (severity → dashboard enum order → rule ID ascending). Per-dashboard TL;DR rendered in HC#15 order (`get-sheets` (`kind: dashboard`) enumeration). Default-name findings never demoted below Warning per HC#11. Verify the on-wire report matches these ordering rules before delivery.

**V5 Count Reconciliation.** Before delivery, check three equalities: (a) dashboards audited + UNSCANNED dashboards = dashboards in scope from `get-sheets` (`kind: dashboard`), after any user-requested subset; (b) distinct worksheets walked + UNSCANNED worksheets = distinct worksheets placed on the audited dashboards (data app and content not readable sheets count as walked, since their titles and captions were read); (c) per-dashboard Warning and Info counts are the same in Tier A, Tier B and `finding_counts` in the handoff. Any mismatch: find the dropped or double-counted element, fix it, and re-check once; if it still fails, block delivery per HC#8.

V-gate failure blocks delivery per HC#8.

## Tool Sequence

- **Phase 0.** `get-sheets` (never twice per run). `get-sheets` (`kind: dashboard`) for enumeration. `get-workbook-extensions` once: which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address (`skill-expertise/data_apps.md`). If it is unavailable or fails twice, use rung 2 of detection.
- **Phase 1 (default).** `get-xml` (`kind: none`) once for the whole workbook. If it fails, times out or is truncated, use the fallback below.
- **Phase 1 (fallback).** `get-xml` (`kind: dashboard`) per dashboard (batched). `get-xml` (`kind: worksheet`) per worksheet on each dashboard (batched, 10 per parallel call). Read each distinct worksheet once, even if it sits on several dashboards.
- **Phase 2-3.** In-memory rule evaluation and report assembly. No tool calls.
- **Phase 4.** Chat delivery. No tool calls. **Optional, on request only:** to show the user an unlabeled zone, `activate-sheet` the dashboard, take one `capture-window-screenshot`, then switch back to the sheet the user was on. The screenshot shows only what is on screen and is never evidence for a finding (V2 stays XML-only).
- **Phase 5.** File-write to Downloads only on opt-in per HC#12.

## Handoff Contract

Emits `caption_audit_report/1` per `skill-expertise/handoff_schema.md`. Consumed by:

- **dashboard-preflight.** Caption findings enrich assembly hygiene.
- **desktop-spellcheck.** After captions are added, spellcheck the new text.
- **viz-critique-pro-studio.** Domain 4 layout scoring cross-references caption presence.
- **workbook-auditor.** Caption findings deltas across runs.

## Known Limitations

- **`get-xml` (`kind: worksheet`) dashboard-bound-sheet reliability gap**. Some worksheets on dashboards return partial XML. HC#9 flags UNSCANNED rather than fabricating.
- **Locale variants.** Default-name regex covers English (`Dashboard \d+`, `Sheet \d+`), French (`Tableau de bord \d+`, `Feuille \d+`), Spanish (`Panel \d+`, `Hoja \d+`), and German (`Dashboard \d+`, `Blatt \d+`). Other locales require regex extension.
- Cannot evaluate caption content quality (spelling, tone, clarity) — routes to desktop-spellcheck and viz-critique-pro-studio.
- Cannot detect intentionally-hidden titles (right-click > Hide Title). XML shows `<title style=hidden>` regardless of intent; skill treats hidden title as missing per DC-TITLE-01 rule.

## Error Handling

| Failure | Response |
|---|---|
| Workbook not open | Ask: Please open the workbook you'd like audited. |
| A modal dialog in Desktop blocks tool calls | Ask the user to dismiss the dialog, then retry the blocked call once. |
| `get-sheets` fails | Retry once. If still failing, exit gracefully. |
| `get-xml` (`kind: dashboard`) returns partial | If the whole-workbook `get-xml` (`kind: none`) read has not been tried yet, try it once and take that dashboard from it. If that also fails, flag UNSCANNED for that dashboard per HC#9. |
| `get-xml` (`kind: worksheet`) returns garbled | Retry once per sheet. If still failing, mark that sheet UNSCANNED. |
| Whole-workbook `get-xml` (`kind: none`) fails, times out or is truncated | Fall back to the per-dashboard and per-worksheet reads (Tool Sequence, Phase 1 fallback). Do not retry the whole-workbook read. |
| Workbook has 0 dashboards | Exit with No dashboards found; nothing to audit. If it has worksheets, follow the Phase 0 "No dashboards" branch. |
| Workbook has 10+ dashboards | Ask user to scope; default to all. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of detection (the Phase 1 worksheet XML) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, name shelf-less sheets on the Data apps line as "content not readable", never empty. All 8 rules still run on them. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it on the Data apps line as "sheet not identified", and mark the text inside every shelf-less worksheet as not checked. Never fire DC-TEXT-EMPTY-05 on a zone you can't identify. |
| A worksheet has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. The usual rules apply. |
| User asks to fix captions | Refuse per HC#1. Route to Desktop-manual instructions in the report. |
| User asks to spellcheck captions | Refuse per HC#10. Route to `desktop-spellcheck` with handoff payload. |
| User asks to audit multiple workbooks | Refuse per HC#2. Ask which workbook. |
| User asks to skip V-gate | Refuse per HC#8. |
| User asks to save file without path confirmation | Refuse per HC#12. Confirm path first. |
| User asks to demote default-name to Info | Refuse per HC#11. Warning stands. |

## Examples

**Example 1: Clean workbook.**

User: audit captions

Skill runs Phases 0-3 silently, then delivers Tier A:

```
**Caption Audit: Sales Overview**
Dashboards audited: 3 · Total findings: 0 Warnings, 0 Info

Per-dashboard TL;DR:
- Sales Overview: 0 missing captions, 0 missing titles
- Regional Detail: 0 missing captions, 0 missing titles
- Product Mix: 0 missing captions, 0 missing titles

No findings. Workbook is fully labeled.

Save the empty report to Downloads for the record? (.md default, .txt option, or skip)
```

**Example 2: Mixed findings.**

User: check my titles

Skill delivers Tier A:

```
**Caption Audit: Q3 Executive Review**
Dashboards audited: 4 · Total findings: 6 Warnings, 3 Info

Per-dashboard TL;DR:
- Q3 Summary: 1 missing title (worksheet Regional Rollup), 1 empty text object
- Product Detail: 2 missing captions, 1 default name (Dashboard 2)
- Customer Segments: 0 missing captions, 0 missing titles
- Financial Rollup: 3 missing captions, 1 missing title

Top 3 recommendations:
1. Rename Dashboard 2 to a descriptive title (right-click > Rename Dashboard).
2. Add title to worksheet Regional Rollup (right-click > Show Title).
3. Fill or delete empty text object on Q3 Summary.

Save the full findings and Desktop-fix instructions to Downloads? (.md default, .txt option, or skip)
```

**Example 3: Refuse fix request.**

User: just fix all the missing captions for me

Skill: I only review labels, so I can't apply caption changes directly. Every recommendation in the report is a Desktop-manual fix path (right-click > Rename, right-click > Show Title, etc.). Want the full report saved to Downloads so you can work through the list?

## Relationship to Other Skills

- **Peer to desktop-spellcheck.** Spellcheck audits text-copy correctness once captions exist; this skill audits whether captions exist at all.
- **Peer to format-drift-scanner.** Format-drift audits font family, font size, and format-string consistency on captions that exist; this skill checks completeness first.
- **Upstream of viz-planner.** Missing-caption Warning findings route to viz-planner for redesign at Rework tier.
- **Adjacent to dashboard-preflight.** Preflight audits assembly hygiene structurally; this skill audits caption completeness. Both are Phase 5 layer.

## MCP Skill Mapping

Desktop-native. No MCP dependency. Uses standard Desktop tools (`get-sheets`, `get-xml` (`kind: none`, `kind: dashboard` or `kind: worksheet`), `get-workbook-extensions`, and optionally `activate-sheet` + `capture-window-screenshot` on request).

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before Phase 2, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (DC-TEXT-EMPTY-05 on their zones, text inside the app), keep what still works (titles, captions, names, device layouts), say what wasn't scanned, never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

---
name: caption-and-tooltip-advisor
description: "Use when the user says 'Rewrite my tooltips', 'fix my captions', 'my tooltips look weird', 'SUM of Sales in the tooltip looks ugly'. Flags weak tooltips, captions, and labels on a dashboard and proposes rewrites for your audience, with steps to apply them. Read-only. Do NOT use for presence-only caption checks (dashboard-caption-audit) or typo checks (spellcheck)."
---

# Tableau Caption and Tooltip Advisor

Reads an open Tableau dashboard, finds weak captions, tooltips, and labels against a locked 6-rule catalog, proposes rewrites in the author's declared audience voice. Pairs with dashboard-caption-audit (presence check) and spellcheck (typo check) by owning the "the labels are there but they are bad" problem neither covers.

## When to use (full trigger detail)

Audit tooltips and captions on a Tableau dashboard and propose rewrites. Reads current tooltip, caption, and label text; flags weak ones against a locked 6-rule catalog (T1-T6. uninformative measure labels, raw field names in tooltips, missing dashboard context captions, missing worksheet captions on complex views, tooltip-field mismatches, placeholder text); proposes rewrites inline with numbered Desktop steps. Author-declared audience shapes the voice. Read-only. Trigger on "rewrite my tooltips", "fix my captions", "my tooltips look weird", "better tooltip text", "SUM of sales in tooltip looks ugly", "tooltip and caption review", "my labels are bad". Do NOT trigger for. presence-only audits (route to dashboard-caption-audit), typo-only checks (route to spellcheck), whole-dashboard critique (route to viz-critique-pro-studio), authoring or editing anything in Desktop (out of scope).

## Reference files

- **`skill-expertise/tooltip-catalog.md`.** The locked T1-T6 rule set with per-rule evidence signals, severity ceilings, and rewrite patterns.
- **`skill-expertise/audience-voice-rules.md`.** Four-profile audience taxonomy (executive, analyst, operations, external) with per-rule voice modifiers.
- **`skill-expertise/data_apps.md`.** Finding data app and extension sheets, which T-rules still apply to them, and what to tell the author.

## When to use

Author has a dashboard with populated captions and tooltips that read poorly. Wants rewrites, not presence checks.

## Scope Boundaries

- **IN.** Tooltip templates, worksheet captions, worksheet titles, axis titles, dashboard title and dashboard text zones (tiled or floating), on one dashboard per run. Story-point captions only when the user asks (see Edge cases).
- **OUT.** Applying any edit (author applies in Desktop), data accuracy (`data-quality-review`), whole-dashboard design critique (`viz-critique-pro-studio`), presence-only checks (`dashboard-caption-audit`), typo checks (`spellcheck`), rendered hover output (no tool simulates a hover; the skill reads templates from XML).
- **Edge cases.** Zero tooltip/caption surfaces (design-reference mode), placeholder-only dashboards (one consolidated finding), non-standard or declined audience, mid-run voice change, unreadable sheets: see Error Handling. Floating text, story points and reused sheets: see below.

**Floating text objects.** Text zones are read from `get-xml` (`kind: dashboard`) whether tiled or floating; T3 and T6 apply to them.

**Story-point captions.** Only on request. Read the story with `get-xml` (`kind: none`) and check each story-point caption against T1 and T6. If the captions cannot be found in the XML, say they were not checked and give the manual path (open the story and review each story-point caption in place).

**One sheet in several zones.** Tooltips, captions and titles belong to the worksheet, so read it once and report each finding once, noting "appears in {N} zones". One fix applies everywhere the sheet is shown.

## Hard Constraints

- **HC-1 Read-only.** Author applies rewrites manually in Desktop.
- **HC-2 Locked T1-T6 catalog.** No ad-hoc rules invented mid-run.
- **HC-3 Proposed text names structure, never fabricates conclusions.** "Total revenue by region" is fine. "Revenue is strong" is not.
- **HC-4 Honest "captions and tooltips read well" verdict.** No manufactured findings.
- **HC-5 Audience declaration shapes voice.** Executive terse, analyst technical, operations action, external context-first. Locked taxonomy.
- **HC-6 Numbered Desktop steps per proposed rewrite.** Every T-rule finding carries the exact Desktop path to apply the fix.
- **HC-7 Standalone-safe routing.**
- **HC-8 No pasted URLs to community resources.**

## Workflow

**Tools used.** `activate-sheet` (before each `get-xml` (`kind: worksheet`) read, then back to the dashboard; not a mutation), `get-xml` (`kind: none`; story-point captions, only on request), `get-sheets` (`kind: dashboard`; to enumerate dashboards and confirm which is the target), `get-sheets` (`kind: worksheet`; to enumerate sheets on the target dashboard and resolve zone-to-sheet mapping for T4 complexity scoring), `list-available-fields` (to resolve technical field names for jargon rewrites in T1 and T2 and to detect tooltip-field mismatches for T5), `get-xml` (`kind: dashboard`; reads dashboard-level title/context-caption and layout only; used for T3), `get-xml` (`kind: worksheet`; load-bearing read for current tooltip templates, worksheet captions, and axis-label text per sheet contained in the target dashboard; used for T1, T2, T4, T5; call once per contained sheet, never once for the whole dashboard, since this data does not exist at the dashboard-XML level), `get-sheets` (to pull data-source names for Analyst and External voice rewrites that benefit from "sourced from X" context; ensure the data-source context is in hand for those two audiences, which may mean a fresh call on a first run or reusing an already-in-hand read on a subsequent mid-session voice change. Skip this call entirely for Executive and Operations audiences, which do not surface data-source detail in their rewrite patterns), `get-workbook-extensions` (once, in step 1: which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address; see `skill-expertise/data_apps.md`).

Steps:

1. Call `get-sheets` (`kind: dashboard`) and `get-workbook-extensions`. Confirm target. If the user names the audience up front, use it and skip the step 3 question.
2. Call `get-xml` (`kind: dashboard`) to read the dashboard title/context caption and text zones (for T3, T6) and the list of contained sheets. If the user asks only for sheet-level tooltips (or names specific sheets), skip this call, enumerate sheets with `get-sheets` (`kind: worksheet`), and say T3 and dashboard-level T6 were not checked. For each contained sheet, call `activate-sheet`, then `get-xml` (`kind: worksheet`) once to read that sheet's tooltip template, worksheet caption, title and axis-label text (for T1, T2, T4, T5, sheet-level T6). An active sheet reduces the chance of a stale or dashboard-bound-sheet read failure. Ask the author to make a sheet active only if `activate-sheet` fails for it. When all sheets are read, `activate-sheet` back to the dashboard.
   - **10+ contained sheets.** Read in batches of 10 with a one-line progress note per batch ("Read 10 of 23 sheets"). When the same rule fires on several sheets with the same current text, report it once with a sheet count and list ("T1 on 6 sheets: ...").
   - **Prior results in the conversation.** If a `dashboard-caption-audit` or `viz-critique-pro-studio` result for the same dashboard is already in the conversation, reuse its sheet list and do not re-report its presence gaps as new findings.
   - **Existing labels.** Before proposing a label, check `list-available-fields` for a renamed field caption (and member aliases, if listed); if a plain-language caption already exists, propose that wording.
2a. **Data app detection.** Follow `skill-expertise/data_apps.md` (Detection). Rung 1 uses the `get-workbook-extensions` result from step 1; rung 2 uses the step 2 worksheet XML. Mark each contained sheet as data app, possible data app, content not readable, or normal, and apply that file's table in steps 4 to 7. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip T4 and T5 for it, keep T1, T2 and T6 on the text its XML holds, and say "not scanned: text inside data app X".
3. Propose an audience. Infer it from the dashboard title and text: words like executive, leadership, board → Executive; daily, shift, queue, ops → Operations; customer, public, partner → External; otherwise Analyst. Ask once: "Writing for {inferred} readers. Confirm, or say executive / analyst / operations / external." If the author declines or does not answer, use the inferred profile and say so.
4. Run T1-T6 against the extracted text. For each weak item, propose a rewrite in the declared audience voice.
5. Emit the output: findings by T-rule with current text + proposed rewrite + Desktop step.
6. If no findings, emit the honest "reads well" verdict (HC-4).
7. **Opt-in file save.** Offer `.md` (default) or `.txt`, or chat only. On yes: confirm the path (Windows `%USERPROFILE%\Downloads\`, macOS `$HOME/Downloads/`), append `_v2`, `_v3` before the extension if the file exists, write it, and report the path. Never write without the author's yes.

## Modes

**Audit mode (default).** Full T1-T6 scan with rewrites.

**Rewrite-suggestions-only mode.** Compressed output: only the rewrites, grouped by sheet. Skip pass/fail reporting. Author triggers with "just the rewrites" or "give me the rewrites only."

## Error Handling

Every recovery path below delivers partial value, never a bare refusal. Name the failure plainly, deliver what the skill can still do, and flag anything downgraded so the author knows the output is incomplete.

| Failure | Cause | Recovery |
|---|---|---|
| `get-sheets` (`kind: dashboard`) returns empty or errors | No workbook open, or workbook has zero dashboards | State plainly that no workbook or dashboard was found. Offer to walk through `tooltip-catalog.md` and `audience-voice-rules.md` as reading reference until a workbook is open. Do not proceed on an assumed dashboard. |
| Dashboard has zero tooltip/caption surfaces | Dashboard is new or uses only chart titles; no tooltip templates have been customized and no caption zones exist | State plainly: "This dashboard has no customized tooltips or captions yet. No audit is possible until something has been written to review. Here are the T1-T6 rules to design to before you build them, so you can skip the rewrite step entirely." Deliver the catalog summary as a design-reference, not a false "already reads well" verdict (which would conflate "no text" with "good text"). If its sheets are data apps or it holds a dashboard extension, don't say nothing has been written: say their text lives inside the apps and isn't readable here. |
| `get-xml` (`kind: dashboard`) returns empty, errors, or missing text | Dashboard XML corrupted, Studio tool failure, or dashboard was never saved after last change | Fall back to `get-sheets` (`kind: worksheet`) and `list-available-fields` for sheet and field enumeration only. State plainly: "Current tooltip and caption text could not be read; audit cannot run. Here is a T1-T6 design-reference the author can hand-check against." Do not fabricate current tooltip or caption text. |
| `get-xml` (`kind: worksheet`) fails on one or more contained sheets (e.g., a dashboard-bound-sheet read failure) while others succeed | Known Desktop reliability gap on some dashboard-bound sheets, or the sheet is not active | Call `activate-sheet` on the failing sheet and retry once; if `activate-sheet` itself fails, ask the author to make the sheet active in Desktop and retry once. If it still fails, proceed with the audit on the sheets that did read successfully. State plainly which sheet(s) could not be read and that findings for those sheets are incomplete, not absent. Do not fabricate tooltip, caption, or axis-label text for an unread sheet. |
| `get-sheets` (`kind: worksheet`) or `list-available-fields` returns empty or errors | Workbook has no worksheets enumerated, or field metadata call fails | Fall back to text already read from `get-xml` (`kind: dashboard`). State plainly: "Zone-to-sheet mapping and T5 ghost-field detection used dashboard XML only; worksheet/field metadata was unavailable. T5 findings may be incomplete." Do not fabricate sheet or field names. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Tool missing from this build, or its output has no sheet names | Use rung 2 of detection (the step 2 worksheet XML) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (T4 and T5 not checked, Partial line), never empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name mismatch in the extension list | Name it on the Data apps line as "sheet not identified", and mark T4 and T5 as not checked on every shelf-less sheet. |
| A contained sheet has no fields on any shelf, and the extension list was available and doesn't name it | A normal sheet with nothing on it | Treat it as a normal sheet. The usual T1-T6 rules apply. |
| Author declares non-standard audience ("my VP", "the readout", "a mixed group") | Audience outside the four locked profiles | Map to the closest locked profile per `audience-voice-rules.md` mapping rules. State the mapping in the output ("Mapping 'the readout' to Executive voice because that's the typical skip-level audience"). Let the author correct the mapping if wrong. Deliver the full audit; do not loop. |
| Author declines to pick an audience ("just pick one", silence, "whatever") | Author wants the audit but does not want to answer the audience question | Use the profile inferred in Workflow step 3. When nothing points elsewhere that is **Analyst** voice (middle of the four profiles for voice-mixing risk; named fields and methodology notes acceptable, which is the safest fallback since analyst voice drifts least when applied to the wrong audience). State the default plainly: "Using {profile} voice because you did not declare one. Say 'use executive voice' or any other profile and I will re-emit." Deliver the full output; do not loop. |
| Author changes the audience mid-run | Author declared one audience, received audit output, then asks for a different voice | Do not force a full re-scan. Re-emit only the proposed rewrites in the new voice; the findings list (which T-rule fired where) stays. State plainly: "Rewriting proposed text in [new audience] voice. Findings and Desktop steps unchanged." Reuse the `get-xml` (`kind: dashboard`) read already in hand; do not re-call it. |
| Dashboard is placeholder-text-only (all text is "Sheet 1", "Dashboard 1", "Insert title here", etc.) | Dashboard was created but never populated with real content | Per T6, every finding will be a placeholder FAIL. State plainly: "This dashboard appears to be an empty template. Every text surface is placeholder content. Rather than emit 15 identical T6 findings, here is a single consolidated recommendation: replace all placeholder text with real content before running the audit again." Do not emit a 15-finding T6 cascade. |
| Opt-in file save fails (`.md` / `.txt` write errors) | Filesystem permissions, path collision, disk full, or user cancels | Emit the full rewrite set inline in chat regardless of save status. State the save failure plainly with path and error. Never gate the audit output on the save succeeding. Default save location is the user's Downloads folder. |
| Author asks the skill to fabricate caption text that overclaims ("say revenue is strong", "write a caption that says Northeast is leading") | User requests an interpretive statement rather than a structural rewrite | Per HC-3, do not fabricate. State plainly: "I rewrite labels to name what the chart shows structurally, not what it means. 'Revenue by region, sorted descending' is in scope. 'Revenue is strong in the Northeast' is not; that is interpretation the author owns. Here is the structural rewrite instead." Deliver the structural rewrite in place of the fabricated one. |

## Rule catalog summary (full catalog in tooltip-catalog.md)

- **T1 Uninformative measure labels.** `SUM(Sales)` left as the axis label or tooltip measure name. Severity: NEEDS ATTENTION. Rewrite to a plain-language label in the audience voice.
- **T2 Raw field names in tooltips.** Tooltip label text that is a technical field name (`cust_nm:`, `ORDER_DT:`) or a default auto-label (`Number of Records`, `Orders (Count)`). Inserted field tokens render as values and are never flagged on their own. Severity: NEEDS ATTENTION.
- **T3 Missing dashboard-level context caption.** Dashboard has no caption describing what it answers. Severity: FAIL for External and Executive (C-suite) audiences, NEEDS ATTENTION otherwise.
- **T4 Missing worksheet caption on complex views.** Worksheet has 3+ pills on Rows + Columns and no caption. Severity: NEEDS ATTENTION. Not applicable to data app sheets; not checked on "content not readable" sheets.
- **T5 Tooltip-field mismatch.** Tooltip template references a field that is no longer anywhere in the view (not on any shelf or Marks-card property, including Tooltip). Fields on the Tooltip shelf are intentional and never flagged. Severity: NEEDS ATTENTION (user confusion). Not applicable to data app sheets (no shelf fields to compare); not checked on "content not readable" sheets.
- **T6 Placeholder text.** "Insert title here," "Double-click to edit," default sheet names like "Sheet 1." Severity: FAIL.

## Output format (Audit mode)

1. **Dashboard and audience confirmed.** One sentence.
2. **Verdict.** Mapped from severities: any FAIL → "Ships broken"; else any NEEDS ATTENTION → "Needs attention"; no findings → "Reads well". Include the counts. A partial run (any sheet unread) never gets "Reads well" (Graceful Degradation). T4 and T5 skipped on data app sheets are not applicable and don't make the run partial; on "content not readable" sheets they are not checked, and the run is partial.
3. **Findings ranked by severity.** Locked order: severity (FAIL, then NEEDS ATTENTION), then sheet name A-Z (dashboard-level findings first), then T-ID. Per finding:
   - Rule ID (T1-T6).
   - Current text (quoted).
   - Proposed rewrite in audience voice. For tooltip findings (T1, T2, T5), give the full paste-ready tooltip text for that sheet with `<Field>` markers where field tokens go, not just the changed line.
   - Numbered Desktop step to apply. For tooltips: paste the text in Edit Tooltip, then use the editor's Insert menu to place each field token where a `<Field>` marker is, if the marker stays plain text.
4. **Rewrite preview.** Table for the top findings (all findings if 10 or fewer).
5. **Opt-in file save.** `.md` or `.txt` with the full rewrite set (Workflow step 7).

**Audit mode skeleton:**

```
Dashboard and audience: {dashboard_name}, {profile} voice{ (inferred) if not declared}.
{Data apps: "{sheet}", ... Titles and captions reviewed; T4 and T5 don't apply; text inside the apps not scanned. (only when found; wording in skill-expertise/data_apps.md)}

Verdict: {Ships broken | Needs attention | Reads well} ({N} findings: {F} FAIL, {A} NEEDS ATTENTION){ — Partial: N of M sheets read}

Findings:
- {T-ID} {rule name}. Sheet: {sheet_name | Dashboard}{ (appears in N zones)}
  Current: "{current text}"
  Proposed ({profile}): "{rewrite}"
  Desktop step: 1. ... 2. ...

Rewrite preview:
| Sheet | Surface | Current | Proposed | Step |
|---|---|---|---|---|
| {sheet} | {tooltip | caption | title | axis title | text zone} | {current} | {proposed} | {short step} |

File save: .md, .txt, or chat only?
```

**Compact findings block (optional).** When the user or a downstream skill (for example `dashboard-caption-audit` or `stakeholder-translator`) asks for machine-readable output, add a fenced block after the findings. Consumers are not confirmed; offer it as-is.

```yaml
schema: caption_tooltip_findings/1
dashboard: "{dashboard_name}"
audience: "{profile}"
verdict: "{Ships broken | Needs attention | Reads well}"
findings:
  - rule: "{T1-T6}"
    severity: "{FAIL | NEEDS ATTENTION}"
    sheet: "{sheet_name | Dashboard}"
    surface: "{tooltip | caption | title | axis title | text zone | story point}"
    current: "{current text}"
    proposed: "{rewrite}"
```

## Output format (Rewrite-suggestions-only mode)

1. **Dashboard and audience confirmed.**
2. **Rewrites by sheet.** Grouped list. Each: current → proposed.
3. **One combined Desktop-steps block** at the end.

## Validation Gate

- **V1.** Audience is one of four locked profiles.
- **V2.** Dashboard named explicitly.
- **V3.** Every finding cites a T-rule ID (HC-2).
- **V4.** Every proposed rewrite names structure, never conclusions (HC-3).
- **V5.** Every rewrite has a numbered Desktop step (HC-6).
- **V6.** If no findings, verdict is "Reads well" and no rewrites are manufactured (HC-4).
- **V7.** No URLs pasted (HC-8).
- **V8.** Voice consistency across every proposed rewrite in a single run. Every rewrite uses the declared audience voice. No proposed rewrite in an Executive-voice run contains analyst-level jargon (named LODs, aggregation syntax, chart-mechanic references). No proposed rewrite in an External-voice run assumes internal product knowledge or uses undefined acronyms. No proposed rewrite in an Operations-voice run reads as abstract strategy (should be action-focused and named-entity). If any single rewrite drifts from the declared voice, revise before shipping.
- **V9.** The finding counts in the verdict line equal the findings rendered (grouped findings count once per sheet they cover).
- **V10.** Every rewrite is within its audience word cap in `audience-voice-rules.md` (tooltip row and caption caps). Shorten any that exceed it, or flag it per Length enforcement.

## Anti-patterns

- Inventing a T-rule not in the locked catalog.
- Fabricating a business conclusion in a rewrite ("Northeast is strong").
- Running audit on a clean dashboard and manufacturing findings to justify output.
- Rewriting into a voice different from the declared audience.
- Omitting the Desktop step for any proposed rewrite.
- Pasting a URL to any community resource.
- Treating a data app sheet as empty, flagging its tooltip fields as stale (T5) or judging its complexity (T4) from empty shelves, or guessing how the app renders (`skill-expertise/data_apps.md`).

## Composability

Standalone-safe.

| Situation | Route target (if installed) | Manual fallback |
|---|---|---|
| Author wants a presence check too | `dashboard-caption-audit` | Author checks each sheet manually for missing titles/captions |
| Author wants typo check alongside | `spellcheck` | Author reads through for typos manually |
| Author wants a full dashboard critique | `viz-critique-pro-studio` | Author reviews against their team's design standard |
| Author wants a plain-language rewrite of the whole dashboard | `stakeholder-translator` | Author composes a stakeholder paragraph from the rewrites |

## Standalone use

The rewrite set and numbered Desktop steps are self-contained.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before running T1-T6, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (T4, T5, text inside the app), keep what still works (titles, captions, placeholder and default names, dashboard caption), say what wasn't checked, never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

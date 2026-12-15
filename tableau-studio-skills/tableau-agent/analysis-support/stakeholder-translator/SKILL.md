---
name: stakeholder-translator
description: "Use when the user says 'Translate this for my VP', 'plain-language version', 'explain this to a non-analyst', 'jargon-free summary'. Turns a dashboard into one page for a non-technical audience: what it answers, what it doesn't, likely questions, and the key chart. Read-only."
---

# Tableau Stakeholder Translator

Produces a plain-language translation of what a Tableau dashboard answers, in the voice of the stakeholder who will consume it. Scope-aware: names what the dashboard does NOT answer, so the author does not overclaim in the meeting.

## When to use

Author has built a technical dashboard and needs to describe it to a non-technical stakeholder. Wants a short rewrite plus the questions that stakeholder is likely to ask, not a design critique.

Translate a Tableau dashboard into plain language for a non-technical stakeholder. Produces a one-page translation layer. what this answers in plain words, what this does NOT answer, three likely follow-up questions, and the one chart that carries the headline. Audience-shaped voice from a locked 5-profile taxonomy (C-suite, business sponsor, operational manager, external customer, cross-functional peer). Read-only. Trigger on "translate this for my VP", "plain language version", "explain this to a non-analyst", "stakeholder version", "jargon-free summary", "what does this answer in their words". Do NOT trigger for. presenter scripts (route to dashboard-walkthrough-generator), metric dictionaries (route to data-scribe), handoff onepagers (route to workbook-summary-onepager), dashboard-level critique (route to viz-critique-pro-studio), authoring or editing anything in Desktop (out of scope).

## Reference files

- **`skill-expertise/stakeholder-voice-guide.md`.** Five locked audience profiles (C-suite, business sponsor, operational manager, external customer, cross-functional peer) with vocabulary rules and follow-up-question patterns.
- **`skill-expertise/jargon-swap-list.md`.** Common analyst-jargon terms with plain-language substitutions, keyed by audience profile.
- **`skill-expertise/data_apps.md`.** How to find data app sheets and dashboard extensions, which rules change for them, and the one line to add.

## Scope

- **IN.** One dashboard per translation (up to 3 named dashboards per run, one translation each). Read-only. The five locked audience profiles. Plain-language translation, scope boundaries, follow-up questions and headline chart.
- **OUT.** Presenter scripts (`dashboard-walkthrough-generator`), metric dictionaries (`data-scribe`), handoff onepagers (`workbook-summary-onepager`), design critique (`viz-critique-pro-studio`), editing anything in Desktop. Stating conclusions the dashboard does not assert (HC-3).
- **Edge cases.**
  - Workbook has no dashboards: offer to translate a named worksheet or story instead (Error Handling).
  - Story: translate it as one target, using its story-point captions and the sheets they show.
  - Single worksheet: translate it as a one-sheet target; section 5 names that sheet.
  - Several dashboards named: up to 3 per run, one full translation each in the order named; for more than 3, ask which 3 to do first.
  - Splash / navigation page: flagged, not translated (Error Handling).

## Hard Constraints

- **HC-1 Read-only.** No mutation.
- **HC-2 Author declares audience before output.** Five locked profiles.
- **HC-3 Translation names structure and framing, never fabricates conclusions.** "This dashboard shows how our customer count has moved by region" is fine. "Customer growth is strong" is not.
- **HC-4 Honest "already plain" verdict.** If the dashboard labels and captions already read in plain language, say so and offer only the follow-up-question section.
- **HC-5 Required "What this does NOT answer" section.** Prevents overclaiming. The skill always surfaces at least one scope boundary even when the dashboard is clean.
- **HC-6 Standalone-safe routing.** Handoffs to dashboard-walkthrough-generator, data-scribe, workbook-summary-onepager all optional with manual fallbacks.
- **HC-7 Audience taxonomy locked.** No ad-hoc audience types.
- **HC-8 No pasted URLs to community resources.**

## Workflow

**Tools used.**

| Tool | Step | Purpose | Branch / skip rule |
|---|---|---|---|
| `get-sheets` (`kind: dashboard`) | 1 | Enumerate dashboards and confirm the target | Always |
| `get-workbook-extensions` | 1 | Which worksheets are data apps and which dashboards hold extensions (`skill-expertise/data_apps.md`, Detection) | Always; once, right after `get-sheets` (`kind: dashboard`) |
| `get-sheets` (`kind: worksheet`) | 3 | Resolve zone-to-sheet mapping; sheets cited in sections 4-5 (V9) | Always |
| `get-xml` (`kind: dashboard`) | 3 | Load-bearing read: title, caption, label and tooltip text, zone sizes and positions | Always for a dashboard target; reused on a mid-session voice change |
| `get-xml` (`kind: none`) | 3 | Mark class of each placed sheet (KPI/BAN tile rule); story text for a story target | Only when the headline tie-break or the 15+ sheet rule needs it, the target is a story, or `get-workbook-extensions` failed (rung 2 of data app detection) |
| `get-xml` (`kind: worksheet`) | 3 | Title, caption and tooltip text of a worksheet target | Only for a worksheet target in a workbook with no dashboards |
| `list-available-fields` | 4 | Resolve technical field names for jargon-swap lookups | Skip under HC-4 already plain, or when the text has no jargon (detection rule below) |
| `get-sheets` | 4 | Data-source names for the Business sponsor "sourced from X" clarification | Skip for C-suite and Operational manager |
| `activate-sheet` then `capture-window-screenshot` | 5 | Confirm the headline chart when zone XML is ambiguous (two zones tie on size, or mark classes are Automatic) | Optional; switch back to the sheet the user was on afterward. A screenshot shows only what is on screen; never use it as data. `export-dashboard-image` is the alternative if the window can't be captured. |

**Why `get-xml` (`kind: dashboard`), not `get-xml` (`kind: worksheet`).** In earlier builds, `get-xml` (`kind: worksheet`) returned 500/`operation-failed` errors on sheets already placed on a dashboard with real data (exactly the sheets this skill reads). This did not recur in the 2026-12-03 re-test, but the skill keeps reading via `get-xml` (`kind: dashboard`) as a precaution.

**Detection rules.**
- **Jargon present:** a case-insensitive match, in title, caption, label or tooltip text, of any term in `jargon-swap-list.md`, a bracketed field reference (`[...]`), or an aggregation pattern (`SUM(`, `AVG(`, `COUNT(`, `COUNTD(`, `MIN(`, `MAX(`, `MEDIAN(`, `ATTR(`). No match = HC-4 already plain. Text inside a data app or extension isn't in the workbook XML, so the verdict covers only the text the XML holds.
- **Spatial priority:** zones sorted by `y` ascending, then `x` ascending, from the dashboard XML.
- **KPI/BAN tile:** a zone holding a sheet whose mark class is Text, or Automatic with nothing on Rows and Columns (from the `get-xml` `kind: none` read). Largest tile = largest `w` x `h`. A data app sheet or dashboard extension zone is never a tile (empty shelves are how data apps look), and a "content not readable" sheet is not counted as one.
- **Long text:** read every tooltip and caption in full for detection, but quote or paraphrase at most its first 2 sentences or 200 characters, whichever is shorter.

**General call-skipping rule.** Skip any read whose output the current branch cannot use. This already applies to `get-sheets` for C-suite/Operational audiences (above); it also applies to `list-available-fields` under the HC-4 "already plain" branch. If `get-xml` (`kind: dashboard`) text shows no analyst-jargon surfaces, do not call `list-available-fields` for jargon-swap lookups, since there is nothing left to swap.

**Mid-session audience change.** When the author asks for a different voice after already receiving output (see Error Handling table below), reuse the `get-xml` (`kind: dashboard`) read already in hand. Do not re-call it. Only the voice-dependent prose is regenerated.

Steps:

1. Call `get-sheets` (`kind: dashboard`). Confirm target. If `get-sheets` (`kind: dashboard`) returns empty or errors, state so and offer to walk through the stakeholder-voice-guide as reading reference until a workbook is open. If a workbook is open but has no dashboards, follow the Error Handling row for that case. If the author named several dashboards, run steps 3-5 once per dashboard (up to 3).
1a. **Data app detection.** Call `get-workbook-extensions` once and follow `skill-expertise/data_apps.md` (Detection); rung 2 waits for the step 3 reads. Mark each sheet on the target data app, possible data app, content not readable, or normal, and apply that file's table in steps 3-5. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip the KPI/BAN tile, headline and splash-page rules for it, and name it in section 1.
2. Ask the author to declare the audience from the five locked profiles. Map any non-standard phrasing before proceeding.
3. Call `get-xml` (`kind: dashboard`) to read current title, caption, and tooltip text.
4. Apply the jargon-swap-list against identified technical terms (detection rule above). For the Business sponsor and External customer voices, if a data-scribe metric dictionary or a `workbook_summary/1` is already in this session, reuse its metric definitions instead of writing new ones.
5. Generate the five-section output, plus section 6 only when its firing rule is met.
6. Optional save, only if the author asks: ask the format (`.md` or `.txt`) and confirm the path. Propose the Downloads folder as the default, but write only after the author confirms the path. On failure, see Error Handling.

## Audience taxonomy (locked)

Full detail in `skill-expertise/stakeholder-voice-guide.md`.

- **C-suite.** 1-2 minute attention budget. Headline only. Strategic follow-ups.
- **Business sponsor.** 3-5 minute budget. Named metrics with definitions. Follow-ups about expectations.
- **Operational manager.** 3-5 minute budget. What to do next. Follow-ups are tactical.
- **External customer.** 5-10 minute budget. Define everything. Follow-ups are clarifying.
- **Cross-functional peer.** 3-5 minute budget. Shared vocabulary from their function. Follow-ups are relational ("how does this affect my team").

## Error Handling

| Failure | Cause | Recovery |
|---|---|---|
| `get-sheets` (`kind: dashboard`) returns empty or errors | No workbook open | State plainly that no workbook was found. Offer to walk through the stakeholder-voice-guide and jargon-swap-list as reading reference until a workbook is open. Do not proceed on an assumed dashboard. |
| Workbook is open but has zero dashboards | Worksheet-only or story-only workbook | Say so, list the worksheets and stories from `get-sheets`, and offer to translate one the author names: a worksheet via `get-xml` (`kind: worksheet`), a story via `get-xml` (`kind: none`). Use the same five-section output; section 5 names the sheet (or story point) that carries the headline. Never pick the target yourself. |
| Dashboard already reads in plain language | Dashboard title, captions, and tooltips use plain-language terms with no analyst-jargon surfaces | Per HC-4, state "The dashboard already reads in plain language. Here is the follow-up-question set anyway." Deliver sections 3-5 (scope boundaries, three questions, headline chart). Skip section 2 (translation paragraph) explicitly. |
| `get-xml` (`kind: dashboard`) returns empty, errors, or missing text | Dashboard XML corrupted, Studio tool failure, or dashboard was never saved after last change | Fall back to `get-sheets` (`kind: worksheet`) and `list-available-fields` for sheet and field enumeration only. State plainly in the output: "Dashboard title and caption text could not be read; translation uses sheet and field names only." Do not fabricate title text. |
| `get-sheets` (`kind: worksheet`) or `list-available-fields` returns empty or errors | Workbook has no worksheets enumerated, or field metadata call fails | Fall back to data already read from `get-xml` (`kind: dashboard`). State plainly: "Jargon-swap lookups used dashboard XML only; worksheet/field metadata was unavailable." Do not fabricate sheet or field names. |
| Author declares non-standard audience ("my boss's boss", "a mixed group", "the readout") | Audience outside the five locked profiles | Map to the closest locked profile per stakeholder-voice-guide.md mapping rules. State the mapping in the output ("Mapping 'the readout' to C-suite voice because that's the typical skip-level audience"). Let the author correct the mapping if wrong. |
| Author declines to pick an audience ("just pick one", silence, "whatever works") | Author wants the output but does not want to answer the audience question | Default to **Business sponsor** voice (middle of the five profiles for voice-mixing risk, assumes some business vocabulary but defines terms on first use). State the default plainly: "Defaulting to Business sponsor voice because you did not declare one. Say 'use C-suite voice' or any other profile and I will re-emit." Deliver the full output; do not loop on the audience question. |
| Author changes the audience mid-run | Author declared one audience, received the translation, then asks for a different voice | Do not force a full rerun. Re-emit sections 2 (translation paragraph) and 4 (three questions in stakeholder voice) in the new voice. Sections 1 (confirmation), 3 (scope boundaries), and 5 (headline chart) stay. State plainly: "Rewriting translation and questions in [new audience] voice. Scope boundaries and headline chart unchanged." |
| Author asks for a conclusion the dashboard does not support ("tell me we're growing", "say the Northeast is strongest") | User requests an interpretive statement rather than a plain-language translation | Per HC-3, do not fabricate. State plainly: "The dashboard does not assert that conclusion. The translation names what the dashboard shows structurally; the interpretation is yours to make." Add the request as a scope-boundary bullet in section 3. |
| Opt-in file save fails (`.md` / `.txt` write errors) | Filesystem permissions, path collision, disk full, or user cancels | Emit the full translation content inline in chat regardless of save status. State the save failure plainly with path and error. Never gate the translation itself on the save succeeding. The Downloads folder is the proposed default, used only after the author confirms the path (Workflow step 6). |
| Dashboard has 15+ sheets (scalability edge) | Large dashboard with more sheets than fit in a translation of this length | Translate the primary surface (KPI tile + headline chart + 1-2 supporting views). State plainly: "This dashboard has [N] sheets. Translation covers the primary [K] sheets by spatial priority. [N-K] additional sheets are not translated; say 'extend to all sheets' or name specific ones to add." Do not emit a 15-section translation; it exceeds a stakeholder's attention budget regardless of audience. |
| Cross-functional peer declared without specifying the peer's function | Author picked Cross-functional peer voice (e.g., "translate this for a peer") without naming the peer's domain. The voice depends on the function (Product → roadmap/feature vocabulary; Marketing → campaign/attribution vocabulary; Sales → pipeline/quota vocabulary; Support → ticket/CSAT vocabulary) | Ask once: "Which function is this peer in: Product, Marketing, Sales, or Support?" If the author answers, use that function's vocabulary. If the author says "just pick one" or declines, default to **Product** (safest generalization: product vocabulary is widely understood across teams). State the default plainly: "Defaulting to Product function because you did not name one. Say 'they are in Sales' or any other function and I will re-emit." Deliver the full output; do not loop. |
| Dashboard appears to be a splash / navigation / cover page | Dashboard has very few sheets, text-only zones dominate, nav buttons or image zones carry the layout, or the only sheet is a title/branding placeholder with no measure encoding. HC-4 "already plain" might fire by accident on such a dashboard, but there is no actual data content to translate | Detect the splash pattern (fewer than 2 data-encoding sheets, or more text/image zones than chart zones). State plainly: "This dashboard appears to be a cover or navigation page rather than a content dashboard. Point me at the content dashboard it links to and I will translate that one. If you did want this one translated anyway (e.g. the cover text itself is the deliverable), say 'translate the cover page' and I will proceed." Do not emit the five-section translation on a splash page. Do not falsely trigger the HC-4 verdict. Data app sheets and dashboard extension zones count as content zones, never as text, image or placeholder zones, so a dashboard built from data apps is never flagged as a splash page for that reason. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Tool missing on this build, tool error, or output without sheet names | Use rung 2 of data app detection (worksheet XML from the `get-xml` (`kind: none`) read, or `get-xml` (`kind: worksheet`) for a worksheet target) and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (Partial line); never call them empty. |
| An extension is listed but its sheet can't be matched to a sheet name | Extension list names an object this run can't find | Name it in section 1 as "sheet not identified", and treat every shelf-less sheet on the target as not checked for the KPI/BAN tile, headline and splash-page rules (Partial line). |
| A sheet's XML has no fields on any shelf, and the extension list was available and doesn't name it | Ordinary sheet with nothing on it | Treat it as a normal sheet with nothing on it; the usual KPI/BAN tile, headline and splash-page rules apply. |

## Output format (five sections, plus optional section 6)

1. **Audience and dashboard confirmed.** One sentence with the mapping if the audience was non-standard. When data apps or extensions were found, add the data app line (`skill-expertise/data_apps.md`, What to tell the user).
2. **What this answers (in their words).** One paragraph. Plain language. Jargon swapped per jargon-swap-list. A data app sheet is described as a data app (custom extension) whose content isn't readable from the workbook, never as empty or simple.
3. **What this does NOT answer.** Required scope boundaries. At least 2 bullet points even on a clean dashboard (HC-5).
4. **Three likely follow-up questions.** Each with: the question in stakeholder voice, where the dashboard answers it (sheet + data point), where it doesn't (if applicable). A data app sheet is never cited as the sheet + data point; a question only an app might answer is marked not confirmed.
5. **The one chart that tells the headline.** Named sheet + 1-sentence framing of why that sheet carries the headline. Tie-break rule when more than one sheet looks headline-worthy: prefer the sheet containing the single largest KPI/BAN tile; if none exists, prefer the topmost-left sheet in the dashboard's zone order. Data app and content-not-readable sheets are not candidates; if no other sheet is, say the headline chart can't be chosen from the workbook.
6. **Optional: numbered Desktop steps** for rewriting a title, caption, or tooltip. Fires only when a label the stakeholder will see on the dashboard still contains jargon (detection rule) that the declared audience voice would fail under V8. Otherwise omit it; it is addressed to the author, not the stakeholder.

Skeleton (bold headers as shown; bullet counts are minimums or exact as stated):

```
**Audience and dashboard confirmed.** [Dashboard name], [profile] voice. [Mapping 'X' to [profile] because ... , only if non-standard]

**What this answers (in their words).**
[One paragraph, plain language, jargon swapped.]

**What this does NOT answer.**
- [Scope boundary 1]
- [Scope boundary 2]
- [More if needed]

**Three likely follow-up questions.**
1. [Question in stakeholder voice] [Answered via (sheet + data point) | Not answered by this dashboard.]
2. [...]
3. [...]

**The one chart that tells the headline.**
[Sheet name], [one sentence on why it carries the headline].

[Only if section 6 fires:]
**Desktop steps to support this translation.**
1. [...]
```

## Validation Gate

- **V1.** Audience is one of five locked profiles.
- **V2.** Dashboard named explicitly.
- **V3.** Translation uses plain language (jargon-swap-list applied).
- **V4.** "What this does NOT answer" section is present with at least 2 bullets.
- **V5.** Three follow-up questions, each tied to a specific data point OR explicitly flagged as "the dashboard does not answer this."
- **V6.** No fabricated business conclusions (HC-3).
- **V7.** No URLs pasted.
- **V8.** Voice consistency across the entire output. Sections 2 (translation paragraph), 4 (three questions in stakeholder voice), and the headline-chart framing in section 5 all use the declared audience voice. No sentence in a C-suite run contains analyst-level jargon (named LODs, aggregation syntax, chart-mechanic references). No sentence in an External customer run assumes internal product knowledge. No sentence in a Cross-functional peer run uses the sender's domain jargon when their jargon is different. If any section drifts from the declared voice, revise before shipping.
- **V9.** Every sheet and field named in sections 4-5 appears in this run's `get-sheets` / `get-xml` reads. Fail: replace it with a sheet or field that does, or mark the question not answered.
- **V10.** A final re-scan of sections 2-5 against the detection rule (jargon-swap-list terms, bracketed field references, aggregation patterns) finds no unswapped term for the declared audience. Sheet and dashboard names, and the word "dashboard" used for the thing being translated (as in HC-3's example), are exempt. Fail: swap the term and re-run V8.

## Anti-patterns

- Fabricating a conclusion in plain language ("revenue is strong" → "customer growth is strong" is the same violation in a different voice).
- Skipping the "What this does NOT answer" section when the dashboard looks clean.
- Running C-suite voice with analyst-level jargon.
- Mapping an unknown audience to "cross-functional peer" without stating the mapping.
- Promising the dashboard answers a stakeholder question it does not have the data to answer.
- Calling a data app sheet empty or simple, treating it as a KPI tile or cover page, or guessing what it shows or how it renders (`skill-expertise/data_apps.md`).

## Composability

Standalone-safe.

| Situation | Route target (if installed) | Manual fallback |
|---|---|---|
| Author wants a presenter script after the translation | `dashboard-walkthrough-generator` | Author uses the translation sections directly as talking points |
| Author wants a metric dictionary alongside | `data-scribe` | Author pastes the "what this answers" paragraph plus a field list manually |
| Author wants a stakeholder-handoff onepager | `workbook-summary-onepager` | Author merges the translation + a one-paragraph headline |

**Optional handoff block.** When the author asks for it, or is handing off to `dashboard-walkthrough-generator` or `workbook-summary-onepager`, append after the output:

```
stakeholder_translation:
  audience: [C-suite | Business sponsor | Operational manager | External customer | Cross-functional peer]
  dashboard: [name]
  answers: [the section 2 paragraph]
  not_answered:
    - [section 3 bullet]
  headline_sheet: [section 5 sheet name]
```

## Standalone use

The five-section output (plus optional section 6) is self-contained. Author can send it to the stakeholder directly or paste into email.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before any rule judges a sheet: the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (KPI/BAN tile, headline and splash-page rules), keep what still works (names, titles, captions, tooltips, zone positions), say what wasn't checked, and never guess. Data app sheets skipped by design don't make the run Partial; content-not-readable sheets do.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

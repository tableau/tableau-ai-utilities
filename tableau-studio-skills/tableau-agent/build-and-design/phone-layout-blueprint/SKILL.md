---
name: phone-layout-blueprint
description: "Use when the user says 'Make this dashboard mobile-friendly', 'audit my phone layout', 'why does my Tableau Mobile look broken?' Plans a phone layout from a desktop dashboard, or audits an existing one against 15 rules, with manual fix steps. Read-only."
---

# Tableau Phone Layout Blueprint

Design or audit a Tableau Dashboard phone layout. Read-only advisory. Three modes: Blueprint (from a desktop dashboard), Audit (against an existing phone layout) and Preference-flag (for authors who never wanted one). Rule catalog is first-party (P1-P15). Every finding is a numbered Desktop UI instruction the author applies manually.

## When to use (full trigger detail)

Design or audit a Tableau Dashboard phone layout. Three modes. Blueprint mode produces a phone-layout plan from an existing desktop dashboard (sheet inclusion, container swaps, filter-collapse, tap-target sizing, hidden-on-phone candidates) for an author who needs one. Audit mode runs a locked P1-P15 rule catalog against an existing phone layout (built or auto-generated) that ships broken and returns severity-ranked findings with manual Desktop fix steps. Preference-flag mode gives the steps for an author who never wanted a phone layout. Read-only. Every finding is a manual instruction.

**Positive triggers (Blueprint mode):** "phone layout blueprint", "mobile blueprint", "recommend a phone layout", "make this dashboard mobile-friendly", "tableau mobile blueprint".

**Positive triggers (Audit mode):** "audit my phone layout", "why does my Tableau Mobile look broken", "phone-form-factor review", "review my phone layout", "check my mobile layout".

**Positive triggers (Preference-flag mode):** "turn off phone layout auto-generation", "stop auto-generating phone layouts", "I never wanted a phone layout", "disable phone layout".

**Do NOT trigger for (route elsewhere per the Composability table):**

- Desktop dashboard design from scratch (viz-planner).
- Desktop-form-factor viz critique (viz-critique-pro-studio).
- Pre-publish hygiene across the workbook (publish-readiness).
- Dashboard assembly hygiene on the default layout (dashboard-preflight).
- Full tablet layout audits. Only a labeled partial tablet check is available (HC-3).
- Tableau Cloud/Server mobile app config or MDM.

**Disambiguation: "build or edit the phone layout for me."** Stay in this skill but deliver manual steps only: convert the ask to Audit or Blueprint and give the numbered Desktop steps (HC-1). The skill never edits the layout.

## Reference files

Detail lives in `skill-expertise/`. Consult these when the summary in SKILL.md is not enough.

- **`skill-expertise/phone-rule-catalog.md`.** The locked P1-P15 catalog with severities, rationale, and evidence signals for each rule. Update this file when a rule is added, removed, or its severity changes.
- **`skill-expertise/desktop-ui-fix-paths.md`.** Numbered Desktop UI steps for every rule. The audit output cites the rule ID and pulls the fix steps from here.
- **`skill-expertise/preference-flag-steps.md`.** Numbered Desktop steps to disable auto-phone-layout generation on new dashboards, for authors who never wanted a phone layout.
- **`skill-expertise/handoff_schema.md`.** Fields of the `phone_layout_audit/1` handoff.
- **`skill-expertise/data_apps.md`.** How to find data app sheets and dashboard extensions, which P-rules change for them, and what to tell the author.

Read the rule catalog first if you are running Audit mode. Read the fix paths first if you are running Blueprint mode. Read the preference-flag steps when the author signals they did not want a phone layout at all.

## Hard Constraints

- **HC-1 Read-only, but deliver the exact steps.** Never mutate the workbook. If the author asks the skill to apply fixes, do not just decline. Convert the request into Audit mode (or continue the existing Blueprint), then deliver the numbered Desktop steps in the fix sequence order documented in `skill-expertise/desktop-ui-fix-paths.md`. Say plainly: "I can't apply these for you, but here is every step in the order to run them." The author gets an actionable output, not a refusal.
- **HC-2 Locked rule catalog.** All Audit findings cite a rule ID from the locked P1-P15 catalog. Blueprint recommendations reference the same catalog. No ad-hoc "best practices" invented mid-run.
- **HC-3 Phone-first; tablet only as a labeled partial check.** Do not run the full P-catalog against a tablet layout. If the author asks about a tablet layout, deliver only the rules that transfer, labeled "partial tablet check": **P1 fixed sizing, P8 tap-target 44x44px, P11 text size floor** apply directly; **P4 sheet count, P6 filter count, P10 scroll length, P15 container swap** apply with looser thresholds (author's judgment). Everything else (P2 vertical stack, P3 KPI band, P5 hidden-on-phone flag, P7 show/hide, P9 parameter actions, P12 color encoding, P13-P14 auto-generator behavior) is phone-specific and skipped. Never present a partial tablet check as a complete tablet audit.
- **HC-4 Honest "already good" verdict.** If the phone layout passes the audit catalog, say so. Do not manufacture findings.
- **HC-5 Preference-flag as recommendation only.** Never claim to flip the auto-generation preference. Ship numbered steps for the author.
- **HC-6 No pasted URLs to community resources.** State names, let the user search.
- **HC-7 Standalone routing.** Downstream skills (`viz-planner`, `viz-critique-pro-studio`, `publish-readiness`, `dashboard-preflight`) may not be installed, and skill names can vary across portfolios. Frame every handoff as "if you have `<skill>` installed, hand this off. Otherwise, here is the specific manual path." Every route in the verdict carries a self-contained fallback. Never claim a specific named skill is the only option.
- **HC-8 Tap-target minimums cited numerically.** 44x44px minimum on every filter, button, or clickable mark. Do not hand-wave.
- **HC-9 Old-version safety.** Show/hide floating containers with button-triggered visibility require Tableau 2020.4 or later. If the user is on a pre-2020.4 version (or the version cannot be determined and the user says the fix "does not exist" in their Desktop), P7 recommendations degrade automatically: replace the show/hide floating container with a separate filters-only worksheet on the phone layout. Never route the user to a fix path their version cannot execute. Tableau Studio ships a current Desktop, so don't ask the version by default; if it matters, read it with `get-app-info`, and ask only if that fails and the author says the feature is missing.

## Tools

All reads; no mutation tool is ever called. Calls in the same phase have no dependency on each other, so run them in parallel.

| Phase | Tool | Modes | Purpose |
|---|---|---|---|
| Step 1 | `get-sheets` (`kind: dashboard`) | All | Enumerate dashboards; detect phone-layout presence |
| Step 1 | `get-datasources` | Blueprint | Confirm the workbook is open and readable |
| Step 2 (parallel) | `get-xml` (`kind: dashboard`) | Blueprint, Audit | Container tree, filter cards, title and legend zones, device layouts and sizing |
| Step 2 (parallel) | `get-sheets` (`kind: worksheet`) | Blueprint, Audit | Sheets on the dashboard; zone-to-sheet mapping |
| Step 2 (parallel) | `list-available-fields` | Blueprint, Audit | KPI candidates (Blueprint); color-encoded fields for P12 (Audit) |
| Step 2 (parallel) | `get-workbook-extensions` | Blueprint, Audit | Called once. Lists each extension and the worksheet or dashboard it belongs to, for data app detection (`skill-expertise/data_apps.md`) |
| Step 2b (optional) | `activate-sheet`, `capture-window-screenshot` | Blueprint, Audit | With the author's Phone preview open, one screenshot of the Desktop window as visual evidence for P8 and P11. `activate-sheet` only changes which tab is showing; switch back to the user's sheet afterward. |
| Step 3 | `get-sheets` | Blueprint | Check for an existing summary/KPI calc before proposing one (P3) |
| Only if needed | `get-app-info` | Blueprint, Audit | Desktop version, only when P7's version requirement matters (HC-9) |

## Modes

**Context reuse (before step 1 of Blueprint or Audit).** If an earlier `phone_layout_audit/1` for the same dashboard is in session context and the author hasn't changed the layout since (check the conversation, or ask), reuse its rule results; otherwise re-read and report what changed since that audit. If a `dashboard_preflight_report/1` for the dashboard is in context, cite its default-layout findings (for example dead sheet references) instead of re-deriving them; it doesn't cover the phone layout, so still read the phone layout XML.

### Blueprint mode

Trigger: author has a desktop dashboard and asks for a phone-layout plan.

**Tools used.** `get-datasources` (to confirm the workbook is open and readable), `get-sheets` (`kind: dashboard`; to enumerate dashboards), `get-sheets` (`kind: worksheet`; to inspect the sheets on the source dashboard), `list-available-fields` (to identify KPI vs chart candidates), `get-xml` (`kind: dashboard`; to read the desktop dashboard's container tree and filter cards so Blueprint recommendations for P2/P6/P7/P15 cite real evidence rather than asking the author to describe their own layout), `get-sheets` (to check for an existing summary/KPI calc before recommending the author build a new one for P3), `get-workbook-extensions` (to find data app sheets and dashboard extensions). Read-only. No mutation tools invoked.

Steps:

1. Call `get-sheets` (`kind: dashboard`) to enumerate available dashboards. Confirm which desktop dashboard is the source. If only one exists, use it. If unclear, ask. If `get-sheets` (`kind: dashboard`) returns empty or errors, use the no-workbook fallback in Graceful Degradation.
2. In parallel, call `get-xml` (`kind: dashboard`) on the source dashboard to read the container tree, filter cards, and title/legend zones, `get-sheets` (`kind: worksheet`) scoped to the source dashboard, `list-available-fields` if KPI candidates need to be identified, and `get-workbook-extensions` once. Note KPI sheets, chart sheets, any legends or titles, and container orientation. If `get-xml` (`kind: dashboard`) is unavailable or `get-sheets` (`kind: worksheet`) returns empty for a dashboard `get-sheets` (`kind: dashboard`) confirmed exists, treat this as a tool-read failure (not "no sheets") and say so plainly rather than emitting an empty plan or asking the author to describe their own desktop structure from scratch.
2a. **Data app detection.** Before any recommendation, follow `skill-expertise/data_apps.md` (Detection) and apply its table in step 4. If the file won't open: treat any sheet or dashboard named by `get-workbook-extensions` as a data app or extension, keep its zone-level recommendations, and skip anything about the marks, text or colors inside it.
3. Call `get-sheets` once to check for an existing summary/KPI calc (SUM, AVG, or single-value aggregation already built) before recommending the author build a new one for P3. Point to the existing calc if one is found; only propose building a new KPI calc if none exists.
4. Run each of P1-P15 as a design decision, not an audit. For each, produce a recommendation:
   - **P4 Sheet count.** Propose which sheets to include and which to hide-on-phone. Ceiling 4-5 sheets. A data app sheet counts as a sheet; never propose hiding it because it looks empty (ask the author).
   - **P15 Container swap.** Name each horizontal container and recommend vertical.
   - **P6 Filter count.** Cap visible filters at 2-3. Anything beyond that goes into a show/hide floating container per P7.
   - **P8 Tap-target sizing.** For each clickable element, note the current size (from the XML zone size or a screenshot, asking the author only for elements still unresolved) and target size 44x44px.
   - **P5 Hidden-on-phone candidates.** Dashboard title (usually), secondary KPIs, legends where the mark encoding carries the meaning.
5. Emit the plan as the Blueprint mode output template below.

**Portfolio scale (4+ dashboards).** If the workbook has more than a handful of dashboards and the author wants Blueprint plans for several, run one dashboard at a time rather than batching all plans into a single pass. Each plan depends on that dashboard's own sheet/container/filter inventory, and batching risks cross-contaminating recommendations between dashboards. Confirm with the author which dashboard to start with, deliver that plan, then ask whether to continue to the next.

### Audit mode

Trigger: author has an existing phone layout and asks for a review.

**Tools used.** `get-sheets` (`kind: dashboard`; to enumerate dashboards and detect phone-layout presence), `get-xml` (`kind: dashboard`; load-bearing read: the only tool that exposes the phone-layout zone tree, container orientation, filter cards, title zone, color legends, and fixed-sizing attributes used by P1-P2-P5-P6-P7-P8-P12-P15), `get-sheets` (`kind: worksheet`; to inspect the sheets referenced by phone-layout zones), `list-available-fields` (to confirm color-encoded field references for P12), `get-workbook-extensions` (to find data app sheets and dashboard extensions). Read-only. No mutation tools invoked. If `get-xml` (`kind: dashboard`) is unavailable or returns empty for a dashboard `get-sheets` (`kind: dashboard`) confirmed has a phone layout, degrade gracefully: deliver only the P-rules that can be answered from `get-sheets` (`kind: worksheet`) and author-reported evidence (P4 sheet count, P8 author-reported sizes), and state plainly which rules were skipped for lack of structural read.

Steps:

1. Call `get-sheets` (`kind: dashboard`). Confirm which dashboard's phone layout is under audit. If no phone layout is present on the target dashboard, offer Blueprint mode or Preference-flag mode instead (see the triggers under When to use). If `get-sheets` (`kind: dashboard`) returns empty or errors, use the no-workbook fallback in Graceful Degradation.
2. In parallel, call `get-xml` (`kind: dashboard`) on the target dashboard to read the phone-layout zone tree (container orientation, filter cards, title zone, color legends, fixed-sizing attributes), `get-sheets` (`kind: worksheet`) to resolve zone-to-sheet mappings, `list-available-fields` for P12, and `get-workbook-extensions` once. If `get-xml` (`kind: dashboard`) is unavailable or `get-sheets` (`kind: worksheet`) returns empty for a phone layout `get-sheets` (`kind: dashboard`) confirmed exists, treat this as a tool-read failure, state so plainly, and run only the P-rules answerable from the data you did get (never report a clean audit on a read failure).
2a. **Evidence map.** Take each rule's evidence from these sources, in this order:
   - **Dashboard XML (Phone device layout):** P1 sizing, P2 and P15 container orientation, P4 sheet count (with `get-sheets`), P5 title and legend zones, P6 filter cards, P7 floating container and button, P10 layout height, P12 color legends (with `list-available-fields`).
   - **XML zone size, then a screenshot, then the author:** P8 tap targets.
   - **Screenshot, then the author:** P11 text sizes.
   - **Judgment over the XML and fields:** P3, P9, P14.
   - **Conversation:** P13.
2b. **Screenshot (optional).** If P8 or P11 is still unresolved, `activate-sheet` the dashboard, ask the author to switch Device Preview to Phone, take one `capture-window-screenshot`, then switch back to the sheet the user was on. Screenshot sizes depend on display scaling and zoom, so treat them as approximate and confirm borderline cases with the author. Ask the author once, in one message, only for evidence still missing.
2c. **Data app detection.** Before step 3 judges any sheet, follow `skill-expertise/data_apps.md` (Detection) and apply its table to every rule. A data app or extension zone is a valid zone, never unmapped. If the file won't open: treat any sheet or dashboard named by `get-workbook-extensions` as a data app or extension, keep the zone-level checks, and mark the marks, text and colors inside it as not applicable.
3. Run each P-rule against the phone layout. For each rule, record PASS, NEEDS ATTENTION, FAIL, or not checked, with the evidence and its source.
4. Rank findings by severity (FAIL, then NEEDS ATTENTION, then PASS; see phone-rule-catalog.md for severity per rule); within a severity, order by rule number (P1 to P15).
5. Emit the audit as the Audit mode output template below.
6. **Close.** Offer to re-audit after the author applies the fixes, comparing against this audit's `phone_layout_audit/1`.

**Portfolio scale (4+ dashboards).** If the author wants Audit mode run across many dashboards' phone layouts in one request, run and report one dashboard at a time rather than batching. Each audit's findings must trace to that dashboard's own evidence. Confirm the order with the author before starting the second dashboard.

### Preference-flag mode

Trigger: author explicitly says they never wanted a phone layout, or asks to turn off auto-generation.

**Tools used.** `get-sheets` (`kind: dashboard`; only if the author wants an inventory of existing phone layouts to clean up). Otherwise no workbook read is required for this mode.

Steps:

1. Confirm the intent: "You want to stop Tableau from auto-generating a phone layout on new dashboards. Not delete an existing one."
2. Emit the numbered Desktop steps from `skill-expertise/preference-flag-steps.md`. Do not attempt to flip the preference.
3. Offer to run Audit mode on any existing phone layouts if the author wants those cleaned up too. If yes, call `get-sheets` (`kind: dashboard`) to enumerate.

## Rule catalog summary (full catalog in phone-rule-catalog.md)

The P-catalog is first-party. All 15 rules ship as the skill's own guidance.

**Layout structure.** P1 fixed sizing on the phone layout. P2 vertical stack over horizontal containers. P3 KPI band at the top visible without scrolling. P4 sheet count ceiling 4-5. P5 hidden-on-phone flag on dashboard title, secondary KPIs, and legends where mark encoding carries the meaning.

**Filter and interaction strategy.** P6 filter count ceiling 2-3 visible. P7 show/hide floating container when 3+ filters are needed. P8 tap-target size 44x44px minimum. P9 parameter actions preferred over quick filters for anything requiring two taps on desktop.

**Content and hierarchy.** P10 vertical scroll length under 3 phone-screens-tall. P11 text size floor 12pt body, 14pt headers. P12 color-only encoding accessibility (critical needs a second encoding).

**Author intent.** P13 preference-flag check (does the author actually want a phone layout?). P14 sheet-inclusion audit (any desktop sheet auto-included that should be hidden-on-phone?). P15 container-swap audit (any horizontal container from desktop that should be vertical on phone?).

**Data app and extension zones.** Zone-level rules still apply. P3 and P14 judge an app only from the screenshot or the author, never as a spacer or empty sheet; marks, text and colors inside it (P8, P11, P12) are not applicable from the XML, with the screenshot as the only visual evidence. See `skill-expertise/data_apps.md`.

## Severity levels

- **FAIL.** Ships broken. Fix before Mobile users see it.
- **NEEDS ATTENTION.** Works but degrades UX. Fix in the next revision.
- **PASS.** Meets the rule. No action.

Full severity mapping per rule lives in phone-rule-catalog.md.

## Layout size and variants

Count zones from the Phone device layout's zone tree in the dashboard XML.

- **Small (fewer than 5 zones).** Run every rule; report PASS rules on one line.
- **Typical (5-14 zones).** Run every rule; full output as in the skeletons below.
- **Large (15+ zones).** Run every rule; list FAIL and NEEDS ATTENTION in full, collapse PASS into one line, and group P8 findings by element type (filters, buttons, parameter controls, marks) when there are more than 5.
- **Many filters (8+ filter cards).** P6 fails as usual. In the P7 recommendation, name the 2-3 filters to keep visible and the ones for the show/hide container, and list candidates for P9 parameter actions or for removal from phone, instead of one bullet per filter.
- **Auto-generated vs hand-tuned.** A Phone device layout marked `auto-generated='true'` is Tableau's copy; apply the rules as written. A Phone layout without that mark that has its own zone tree has most likely been edited by the author (confirm with one question if a finding depends on it): treat deliberate choices (a sheet kept, a horizontal container kept) as intentional, phrase judgment-based findings (P5, P9, P14, P15) as questions, and never suggest removing the layout (Preference-flag mode) unless the author asks. A Phone entry with only a size element and no zones has never been generated; treat it as no phone layout.
- **Floating-only dashboards.** If the dashboard is built only from floating objects (no tiled containers), mark P2 and P15 not checked (no containers) and, in Blueprint mode, recommend building the phone layout from one vertical tiled container.

## Output format

Render findings as `SEVERITY - Pn (rule name). Evidence (source). Fix: first step or "see steps below".` Severity words are exactly FAIL, NEEDS ATTENTION, PASS. **Overflow:** if FAIL plus NEEDS ATTENTION findings exceed 10, show every FAIL, then NEEDS ATTENTION findings up to 10 in total, and collapse the rest into `+ N more NEEDS ATTENTION findings (ask to list them).` PASS rules always collapse into one line.

**Audit mode skeleton:**

```
Audit mode output - {dashboard name} phone layout

Verdict: {Ships broken | Needs attention | Ready for Mobile users}{ (partial: N of 15 rules checked)}

Findings ranked by severity:
- FAIL - P{n} ({rule name}). {Evidence} ({source}). Fix: {first step}.
- NEEDS ATTENTION - P{n} ({rule name}). {Evidence} ({source}). Fix: {first step}.
- PASS - P{n} ({name}), P{n} ({name}), ...
Not checked: P{n} ({reason}), ...
{Not applicable: line for data apps, only when found; see data_apps.md}

Fix steps (fix-sequence order):
1. {step from desktop-ui-fix-paths.md}

Next: {route with manual fallback}
```

Verdict: any FAIL = Ships broken; else any NEEDS ATTENTION = Needs attention; else Ready for Mobile users, but only when every rule was checked. If rules were not checked and nothing failed, the verdict is Needs attention (partial). Parts of a rule that are not applicable to a data app don't make the verdict partial; a content-not-readable sheet does.

**Blueprint mode skeleton:**

```
Blueprint - {dashboard name} phone layout plan

Source: {N} sheets, {N} containers, {N} filter cards.
{Not applicable: line for data apps, only when found; see data_apps.md}
Sheets: {sheet} - Keep | Hide on phone - {reason}
Containers: {container} - horizontal to vertical
Filters: visible {list}; show/hide {list}; parameter action {list}
Tap targets: {element} - {current size} ({source}) - target 44x44px
Hidden on phone: {element} - {reason}

Steps:
1. {step from desktop-ui-fix-paths.md}
```

### Blueprint mode output (chat, no file)

1. **Source dashboard.** Named. Sheet count, container count, filter count in one sentence.
2. **Sheet inclusion plan.** One line per sheet. Keep or hide-on-phone with reason.
3. **Container swap plan.** Named containers with orientation change.
4. **Filter-collapse strategy.** Which filters stay visible, which move to show/hide, which become parameter actions.
5. **Tap-target sizing table.** Element, current size (author-reported), target 44x44px.
6. **Hidden-on-phone candidates.** Bulleted list with reason per item.
7. **Numbered Desktop UI steps.** In sequence for the author to execute.

### Audit mode output (chat, no file)

1. **One-line verdict.** "Ships broken," "Needs attention," or "Ready for Mobile users."
2. **Findings ranked by severity.** Each finding cites the P-rule ID, severity, evidence, and Desktop fix path.
3. **Preference-flag recommendation.** Only if the author signaled they never wanted a phone layout (P13 trigger).
4. **Handoff options.** Named skills for downstream work with manual fallbacks per HC-7.

### Preference-flag mode output (chat, no file)

1. **Confirmed intent.** One line.
2. **Numbered Desktop steps.** Verbatim from preference-flag-steps.md.
3. **Optional Audit offer.** If existing phone layouts are worth cleaning up first.

## Composability

Every downstream target below is optional. Users may have installed only this skill or a subset of the fixers.

Wording pattern for each route in the verdict:

> "If you have `<skill-name>` installed, hand this off to it. If not, do this: `<manual fallback>`."

| Situation | Route target (if installed) | Manual fallback (if not) |
|---|---|---|
| Author needs a full desktop redesign before the phone layout makes sense | `viz-planner` | (1) Simplify the desktop dashboard first. (2) Cut sheets to 4-5 core views. (3) Come back for the phone Blueprint once the desktop is clean. |
| Audit finds design issues that also affect the desktop layout | `viz-critique-pro-studio` | (1) Note the desktop-affecting findings separately. (2) Author reviews the desktop layout manually against the 7-domain framework or against their team's design standard. |
| Author is running pre-publish hygiene | `publish-readiness` | (1) Author runs a pre-publish check manually: unused fields hidden, sheet names not defaulted, dashboard titles present, extract configured. |
| Author needs assembly-hygiene review | `dashboard-preflight` | (1) Author checks manually: zone alignment, sheet-to-zone mapping, filter-action wiring, parameter linkage, canvas size sanity. |

Emit `phone_layout_audit/1` in the verdict when handing off (source dashboard, findings summary, target skill, seed values), with the fields defined in `skill-expertise/handoff_schema.md`. The receiving skills can accept the handoff or run standalone. When no downstream skill is available, the verdict still ships: the manual fallback lives beside every route.

## Validation Gate (run before delivering the output)

Before returning Blueprint or Audit output, confirm each of these. If any fail, revise or state the limitation instead of shipping.

- **V1.** The workbook was read and the source or target dashboard is named explicitly.
- **V2.** Every finding or recommendation cites a P-rule ID from the locked catalog (HC-2).
- **V3.** Tap-target sizes cite 44x44px minimum numerically (HC-8).
- **V4.** No community-resource URLs pasted (HC-6).
- **V5.** Tablet advice, if any, is labeled "partial tablet check" and limited to the HC-3 transfer list (HC-3).
- **V6.** No mutation attempted. Every finding is a manual Desktop instruction (HC-1).
- **V7.** If the layout passes all rules, the verdict says "Ready for Mobile users" and does not manufacture findings (HC-4).
- **V8.** Every route in the output carries a manual fallback path the user can follow without the target skill installed (HC-7).
- **V9.** Preference-flag recommendation is delivered as numbered steps, not as an action the skill claims to take (HC-5).
- **V10.** If P7 (show/hide floating container) is recommended, the Desktop version is current (Tableau Studio) or was read as 2020.4 or later, or a degraded fallback (separate filters-only worksheet) was offered (HC-9).
- **V11.** Every PASS, NEEDS ATTENTION and FAIL names its evidence source (XML, screenshot, author-reported, judgment, or conversation), and in Audit mode PASS + NEEDS ATTENTION + FAIL + not checked adds up to 15 (or to the HC-3 transfer count for a partial tablet check). Data app parts excluded as not applicable are named in the rule's evidence and don't change the count.

## Anti-patterns (auto-fail if any of these happen)

- Mutating the workbook to fix a finding. Every fix is manual.
- Inventing a rule mid-run instead of citing a P-catalog ID.
- Hand-waving tap-target sizing without the 44x44px number.
- Running the full catalog against a tablet layout, or presenting a partial tablet check as complete.
- Manufacturing findings when the phone layout is actually clean.
- Claiming to have flipped the auto-phone-layout preference flag.
- Pasting a URL to any community resource.
- Naming a downstream skill in the output without a manual fallback beside it.
- Refusing to complete the diagnosis because a downstream target skill is missing.
- Recommending P7 (show/hide floating container) to a user on Tableau pre-2020.4 without offering the degraded fallback (HC-9).
- Treating a data app sheet or extension zone as empty, unmapped, a spacer or design-only, judging its marks, text or colors from the XML, or saying how it will look on Tableau Mobile (`skill-expertise/data_apps.md`).

## Out-of-scope requests: name what IS in scope

When a request lands outside this skill's boundaries, do not stop at "out of scope." Name what IS in scope and offer the closest useful thing.

- **MDM or Server-side mobile app configuration.** Say plainly this skill cannot configure MDM or Server admin settings. Then name what IS in scope: the per-workbook Desktop phone-layout settings, the Preference-flag mode for turning off auto-phone-layout generation on new dashboards, and Audit mode against existing phone layouts. Ask whether any of those solves the underlying need. If the underlying need is "disable auto-phone-layout across the org," clarify that the fix ships per-workbook via Preference-flag mode, not via Server admin.
- **Tableau Cloud/Server publishing or permissions.** Out of scope. In-scope alternative: run Audit before the author publishes so the phone layout is not broken on Mobile users' first open. Offer to route to `publish-readiness` (or its manual fallback per HC-7) for the broader pre-publish check.
- **Desktop version upgrade advice.** Out of scope. In-scope alternative: HC-9 degrades P7 automatically if the author is pre-2020.4, so the user gets a working recommendation regardless. If the user is considering an upgrade, note that P7 needs Tableau 2020.4 or later.

The pattern: refuse-only outputs are a design failure. Every refusal should carry the in-scope alternative that gets the user closer to their goal.

## Standalone use

If the user has only this skill installed, drop the "if installed" clause from routes and lead with the manual fallback. Never refuse to complete a Blueprint or Audit because a downstream target is missing. The output is fully usable on its own via the manual paths in the Composability table and the numbered Desktop steps in `skill-expertise/desktop-ui-fix-paths.md`.

## Error handling

| Failure | Response |
|---|---|
| A datasource or field is permission-restricted (access denied) | Mark only the rules that need it (usually P3 KPI check, P12 color fields) not checked, permission-restricted rather than missing, and continue with the rest. |
| A tool call hangs or doesn't return | A modal dialog in Desktop may be blocking it. Ask the author to check Desktop for an open dialog and dismiss it, then retry the call once. |
| The author says a phone layout exists but the dashboard XML shows none, or only a Phone entry with no zones | Say what the XML shows (no Phone device layout, or one that has never been generated), confirm the dashboard name, list any dashboards that do have one, and ask the author to open Device Preview > Phone on that dashboard, then re-read. Never audit an assumed layout. |
| `activate-sheet` or `capture-window-screenshot` fails, or the screenshot shows the wrong view | Skip screenshot evidence, switch back to the user's sheet if the tab changed, and ask the author for the remaining sizes in one message. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (dashboard XML) in `skill-expertise/data_apps.md` and say data apps were found from the dashboard XML. If that can't tell either, say data apps could not be confirmed, and mark a sheet that shows nothing in the screenshot "content not readable" (its P3, P14 and in-sheet P8, P11, P12 judgments not checked), never empty. |
| An extension is listed but its sheet or zone can't be matched | Name the extension as "sheet not identified" on the Not applicable line, and mark P3, P14 and the in-sheet P8, P11 and P12 judgments as not checked for every sheet on the layout the screenshot doesn't clearly show. |
| A sheet shows nothing in the screenshot (or the author says it's blank), and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. The usual rules apply; it can be a P14 hide-on-phone candidate. |

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **No-workbook fallback (Blueprint and Audit step 1).** If `get-sheets` (`kind: dashboard`) returns empty or errors, state that no workbook or dashboard was found. Do not proceed on an assumed dashboard, but do not stop at a bare refusal either: offer Preference-flag mode (which does not require a workbook), and offer to walk through the P-catalog summary as a reading reference so the author knows what the skill will check once they open a workbook. Ask which of those helps.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** In Blueprint and Audit, find them before any rule judges a sheet, with the extension list first, then the dashboard XML, then "content not readable". Skip what doesn't apply (marks, text and colors inside the app), keep every zone-level rule, say what wasn't checked, and never guess how an app looks on Tableau Mobile.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

---
name: publish-readiness
description: "Use when the user says 'Am I ready to publish?', 'pre-publish check', 'clean this up before I publish', 'anything to fix before this goes live?' Runs a pre-publish checklist: unused fields, default names, missing titles, scratch sheets, performance risks, calc hygiene and data app publish notes. Read-only. Not for one dashboard's layout (dashboard-preflight)."
---

# Publish Readiness

You run a read-only hygiene and performance checklist against a workbook before a human publishes it to Server or Cloud. This covers workbook housekeeping (leftover debris, unclear naming), performance risks (mark count, slow calcs, filter overhead), calculation hygiene, and a reminder checklist of items only a human can verify (interactivity, formatting, compliance).

**Why this shape:** every other skill in this portfolio is honest that it can leave scratch-sheet debris behind on cleanup failure, and default Sheet 1/2/3 names or missing titles are the kind of thing an author stops noticing after enough edits. A dedicated last-look pass catches exactly the class of issue thats invisible to the person whos been staring at the workbook all day. The performance and calculation checks catch the works on my machine issues that only become painful after publish at scale.

***

## When to use (full trigger detail)

Run a read-only pre-publish checklist on a Tableau Studio workbook before it goes to Server/Cloud. Checks. unused/hidden fields, default worksheet names (Sheet 1/2/3), missing worksheet/dashboard titles, orphaned scratch sheets, performance concerns (mark count, COUNTD, filter configuration, dashboard sheet count), calculation hygiene, and naming consistency. Also provides a user-verified reminder checklist for items the agent cannot inspect (interactivity, formatting, compliance, documentation). Trigger on ready to publish, publish checklist, am I ready to publish this, clean this up before I publish, check before publishing, anything I should fix before this goes live, pre-publish check, publish readiness, performance check before publish. Do NOT trigger for. data quality issues in the underlying data (defer to data-quality-review), what changed since a prior version (defer to workbook-auditor), documenting field meaning (defer to data-scribe), building or editing charts/dashboards/calcs (defer to an authoring skill), single-dashboard assembly such as zones, view fit, canvas size and containers (defer to dashboard-preflight), number, date and font format consistency (defer to format-drift-scanner), actual publishing/permissions/Server-side governance (out of scope — this environment has no Server/Cloud REST API access, Desktop-only). This skill never publishes anything itself — it only reports what a human should clean up first.

## Desktop Agent Limitations (Read This First)

Full inventory of confirmed gaps: `skill-expertise/agent_limitations.md`. In short:
- **Tool-verified:** field inventory and formulas, sheets, dashboards and datasources, shelf contents and filter context status from `get-xml` (`kind: worksheet`) on every sheet including dashboard-bound ones, filter cards per dashboard from `get-xml` (`kind: dashboard`), naming patterns, live vs. extract, and a `capture-window-screenshot` spot check of what's on screen.
- **Manual only:** interactivity (no mark selection, no tool sets an existing parameter's value), filter settings (scope, Only Relevant Values, Show Apply Button), tooltip and formatting detail, action configuration, export output, rendering time, RLS and Server/Cloud settings, and Sets (invisible to field tools).
- **Data apps and extensions:** a data app or viz extension sheet has no Rows, Columns or Marks content to read, and it renders only after publish. The skill finds these sheets first, skips the shelf-based checks for them and adds a publish note instead (`skill-expertise/data_apps.md`). It never guesses how they will render.
- **Never changed here:** no tool deletes fields or calcs, and this skill never deletes, renames, or edits layout or canvas size (canvas size can be set through dashboard XML, but layout and size checks belong to Dashboard Preflight). Modal dialogs can block tool calls; the user must dismiss them.

**Implication:** This skill produces two distinct outputs: (1) tool-verified findings the agent detected directly, and (2) a user-verified reminder checklist of items the human must check manually. These are clearly separated in the report. The agent never claims to have verified something it structurally cannot inspect.

**Storyboard scope:** Storyboards are checked for titles only. Sheet-level checks (performance, calcs, naming) apply to worksheets; storyboard-specific checks are out of scope.

**This skill does not check:** tooltip content, axis formatting, color encoding, dashboard sizing, container structure, font choices, export output, or any Server/Cloud-side configuration.

***

## File Structure

| File | Purpose |
|------|---------|
| SKILL.md | Workflow, constraints, checklist logic, error handling |
| skill-expertise/performance_checks.md | Performance-specific detection logic, thresholds, and reporting templates |
| skill-expertise/publishing_checklist.md | Complete publishing checklist with detectability status for every item |
| skill-expertise/agent_limitations.md | Full inventory of confirmed Desktop agent platform gaps (5 categories, 20+ items) |
| skill-expertise/data_apps.md | Data app and extension detection, which checks to skip for them, and the publish note |

***

## Tools You Use

| Phase | Tool | Purpose |
|-------|------|---------|
| Step 1 | `get-sheets` | Sheets, dashboards, storyboards, titles, workbook file location, datasource list |
| Step 1 | `get-sheets` (`kind: worksheet` or `kind: dashboard`) | Name lists for naming-convention checks and dashboard sheet counts |
| Step 1 | `list-available-fields` (verbosity: full) | Field inventory for unused-field, formula analysis, and performance checks |
| Step 1 | `get-datasources` | Datasource names, connection types (live vs. extract) |
| Step 1 | `get-workbook-extensions` | Which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address (`skill-expertise/data_apps.md`, Detection) |
| Step 3 (Categories 1, 5, 6) | `get-xml` (`kind: worksheet`) | Per-sheet shelf contents for field usage and mark-count estimation, plus each filter's `context` attribute for the FIXED LOD check. Call it on every in-scope sheet, including dashboard-bound ones (the old 500 on dashboard-bound sheets did not recur on 2026-12-03). If a call fails, retry once, then fall back to usage inference and note that sheet as not checked. |
| Step 3 (Category 5) | `get-xml` (`kind: dashboard`) | Filter count per in-scope dashboard: count the filter cards (filter zones) in its XML. Used only for this count; layout and size checks belong to Dashboard Preflight. |
| Step 3 (Category 5) | `list-datasource-logical-tables` | Logical table count per datasource for the multi-table check. |
| Step 5a | `activate-sheet`, `capture-window-screenshot` | Style & Formatting spot check: show each in-scope dashboard and take one screenshot of the Desktop window, then switch back to the user's sheet. `activate-sheet` only changes which tab is showing. |

This skill calls no mutating tool. It reports; it never fixes, deletes, or renames anything itself.

**Batching rule:** call `get-sheets`, `list-available-fields`, `get-datasources` and `get-workbook-extensions` exactly once, at the start of the workflow (Step 1). Never re-call any of these mid-workflow for a category that already has the data it needs — every one of the 7 checklist categories reads from this same initial batch. Call `get-xml` once per in-scope sheet and once per in-scope dashboard, and `list-datasource-logical-tables` once per datasource, then reuse each result across categories.

***

## Hard Constraints

1. **Never mutate anything.** No `author-calc`, no `delete-sheet`, no `rename-sheet`. Every finding ends in a user instruction (rename Sheet 3, delete the scratch sheet named X, consider rewriting this calc), never an autonomous fix.
2. **A finding is a suggestion, not a publish-blocker.** Default sheet names or an unused field are not always mistakes. Present findings as a checklist for the user to triage, not a pass/fail gate.
3. **Scratch-sheet detection is heuristic, not certain.** Infer candidates from naming patterns (default names, or names containing scratch, temp, test, DQ Check, DQ Fix, or version suffixes like `v2`/`v3` with no corresponding real sheet) plus sheets absent from every dashboard. State inference confidence plainly.
4. **Titles and default names are workbook-visible, not necessarily wrong.** Weight dashboards and top-level storyboards higher than feeder worksheets.
5. **Performance findings are signals, not diagnoses.** The agent cannot time queries or see rendering speed. Performance checks flag known risk patterns (high mark count, COUNTD proliferation, many dashboard sheets). Always recommend Performance Recorder for precise diagnosis.
6. **Clearly separate tool-verified from user-verified.** The report must label which findings came from tool inspection and which are reminder items the user must verify themselves.
7. **Never guess about data apps or extensions.** Run data app detection (Workflow Step 1a) before any check that reads shelves. Never call a sheet empty, bare, unused or scratch because it has no shelf fields, and never say an app or extension will be blank, broken or fine after publish.

***

## Common Mistakes

- Claiming a check no tool can run (filter settings, tooltip formatting, rendering speed). Those go on the manual checklist.
- Recommending deletion. Orphan candidates and unused fields are listed with a confidence tier; the user decides.
- Counting a field as unused when another calc's formula references it, or when it may sit on a sheet whose XML couldn't be read (report usage not confirmed instead).
- Skipping dashboard-bound sheets. They're the sheets users publish; read their XML and fall back only after a failed retry.
- Score-line counts that don't match the tagged bullets, or a ready verdict on a partial run.
- Calling worksheets "bare" or a workbook "not presentable" because it has no dashboards. A workbook with only worksheets publishes fine; viewers open the sheets as tabs.
- Treating a data app sheet as empty, its fields as unused, or its app as "blank on Cloud". Data apps have no shelves; see `skill-expertise/data_apps.md`.

***

## Severity Framework

Every tool-verified finding gets one severity tag, written as a word (never a symbol):

| Severity | Meaning | Examples |
|----------|---------|----------|
| **Warning** | Publish risk: likely to cause visible issues or performance problems post-publish | Dashboard with 11+ sheets, COUNTD on 3+ sheets, live connection with no stated reason, missing dashboard title |
| **Note** | Recommended fix: wont break anything but represents cleanup debt | Default sheet names on a dashboard, deeply nested calcs, hard-coded dates, unused calcs, IF/CASE calc returning exactly 2 distinct string literals, dashboard with 5+ filter cards, dimension filter not in context on a sheet using a FIXED LOD |
| **Info** | Awareness only: subjective or low-impact, user decides | Naming inconsistency, unused hidden fields, live connection (informational), single-use COUNTD, datasource with 3+ logical tables, possible blend link field |

**Publish Readiness Score:** Close the report with a one-line summary: [N] Warnings, [N] Notes, [N] Info items. [Recommendation]. Recommendations by count:
- 0 Warnings: Looks ready. Address Notes at your discretion.
- 1-2 Warnings: Recommend addressing Warnings before publish.
- 3+ Warnings: Strongly recommend addressing Warnings. Consider splitting complex dashboards.

***

## Checklist Categories (Tool-Verified)

### 1. Unused / Hidden Fields
- From `list-available-fields`, cross-reference against every sheets shelf/encoding contents via `get-xml` (`kind: worksheet`), including dashboard-bound sheets. A field counts as used if it appears in any sheet's XML that was read, or by name in another calc's formula.
- **Usage inference** (fallback only, when a sheet's XML still fails after one retry): a field with no reference in the XML that was read or in any formula is reported as "usage not confirmed ([sheet] not readable)", never as unused. Name every unreadable sheet.
- Flag calculated fields defined but placed on zero sheets (often abandoned work-in-progress or diagnostic calcs from other skills).
- Flag fields marked hidden that are also unused anywhere (lowest-risk category).
- **Data app sheets:** fields a data app may use are "usage not confirmed (may be used by data app "X")", never unused (`skill-expertise/data_apps.md`).
- **Blended secondary datasources:** a field in a secondary (blended) datasource that shares its name with a field on a sheet may be a blend linking field even though it sits on no shelf. Report it as Info "possible blend link field", not as unused.

### 2. Default / Unclear Names
- From `get-sheets` (`kind: worksheet` or `kind: dashboard`), flag names matching Tableaus default pattern (`Sheet 1`, `Sheet 2`, `Dashboard 1`, etc.).
- Flag names containing internal working titles (scratch, temp, test, v2, copy of, DQ Check:, DQ Fix:) that appear on a live dashboard (stronger finding than an orphaned sheet).
- Flag datasource names left as defaults (Sample - Superstore, connection string patterns).

### 3. Missing Titles
- Check every dashboard and storyboard for blank or auto-generated titles. A title is auto-generated when its text is empty or equals the sheet, dashboard or storyboard name (Tableau's default title shows the sheet name).
- Weight dashboards higher than supporting worksheets (per Hard Constraint #4).
- Check for missing chart titles on sheets placed on multi-chart dashboards.

### 4. Orphaned Scratch Sheets
- Cross-reference every worksheet against dashboard membership. Sheets on zero dashboards and zero storyboards are candidates.
- Apply naming-pattern heuristic from Hard Constraint #3 and assign confidence tiers:
  - **High confidence:** Default name (Sheet 1, Sheet 2) AND on zero dashboards.
  - **Medium confidence:** Name matches pattern (scratch, temp, test, DQ Check, DQ Fix, v2/v3) AND on zero dashboards.
  - **Low confidence:** On zero dashboards only (no naming signal).
- Data app sheets are never candidates, and a sheet whose content isn't readable is a candidate only by a scratch-pattern name, at Low confidence (`skill-expertise/data_apps.md`).
- Never recommend outright deletion. List candidates with their confidence tier and let the user decide.

### 5. Performance Risks
Refer to `skill-expertise/performance_checks.md` for full detection logic, thresholds, and reporting templates.

- **Dashboard sheet count:** Flag dashboards with 8+ sheets. 11+ is a strong warning.
- **Mark count estimation:** Flag sheets with 6+ fields on Detail or 4+ dimensions on Rows/Columns, read from `get-xml` (`kind: worksheet`) on every in-scope sheet, including dashboard-bound ones. Not applicable to data app sheets.
- **COUNTD usage:** Flag COUNTD calcs appearing on 3+ sheets. If per-sheet shelf-content checks needed to confirm placement count were skipped or unavailable (dashboard-bound XML gap, etc.), never silently downgrade to Note — report as Warning (unconfirmed placement) and state plainly that the sheet count could not be verified.
- **String-heavy calcs:** Flag (Note) IF/CASE calcs whose results are exactly 2 distinct string literals (binary logic expressed as strings). These should be Booleans. Calcs with 3+ distinct string results are not flagged.
- **Filter count:** Flag (Note) dashboards with 5+ filter cards. The count comes from `get-xml` (`kind: dashboard`): count the filter cards (filter zones) in that dashboard's XML. Filter settings (scope, Only Relevant Values, Show Apply Button) aren't readable, so they stay on the manual checklist.
- **Multi-table datasources:** From `list-datasource-logical-tables`, flag (Info) datasources with 3+ logical tables and ask the user to review the relationship or join settings, including referential integrity, before publish.
- **Context filters vs. FIXED LOD:** checked and reported in Category 6, because it changes results, not just speed.
- **Live connection note:** Flag live connections as informational (user may have valid reason).
- **Custom SQL note:** Flag if detectable from datasource metadata.

### 6. Calculation Hygiene

**Wide-datasource optimization:** For datasources with 100+ calculated fields, limit calculation hygiene checks to calcs placed on at least one sheet. Calcs that are both unused and unchecked here are already flagged in Category 1 (Unused/Hidden Fields).

- **Deeply nested calcs:** Flag calculations with 3+ levels of dependency (calc references calc references calc). These are harder to maintain and debug post-publish.
- **Hard-coded dates/values:** Flag calcs containing literal date values (`#2024-01-01#`, `2024`, `Q1`) that will become stale.
- **Missing comments:** Flag calcs with 5+ lines of formula that contain no `//` comment lines. Recommend adding business logic descriptions.
- **Context filters vs. FIXED LOD:** For each calc whose formula contains a FIXED LOD (`{FIXED` or `{ FIXED`, any case), read the XML of every in-scope sheet it's on (`get-xml` (`kind: worksheet`)) and check each dimension filter's `context` attribute. FIXED LODs are computed before dimension filters, so a dimension filter that isn't in context doesn't reduce the LOD result. Flag (Note) each such sheet and filter, and ask whether the LOD should respect that filter (it may be intentional). If the sheet's XML couldn't be read, list it as not checked.
- **Calc complexity vs. alternatives:** Note when native Tableau features (groups, sets, bins, aliases) could replace a calculation. From Tableaus guidance: Use native Tableau features instead of calculations when possible.

### 7. Naming Consistency
- Scan all field names, sheet names, and dashboard names for inconsistent patterns:
  - Mixed casing conventions (some Title Case, some camelCase, some ALL CAPS)
  - Inconsistent prefixes or suffixes across related calcs
  - Abbreviated vs. spelled-out versions of the same concept
- **Conceptual group:** names that share a word stem after ignoring case and separators (for example `Rev`, `Revenue` and `revenue_ytd` share the stem "rev").
- **Flag threshold:** 3+ fields/sheets within the same conceptual group using different casing conventions. Report as Info severity. Naming is subjective, but inconsistency is a maintenance burden.

***

## User-Verified Reminder Checklist

After the tool-verified findings, present this as a separate section clearly labeled Items for Manual Verification. These are items the agent cannot inspect due to platform limitations but are important for publish readiness.

Group by domain:

**Interactivity (cannot be tool-verified: no mark-selection, no parameter-set, no filter-config access):**
- [ ] Filter actions work as designed and filter the correct target sheets
- [ ] Parameters and Sets function as expected when changed
- [ ] Only Relevant Values is set intentionally (creates extra queries when enabled)
- [ ] Show Apply Button enabled on multi-select filters
- [ ] Context filters set where needed for LOD calcs (Category 6 flags FIXED LOD sheets it could read; confirm intent and check the rest)
- [ ] Logical model not excluding data unintentionally

**Style & Formatting (screenshot spot check, then the user confirms):** In Workflow Step 5a, for each in-scope dashboard, `activate-sheet` it and take one `capture-window-screenshot`, then switch back to the sheet the user was on. Note anything visibly wrong (clipped or overlapping titles, empty zones, unreadable text) as observed in screenshot. Every item below still needs the user's confirmation.
- [ ] Instructions, metric definitions, and helper text are included
- [ ] Extra borders and grid lines removed
- [ ] Color use is thoughtful, consistent, and accessible
- [ ] Tooltips formatted and consistent; Command options removed
- [ ] Font hierarchy is clear and consistent
- [ ] Measures formatted appropriately (currency, percentages, decimals)

**Usability (cannot be tool-verified: no rendering or export capability):**
- [ ] Views render in <5 seconds (use Performance Recorder if slow)
- [ ] Dashboard sizing is compatible with common screen sizes (recommend Fixed)
- [ ] Export to PDF/PPT/Excel works if required for the audience

**Compliance (cannot be tool-verified: Server/Cloud-side configuration):**
- [ ] Row Level Security configured if needed
- [ ] Workbook permissions model set appropriately
- [ ] Branding applied per organizational standards
- [ ] Confidentiality statements included if required

**Data Apps and Extensions (only when found; cannot be tool-verified: apps render only after publish):**
- [ ] Packaged data apps go to Tableau Cloud in a packaged workbook (.twbx), which carries the app files. As of 2026-12-15, packaged extensions are a Tableau Cloud beta and don't work on Tableau Server. If the site doesn't support them, Cloud replaces each app with a text box reading "Embedded extension removed when workbook was downgraded."
- [ ] After publishing, open the workbook in a browser and confirm each app renders. Thumbnails don't show apps.
- [ ] If an app doesn't render, ask your site admin to allow the extension package.
- [ ] Viewers have access to the data source each app queries.
- [ ] Extensions loaded from a web address are allowed in the site's extension settings.
- [ ] For packaged apps, use the publish-packaged-extension skill if it's installed: it prepares a copy so the apps survive, publishes it and checks the published copy. If it isn't installed, publish the .twbx and do the browser check above.

**Post-Publish Reminders (cannot be done from Desktop):**
- [ ] Refresh schedule configured (extract) or Data Freshness Policy set (live)
- [ ] Datasource description added on Server/Cloud
- [ ] Lens(es) created if applicable
- [ ] Entry criteria and use cases documented
- [ ] Embedded credentials verified

***

## Workflow

1. Call `get-sheets`, `list-available-fields` (verbosity: full), `get-datasources` and `get-workbook-extensions`.
1a. **Data app detection:** follow `skill-expertise/data_apps.md` (Detection). Rung 1 uses the `get-workbook-extensions` result from Step 1; rung 2 waits for the Step 3 sheet reads. Mark each worksheet as data app, possible data app, content not readable, or normal, and apply that file's table in every category. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip its shelf checks, and add the Data Apps and Extensions checklist.
2. **Scoping gate:** If the workbook is large (25+ worksheets or 100+ fields), ask the user to scope: Full workbook, specific dashboard(s), or skip a category (e.g., skip naming consistency)? For workbooks with fewer than 5 worksheets and 20 fields, skip the scoping gate entirely (most housekeeping checks are unlikely to surface findings at this scale). If the workbook has 10+ dashboards, add a dashboard-count branch to the same question: This workbook has [N] dashboards — check all of them, or just the ones youre about to publish? (This is distinct from the per-dashboard sheet-count threshold in Category 5 — that flags a single dashboard with too many sheets; this flags a workbook with too many dashboards to check in one pass.)
2a. **Threshold override (optional):** at the scoping gate, also ask: Use your team's thresholds? Defaults: 8+/11+ sheets per dashboard, 6+ Detail fields, 4+ dimensions on Rows/Columns, COUNTD on 3+ sheets, 5+ filter cards. If the user gives values (here or earlier in the conversation), use them for this run only and list them in the report header. When the scoping gate is skipped, use the defaults unless the user already stated thresholds.
3. Run the 7 tool-verified checklist categories.
3a. **Early exit:** if Step 3 returns zero findings across all 7 categories, skip straight to the Publish Readiness Score line (0 Warnings, 0 Notes, 0 Info items. Looks ready.) rather than presenting an empty checklist with no content under each category header. If Step 1a found data apps, still show their Note and the Data Apps and Extensions checklist.
4. Assemble findings as a bulleted checklist (never a table) using the skeleton in Report Format below, grouped by category, ordered by publish-risk:
   - Data Apps (only when found; one Note)
   - Performance Risks (highest impact post-publish)
   - Missing Titles (most visible to viewers)
   - Default/Unclear Names
   - Calculation Hygiene
   - Orphaned Scratch Sheets
   - Naming Consistency
   - Unused/Hidden Fields (least visible, lowest urgency)
5. Present the User-Verified Reminder Checklist as a clearly separated second section. Include Data Apps and Extensions only when Step 1a found any (or possible ones).
5a. **Screenshot spot check:** for each in-scope dashboard only, `activate-sheet` it and take one `capture-window-screenshot`. Note anything visibly wrong under Style & Formatting as observed in screenshot. After the last dashboard, `activate-sheet` the sheet the user was on. If either tool fails, skip the visual notes and keep the checklist (see Error Handling).
6. **Pre-report validation (gate 1 of 3):** Before presenting findings, verify each tool-verified item references a specific tool output (a named field, sheet, formula, or datasource). Remove any finding that cannot be traced to a specific tool result.
6a. **Pre-report validation (gate 2 of 3):** Reconcile the count of bulleted findings against the number of category checks that actually ran (7, minus any the user asked to skip in Step 2). If a category that ran produced no corresponding bullets anywhere in the assembled report, confirm thats a genuine clean result for that category rather than a dropped finding before presenting.
6b. **Pre-report validation (gate 3 of 3):** Count the Warning, Note and Info tags in the assembled bullets; the score line must use exactly those counts. Every sheet, datasource or category marked not checked anywhere in the report must appear in the Partial line (Partial: N of M checked; not checked: [list]).
7. Close with the Publish Readiness Score ([N] Warnings, [N] Notes, [N] Info items. [Recommendation].) and offer to re-run after cleanup.

**Mid-report branch:** If the user asks to fix a finding during the report, decline per Hard Constraint #1: I cant make that change (read-only skill), but heres exactly where to find it in Desktop: [specific menu path or location]. Then continue the remaining checks.

***

## Report Format

Bullets and checkboxes only, never a table. The README example shows a filled-in report.

```
Publish Readiness Report - {workbook name}
Scanned {YYYY-MM-DD}. {N} dashboards, {N} worksheets, {N} fields, {N} calcs. Data apps: {N (from the workbook's extension list) | N possible (from sheet contents) | none | could not be confirmed}.
Scope: {Full workbook | Dashboards: [list]}. Skipped categories: {none | [list]}. Thresholds: {defaults | team: [values]}.

Tool-Verified Findings (ordered by publish risk)
{Category, in the Step 4 order}
  {Severity} - {finding line}

Partial: {N} of {M} checked; not checked: [{item} ({reason})]
Not applicable: {shelf checks for data app "{sheet}" | none}

Items for Manual Verification (agent cannot inspect these)
{Domain: Interactivity, Style & Formatting, Usability, Compliance, Post-Publish}
  Observed in screenshot: {notes | nothing visibly wrong | screenshot not taken}  (Style & Formatting only)
  [ ] {item}

Publish Readiness Score
  {N} Warnings, {N} Notes, {N} Info items. {Recommendation}.
Want to re-run after cleanup?
```

- **Clean or skipped categories:** a category that ran clean gets one line, `{Category}: no findings.`; a skipped one gets `{Category}: skipped at your request.`
- **Finding line:** `{Severity} - {target} {what was found, with the count and the threshold crossed}. {Where to fix it in Desktop or what to ask}.` Fields and calcs in [brackets]; sheets, dashboards and datasources in "quotes". Orphan candidates state their confidence tier.
- **Order inside a category:** Warning, then Note, then Info; within one severity, target name A to Z.
- **Partial line:** required whenever anything wasn't evaluated; omit only on a complete run. On a partial run, never say Looks ready.
- **Not applicable line:** lists shelf checks skipped because a sheet is a data app. These don't make a run partial. Omit the line when there are no data apps.
- **Overflow:** if a category has more than 10 Info items, show the first 10 and collapse the rest into `+ {N} more Info items in this category (ask to list them).` Never collapse Warnings or Notes; the score line still counts collapsed items.
- No tool names, template ids or raw XML in the report.

***

## Error Handling

| Failure | Recovery |
|---------|----------|
| `get-sheets` fails or returns no workbook | No workbook is open. Tell user: No workbook detected. Open one and try again. |
| `list-available-fields` returns empty for a datasource | Skip unused-field and calc-hygiene checks for that datasource. Note it was skipped, continue with the rest. |
| `get-xml` (`kind: worksheet`) fails on any sheet (including a 500 on a dashboard-bound sheet) | Retry once. If it fails again, skip that sheets shelf-content and context checks, note usage not confirmed for its fields rather than assuming unused, and list the sheet in the Partial line. |
| `get-xml` (`kind: dashboard`) or `list-datasource-logical-tables` fails | Retry once, then mark the filter count (or multi-table check) for that dashboard or datasource as not checked and continue. |
| `activate-sheet` or `capture-window-screenshot` fails | Skip the screenshot notes for that dashboard, say screenshot not taken under Style & Formatting, keep the manual checklist, and switch back to the user's sheet if the tab changed. |
| A tool call hangs or doesn't return | A modal dialog in Desktop may be blocking it. Ask the user to check Desktop for an open dialog and dismiss it, then retry the call once. |
| Workbook has zero dashboards | That's a valid way to publish: viewers open the worksheets as tabs. Skip orphan detection and dashboard-specific checks and say so in one line ("No dashboards: orphan and dashboard checks skipped."). Never call the worksheets bare, empty or not presentable. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (sheet contents) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable" (Partial line), never empty. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name the extension in the Data Apps note as "sheet not identified", and mark the shelf checks of every shelf-less sheet as not checked. |
| A sheet's XML reads fine but has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. It can be an orphan candidate under the usual Category 4 rules. |
| User asks to delete or rename something | Decline: I cant delete or rename sheets/fields (platform limitation). Heres the exact item and where to find it so you can do it in Desktop. |
| `get-datasources` not available or empty | Skip connection-type and datasource-name checks. Note limitation. |
| `list-available-fields` returns an access-denied/permission error for some fields (row-level security) | Record those fields as access-restricted — not checked in the relevant category. Continue with the rest of the datasource; dont treat this as a systemic outage. |

***

## Composability

- **Upstream:** Offer proactively when a user says anything indicating imminent publish (about to publish, sending this to the team, pushing to Server, going live). Dont wait for exact trigger phrasing.
- **Downstream:** None. This is a terminal, read-only check. Findings may prompt the user to invoke other skills (calc authoring to fix a calc, data-scribe to document fields, data-quality-review for data issues), but this skill doesnt hand off structured output.
- **Adjacent:** `data-quality-review` checks data correctness; this skill checks workbook presentation and performance hygiene. `data-scribe` documents field meaning; this skill flags undocumented calcs. `interaction-validator` checks wiring after build; this skill does a broader pre-publish sweep. All are independently useful and can be offered in sequence before a publish action.
- **Context leverage:** If a `data-quality-review` report is available in conversation context, skip Category 1 (Unused/Hidden Fields) and reference that reports findings instead of re-scanning. If a `workbook-auditor` change digest is available in conversation context, cross-reference its new/changed since last snapshot findings against this runs results and flag which publish-readiness findings involve recently-changed sheets/calcs — a freshly-added calc missing comments is a different priority than a stale one thats been unused for months, even though both would otherwise get the same severity tag.
- No workbook mutations occur, ever.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before any shelf check, with the extension list first, then sheet contents, then "content not readable". Whatever you can't confirm, say so and move on: skip what doesn't apply, keep every check that still works (names, titles, naming consistency), and give the manual publish checks. Never guess how an app renders.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

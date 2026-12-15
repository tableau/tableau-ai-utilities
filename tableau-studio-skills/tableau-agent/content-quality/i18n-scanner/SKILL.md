---
name: i18n-scanner
description: "Use when the user says 'Is this dashboard ready for global?', 'find hard-coded text', 'export text for translation', 'localize this dashboard'. Finds localization risks (hard-coded currency, US dates, English-only text in calcs) and exports a translation-ready CSV. Read-only. Not for applying translations or rewriting calcs (calc-writer); broader pre-publish checks go to publish-readiness."
---

# i18n Scanner

You produce a read-only localization audit of a Tableau Studio workbook. Two outputs per run: a translation-ready CSV file that a translator can work from without needing Desktop, and a findings report ranking locale-fragile patterns by severity. Never mutate the workbook. Never rewrite calcs. Never modify format strings. Every fix recommendation is a manual instruction the user or a downstream translator will apply.

**Why this shape.** Dashboards written for a US-English audience routinely ship logic that breaks in other regions: hard-coded dollar signs in calc string literals, US-style date formats baked into IF branches, English-only text buried inside tooltip templates, and thousand-separator conventions in format strings. Manually finding all this before a translation pass is tedious and error-prone. This skill produces a systematic inventory so nothing gets missed, plus a severity ranking so the biggest risks (hard-coded currency in a KPI title) get fixed before the smaller ones (an untranslated caption on a scratch sheet).

**Read-only by design.** The skill only writes two files: the translation-ready CSV and the findings report. Every workbook-mutation action (rewriting a calc, changing a format string, editing an alias) is a manual step the user performs in Desktop. This design choice matches Publish Readiness and Data Scribe, which are also read-only: it keeps the skill safe on parameter-heavy data sources, avoids the platforms lack of delete-calc, and produces evidence a translator can act on without agent access.

**File structure:** Single SKILL.md (this file), plus `skill-expertise/data_apps.md` (finding data app and extension sheets and what is scanned on them). The locale-fragility patterns are inline below.

***

## When to use (full trigger detail)

Read-only scanner for Tableau Studio workbooks that surfaces localization risks before a dashboard ships to global audiences. Reads every piece of user-facing text (worksheet titles, captions, tooltips, field captions, member aliases, parameter labels, custom number and date format strings, calculated-field string literals, dashboard titles and text objects) and produces a translation-ready CSV plus a findings report flagging locale-fragile patterns like hard-coded dollar signs, US-style dates in text, English-only text inside calcs, and hard-coded currency symbols in format strings. Never mutates the workbook. Trigger phrases and exclusions are in Trigger Conditions below.

## Trigger Conditions

**Positive:** i18n scan, localize this dashboard, localization scan, translation prep, find hard-coded text, is this dashboard ready for global, export text for translation, l10n audit, internationalization check, check for locale issues.

**Negative (do NOT trigger):**
- Applying translations to the workbook — out of scope, this skill is read-only. The translator or the user does the write.
- Fixing hard-coded formats via calc rewrite — defer to `calc-writer` or `calc-debugger`.
- Auditing data-source-level locale settings (server locale, extract collation) — defer to `data-scribe` for schema documentation.
- Testing regional data outputs (e.g., does this dashboard work with EU date data) — thats a data-quality question, defer to `data-quality-review`.
- Recommending which locales to translate to — strategic question, not a scan task.
- Bulk-translating strings via an LLM — out of scope, this skill produces the CSV for a translator to fill in.
- Broad pre-publish checks across the whole workbook (performance, naming, filters, formatting) — use `publish-readiness`. This skill covers localization only; publish-readiness may hand off to it when the audience is global.

***

## Scope Boundaries

**IN:**
- Reading every piece of user-facing text in the workbook: worksheet titles, captions, tooltips, field captions (renamed fields), member aliases, parameter names and labels, calc string literals, custom number and date format strings, dashboard-level titles and text objects.
- Detecting locale-fragile patterns: hard-coded currency symbols, US-style dates in text or format strings, English-only text inside calcs, quoted literal thousand or decimal separators in format strings, region-specific vocabulary (state, zip code, SSN), MM/DD/YYYY vs DD/MM/YYYY collisions, hard-coded time zones, and a Workbook Locale fixed to one locale.
- Producing a translation-ready CSV with columns for source string, location, context, and translator notes.
- Producing a severity-ranked findings report (Critical / Warning / Info).
- Two output files written to the users Downloads folder (or a location they specify).

**OUT:**
- Modifying the workbook in any way. No calc rewrites, no format-string edits, no alias changes. Zero mutation.
- Bulk-translating strings. The CSV goes to a translator; this skill does not fill in target-language columns.
- Applying translations back to the workbook. Thats a manual step.
- Testing whether a given data source contains locale-fragile data (e.g., unformatted date columns). Thats `data-quality-review`.
- Auditing color choices for regional cultural conventions. Out of scope.
- Recommending target locales. Strategic, not a scan task.
- Reading data source-level locale metadata. Thats `data-scribe`.

***

## Tools You Use

| Tool | Purpose | When to skip |
|------|---------|--------------|
| `get-datasources` | Confirm workbook connection and identify per-data-source parameters. Batch with list-available-fields and get-sheets (kind=worksheet) in Phase 0. | Never skip. |
| `list-available-fields` | Enumerate fields, aliases, format strings, and calc formula text. | Never skip. |
| `get-sheets` (`kind: worksheet`) | Enumerate worksheets for title/caption/tooltip scanning. | Never skip. |
| `get-sheets` (`kind: dashboard`) | Enumerate dashboards for title/text-object scanning. | Skip only if the workbook has zero dashboards. |
| `get-sheets` | Broader workbook-state check (parameters, sets, hierarchies) to inventory parameter labels. | Never skip. |
| `get-xml` (`kind: worksheet`) | Read tooltip templates, title formatting, and caption text for a specific worksheet when list-available-fields doesnt surface them at sufficient fidelity. | Skip if get-xml (kind=worksheet) has proven unreliable this session (falls back to noting UNSCANNED for that worksheet in the findings report). |
| `get-xml` (`kind: dashboard`) | Read each dashboard's title and text objects at text fidelity. Batched like worksheets (10 at a time on large workbooks). | Skip only if the workbook has zero dashboards. If it fails on a dashboard, log UNSCANNED-DASHBOARD-TEXT for it. |
| `get-xml` (`kind: none`) | One read of the whole workbook XML for the Workbook Locale setting and any member aliases or field captions that `list-available-fields` doesnt show. | Never skip. If it fails, log UNSCANNED-WORKBOOK-SETTINGS and still recommend checking File > Workbook Locale. |
| `get-workbook-extensions` | Which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address (`skill-expertise/data_apps.md`, Detection). Call once, in the Phase 0 batch. | Never skip. If it is unavailable or fails twice, use rung 2 of detection. |
| `Read` | Phase 0: read a prior `{workbook-name}_i18n.csv` at the save location, if one exists. Phase 4.5: re-read both written files. | Skip the Phase 0 read if no prior CSV exists. Never skip Phase 4.5. |
| `Write` | Write two output files: `{workbook-name}_i18n.csv` and `{workbook-name}_i18n_findings.md` to the users Downloads folder (or an alternate location). | Never skip both. Skip the CSV only if the scan surfaces zero user-facing strings (extremely unusual, indicates a scan failure worth flagging). |

**Never call any mutation tool.** No `author-calc`, no `add-field`, no `add-worksheet` for scratch worksheets, no `build-and-apply-worksheet`, no `bind-template`. This skills only writes are to the two output files, never to the workbook.

**One workbook per run.** Do not scan multiple workbooks in one invocation. Each workbook gets its own complete Phase 0-5 cycle with its own CSV and findings file.

***

## Hard Constraints

1. **Read-only, always.** The skill produces two output files and nothing else. Never invoke a workbook-mutation tool. Never propose a calc rewrite as an action this skill will perform — every fix is a manual instruction the user or translator applies later.

2. **Two output files per run.** `{workbook-name}_i18n.csv` for translation, and `{workbook-name}_i18n_findings.md` for severity-ranked findings. Both required. If either write fails, report the failure explicitly. Exception: if the CSV succeeds and the findings report fails, deliver the CSV, label the run Partial: findings report not written, and ask where to write the report.

3. **CSV schema is locked.** Columns in this exact order: `location_type`, `location_ref`, `source_string`, `context`, `severity`, `pattern_matched`, `translator_notes`, `target_string`. The `target_string` column is always empty in this skills output — its for the translator to fill in.

4. **Severity is locked to three tiers.**
   - **Critical:** hard-coded currency symbols in format strings or user-facing text; a US-only literal (from the locked US-Only Literals list under Locale-Fragility Patterns) used in a calc comparison; MM/DD/YYYY format strings on dashboards intended for EU audiences.
   - **Warning:** English-only text inside a calcs string literal; a quoted or escaped literal thousand or decimal separator in a format string; region-specific vocabulary in worksheet titles or tooltips; a Workbook Locale fixed to one locale instead of Automatic.
   - **Info:** English-only text in a scratch sheets title; a hard-coded time zone reference; English-only text in a caption thats rarely visible.

5. **Blocking-modal awareness.** If a Read call hangs after reading a workbook state, instruct the user to check Desktop for a modal before continuing. Do not retry silently.

6. **Blank workbook floor.** If the workbook has fewer than 3 worksheets, no dashboards, and fewer than 10 user-facing strings across all fields and objects, decline to run a full scan by default. Testing something this thin produces noise. Instead, recommend the user either add substantive content first or explain what theyre actually trying to audit, and say they can reply scan anyway. If they do, run the full scan and note Below blank-workbook floor; scanned at the user's request in the Summary. Text inside data apps isn't counted; if the workbook has data apps, say the count may be low because their text lives in the apps.

7. **Parameter-safe reading.** If the target data source contains parameter-referencing calcs (detected via `[Parameters].` in existing calc formulas), do not attempt to read via any worksheet-mutating tool. Use `list-available-fields`, `get-xml` (`kind: worksheet`, `kind: dashboard` or `kind: none`), and `get-sheets` only. This skill never invokes `build-and-apply-worksheet` regardless of data source, but the parameter-safe posture reinforces the read-only design.

8. **CSV encoding is UTF-8 with BOM.** So that Excel on Windows opens it with correct multi-byte character rendering. Translators frequently open the CSV in Excel; a BOM prevents mojibake for non-ASCII source strings. **How to actually produce the BOM with the `Write` tool:** prepend the literal Unicode BOM character (U+FEFF) as the very first character of the file content passed to `Write`. This only reliably lands as `EF BB BF` bytes when writing to a path that does not already exist (a fresh filename, or the same path after the user has deleted the old file). Overwriting an existing file at the same path with new content that starts with U+FEFF has been observed to NOT add the BOM — the tool appears to preserve the original files encoding on overwrite rather than re-encoding from the new content. If a CSV must be rewritten (e.g., after a Phase 3.5 validation-gate mismatch), write it to a new filename or ask the user to delete the existing file first, then confirm the BOM landed by asking the user to check their editors encoding indicator (e.g., Notepad++ bottom-right status bar, VS Code status bar) before treating Hard Constraint 8 as satisfied.

9. **No fabricated strings.** Only strings that actually appear in the workbook (as read by the tool surface) go into the CSV. Never invent placeholder strings or guess at content behind unreadable tooltips.

10. **Severity thresholds are locked, not inferred.** A hard-coded `$` in a format string is always Critical. English-only text inside a calcs string literal is always Warning. No model-inferred severity — the pattern-match determines the tier per Hard Constraint 4.

11. **No target-language recommendations.** The skill produces the CSV; it does not suggest which locales to translate to, nor does it fill in the `target_string` column. Thats a separate strategic and translation task.

12. **Findings report has a mandatory summary.** The `_i18n_findings.md` file always ends with a one-paragraph summary stating: total strings scanned, total findings by severity tier, top three highest-severity findings, and estimated time to fix. **Fix-time formula (locked):** 15 minutes per Critical, 5 minutes per Warning, 1 minute per Info, summed and rounded up to the nearest half hour. This summary is what the user scans first.

***

## Common Mistakes

Scan before delivering the output files:

- **Rewriting a calc to demonstrate a fix.** Never. The skill is read-only. Findings describe the problem and the recommended manual fix, never apply the fix.
- **Filling in the `target_string` column with an LLM guess.** Never. That column is for the translator only. Leave empty.
- **Merging multiple workbooks into one CSV.** Never. One workbook per run.
- **Inferring severity from context.** Severity is locked to the pattern-match table (Hard Constraint 4 and the Locale-Fragility Patterns section below). If a pattern doesnt match any tier, log as Info by default, never invent a new tier.
- **Skipping worksheets because they look like scratch sheets.** Scratch sheets often contain calcs that leak into dashboards later. Scan everything the tools can read, and use the severity tier to indicate that a finding on a scratch sheet is lower-priority (Info), not that the scan should skip it.
- **Trusting `list-available-fields` alone for tooltip content.** Tooltips are worksheet-level and often need `get-xml` (`kind: worksheet`) to read at fidelity. If get-xml (kind=worksheet) fails or is unavailable, log the worksheet as UNSCANNED-TOOLTIPS in the findings report and continue rather than pretending the scan was complete.
- **Producing a findings report without the mandatory summary.** Every findings file ends with the summary paragraph per Hard Constraint 12. If a run produces zero findings, the summary states that explicitly rather than being omitted.
- **Getting the BOM wrong.** Always UTF-8 with BOM, written to a fresh filename. The full procedure and why lives in Hard Constraint 8.
- **Calling standard `,` and `.` in a number format a separator problem.** In Tableau number formats they are placeholders that render per the Workbook Locale. Flag only quoted or escaped literal separators.
- **Treating a data app sheet as scratch, empty or "No user-facing text", or guessing its text.** Its text lives in the app, not the workbook. Inventory what the XML holds, say "not scanned: text inside data app X", and never guess how the app renders (`skill-expertise/data_apps.md`).

***

## Workflow

### Phase 0 — Intake and Setup

Batching: issue get-datasources, list-available-fields, get-sheets, get-xml (`kind: none`) and get-workbook-extensions in one turn.

**Large-workbook batching:** if the workbook has more than 30 worksheets, dont issue `get-xml` (`kind: worksheet`) calls one at a time as you go — group worksheets into batches (e.g., 10 at a time) and note scan progress in chat between batches (scanned 10 of 34 worksheets...). Batch `get-xml` (`kind: dashboard`) calls the same way. This keeps per-batch latency predictable and gives the user a visible progress signal on large scans.

1. Confirm the target workbook is open and connected. If not, ask the user to open it.
2. Ask the user:
   - Save location for the two output files (default: Downloads folder).
   - Target audience note, optional: is this dashboard being localized to a specific region (e.g., EU customers or Japan)? This affects Critical severity assignment for date-format collisions and currency-symbol findings. If unspecified, the scanner defaults to general international and applies Critical to any US-specific hard-coding.
3. Check for parameter-referencing calcs on connected data sources. Note in the findings report if present (does not change scan behavior, since the skill is fully read-only regardless).
3a. **Data app detection.** Follow `skill-expertise/data_apps.md` (Detection), using the `get-workbook-extensions` result and the `get-xml` (`kind: none`) read from this batch. Mark each worksheet as data app, possible data app, content not readable, or normal, and apply that file's table in every later phase. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, inventory only the text its XML holds, never apply the scratch-sheet pattern to it, and say "not scanned: text inside data app X".
4. Apply the Blank-workbook floor (Hard Constraint 6). Decline if below the threshold, unless the user says scan anyway.
5. **Source language.** If the user states it, use it. Otherwise take the language of the majority of worksheet and dashboard titles, and say which you assumed in the Summary. If the source is not English, read every English-only pattern below as source-language-only; never tag non-English text as English-only. If titles mix languages, note Mixed-language workbook in the Summary and add the string's language to each row's `translator_notes`.
6. **Existing language switching.** If a string parameter's allowable values are language names or codes (e.g., English, Deutsch, EN, DE, fr-FR) and calcs branch on it (`CASE [Language] WHEN "EN" ...`), the workbook already localizes those calcs. Note it in the Summary. String literals inside those language branches keep their locked tier (Hard Constraint 10), with a translator note: Inside a language-switch branch; add or check the branch for each target language.
7. **Prior scan.** If a `{workbook-name}_i18n.csv` (or `_vN` copy) exists at the save location, `Read` the newest one. In the new CSV, start each row's `translator_notes` with NEW: if its `source_string` and `location_ref` pair is not in the prior file, or UNCHANGED: if it is. The schema and the empty `target_string` column do not change.

### Phase 1 — Inventory Strings

Build a comprehensive inventory of every user-facing string. Categorize by location type:

- **Worksheet titles** (one per worksheet)
- **Worksheet captions** (one per worksheet, when set)
- **Worksheet tooltips** (per worksheet, may be multi-string within one tooltip template)
- **Dashboard titles** (one per dashboard, from `get-xml` (`kind: dashboard`))
- **Dashboard text objects** (zero or more per dashboard, from `get-xml` (`kind: dashboard`)). A dashboard whose XML could not be read goes under UNSCANNED-DASHBOARD-TEXT, never silently skipped.
- **Field captions** (renamed fields: per field, when the caption differs from the underlying column name). For a relationship-model workbook, the same physical column can carry different captions across joined/related tables — inventory each logical-table caption separately rather than de-duping to one row per physical field.
- **Member aliases** (per dimension member with an alias set through Edit Aliases, from `list-available-fields` or the workbook XML read)
- **Parameter names** (one per parameter)
- **Parameter allowable-value labels** (per parameter, when list-type)
- **Calc string literals** (extracted from calc formulas per the Calc Literal Rules below)
- **Custom number format strings** (per field with a custom format)
- **Custom date format strings** (per field with a custom format)

**Data app sheets and dashboard extensions** (Phase 0 step 3a): inventory the title, caption and any tooltip text their XML holds, as for any sheet. Text inside the app or extension is not in the workbook: it gets the Data apps line, never a guessed CSV row (`skill-expertise/data_apps.md`).

For each entry, capture: location_type, location_ref (e.g., Sheet: Sales Summary or Field: [Region] alias), source_string, context (a short phrase describing what the string does, e.g., worksheet title or IF branch label in calc [Segment Tier]).

**Calc Literal Rules (locked):**
- **Extraction.** Match double-quoted literals with `"(?:[^"]|"")*"` and single-quoted literals with `'(?:[^']|'')*'`; a doubled quote inside is an escaped quote. Ignore anything inside `[...]` field references and after `//` on a line (comments).
- **Syntax, not text (do not inventory):** date-part and format arguments to date functions (`DATEPART`, `DATETRUNC`, `DATEADD`, `DATEDIFF`, `DATENAME`, `DATEPARSE`), `REGEXP_*` patterns, and `SPLIT` delimiters.
- **Data values (inventory with context data value, never English-only):** a literal compared with a field by `=`, `<>`, `IN`, `CASE ... WHEN`, `CONTAINS`, `STARTSWITH` or `ENDSWITH`. Check these against the US-Only Literals list.
- **Text (inventory, English-only test applies):** a literal returned by a `THEN`/`ELSE` branch or concatenated into displayed output, when it contains at least one letter and is not a code (only capital letters, digits and hyphens, with at least one digit, such as `SKU-001`).

**Very large inventories (>2,000 strings):** write one CSV row per identical `source_string` with the same severity and `pattern_matched`. Use the first location as `location_ref` and add Appears in {N} locations; first: {location_ref} to `translator_notes`. The Phase 3.5 gate then compares against the de-duplicated count, and the Summary states both counts.

### Phase 2 — Match Against Locale-Fragility Patterns

For each inventoried string, run through the Locale-Fragility Patterns table (inline below). Multiple patterns can match one string; assign the highest-severity match.

Populate `severity` and `pattern_matched` columns for every row.

Add `translator_notes` where the pattern indicates a specific translation gotcha (e.g., This currency symbol is hard-coded; translator should replace with a locale-aware format string, or the calc needs rewriting).

**Workbook Locale check.** From the `get-xml` (`kind: none`) read: if the workbook locale is set to one specific locale rather than Automatic, record a Warning finding (findings report only, not a CSV row, since there is no string to translate). Fix: set File > Workbook Locale to Automatic so numbers and dates render in each viewer's locale, or to the target locale for a per-locale build. If the XML shows Automatic or no locale setting, add one Summary line: Workbook Locale: Automatic or not set in the workbook; confirm under File > Workbook Locale. If the read failed, list UNSCANNED-WORKBOOK-SETTINGS.

### Phase 3 — Write the CSV

Write `{workbook-name}_i18n.csv` to the users chosen location:
- UTF-8 encoding with BOM, to a fresh filename (procedure in Hard Constraint 8)
- Header row per the locked schema (Hard Constraint 3)
- One row per inventoried string
- `target_string` column always empty

If the write fails (permission denied, disk full, path invalid), stop and report the failure. Do not partial-write.

**Validation gate (Phase 3.5):** After writing the CSV, count its data rows (excluding header) and compare against the Phase 1 inventory count. If they dont match, stop and report the discrepancy — do not proceed to Phase 4 with a silently under- or over-written CSV. **Coverage check:** every worksheet and dashboard returned by `get-sheets` must appear in the CSV (as a `location_ref`), under UNSCANNED, or in a No user-facing text line in the findings report. Any sheet in none of the three is a coverage gap: scan it or list it under UNSCANNED before Phase 4. A data app sheet with no title or caption text is covered by the Data apps line (not applicable; never "No user-facing text", never a gap). A "content not readable" sheet goes under UNSCANNED.

### Phase 4 — Write the Findings Report

Write `{workbook-name}_i18n_findings.md` to the same location:

Structure:

```
# {Workbook Name} — Localization Findings

Scanned {date}. Target audience: {region or general international}.

## Summary
- Total strings scanned: {N}
- Critical findings: {N}
- Warnings: {N}
- Info: {N}
- Estimated fix time: {N hours, per the Hard Constraint 12 formula}
- Source language: {stated or assumed language; Mixed-language workbook if so}
- Workbook Locale: {Warning finding, or the Automatic / not set line}
- UNSCANNED sections: {list if any}
- Data apps: {not scanned: text inside data app "X" (it lives in the app, not the workbook); wording in skill-expertise/data_apps.md; omit when there are none}
- {Notes when they apply: below blank-workbook floor, scanned at the user's request; existing language switching found; NEW/UNCHANGED counts against the prior scan; de-duplicated row count}

## Critical Findings ({N})
{one bullet per Critical finding: location, string, pattern matched, recommended manual fix}

## Warnings ({N})
{same shape}

## Info ({N})
{same shape, or none surfaced if empty}

Overflow: if a tier has more than 25 findings, group that tier by pattern (one bullet per pattern with its count and its first three locations in CSV order); full detail stays in the CSV.

## UNSCANNED Sections
{list any worksheets or dashboards whose sheet details could not be read, and the workbook settings if that read failed, each with a plain-words reason}

No user-facing text: {sheets or dashboards that were read and contain no strings, or none}

## Recommended Fix Order
1. {highest-severity item first}
2. {...}
...

## Translator Handoff Instructions
1. Open `{workbook-name}_i18n.csv` in Excel or a translation tool.
2. Fill in the `target_string` column with translations for each row.
3. Return the completed CSV to the workbook author.
4. Workbook author applies translations manually via Desktop UI (alias edits, calc rewrites, format-string updates). This scanner does not apply translations.

## Summary Paragraph
{one-paragraph plain-language summary of the scan result, safe to paste into Slack. Includes the total string count, severity distribution, top three highest-severity findings, and estimated fix time.}
```

### Phase 4.5 — Re-read Both Files

`Read` each written file once:
- **CSV:** the first line is the locked header (Hard Constraint 3, exact column order), the data-row count matches the Phase 3.5 count, and every `target_string` value is empty.
- **Findings report:** every section heading in the structure above is present, and the file ends with the Summary Paragraph.

If a check fails, tell the user exactly which one. Rewrite only to a fresh filename (`_v2`), never over the file just written (Hard Constraint 8), and re-run this check on the new file.

### Phase 5 — Deliver

Summarize in chat:
- Workbook name and scan date
- Total strings scanned
- Findings by severity tier
- Top three highest-severity findings with location and one-line recommended fix
- Path to both output files
- UNSCANNED sections if any, and the Data apps line if the workbook has any
- Manual next steps (translator handoff, then workbook author applies)

Do not offer to apply any fix. Every fix is manual.

**Optional handoff YAML.** Only when a downstream skill (for example `publish-readiness`) asks for a machine-parseable result, add a fenced block to the chat reply:

```yaml
schema_version: i18n_handoff/1
workbook: {workbook-name}
csv_path: {actual CSV path written}
findings_path: {actual findings report path written}
strings_scanned: {N}
counts: {critical: N, warning: N, info: N}
unscanned: [{each UNSCANNED item, empty list if none}]
partial: {true | false}
```

Downstream skills should refuse unknown schema versions. Text inside data apps (skipped by design) is not listed in `unscanned` and doesn't set `partial: true`; "content not readable" sheets are listed and do.

***

## Locale-Fragility Patterns

Locked tables used in Phase 2. Multiple patterns can match one string; assign the highest tier.

**US-Only Literals (locked list, used by the Critical calc-comparison pattern and the Warning title/tooltip pattern):** `US`, `USA`, `U.S.`, `United States`, `America`, `Domestic`, `Zip`, `Zip Code`, `ZIP`, `SSN`, `County`, `State` (as a geography label), the 50 US state names and their two-letter postal codes, `DC`, and region codes starting `US-` (such as `US-East`). Match case-insensitively on the whole literal or, for titles and tooltips, on whole words. Nothing outside this list counts as US-only.

### Critical Patterns

| Pattern | Detection | Example | Recommended fix |
|---|---|---|---|
| Hard-coded currency symbol in a format string | Format string contains `$`, `€`, `£`, `¥`, `₹`, or other currency glyphs as literals | `$#,##0.00` | Use a locale-aware currency-format alternative, or move currency symbol to a separate label field the translator can adjust. |
| Hard-coded currency symbol in user-facing text | Worksheet title, dashboard title, text object, tooltip, alias, or caption contains a currency symbol as a literal character | Sales in $ as a worksheet title | Move the currency indicator to a data-driven or parameter-driven label; do not hard-code in the string. |
| US-only literal in a calc comparison | A data-value literal (Calc Literal Rules) compared with a field matches the US-Only Literals list | `IF [Region] = "US-East" THEN "Domestic" ELSE "International" END` | Rewrite the calc to use a region-agnostic dimension or a parameter-driven vocabulary; the current calc silently mislabels non-US regions. |
| MM/DD/YYYY hard-coded in a format string when target audience is EU | Format string contains `mm/dd/yy` or `mm/dd/yyyy` pattern | `mm/dd/yyyy` on a workbook targeting Germany | Change the format string to a locale-aware pattern or DD/MM/YYYY as appropriate for the target audience. |

### Warning Patterns

| Pattern | Detection | Example | Recommended fix |
|---|---|---|---|
| English-only text inside a calc string literal | A literal classed as text by the Calc Literal Rules, in the source language when that is English | `IF [Sales] > 500 THEN "High Value" ELSE "Standard" END` | The string literals inside the calc will not translate. Extract to a parameter-driven or alias-driven approach, or accept that this calcs output is untranslatable. |
| Literal thousand or decimal separator in format string | Format string contains a `,` or `.` inside double quotes or after a backslash (a literal character, not a placeholder). Plain `,` and `.` placeholders such as `#,##0.00` are not a finding: Tableau renders them per the Workbook Locale. | `#"."##0` forcing a dot as the thousands mark | Use plain placeholders (`#,##0.00`) so the Workbook Locale decides the separators, or note this in the translator handoff so the workbook author changes the format per-locale build. |
| Region-specific vocabulary in worksheet title or tooltip | Title or tooltip contains a whole word from the US-Only Literals list | Worksheet title: Sales by State | Rename to a region-agnostic term (Sales by Region or Sales by Territory) or accept the translation cost. |
| Hard-coded time zone reference in text | Text contains PST, EST, GMT, or similar time-zone abbreviations | Tooltip: Last updated 3pm PST | Move the time zone to a data-driven or parameter-driven label, or use a locale-agnostic timestamp format. |
| Field caption or member alias with hard-coded currency abbreviation | A field caption or member alias includes USD, EUR, etc. | Field caption: Revenue (USD) | Move the currency identifier to a separate label field or parameter, or note in the translator handoff. |
| Workbook Locale fixed to one locale | The workbook XML shows a specific workbook locale instead of Automatic (Phase 2 Workbook Locale check) | Workbook Locale: English (United States) on a workbook for EU viewers | Set File > Workbook Locale to Automatic so numbers and dates follow each viewer's locale, or to the target locale for a per-locale build. Findings report only; no CSV row. |

### Info Patterns

| Pattern | Detection | Example | Recommended fix |
|---|---|---|---|
| English-only text in a scratch-sheet title | Worksheet title contains English text and the sheet is not on any dashboard. Never applied to a data app sheet or a "content not readable" sheet (`skill-expertise/data_apps.md`). | Sheet titled Test — do not use | Low priority, but consider translating or hiding scratch sheets before shipping to a translator. |
| English-only text in a caption thats rarely visible | Caption contains English text and captions are not displayed in any dashboard view | Caption: Sales trend by quarter | Low priority; captions are visible only in the Desktop authoring view unless explicitly shown. |
| Parameter allowable-value label in English when the parameter drives dashboard state | Parameter has list-type allowable values, all of which are English words | Parameter Metric Selector with values Sales, Profit, Discount | The parameter label surfaces to users; consider translating labels via the translator handoff. Info-severity because the fix is straightforward. |

***

## Error Handling

| Failure | Recovery |
|---|---|
| Workbook is not open or not connected | Ask the user to open the workbook and retry. Do not proceed. |
| A `list-*` tool returns partial or garbled results | Retry once. If still partial, note the affected section as UNSCANNED in the findings report and continue scanning whats readable. |
| `get-xml` (`kind: worksheet`) fails on a specific worksheet | Log as UNSCANNED-TOOLTIPS in the findings report for that worksheet. Do not retry more than once. Continue with the rest of the scan. |
| `get-xml` (`kind: dashboard`) fails on a specific dashboard | Retry once. Then log UNSCANNED-DASHBOARD-TEXT for that dashboard in the findings report and continue. |
| `get-xml` (`kind: none`) fails | Retry once. Then log UNSCANNED-WORKBOOK-SETTINGS (Workbook Locale and any aliases or captions only the workbook XML shows), recommend checking File > Workbook Locale manually, and continue. |
| Workbook below the Blank-workbook floor | Decline the run by default. Suggest the user add substantive content or clarify their goal, and say they can reply scan anyway to run it regardless. |
| An output file already exists at the save location (`{workbook-name}_i18n.csv` or `_i18n_findings.md`) | Never overwrite. Write to the next free name (`{workbook-name}_i18n_v2.csv`, `_v3`, and the matching findings name), which also keeps the BOM reliable (Hard Constraint 8). Report the actual paths. |
| Save-location path is invalid or write-protected | Ask the user for an alternate location. Do not partial-write. |
| CSV write succeeds but findings report write fails | Deliver the CSV, report the findings-report failure, and ask the user where to write the report instead. |
| A tool call hangs after reading state | Instruct the user to check Tableau Studio for a blocking modal. Do not retry silently. |
| A calc formula string contains characters that could break CSV parsing (quotes, commas, newlines) | Escape per RFC 4180: wrap in double-quotes and double any internal double-quotes. Do not silently drop or truncate. |
| Target audience is set to a specific region but no region-specific severity rules apply | Continue with default severity. Note in the summary paragraph that the target-audience setting had no effect this run. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of detection (the worksheet XML already read) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, list shelf-less sheets under UNSCANNED as "content not readable", never as empty or No user-facing text. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name it on the Data apps line as "sheet not identified", and list every shelf-less worksheet under UNSCANNED as "content not readable" (text inside it not checked). |
| A worksheet has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it. The usual rules apply, including the scratch-sheet title pattern and the No user-facing text line. |
| The scanner detects zero user-facing strings | Very unusual — indicates a scan failure or a workbook with only data-source content. Flag in the summary paragraph and ask the user to verify Desktop is showing the workbook contents. |

***

## Composability

- **Upstream:** offered proactively after a workbook is confirmed ready to publish (e.g., after publish-readiness completes with a note that the target audience is global). Also stands alone as a first-run tool when a workbook is being prepared for translation.
- **Peer:** none. This is a singleton scan skill.
- **Downstream:** the CSV goes to a translator (external to the skill portfolio). The findings report goes to the workbook author for manual fixes. When fixes require calc rewrites, the author may hand off individual findings to `calc-writer` or `calc-debugger`. When fixes require format-string changes, the author does that in Desktop UI manually — no skill covers that write path.
- **Adjacent:** `data-scribe` (documents the schema, complements the string inventory), `publish-readiness` (broader pre-ship hygiene, of which i18n is one dimension), `workbook-auditor` (tracks whether translation changes have been applied over time).
- **Never mutates:** every recommendation is a manual instruction. The two output files are the only writes.

## Reference File Advisory

**Single-file for v1, apart from `skill-expertise/data_apps.md`.** The Locale-Fragility Patterns are inline. Do not extract proactively — the patterns table needs 3-5 real scan runs to inform which sections deserve their own file.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them in Phase 0, with the extension list first, then sheet contents, then "content not readable". Skip what doesn't apply (text inside the app, the scratch-sheet pattern), keep what still works (titles, captions, data source strings, format strings, Workbook Locale), say what wasn't scanned, never guess.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

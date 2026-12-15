# Dashboard Caption Audit

Audits an open Tableau workbook for missing or default titles and captions across dashboards, worksheets, dashboard text objects, and phone / tablet device-layout variants.

**Example:** Ask for a caption audit on a workbook where half your worksheets still say "Sheet 1" and three dashboards ship with the placeholder `<Sheet Name>` text, and you get back a prioritized eight-rule report with exact locations and manual-fix steps.

## What it does

Scans every dashboard, worksheet, and text object in an open Tableau workbook for title and caption hygiene against an eight-rule completeness catalog. Catches missing titles, missing captions, empty text objects, default names in English / French / Spanish / German, device-layout inheritance duplicates, and placeholder-title text like `<Sheet Name>` that Tableau leaves in when you disable auto-title. Read-only. Every finding is a manual Desktop-fix instruction; you apply the fix. Two-tier delivery: compact chat summary plus opt-in file save.

## When to use it

- "I have a workbook that ships with 'Sheet 1' worksheet titles and I want to catch them before publish"
- "I want to run a monthly QA sweep across a governance library for caption completeness"
- "I'm auditing device-layout variants (phone / tablet) and want to know which ones inherit stale defaults from desktop"
- "I need a prioritized list of caption gaps for a workbook I'm about to hand off"
- "I want to verify a workbook has no placeholder title text before it goes to a stakeholder"

## When NOT to use it

- Not for spellcheck or typography (use `desktop-spellcheck` for text hygiene)
- Not for tooltip content audit (use `caption-and-tooltip-advisor` to rewrite weak tooltips or captions, or `viz-critique-pro-studio` for a whole-dashboard critique)
- Not for caption position or sizing sanity (out of scope)
- Not for format-string drift on caption fonts (use `format-drift-scanner`)
- Not for dashboard assembly hygiene like zone alignment or filter-action wiring (use `dashboard-preflight`)
- Not for calc issues (use `calc-orchestrator`)

## How to trigger it

- "caption audit"
- "check my titles and captions"
- "audit dashboard captions"
- "dashboard-caption-audit"
- "find missing titles in this workbook"

## What you'll need

- Tableau Studio with the target workbook open
- Every relevant dashboard and worksheet accessible via `get-xml` (`kind: dashboard` or `kind: worksheet`)
- A Downloads path or user-specified folder for the optional file output

## Example walkthrough

**Input:** "caption audit" on a workbook with 3 dashboards, 12 worksheets, phone layouts on 2 dashboards

**Tier A chat output:**

```
**Caption Audit: SalesReview_Q3**
Dashboards audited: 3 · Total findings: 7 Warnings, 3 Info

Per-dashboard TL;DR:
- Executive Overview: 1 missing caption, 1 missing title, 2 default names
- Regional Detail: 1 missing caption, 1 missing title, 2 default names
- Product Mix: 1 missing caption, 1 missing title

Top 3 recommendations:
1. Show the title on Executive Overview and edit it to a descriptive name.
2. Rename worksheet Sheet 1 on Executive Overview to a descriptive name.
3. Rename worksheet Sheet 4 on Executive Overview to a descriptive name.

Save the full findings and Desktop-fix instructions to Downloads? (.md default, .txt option, or skip)
```

Rule IDs, XML evidence and step-by-step fixes appear only in the Tier B file, never in chat.

**Tier B (opt-in file output, after path confirmation):** a `.md` document with per-dashboard sections, per-worksheet findings, exact Desktop-fix instructions per rule, and a handoff YAML block for downstream skills.

## What you get back

- Compact chat summary (Tier A): totals, one TL;DR line per dashboard, top 3 recommendations sorted deterministically
- Optional full report (Tier B): every finding with exact location and Desktop-fix instruction
- Handoff schema `caption_audit_report/1` for downstream skills (dashboard-preflight, desktop-spellcheck, format-drift-scanner, viz-planner, workbook-auditor)
- Deterministic ordering: same input produces byte-identical top-3 across runs (HC#14 + HC#15)

## Limitations

- One workbook per run. Bulk-workbook runs are refused.
- Locale coverage for default-name detection is English, French, Spanish, and German. Other languages will fall through to non-detection.
- Tooltip content is not audited (use `caption-and-tooltip-advisor` for tooltip rewrites).
- Caption position and sizing are not audited (out of scope).
- Spellcheck of caption text is out of scope (defer to `desktop-spellcheck`).
- Font-family or font-size drift in captions is not detected here (defer to `format-drift-scanner`).
- Can't see inside data apps. It finds data app and dashboard extension zones, still checks their sheet titles, captions and names, and lists the text inside the app as not scanned.

## Troubleshooting

- **"get-xml (kind=worksheet) failed on dashboard-bound sheet"** then hits a known reliability gap on dashboard-bound worksheets. The skill retries once, then marks that sheet UNSCANNED with the reason (a dashboard that cannot be read is listed under `unscanned_dashboards` in the handoff) and continues. That one sheet's caption findings will be missing, the report says the run is partial, and the rest of the audit is intact.
- **"Placeholder title text not caught"** then the placeholder pattern is outside DC-TITLE-08's regex.
- **"Default name not caught in language X"** then the locale isn't in the four-language regex list. English, French, Spanish, German covered.
- **"It called my data app or dashboard extension an empty text object"** then that zone was read as a text zone. The skill now finds data apps and extensions first and never fires the empty-text-object rule on them, or counts them as the dashboard caption. Title, caption and default-name rules still apply to a data app sheet, and the summary lists the text inside the app as not scanned.
- **"Save aborted, no path confirmed"** then HC#12 blocked a silent file write. Confirm a Downloads path when prompted.
- **"Same top-3 not identical across runs"** should not happen; V4 gate enforces deterministic ordering. If it does, file a bug with both run outputs.

## Support

File issues in the Tableau Agent Skills repo.

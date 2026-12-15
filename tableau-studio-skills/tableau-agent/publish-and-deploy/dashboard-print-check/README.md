# Dashboard Print Check

Audit a Tableau dashboard for print-readiness against a locked 4-check catalog: size mode and shape (DPC-SIZE-02), fits the page (DPC-OVERFLOW-04), black-and-white safety (DPC-COLORSAFE-05), and text size (DPC-TEXTLEGIBLE-08).

**Example:** "Is this dashboard print-ready for Letter?"

***

## What it does

Runs 4 checks against one dashboard and a print target (Letter, A4, Legal or custom, portrait or landscape; default Letter landscape), tiers findings by severity, and gives a manual Desktop-fix instruction per finding. Read-only. Thresholds: a 2:1 aspect ratio, the page size at 100 px per inch (the scale of Tableau's paper-size presets) with a 0.1 in tolerance, and an 8pt text floor you can change. An optional screenshot of the dashboard supports findings; it is not a print preview.

## When to use it

- "I'm handing this dashboard out at a meeting and want to make sure it prints well."
- "I need to know if my dashboard will look OK on Letter paper."
- "Will this dashboard print OK in black and white?"

## When NOT to use it

- Not for PDF or PowerPoint export-format compatibility (not supported).
- Not for interactive-element behavior in print like filter states or tooltip visibility (out of scope).
- Not for non-print dashboard hygiene (route to dashboard-preflight).
- Not for chart-type appropriateness (route to chart-swap-advisor).
- Not for multi-dashboard batch runs (one dashboard per invocation).

## How to trigger it

- "audit this dashboard for print"
- "print check"
- "print layout audit"
- "is this dashboard print-ready"
- "dashboard-print-check"

## What you'll need

- Tableau Desktop 2024.3 or later with the MCP agent connected.
- The dashboard open in the workbook.
- Optionally, a print target (Letter, A4, Legal, or custom width x height in inches, portrait or landscape) and a text-size floor. If you don't give them, the skill uses Letter landscape and 8pt and tells you how to change them.

## Example walkthrough

**Input:** "Is Overview print-ready for Letter landscape?"

**Output:**

```
Dashboard Print Check: Overview
Print target: Letter landscape, text threshold 8pt (stated)
Checks evaluated: 4 of 4
Findings: 1 Warning, 1 Info

Top 3 Warning-tier findings:
1. Fits the page: the dashboard is 1400 x 900 px; Letter landscape is 1100 x 850 px
   at 100 px per inch, so it is 3.0 in too wide and 0.5 in too tall (basis: XML).
   Desktop fix: set the dashboard to Letter Landscape (1100 x 850) in the Dashboard pane
   Size list, or set File > Page Setup > Print Scaling to fit 1 page wide by 1 page tall.

Next step: run dashboard-preflight for a container-nesting check?
Save full print report to file?
```

## What you get back

- Per-check findings with severity tier and Desktop-fix instructions, in plain language (check IDs appear in the saved report).
- A `dashboard_print_report/1` handoff for downstream consumers (dashboard-preflight, publish-readiness, workbook-auditor).
- The print target and text threshold used, and a clear pass, findings, or partial result.

## Limitations

- File > Page Setup values (orientation, print scaling) are not read; fixes name them as manual steps.
- Retired checks (page-break, header/footer, margins, standalone orientation) never had settings in the XML the skill reads. The shape concern behind orientation is part of DPC-SIZE-02 at the 2:1 threshold.
- No print preview: findings come from dashboard and worksheet XML, with an optional on-screen screenshot as support.
- One dashboard per invocation.
- Can't see inside data apps or dashboard extensions. It finds them and skips the checks that read shelves or in-app text (black-and-white safety, in-app text size); size and page checks still run.

## Troubleshooting

- **"It used Letter landscape but I print on A4."** Say "A4 portrait" (or your size) and it re-checks against that page.
- **"Fits the page cleared but the dashboard still feels crowded."** This skill checks size, not density. Consider running dashboard-preflight for a broader hygiene check.
- **"Findings look wrong for my custom paper size."** Provide exact width and height in inches; the skill recomputes the page at 100 px per inch.
- **"It said my data app was safe in black and white, or found no print-relevant content on my data app dashboard."** It no longer does. Data app sheets and dashboard extensions are found first (from the workbook's extension list, or from sheet contents if that list isn't available). Their colors and in-app text are listed as not applicable, and the size and page checks still run. Print one test page to see how the app prints.

## Support

File issues in the Tableau Studio Agent Skills repo.

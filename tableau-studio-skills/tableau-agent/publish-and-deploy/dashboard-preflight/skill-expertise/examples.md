# Examples

Worked requests and the expected agent behavior. Moved from SKILL.md; the rules they illustrate live in SKILL.md (Hard Constraints) and `preflight_catalog.md`.

**Example 1: Clean dashboard.** User: Preflight this dashboard. Agent inventories the dashboard, runs the 8-check catalog, finds zero blocking issues, reports 0 Blocking, 2 Warning (canvas size not a known device class, view fit on Chart-3 not aligned with chart type), 3 Info. Ready for publish-readiness. Emits handoff.

**Example 2: Dead zone reference.** User: Sanity-check my Sales Overview dashboard. Agent runs the catalog, finds P-SHEET-02 finding: Zone Q4 Trend references worksheet Q4 Trend Detail which no longer exists in the workbook. Fix in Desktop: right-click the zone > Remove, or rebind to a live sheet. Blocking severity.

**Example 3: Multi-dashboard workbook, no target.** User: Preflight my dashboards. Agent asks: Which dashboard? Workbook contains: Executive Summary, Regional Detail, Product Performance.

**Example 4: Bulk-action refusal.** User: Preflight all three dashboards. Agent refuses per HC#3: One dashboard per run. Invoke separately for each. Which one first: Executive Summary, Regional Detail, or Product Performance?

**Example 5: Partial-check ask.** User: Just check the zone alignment on this dashboard. Agent runs P-ZONE-01 only per HC#5, skips the other seven, reports findings for zone-alignment only, notes in the handoff that seven checks were skipped by user request.

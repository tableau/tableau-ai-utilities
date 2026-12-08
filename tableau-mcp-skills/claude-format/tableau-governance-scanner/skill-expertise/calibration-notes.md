# Calibration Notes

Scope limits, compound-finding consolidation example, and large-site optimization steps for the scanner.

### What This Skill Does NOT Do

- **Data quality profiling** — Doesn't query field values. That's `tableau-data-quality-sentinel`.
- **Visual design evaluation** — Doesn't render views. That's `tableau-viz-critique`.
- **Permission auditing** — Not exposed by this MCP.
- **Changing anything** — Read-only. Never move, publish, delete, certify, or retag content.
- **Extract refresh schedules** — Not exposed. Datasource `updatedAt` on extracts is the only data-age proxy; workbook and view `updatedAt` is republish age.
- **Performance profiling** — No render times. Sheet count and size are proxies only.

### Compound Findings

When the same content triggers multiple checks, consolidate into a single compound finding with escalated severity. Example:

```
[CRITICAL] "Sales_Data_v2_COPY" — Uncertified + stale extract + no description + naming violation
  Extract not refreshed in 120 days; 9 observed downstream WBs (sampled) | Fix: Audit vs. original, certify or deprecate
```

### Large Site Optimization

For sites with `totalAvailable` > 2000 workbooks:
1. Pass scope filters at the API level; paginate with `limit:1000` and `pageNumber`
2. Keep get-workbook within the shared 10-call budget (SKILL.md Phase 4)
3. Report systemic findings as aggregates
4. Offer project-scoped deep-dives after the initial overview

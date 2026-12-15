# Report Template (Locked, Chat + File)

Every `dashboard-caption-audit` delivery follows this shape. Compact Tier A chat + opt-in Tier B file. Never deviate from the section order; never rename headers.

## Tier A: Compact Chat Summary

```markdown
**Caption Audit: {workbook_name}**
Dashboards audited: {N} · Total findings: {N} Warnings, {N} Info

Per-dashboard TL;DR:
- {Dashboard A}: {n} missing captions, {n} missing titles{, N default names if any}
- {Dashboard B}: {n} missing captions, {n} missing titles

Top 3 recommendations:
1. {one-line teaser, no rationale}
2. {one-line teaser, no rationale}
3. {one-line teaser, no rationale}

Save the full findings and Desktop-fix instructions to Downloads? (.md default, .txt option, or skip)
```

**Compact summary rules.**

- Target under 25 lines total.
- **Data apps line.** When the workbook has data apps or dashboard extensions on the audited dashboards, add one line right after the `Dashboards audited` line, worded per `data_apps.md` (What to tell the user). Omit it otherwise.
- One TL;DR line per dashboard. If workbook has 10+ dashboards, collapse remaining dashboards after the first 8 into `+ {N} more (see full report)`.
- Per-dashboard TL;DR ordering locked per HC#15: render in `get-sheets` (`kind: dashboard`) enumeration order. Never sort by finding count, severity mix, or judgment.
- Zero findings on a dashboard renders inline in its enumeration slot as `{Dashboard}: fully labeled`.
- An UNSCANNED dashboard renders inline in its enumeration slot as `{Dashboard}: not checked ({plain reason, e.g. "its layout could not be read"})`, and the second line reads `Dashboards audited: {N} of {M} (partial) · Total findings: ...`.
- **Re-scan or delta run (SKILL.md Phase 6).** Insert a "Since last check:" block before Top 3 with three lines in this order: `Fixed: {n}`, `Remaining: {n}`, `New: {n}`, each followed by up to 3 element names. Omit the block on a first run.
- Top 3 recommendations one-line only. No rationale, no rule ID, no XML citation in chat.
- Top-3 selection is locked per HC#14: sort by severity (Warning → Info), then dashboard enumeration order, then rule ID ascending; take the first 3. Never selected by subjective importance.
- Save-file offer is the last line.

**Never in Tier A.**

- Per-finding XML citations.
- Full recommendation list beyond top 3.
- Handoff schema payload.
- V-gate output.
- Desktop-fix step-by-step details.

## Tier B: Full Findings File

Path: `{Downloads}/{workbook_name}_caption-audit.md` (or `.txt`). Fresh-filename discipline: increment `_v2`, `_v3` on collision.

```markdown
# Caption Audit: {workbook_name}

**Report generated:** {ISO-8601 timestamp}
**Workbook:** {workbook_name}
**Dashboards audited:** {N}
**Total findings:** {N} Warnings, {N} Info
**UNSCANNED dashboards:** {list_or_none}

## Summary

{One paragraph summarizing the workbook's caption completeness state. Cite highest-severity findings first. Tone: neutral-constructive.}

## Per-Dashboard Findings

### Dashboard: {dashboard_name}

**Findings:** {N} Warnings, {N} Info

{For each finding on this dashboard:}

- **[{rule_id}] {rule_name}** ({severity})
  - **Element:** {element_name_and_type}
  - **XML evidence:** `{quoted_xml_snippet}`
  - **Desktop fix:** {step_by_step_instruction}

{Repeat per dashboard until all findings covered.}

## UNSCANNED Dashboards

{If any dashboard flagged UNSCANNED per HC#9, list here with reason.}

- **{dashboard_name}:** {reason} (e.g., "get-xml (kind=dashboard) returned partial results")

## Recommended Actions

{Prioritized action list across the workbook. Warnings first, then Info.}

1. **{action_title}.** {specific_desktop_fix_path}. Affects: {dashboard_or_worksheet_list}.
2. **{action_title}.** ...

## Handoff Payload

```yaml
schema: caption_audit_report/1
workbook_name: "{name}"
dashboards_audited: {N}
findings:
  - rule_id: "DC-TITLE-01"
    severity: "Warning"
    dashboard: "{name}"
    element: "{element_ref}"
    xml_evidence: "{snippet}"
    desktop_fix: "{instruction}"
  - {more findings same shape}
unscanned_dashboards: [{list_or_empty}]
routing:
  desktop_spellcheck: {true | false}
  format_drift_scanner: {true | false}
  viz_planner: {true | false}
  dashboard_preflight: {true | false}
```

## Next Steps

{One or two-line concrete pointer based on findings. Never generic.}

## Reference

- Completeness catalog: `completeness_catalog.md` in the skill directory.
- Handoff schema: `handoff_schema.md`.
```

## Section Rendering Rules (Tier B)

**Header block.** Always renders skill version, timestamp, workbook name, dashboards audited count, total finding counts, and UNSCANNED list. Adds a `**Data apps:** {...}` line after the UNSCANNED line only when data apps or dashboard extensions were found (`data_apps.md`). Data apps are never listed as UNSCANNED.

**Summary section.** 1-2 paragraphs. Plain-language. Neutral-constructive tone regardless of finding count.

**Per-Dashboard Findings.** Every dashboard renders a section, even fully-labeled ones (renders `{N} Warnings, {N} Info` where N=0 and one line "Fully labeled."). Never omit a dashboard's section.

**UNSCANNED Dashboards.** Renders only if HC#9 fired on any dashboard. If empty, section is omitted.

**Since Last Check.** Renders only on a re-scan or delta run (SKILL.md Phase 6), after Per-Dashboard Findings: three sub-lists, Fixed, Remaining, New, each finding as `[{rule_id}] {element} on {dashboard}`, or "None." when empty.

**Handoff Payload.** Always rendered as a YAML block.

**Next Steps.** Concrete pointer per severity mix. Never generic.

## Overflow Handling

- **Many findings (30+).** No inline cap in Tier B; every finding renders. Group by dashboard preserves scan-ability.
- **10+ dashboards.** Tier A collapses remaining dashboards after the first 8 into `+ {N} more (see full report)`. Tier B renders every dashboard. This is the only collapse threshold; SKILL.md Phase 4 uses the same one.
- **50+ dashboards (very wide).** Progress note every 10 dashboards instead of every dashboard ("Checked 20 of 64 dashboards"). Tier B adds a Contents list right after the header block (one line per group of 25 dashboards in enumeration order, naming the first and last dashboard), and Per-Dashboard Findings is rendered in those groups, each introduced by a plain line `Dashboards {a}-{b} of {M}`. Tier A is unchanged (first 8 plus the collapse line).
- **UNSCANNED dashboards.** Fire only when `get-xml` (`kind: dashboard`) returns partial results (HC#9). Report explains why the dashboard was skipped.

## Literal Examples (Edge Renderings)

### Fully clean workbook, Tier B

````markdown
# Caption Audit: Sales Overview

**Report generated:** 2026-12-14T10:30:00Z
**Workbook:** Sales Overview
**Dashboards audited:** 3
**Total findings:** 0 Warnings, 0 Info
**UNSCANNED dashboards:** none

## Summary

All 3 dashboards, the worksheets placed on them and their text objects have titles and context text, with no default or placeholder names. No label fixes are needed.

## Per-Dashboard Findings

### Dashboard: Sales Overview

**Findings:** 0 Warnings, 0 Info

Fully labeled.

### Dashboard: Regional Detail

**Findings:** 0 Warnings, 0 Info

Fully labeled.

### Dashboard: Product Mix

**Findings:** 0 Warnings, 0 Info

Fully labeled.

## Recommended Actions

None. The workbook is fully labeled.

## Handoff Payload

```yaml
schema: caption_audit_report/1
workbook_name: "Sales Overview"
dashboards_audited: 3
findings: []
unscanned_dashboards: []
routing:
  desktop_spellcheck: false
  format_drift_scanner: false
  viz_planner: false
  dashboard_preflight: true
```

## Next Steps

No further action needed.

## Reference

- Completeness catalog: `completeness_catalog.md` in the skill directory.
- Handoff schema: `handoff_schema.md`.
````

### One dashboard UNSCANNED, Tier A then the Tier B parts that change

````markdown
**Caption Audit: Q3 Review**
Dashboards audited: 2 of 3 (partial) · Total findings: 1 Warnings, 0 Info

Per-dashboard TL;DR:
- Q3 Summary: fully labeled
- Regional Detail: not checked (its layout could not be read)
- Product Detail: 0 missing captions, 0 missing titles, 1 default name

Top 3 recommendations:
1. Rename worksheet Sheet 2 on Product Detail to a descriptive name.

Save the full findings and Desktop-fix instructions to Downloads? (.md default, .txt option, or skip)
````

Tier B for the same run: the header reads `**UNSCANNED dashboards:** Regional Detail`; the Summary starts with `Partial: 2 of 3 dashboards checked; not checked: Regional Detail.`; the UNSCANNED Dashboards section renders `- **Regional Detail:** get-xml (kind=dashboard) returned partial results`; and the handoff has `unscanned_dashboards: ["Regional Detail"]`. Never describe the run as clean or fully labeled while any dashboard is UNSCANNED.

## File-Write Confirmation Flow

1. Tier A chat summary renders with save-file offer.
2. If user opts in:
   - Confirm format (.md default, .txt option).
   - Resolve Downloads folder OS-agnostically. Windows: `%USERPROFILE%\Downloads\`. macOS: `$HOME/Downloads/`.
   - Confirm the exact save path before writing.
   - Write per Tier B shape.
   - Report path back in chat.
3. If user declines, no file is written. Handoff schema still emits to session context.

Never write silently. HC#12 non-override.

Fresh-filename discipline: append `_v2`, `_v3` on collision.

## Refuse to Fabricate

Never render a finding without citing XML evidence. Never invent a rule beyond the 8-rule catalog. Never suppress a Warning to please the user. Never render the improvement plan in Tier A chat.

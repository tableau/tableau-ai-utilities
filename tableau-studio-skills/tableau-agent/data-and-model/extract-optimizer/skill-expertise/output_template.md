# Output Template (Locked)

Deterministic output shape. Every delivery renders these sections in this order. Never skip a section; render "None applicable" if a section has nothing to report.

## Template

```markdown
## Summary

- **Data source audited:** {datasource_name}
- **Extracts found:** {N}
- **Findings by severity:** Warning {N_w}, Note {N_n}, Info {N_i}
- **Sample-size status:** {all_verified | mixed | all_unverified}
- **Precedence applied:** {yes_multiple_dimensions_fired | no_single_dimension}
- **Run settings:** dimensions {D1-D4 | the user's subset}; severity cutoffs {default | the user's cutoffs}
- **Data apps:** {"{sheet}", ... (from the workbook's extension list | possible, from sheet contents). They were left out of the every-sheet checks. Changes to {data source | every data source} may affect them.}

## Findings by Dimension

### D1 Incremental Refresh Key

For each D1 finding:
- **{extract_name}** — {severity}
  - Current setting: {refresh mode and key as read from the workbook, or "not shown in workbook XML"}
  - Evidence: {candidate_field_name}, key range {key_min} to {key_max}
  - Quantified impact: {refresh_time_reduction_percent}, {new_rows_per_interval}
  - Caveat: incremental refresh does not pick up updated or deleted rows; plan a periodic full refresh if the source changes old rows.
  - Fix: Data → [datasource] → Extract → Edit → All rows / Incremental refresh → New rows identified by [field]
  - {optional_precedence_note: "Secondary to D3/D4"}

Render "None." if D1 has no findings (add the current key if incremental refresh is already set), or "Not run (user choice)." if the user excluded it.

### D2 Aggregation

Same format as D1. Current setting: aggregation on or off. Caveat line: "An aggregated extract changes COUNTD, median, percentile and finer-grain LOD results; affected calcs: {names, or none found}."

### D3 Hidden-Field Pruning

Same format. Current setting: number of fields already hidden. Candidate list: see the overflow rule in Filling Rules.

### D4 Filter-at-Extract

Same format. Current setting: existing extract filters, or "none".

## Not Quantified

For each dimension that fired or was attempted but could not be quantified:
- **{extract_name}** — {D-ID}: not quantified: {reason, e.g. sampling insufficient, tool did not respond, sheets partially read}

Render "None." if every dimension run was quantified. Items here are not findings and are never counted as clean.

## Handoff (if applicable)

- **Calc perf next?** Ask `calc-optimizer` to "optimize this calc" for each slow calc on {datasource_name}.
- **Dashboard or workbook perf next?** Trigger the built-in `workbook-optimizer` with: "optimize the performance of {workbook_name}."
- **Full pre-ship hygiene?** Trigger `publish-readiness` with: "publish readiness check for {workbook_name}."
- **Not sure what's next?** No handoff. Skill's job ends at findings delivery.

## Handoff YAML (optional, schema_version extract_audit_handoff/1)

Only render if a downstream skill has requested a machine-parseable handoff.

```yaml
schema_version: extract_audit_handoff/1
datasource_name: {name}
extracts:
  - extract_name: {name}
    findings:
      - d_id: {D1 | D2 | D3 | D4}
        severity: {warning | note | info}
        quantified_impact: {string_with_numbers}
        verified: {true | false}
    dimension_precedence_applied: {true | false}
summary_counts:
  critical: 0  # always 0; no dimension defines Critical, key kept for schema compatibility
  warning: {N_w}
  note: {N_n}
  info: {N_i}
verified: {true | false}
notes: {optional_free_text}
```
```

## Filling Rules

- Every `{placeholder}` filled or replaced with "not applicable." No placeholders in delivered output.
- Every D-section header renders even with zero findings ("D1 Incremental Refresh Key" with "None." body).
- Sample-size status: `all_verified` (all findings ≥1000 rows), `mixed`, or `all_unverified`.
- Precedence Applied: `yes` if multiple D-dimensions fired on same extract and precedence broke ties; `no` otherwise.
- Severity tiers are Warning, Note and Info only (as defined in `extract_dimensions.md`). Findings are ordered Warning, then Note, then Info.
- Every finding's Current setting line comes from the workbook XML read (SKILL.md Phase 1b), or reads "not shown in workbook XML". Never guess a setting.
- **Data app line:** a D2, D3 or D4 finding on a data source a data app may read adds `- Data app: may be used by data app "{sheet}"; check the app before {aggregating | hiding | filtering}.` after its Evidence line. Omit the Summary Data apps bullet when none are found.
- **D3 candidate overflow:** list at most 20 candidate field names, alphabetically, then "and {N} more". For a wide extract (>200 fields), group candidates by table and apply the same limit per table.
- The Not Quantified section always renders, even if empty ("None.").
- Handoff YAML renders only on downstream skill request.

## What NOT to Render

- Tool names (`get-summary-data`, `list-available-fields`). Stay user-facing.
- Internal reference-file names.
- Grader IDs, gate IDs, HC IDs.
- Hedged language ("should improve performance"). HC#3 banned. Quantify, or move the item to Not Quantified.

## Refuse to Deliver on Validation Gate Failure

- **V1 fail (finding without D-ID):** Drop the finding.
- **V2 fail (severity off-rubric):** Recompute from rubric.
- **V3 fail (unquantified impact):** Move it to Not Quantified with the reason. Never render it as a finding with hedged language (HC#3).
- **V4 fail (evidence re-check):** Remove the D3 or D4 candidate that failed the calc or filter re-check.

The Validation Gate is a hard block, not a soft warning.

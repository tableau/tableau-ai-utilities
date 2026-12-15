# Handoff Schema for `phone_layout_audit/1`

Emitted in the verdict whenever phone-layout-blueprint hands off to another skill, and kept in session context so a later run can compare against it (SKILL.md, Context reuse). Receiving skills may accept it or run standalone (HC-7). Sentinels: use `null` or `[]` for missing data, never blank strings.

## Full Schema

```yaml
schema_version: phone_layout_audit/1
workbook_name: {name}
dashboard_name: {source or target dashboard}
mode: {blueprint | audit | preference-flag}
form_factor: {phone | tablet-partial}
layout_origin: {auto-generated | hand-tuned | not-generated | none}
tableau_version: {version | null}
verdict: {Ships broken | Needs attention | Needs attention (partial) | Ready for Mobile users | null}
rule_results:
  - rule_id: {P1 ... P15}
    status: {PASS | NEEDS ATTENTION | FAIL | not checked}   # audit; null in blueprint
    recommendation: {short_string | null}                   # blueprint; null in audit
    evidence: {short_string}
    evidence_source: {xml | screenshot | author-reported | judgment | conversation}
    fix_ref: {rule section in desktop-ui-fix-paths.md, e.g. "P7" | null}
unscanned_rules:
  - rule_id: {P1 ... P15}
    reason: {tool_failure | permission_restricted | no_containers | not_transferable_to_tablet | no_evidence}
findings_summary:
  fail: {N}
  needs_attention: {N}
  pass: {N}
  not_checked: {N}
target_skill: {skill name | null}
seed_values: {key facts the target skill needs, e.g. sheet list, filter cards, containers to swap}
timestamp: {ISO-8601}
```

## Field notes

- **mode.** Preference-flag runs emit only `workbook_name`, `dashboard_name` (or `null`), `mode`, `target_skill` and `timestamp`; the rest are `null` or `[]`.
- **form_factor.** `tablet-partial` only for the labeled partial tablet check (HC-3); `rule_results` then holds only the transferred rules.
- **layout_origin.** `auto-generated` when the Phone device layout is marked `auto-generated='true'`; `hand-tuned` when it has its own zone tree without that mark; `not-generated` when the Phone entry has no zones; `none` when there is no Phone layout.
- **rule_results.** One entry per rule in scope. In Audit mode, `findings_summary` counts must add up to 15 (or to the transferred-rule count for `tablet-partial`), matching V11.
- **evidence / evidence_source.** Required for every entry with a status (V11). When a data app or extension was excluded from a rule as not applicable, `evidence` names it (for example `data app "Forecast App" excluded: not applicable`). A content-not-readable sheet whose rule couldn't be judged goes in `unscanned_rules` with reason `no_evidence` (`data_apps.md`).
- **target_skill / seed_values.** The skill being handed to and the values it needs; `null` when no handoff happens.

## Consumers

- **viz-planner, viz-critique-pro-studio, publish-readiness, dashboard-preflight.** Optional; each may read `findings_summary` and `seed_values`. Every route still carries a manual fallback (HC-7).
- **phone-layout-blueprint (later run).** Compares `rule_results` to show what changed since the last audit.

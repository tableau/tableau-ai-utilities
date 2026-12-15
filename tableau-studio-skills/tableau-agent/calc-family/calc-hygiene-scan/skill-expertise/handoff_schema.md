# Handoff Schema for `calc_hygiene_report/1` (Locked)

Every completed `calc-hygiene-scan` run emits this schema. Downstream skills (`calc-linter`, `calc-optimizer`, `workbook-auditor`) may consume it. Schema is versioned; consumers refuse unknown versions.

**Where it is emitted.** At the end of the Tier B file, and as one fenced YAML block in chat when the user routes to a downstream skill or asks for the handoff. Not shown in Tier A.

## Full Schema

```yaml
schema_version: calc_hygiene_report/1
workbook:
  name: {name}
  fingerprint: {workbook_fingerprint}
scope: {all | data_source_name}
diff_mode: {fresh_scan | reused_verbatim | targeted_rescan}
handoff_consumed: {true | false}
stale_handoff: {true | false}
user_overrides:
  hidden_rules: [{rule_ids_or_empty}]
  house_naming_convention: {stated_convention_or_null}
calcs:
  - calc_name: {name}
    datasource_name: {name}
    published_datasource: {true | false}
    signal_source: {handoff | local_extract | unresolved}
    rules_triggered:
      - rule_id: {CH-NAMING-01 ... CH-LOD-OVERUSE-08}
        severity: {Warning | Info}
        evidence: {verbatim_formula_substring_or_usage_counts}
        desktop_fix: {manual_desktop_step}
        autofixable: {true | false}
        routing:
          calc_linter: {true | false}
          calc_optimizer: {true | false}
        signal_source: {only_when_different_from_the_calc}
    rules_cleared: [{rule_ids}]
    sentinels:
      - rule_id: {rule_id}
        value: "unable to determine"
        reason: {formula_unreadable | handoff_stale | usage_read_failed | description_not_readable | blend_reference | non_latin_name | batch_failed | may_be_used_by_data_app | sheet_content_not_readable}
        data_app: {sheet_name | sheet not identified}  # only for may_be_used_by_data_app
totals:
  warning_count: {n}
  info_count: {n}
  sentinel_count: {n}
  autofixable_count: {n}
routing_offered:
  calc_linter: {true | false}
  calc_optimizer: {true | false}
  workbook_auditor: {true | false}
v_gate:
  V1: {pass | fail}
  V2: {pass | fail}
  V3: {pass | fail}
  V4: {pass | fail}
  V5: {pass | fail}
  V6: {pass | fail}
  unresolved_checks: [{list_or_empty}]
run_metadata:
  timestamp: {ISO-8601}
  tool_failures: [{list_or_empty}]
  notes: {optional_free_text}
```

## Field Notes

- **calcs[].signal_source.** One value per calc (HC#10). A rule entry repeats `signal_source` only when its source differs from the calc's.
- **calcs[].published_datasource.** True when the calc belongs to a published data source. Its findings are never routed to calc-linter (V5).
- **rules_triggered[].evidence.** For formula-based rules, a verbatim substring of the calc's formula (V6). For CH-UNUSED-03, the usage counts (worksheets, dashboards, calcs).
- **calcs[] order.** HC#9 sort: severity tier, then rule ID, then calc name.
- **totals.** `warning_count + info_count` equals the number of `rules_triggered` entries across all calcs; `sentinel_count` equals the number of `sentinels` entries (V6).
- **sentinels[].reason `may_be_used_by_data_app`.** CH-UNUSED-03 on a calc a data app may use (`data_apps.md`). Consumers treat it as usage not confirmed, never as unused. It counts in `sentinel_count`, but Tier A shows it on the Data apps line, not as not checked.
- **user_overrides.hidden_rules.** Rules hidden from Tier A only. All 8 rules are still evaluated and listed here (HC#3).
- **Full lists.** Never truncated in the handoff, even when Tier A or Tier B presentation is truncated (HC#15).

## Downstream Consumer Expectations

- **`calc-linter`.** Reads findings with `routing.calc_linter: true` (CH-NAMING-01, CH-HARDCODED-05, CH-DEPRECATED-06).
- **`calc-optimizer`.** Reads findings with `routing.calc_optimizer: true` (CH-NESTING-04, CH-LOD-OVERUSE-08).
- **`workbook-auditor`.** Compares `calcs[]` and `totals` across runs for hygiene deltas, using `workbook.fingerprint` and `diff_mode`.

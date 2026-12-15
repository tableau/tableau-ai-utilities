---
name: calc-migrator-diff-report
description: "Use when the user says 'Diff my migration', 'review migration output', 'show migration changes', 'calc migration diff'. After a calc migration, compares each calc's source and target formulas, field remaps, and validation status, and flags what needs follow-up. Read-only. Not for running a migration (calc-migrator), hygiene audits (calc-hygiene-scan), rewriting calcs (calc-writer, calc-optimizer), or NULL diagnosis (calc-debugger)."
---

# Calc Migrator Diff Report

## When to use (full trigger detail)

Produce a per-calc source-DS vs. target-DS formula diff report from a calc-migrator run. Consumes calc_migration_report/1 handoffs and re-validates each calc against current workbook state via V5 formula-hash and workbook fingerprint per HC#13 (portfolio-wide HC#15). For every migrated calc. source formula, target formula, field remaps applied, sentinels emitted, validation status, downstream routing signals. Read-only. Two-tier delivery. compact Tier A chat summary with findings per HC#15 plus opt-in Tier B full per-calc detail file save as .md or .txt per HC#11. Trigger with calc migration diff, diff my migration, review migration output, calc-migrator-diff-report, show migration changes, per calc migration diff. Do NOT trigger on. running a migration itself (route to calc-migrator), general hygiene audit (route to calc-hygiene-scan), rewriting migrated calcs (route to calc-writer or calc-optimizer), diagnosing NULL returns post-migration (route to calc-debugger), or workbook-level summary handoff (route to workbook-summary-onepager).

## Purpose

Produce a per-calc source-DS vs. target-DS formula diff report from a `calc-migrator` run. Consumes `calc_migration_report/1` handoffs and re-validates each calc against current workbook state per HC#13 staleness detection (portfolio-wide HC#15). Read-only. Every finding cites source formula, target formula, field remaps applied during migration, sentinels emitted, validation status, and downstream routing signal (calc-migrator re-run for unresolved, calc-writer for sentinels, calc-debugger for validation failures).

## Trigger Conditions

- calc migration diff
- diff my migration
- review migration output
- calc-migrator-diff-report
- show migration changes
- per calc migration diff
- what did the migration change
- audit my migration

## Do NOT Trigger On

- Running a migration itself → route to `calc-migrator`.
- General calc hygiene audit → route to `calc-hygiene-scan`.
- Rewriting migrated calcs to be simpler or faster → route to `calc-writer` or `calc-optimizer`.
- Diagnosing NULL returns post-migration → route to `calc-debugger`.
- Workbook-level summary handoff for stakeholders → route to `workbook-summary-onepager`.
- Explaining a single migrated calc in plain language → route to `calc-explainer`.
- Documenting every calc in detail (full dictionary) → route to `calc-documenter`.

## Scope Boundaries

- **IN.** One migration run per invocation. calc-migrator writes one calc per `calc_migration_report/1` handoff (its HC#8), so a run here is every such handoff in this session with the same source and target data sources, combined into one report (latest handoff per calc; see HC#2). Read-only. Per-calc source-DS vs. target-DS formula diff. Required `calc_migration_report/1` handoff consumption with V5 formula-hash per-calc + workbook-fingerprint staleness detection per HC#13. Field-remap surfacing per calc. Sentinel surfacing per calc (whatever calc-migrator emitted as `unable to determine` gets its own diff-report finding). Validation-status surfacing per calc. Scale handling per HC#15 (handoff count and source calc count). Downstream routing signals per finding. Handoff schema `calc_migration_diff/1`. Two-tier delivery: compact Tier A chat + opt-in Tier B file save as `.md` or `.txt`.
- **OUT.** Any workbook mutation. Running the migration itself (route to calc-migrator). Rewriting migrated calcs (route to calc-writer / calc-optimizer). NULL-return diagnosis (route to calc-debugger). Multi-migration-run comparison (single-migration-run diff only). PDF or DOCX output (`.md` and `.txt` only). Diff against prior migration runs. Building scratch sheets to compare values (read-only; the report shows calc-migrator's own optional value check instead).

**Target shapes.** Multi-table target: re-validation resolves fields by name as usual; when the target has several logical tables, add a per-calc note naming the logical table(s) of its fields from `list-datasource-logical-tables` (one call for the target), or "logical table not determined" if the output does not say. Published target: the migrated calc lives in this workbook only, so Tier A says the published source itself was not changed. Embedded targets need no note.

## The Per-Calc Diff Schema (Locked)

Every diff finding cites a `finding_type`. Multi-type findings tier by highest severity. Full detection criteria, evidence patterns, and worked examples in `skill-expertise/diff_catalog.md`.

| # | Finding Type | ID | Severity | Signal source | Downstream routing |
|---|---|---|---|---|---|
| 1 | Clean migration (all fields confirmed on target, validated) | DIFF-CLEAN-01 | Info | handoff + re-validation | None (no action needed) |
| 2 | Field-remap applied | DIFF-REMAP-02 | Info | handoff `field_remaps[]` | None (informational) |
| 3 | Sentinel emitted by calc-migrator (unresolved field, unresolvable calc) | DIFF-SENTINEL-03 | Warning | handoff `sentinels[]` | calc-writer (manual authoring) |
| 4 | Validation failure post-migration (target formula fails syntax or type check) | DIFF-VALIDATION-04 | Warning | handoff `validation_status` + re-validation | calc-debugger (NULL / error diagnosis) |
| 5 | Staleness detected (source workbook state changed since migration ran) | DIFF-STALE-05 | Warning | V5 formula-hash mismatch per calc, workbook-fingerprint mismatch | calc-migrator (re-run) |
| 6 | Unmigrated calc (one the user meant to migrate, but no applied handoff exists) | DIFF-UNMIGRATED-06 | Warning | intended calcs (session handoffs + calcs the user names) vs. applied handoffs | calc-migrator (re-run with wider scope) |
| 7 | Formula-identical migration (target formula byte-identical to source; no remap needed) | DIFF-IDENTICAL-07 | Info | handoff formula comparison | None (informational; may indicate no-op migration) |

**Plain labels (Tier A).** Tier A shows these labels, never the finding IDs; IDs appear only in Tier B and the YAML: DIFF-CLEAN-01 "Clean migration", DIFF-REMAP-02 "Field mappings applied", DIFF-SENTINEL-03 "Unresolved reference", DIFF-VALIDATION-04 "Validation problem", DIFF-STALE-05 "Changed since migration", DIFF-UNMIGRATED-06 "Not migrated yet", DIFF-IDENTICAL-07 "Identical formula".

**Not-requested source calcs.** Source calcs that no session handoff covers and the user did not name are not findings. They appear as one Info line: "{K} other calcs on {source_ds} were not part of this migration" (names listed only when K is 30 or fewer; see HC#15). If a `calc_inventory_handoff/1` for the source data source is in session, add "({U} of them are unused per the calc inventory)".

**Multi-type tagging.** A calc can fire multiple finding types (e.g., DIFF-REMAP-02 + DIFF-VALIDATION-04 both fire when field remap applied but target formula still fails validation). Skill emits all triggered finding IDs in `findings_triggered[]`; severity tier set by highest match. Deterministic sort per HC#9: severity tier (Warning → Info) → finding ID ascending → calc name alphabetical.

**Fallback discipline (HC#5).** When diff detection depends on data thats unavailable per calc (handoff missing formula body, re-validation tool call fails), skill emits `unable to determine` sentinel per HC#5 for that specific finding type on that specific calc. Other finding types on the same calc still evaluate.

## Workflow Phases

- **Phase 0 Scope.** Collect every `calc_migration_report/1` handoff in session context. If none, stop and tell the user to run `calc-migrator` first — do not proceed to Phase 1 on a missing handoff. If the handoffs cover more than one source → target pair, ask one clarifier: which pair to report on (one report per pair). Record the intended calcs: every calc named in a handoff for that pair (any status) plus any calc the user names in this request. Confirm workbook is open via `get-sheets`; if the call fails, returns no workbook, or the session is disconnected, stop and tell the user to confirm Tableau Studio is open with a workbook loaded. Ensure one migration run per invocation per HC#2.
- **Phase 1 Handoff Verification.** Verify `calc_migration_report/1` handoff completeness. Field mapping from calc-migrator's `calc_migration_report/1` (one calc per handoff): `source_datasource` = `source.datasource`; `target_datasource` = `target.datasource`; `migrated_calcs[]` has one entry per handoff (if a calc appears in several handoffs, use the one with the latest `run_timestamp`), with `calc_name` = `target.calc_name` (source name from `source.calc_name`), `source_formula` = `source.formula`, `target_formula` = `target.formula`, `field_remaps[]` = `consent_log[]` (each entry's `field` and `approved`; calc-migrator is same-schema, so the source and target references are the same field name), `sentinels[]` = `unresolved_references[]`, and `validation_status` derived from `status`, `v_gate` and `read_back_verified` per the status mapping below. Apply this mapping before checking completeness.

  **Status mapping (locked):**

  | Handoff | `validation_status` | Findings |
  |---|---|---|
  | `status: applied`, `read_back_verified: true`, v1-v5 all pass | `passed` | Evaluate every finding type normally. |
  | `status: applied` but `read_back_verified: false` or any of v1-v5 fails | `failed` | DIFF-VALIDATION-04. |
  | `status: pending_manual_apply` | `unable to determine` until the Phase 2 re-read | If the re-read finds the target calc and it matches `target.formula` byte-for-byte, treat it as applied and note "manual paste confirmed by re-read". Otherwise emit `unable to determine` on DIFF-VALIDATION-04 with the next step "finish the manual paste, then ask calc-migrator to re-check it". |
  | `status: refused` | not migrated | `unresolved_references[]` non-empty: DIFF-SENTINEL-03. Empty: DIFF-UNMIGRATED-06 (the calc was intended but nothing was written). |
  | `status: failed` | `failed` | DIFF-VALIDATION-04 (the write failed or the read-back did not match the approved formula). |
  | `v_gate.v6_value_check: fail` (optional check, if present) | unchanged | Add DIFF-VALIDATION-04 with evidence "values differ from the source calc". `pass` or `not_comparable` is shown in the Tier B per-calc detail only. |

  **Workbook fingerprint.** `calc_migration_report/1` carries no workbook fingerprint. When the handoff has none, skip the run-level fingerprint comparison: set `workbook_fingerprint_migration: null` and `run_stale: unable to determine`, and say "Run-level change check not available (the migration handoff has no workbook fingerprint)" in Tier A. Per-calc staleness (Phase 2 step 1) still runs.

  **Completeness.** Required fields: `source_datasource`, `target_datasource`, `migrated_calcs[]` with per-calc `source_formula`, `target_formula`, `field_remaps[]`, `sentinels[]`, `validation_status`. If any required field is missing on the handoff itself, treat the run as incomplete and emit `handoff_incomplete: true` in output metadata; skill can still render diff for the calcs that do have complete data, but flags the handoff as partial. Populate workbook-fingerprint from `get-sheets` for HC#13 comparison in Phase 2 (only when the handoff carries a fingerprint to compare against). **Single-fetch discipline:** `get-sheets` is called once in Phase 1; its result (workbook fingerprint and inventory snapshot) is cached and reused for both the Phase 1 completeness check and the Phase 2 staleness re-validation — never re-fetched mid-run.
- **Phase 2 Re-Validation (numbered checklist).**
  1. For each calc in `migrated_calcs[]`, verify V5 formula-hash on the target formula against current workbook state. `formula-hash` and `workbook fingerprint` are values computed by this skill (a hash of the formula text and a hash of overall workbook state), not native Tableau APIs or Tableau-exposed properties — they exist purely for this skills own staleness bookkeeping. calc-migrator's handoff stores the target formula, not its hash, so compute the check from `target.formula`: re-read the target calc's current formula with `list-available-fields` (verbosity: full) and compare it byte-for-byte with `target.formula` (equal text means equal hash; no hash value has to be produced). If they differ, mark the calc `stale: true` and fire DIFF-STALE-05. If the calc is no longer on the target, follow the DIFF-STALE-05 "calc no longer exists" edge case. Record the re-read result for every calc (V7).
  2. Verify workbook fingerprint from the handoff matches current workbook fingerprint per HC#13. If the handoff has no fingerprint, skip this step per the Phase 1 workbook-fingerprint rule. If mismatch, mark the whole run `run_stale: true`; per-calc staleness still evaluated individually via step 1.
  3. Re-validate every calcs target formula against the target datasource. Batch `resolve-field` calls in groups of 20 per portfolio-wide HC batching cap (matches calc-migrators Phase 2 pattern). If a batch call fails outright (timeout, disconnect), retry that batch once; on a second failure, emit `unable to determine` sentinel for every calc dependent on that batchs resolution and continue with remaining batches — do not abort the whole diff.
  4. For each calc, apply the 7 finding types from `skill-expertise/diff_catalog.md`. Populate `findings_triggered[]` with the finding ID, evidence citation, and `signal_source`.
  5. Enumerate source-DS calc list via `list-available-fields` and compare to the intended calcs from Phase 0, matching on the source calc name (`source.calc_name`). An intended calc with no applied handoff fires DIFF-UNMIGRATED-06 (if not already covered by the status mapping). Every other source calc not in `migrated_calcs[]` goes into the single not-requested Info line, not a finding.
  6. For findings with unresolvable signals, emit `unable to determine` sentinel per HC#5 rather than skipping.
- **Phase 3 Severity Tiering + Deterministic Sort.** Sort per HC#9: severity tier (Warning → Info) → finding ID ascending → calc name alphabetical. Warning-tier findings surface in Tier A per HC#15.
- **Phase 4 Validate.** Run the 7-check V-gate: finding coverage, per-calc signal-source attribution, ordering determinism, handoff completeness, downstream routing correctness, finding inputs present, target re-read recorded. If any check fails, do not discard the run: re-run only the failing checks underlying data pull once (e.g., re-fetch signal-source labels for V2, re-sort for V3), then re-validate that check. If it fails a second time, deliver Tier A with the specific V-check named as unresolved and the affected calcs/findings listed, rather than blocking delivery entirely or silently passing.
- **Phase 5 Deliver.** Two-tier: compact Tier A chat summary with counts and Warning-tier findings per HC#15 (staleness, validation failures, sentinels, unmigrated calcs), using plain labels; opt-in Tier B file save requires user path confirmation per HC#11 (format defaults to `.md`). Options the user can set in the request: "migrated calcs only" hides the DIFF-UNMIGRATED-06 findings and the not-requested line in Tier A and Tier B (they stay in the YAML, and V1 still evaluates them); "save as .txt" changes the Tier B format.

## Tools Used

| Phase | Tool | Purpose | Depends on |
|---|---|---|---|
| 0-1 | `get-sheets` | Workbook open check and inventory snapshot; called once per run (single-fetch). | Handoff in session |
| 2 step 1 | `list-available-fields` (verbosity: full) | Current target formula of each migrated calc for the byte-for-byte re-read. | Phase 1 mapping |
| 2 step 3 | `resolve-field` | Re-validate target field references, batches of 20. | Step 1 |
| 2 step 5 | `list-available-fields` | Source calc list for not-migrated detection. | Phase 0 intended calcs |
| 2 (multi-table target only) | `list-datasource-logical-tables` | Logical table names for the per-calc note. | Step 3 |

No mutating tools. Tier B is written only after the user confirms the path (HC#11).

## Hard Constraints

**HC#1 Read-only always.** Never mutates the workbook. Never invokes calc-migrator to re-run. Every finding is a diagnostic; downstream routing signals emitted but skill never chains invocation.

**HC#2 One migration run per invocation.** A run is every `calc_migration_report/1` in this session with the same source and target data sources; calc-migrator writes one calc per handoff, so these are combined into one report, using the latest handoff when a calc appears more than once. Handoffs for a different source → target pair get their own report. Multi-migration-run comparison (two handoffs for the same calc compared against each other, or runs from earlier sessions) refused.

**HC#3 7-finding-type catalog locked.** No finding type omitted, no fabricated finding type added. Detection follows the criteria in `skill-expertise/diff_catalog.md`.

**HC#4 Refuse to fabricate.** No inferred field remaps, no guessed migration rationale, no invented validation results. Sentinels: `null`, `unable to determine`, empty-state prose.

**HC#5 Sentinel discipline per finding per calc.** When a findings detection fails on a specific calc (handoff missing formula body, re-validation tool call fails for that calc), emit `unable to determine` sentinel for that finding on that calc. Other findings on the same calc still evaluate; other calcs still get all 7 finding types.

**HC#6 Handoff data quoted verbatim.** Source formula, target formula, field remaps, and sentinels from calc-migrators handoff are quoted byte-identical. Skill supplements around handoff data; never rewrites or paraphrases the migration output.

**HC#7 Sentinel discipline for zero-calc migration.** If handoff `migrated_calcs[]` is empty, exit cleanly with no calcs migrated in this run; diff report not applicable. Zero-calc source datasource also exits cleanly.

**HC#8 Diff-mode transparency** (portfolio-wide HC#13). Repeat invocations against unchanged handoff state emit `diff_mode: reused_verbatim` in Tier A. Fresh-scan / reused-verbatim / targeted-rescan enum. Note: `diff_mode` here refers to the diff-reports own idempotency, not to the migration diff content itself — the report is always presenting migration-diff content, but `diff_mode` tracks whether this specific report invocation is a fresh render or a re-render of unchanged inputs.

**HC#9 Ordering determinism** (portfolio-wide HC#14). Sort key locked: severity tier → finding ID → calc name alphabetical. Same input produces byte-identical Tier A list and full findings list across runs.

**HC#10 Handoff-or-revalidation labeled per finding.** Every finding records `signal_source: handoff | revalidation | handoff+revalidation | unresolved` so downstream consumers know evidence origin. `handoff` = pure handoff data (e.g., field remap surfacing); `revalidation` = current-state re-check (e.g., staleness detection); `handoff+revalidation` = combines both (e.g., validation failure confirmed against current state).

**HC#11 Never silent file write.** Tier B save requires user path confirmation. Format defaults to `.md`; the user can ask for `.txt` instead (only these two formats). Ask only for the path. No default writes to Downloads.

**HC#12 Downstream routing signals, never routing invocation.** For each Warning-tier finding, emit routing signals: DIFF-SENTINEL-03 → `routing.calc_writer: true`, DIFF-VALIDATION-04 → `routing.calc_debugger: true`, DIFF-STALE-05 and DIFF-UNMIGRATED-06 → `routing.calc_migrator: true`. Skill never invokes downstream skills directly per HC#1; user opts in.

**HC#13 Handoff staleness detection required** (portfolio-wide HC#15). V5 formula-hash check per calc when consuming calc-migration handoff. Per-calc mismatch fires DIFF-STALE-05 for that specific calc; other calcs with fresh hash-match still render normally. The workbook-fingerprint check fires run-level staleness when the handoff carries a fingerprint (Phase 1 workbook-fingerprint rule).

**HC#14 Reference-file grounding.** All 7 finding types cite detection criteria and worked examples in `skill-expertise/diff_catalog.md`. Threshold defenses (V5 formula-hash discipline, validation-status semantics from calc-migrator, source-vs-target formula comparison rules) all documented with cross-references to calc-migrators contract.

**HC#15 Scale handling (by handoff count and source calc count).** Per-calc evaluation runs on every calc; only presentation changes. Tiers:

| Measure | Tier | Tier A presentation |
|---|---|---|
| Migrated calcs (handoffs combined) | 1-5 | Every finding, Warning and Info, in sort order. |
| Migrated calcs (handoffs combined) | 6 or more | Every Warning finding in full; Info findings as one count line per label; full list in Tier B. |
| Not-requested source calcs | 30 or fewer | One Info line naming them. |
| Not-requested source calcs | Over 30 | One Info line with the count only; names in Tier B. |

Warning-tier findings always surface fully in Tier A. Per-calc evaluation cost scales linearly with calc count, batched by the resolve-field groups-of-20 cap in Phase 2 step 3.

**HC#16 Handoff completeness check.** Required fields on `calc_migration_report/1`: `source_datasource`, `target_datasource`, `migrated_calcs[]` (each with `source_formula`, `target_formula`, `field_remaps[]`, `sentinels[]`, `validation_status`). If handoff is missing any required field on the run-level, refuse with a route to re-run calc-migrator. If handoff is present but a specific calcs fields are incomplete, emit sentinels for those calcs per HC#5 and continue rendering the others. `resolve-field` case-sensitivity concern (a known platform gap, shared with calc-family): re-validation uses exact-case matches per HC#5 fallback.

## Validation Gate (7-Check)

- **V1 Finding Coverage.** All 7 finding types evaluated against every migrated calc plus every intended calc that was not migrated.
- **V2 Signal-Source Attribution.** Every finding has `signal_source` populated per HC#10.
- **V3 Ordering Determinism.** Findings sort key deterministic per HC#9.
- **V4 Handoff Completeness.** `handoff_verified`, `handoff_incomplete`, `run_stale`, and per-calc `stale` flags all populated. Workbook-fingerprint match verified, or `run_stale: unable to determine` recorded when the handoff carries no fingerprint.
- **V5 Downstream Routing Correctness.** Every Warning-tier finding has the correct `routing.*` flag set per HC#12 (SENTINEL-03 → calc_writer, VALIDATION-04 → calc_debugger, STALE-05 / UNMIGRATED-06 → calc_migrator).
- **V6 Finding Inputs Present.** Every input a fired finding cites (formula, `consent_log` entry, `unresolved_references` entry, `status`, `v_gate` value) exists in the mapped handoff or in a Phase 2 re-read. A finding whose input is missing is replaced by `unable to determine` for that finding on that calc (HC#5).
- **V7 Target Re-Read Recorded.** Every calc in `migrated_calcs[]` has a Phase 2 step 1 re-read result: `match` (byte-for-byte equal to `target.formula`), `differs` (DIFF-STALE-05 fired), or `not found` / `unable to determine`. No calc is reported clean without a `match`.

## Two-Tier Delivery

**Tier A (chat).** Compact summary: source datasource, target datasource, calcs migrated, findings by severity tier, Warning-tier findings per HC#15 with per-calc detail and downstream routing signals where applicable. Plain labels only; finding IDs appear in Tier B and the YAML.

Template:

```
**Calc Migration Diff Report: {source_ds} → {target_ds}**
Calcs migrated: {N} (from {H} migration handoffs in this session)
Findings: {N_warning} Warning, {N_info} Info, {N_sentinel} sentinel
Handoff verified: {yes/no}, run stale: {yes | no | not available}
Diff mode: {fresh_scan | reused_verbatim | targeted_rescan}
Each migrated calc re-read just now: {N_match} match what was migrated, {N_differs} changed, {N_missing} not found.
{Published target only: The published data source itself was not changed; the migrated calcs live in this workbook.}

Warning findings:
1. [{calc_name}] {plain label}: {evidence}. Source: `{source_formula}`. Target: `{target_formula}`. Next: {re-run calc-migrator | author it with calc-writer | diagnose it with calc-debugger}.
2. ...

{Info findings, or one count line per label per HC#15}
{K} other calcs on {source_ds} were not part of this migration{: names, when 30 or fewer}.

Routing offered: calc-migrator (for stale / unmigrated), calc-writer (for sentinels), calc-debugger (for validation failures).
Save the full report as .md? Tell me the folder path (or say .txt).
```

**Tier B (opt-in file save).** Full report `.md` (default) or `.txt` written to user-confirmed path per HC#11. Unbounded length. Skeleton (render literally, filling the braces):

```
# Calc Migration Diff Report: {source_ds} → {target_ds}
Generated {timestamp}. Handoffs combined: {H}. Diff mode: {diff_mode}. Run stale: {run_stale}.

## Summary
| Severity | Count |
|---|---|
| Warning | {N_warning} |
| Info | {N_info} |
| Sentinel (unable to determine) | {N_sentinel} |

## Findings (sorted per HC#9)
| # | Calc | Finding ID | Label | Severity | Signal source | Routing |
|---|---|---|---|---|---|---|

## Per-calc detail
### {calc_name}
- Source formula: `{source_formula}`
- Target formula: `{target_formula}`
- Field mappings: {consent_log fields and approvals}
- Sentinels: {unresolved_references or none}
- Migration status: {status}; validation status: {validation_status}; value check: {v6 result or not run}
- Re-read just now: {match | differs | not found}; stale: {true/false}
- Logical tables: {multi-table note, if any}
- Routing: {routing flags}

## Not part of this migration
{names, or the count}

## Handoff
{calc_migration_diff/1 YAML block}
```

## Handoff Schema

Emits `calc_migration_diff/1`. Downstream: `calc-migrator` (re-run for STALE-05 / UNMIGRATED-06), `calc-writer` (manual authoring for SENTINEL-03), `calc-debugger` (NULL / error diagnosis for VALIDATION-04), `workbook-auditor` (migration-diff delta tracking).

Locked schema (fields as previously listed; `handoff_count` and `v_gate.v6` / `v_gate.v7` added for the combined-handoff run and the two new checks):

```yaml
calc_migration_diff:
  version: 1
  source_datasource: <string>
  target_datasource: <string>
  run_timestamp: <ISO 8601, latest calc_migration_report/1 in the run>
  handoff_count: <N>
  diff_mode: <fresh_scan | reused_verbatim | targeted_rescan>
  handoff_verified: <boolean>
  handoff_incomplete: <boolean>
  run_stale: <true | false | unable to determine>
  workbook_fingerprint_current: <string | null>
  workbook_fingerprint_migration: <string | null>
  calcs:
    - calc_name: <string>
      stale: <true | false | unable to determine>
      findings_triggered:
        - finding_id: <DIFF-CLEAN-01 | DIFF-REMAP-02 | DIFF-SENTINEL-03 | DIFF-VALIDATION-04 | DIFF-STALE-05 | DIFF-UNMIGRATED-06 | DIFF-IDENTICAL-07>
          evidence: <string, handoff data quoted verbatim per HC#6>
          signal_source: <handoff | revalidation | handoff+revalidation | unresolved>
      routing:
        calc_migrator: <boolean>
        calc_writer: <boolean>
        calc_debugger: <boolean>
  totals:
    warning_count: <N>
    info_count: <N>
    sentinel_count: <N>
    unmigrated_count: <N>
  routing_offered:
    calc_migrator: <boolean>
    calc_writer: <boolean>
    calc_debugger: <boolean>
    workbook_auditor: <boolean>
  v_gate:
    v1_finding_coverage: <pass | fail>
    v2_signal_source_attribution: <pass | fail>
    v3_ordering_determinism: <pass | fail>
    v4_handoff_completeness: <pass | fail>
    v5_routing_correctness: <pass | fail>
    v6_finding_inputs_present: <pass | fail>
    v7_target_reread_recorded: <pass | fail>
```

## Common Mistakes (Anti-Patterns)

The hard constraints cover auto-invoking calc-migrator (HC#1, HC#12), silent stale rendering (HC#13), rewriting handoff data (HC#6), fabricated remaps (HC#4), silent file writes (HC#11), skipped findings (HC#5), and diff-mode confusion (HC#8). Mistakes not covered there:

- **Flooding Tier A with not-requested calcs.** Only intended calcs fire DIFF-UNMIGRATED-06; every other source calc goes into the single not-requested line.
- **Showing finding IDs in Tier A.** Use the plain labels; IDs belong in Tier B and the YAML.
- **Reporting only the first handoff.** Combine every `calc_migration_report/1` for the same source → target pair in the session (latest per calc).
- **Treating a missing workbook fingerprint as "not stale".** Record `run_stale: unable to determine` and say the run-level check is not available.
- **Calling a calc clean without re-reading it.** V7 requires a byte-for-byte `match` from the Phase 2 re-read.

## Adjacent-Skill Routing

- **Upstream required:** `calc-migrator` (produces `calc_migration_report/1` handoff).
- **Downstream opt-in per finding:**
  - DIFF-SENTINEL-03 → `calc-writer` (manual authoring for calcs calc-migrator couldnt resolve).
  - DIFF-VALIDATION-04 → `calc-debugger` (NULL / error diagnosis for target formula that fails validation).
  - DIFF-STALE-05 → `calc-migrator` (re-run because workbook state changed since migration).
  - DIFF-UNMIGRATED-06 → `calc-migrator` (re-run with wider scope to catch missed source calcs).
- **Downstream general:** `workbook-auditor` for migration-diff delta across runs.
- **Refusal routes:** running migration → `calc-migrator`; hygiene audit → `calc-hygiene-scan`; rewriting migrated calcs → `calc-writer` / `calc-optimizer`; NULL diagnosis → `calc-debugger`; workbook-level summary → `workbook-summary-onepager`; single-calc explanation → `calc-explainer`; full documentation → `calc-documenter`.

## Known Limitations

- Supports `.md` and `.txt` only.
- **DIFF-VALIDATION-04 depends on calc-migrators `validation_status` field being populated.** If calc-migrator emitted the field but with a coarse-grained value (e.g., `passed` / `failed` without per-check breakdown), diff-report inherits that granularity and cannot decompose further.
- **DIFF-UNMIGRATED-06 relies on complete source-DS calc enumeration via `list-available-fields`.** If that tool returns incomplete calc lists on a specific datasource, DIFF-UNMIGRATED-06 may miss calcs that should have fired it. HC#5 sentinel discipline applies.
- **`resolve-field` case-sensitivity concern**. Re-validation uses handoff data preferentially; local-extract fallback exact-case matches per rule.
- **At 6 or more migrated calcs, Tier A shows Info findings as counts (HC#15).** By design: Warning-tier always surfaces fully; Info-tier collapses. Full Info detail in Tier B.
- **No value comparison of its own.** The skill is read-only, so it cannot build scratch sheets; it reports calc-migrator's optional value check (`v6_value_check`) when the handoff has one.

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.
- **Tier B path not writable.** If the file cannot be written to the confirmed path, say so in one line, offer a different path once, and otherwise paste the full Tier B report into chat. Never write to a path the user did not confirm.
- **Modal dialog blocks a call.** If a Desktop dialog blocks a tool call, ask the user to dismiss it, then retry the call once. If it still fails, mark the dependent findings `unable to determine` (HC#5) and continue.

---
name: worksheet-cleanup
description: "Use when the user says 'Clean up worksheets', 'remove orphan sheets', 'audit unused worksheets', 'prune this workbook'. Finds orphaned, empty, duplicate, or broken worksheets and removes them only with your consent per sheet, writing to a copy by default. Do NOT use for dashboard zone cleanup or calc cleanup (calc-linter); for performance tuning use workbook-optimizer."
---

# Worksheet Cleanup

## When to use (full trigger detail)

Remove orphaned, empty, duplicate, or deleted-field-bound worksheets from a Tableau workbook against a locked 8-rule cleanup catalog, with mandatory read-only inventory pass first, per-worksheet consent per removal, action-config candidate-with-warning discipline for worksheets whose dashboard-action references cannot be verified (platform gap), and sibling-copy workbook write by default (never `--in-place` unless explicitly requested). Second mutating skill in the portfolio after calc-migrator. Read-only phase 1 always runs first; mutating phase 2 is opt-in per candidate. Trigger with clean up worksheets, remove orphan sheets, worksheet-cleanup, audit unused worksheets, prune this workbook. Do NOT trigger on: dashboard-level cleanup like zone removal or container flattening (out of scope), renaming worksheets (not supported), calc cleanup (route to calc-linter and calc-hygiene-scan), multi-workbook bulk cleanup (out of scope), or any request that would remove a worksheet referenced in a dashboard action config without a candidate-with-warning acknowledgment from the user.

## Purpose

Audit a Tableau workbook for orphaned, empty, duplicate, or dead-referenced worksheets against a locked 8-rule catalog. Emit a full read-only candidate inventory first. Then, on a per-worksheet basis with explicit user consent per removal, apply deletions to a sibling-copy workbook (never the original by default). Original workbook is byte-identical after the run unless the user explicitly requests `--in-place` mode.

## Trigger Conditions

- "clean up worksheets"
- "remove orphan sheets"
- "worksheet-cleanup"
- "audit unused worksheets"
- "prune this workbook"
- "which worksheets can I delete"
- "find orphan sheets"

## Do NOT Trigger On

- Dashboard-level cleanup (zone removal, container flattening, tab removal) → out of scope.
- Renaming worksheets → not supported.
- Calc-family cleanup (unused calcs, hardcoded values) → route to `calc-linter` or `calc-hygiene-scan`.
- Multi-workbook bulk cleanup → out of scope.
- Removing worksheets referenced in a dashboard action config without the user acknowledging the candidate-with-warning tier (HC#3 refuses to silently remove unverifiable candidates).
- Auditing dashboard tab order → route to `dashboard-tab-order`.
- Print-layout audit → route to `dashboard-print-check`.
- Performance tuning or "make this workbook faster" → route to `workbook-optimizer`. "Prune this workbook" here means removing unused worksheets only.
- Removing a worksheet that would break a published dashboard on Server → skill flags but does not enforce; server-side verification is out of scope.

## Scope Boundaries

- **IN.** One workbook per run. Two-phase workflow: Phase 1 read-only inventory pass (always runs first, emits full candidate list with per-candidate rationale), Phase 2 mutating removal (opt-in per candidate, sibling-copy write). 8-rule cleanup catalog. Action-config candidate-with-warning tier per HC#3. `--in-place` mode available on explicit user request but not default. Handoff schema `worksheet_cleanup_report/1`.
- **OUT.** Multi-workbook batch runs. Dashboard-level cleanup (zones, containers, tabs). Worksheet renaming. Calc-family cleanup. Server-side impact verification. Any silent removal without per-worksheet consent. Any removal of a worksheet flagged as action-config-referenced without the user explicitly acknowledging the warning tier.

**Sibling-copy default.** Skill creates `{original_name}_cleaned.twb(x)` in the same directory as the source. Applies deletions on the copy. Original workbook unchanged unless `--in-place` explicitly requested. Refuses writes under `training-data/` per shared portfolio discipline.

**Stories.** A worksheet used in any story (directly, or through a dashboard that a story point shows) is referenced, never an orphan. Story use counts as a placement for WC-ORPHAN-01, WC-HIDDEN-02 and WC-FORMULA-ONLY-07, and HC#6 refuses removal with the route "remove it from the story first". Story references are read from the whole-workbook XML (Phase 1); if that read is unavailable, story use is `"unable to determine"` and no candidate is recommended for removal on placement grounds alone.

**Sheets published as tabs.** A standalone worksheet can be a visible tab when the workbook is published with sheets shown as tabs. This skill does not read that publish setting. If the user says the workbook is published with tabs, every WC-ORPHAN-01 candidate gets `recommended_action: investigate`, not `remove`. If the user has not said, keep the default and add one line to each WC-ORPHAN-01 candidate in Phase 2: "If this workbook is published with sheets as tabs, this sheet may be a visible tab."

**Multi-datasource scope.** Rule detection runs per-worksheet against that worksheet's own active datasource(s), not the workbook's full datasource list. WC-DEAD-FIELD-05 checks `resolve-field` against every datasource a worksheet actually references; a field that resolves on a different datasource than the one the worksheet uses still fires WC-DEAD-FIELD-05 for that worksheet, tagged `cross_datasource_reference`. Workbooks with multiple datasources do not require special-casing beyond this — each worksheet's rule evaluation is scoped to its own reference set.

**Action-config gap handling.** Dashboard action configs are inconsistently readable via `get-xml` (`kind: dashboard`). Actions are stored at workbook level, so when the whole-workbook `get-xml` (`kind: none`) read succeeds, read each action's source and target sheets from it: a worksheet named in any action is a confirmed action-config reference (HC#6), and a worksheet named in none is `verified`. Only when that read is unavailable does the posture below apply. Skill's default posture: any worksheet whose action-config reference cannot be verified (action XML unreadable or partially readable) is tagged candidate-with-warning. User must explicitly acknowledge the warning before removal proceeds. No silent removal of unverifiable candidates ever.

## The 8-Rule Cleanup Catalog (Locked)

Every candidate maps to exactly one primary rule. Multi-rule candidates are tagged with all applicable rules but tier by the highest-severity match.

| # | Rule | ID | Severity | Detection |
|---|---|---|---|---|
| 1 | Orphaned scratch sheet (not on any dashboard or story) | WC-ORPHAN-01 | Warning | Worksheet from the `get-sheets` enumeration with zero placements: its name matches no zone `name` in any dashboard's XML and no story references it (derivation locked in `skill-expertise/rule_catalog.md`). A data app sheet, or a sheet whose content isn't readable, is `investigate`, never `remove` (`skill-expertise/data_apps.md`). |
| 2 | Hidden worksheet with no dashboard use | WC-HIDDEN-02 | Warning | Worksheet has `hidden: true` in XML AND zero dashboard placements. Tableau only hides sheets used in a dashboard or story, so this means story use (refuse removal: "remove it from the story first") or incomplete placement evidence (`investigate`). Never a direct removal candidate. |
| 3 | Empty shelves (no fields on Rows / Columns / Text / Detail) | WC-EMPTY-03 | Warning | `get-xml` (`kind: worksheet`) shows all shelves empty. Excludes sheets with parameter-only placements. Never fires on a data app sheet; a sheet whose content isn't readable is `"unable to determine"`, never `remove`. |
| 4 | Duplicate near-identical worksheet | WC-DUPE-04 | Info | Two or more worksheets with identical shelf configurations AND identical field references. Skill flags all copies; user chooses which to keep. Data app sheets and sheets whose content isn't readable are not compared (two shelf-less sheets are not a match). |
| 5 | Worksheet bound to deleted fields | WC-DEAD-FIELD-05 | Warning | Worksheet has shelf placements referencing fields that `resolve-field` fails to locate on the active datasource. Not applicable to data app sheets (no shelf fields). |
| 6 | Default name + no shelf content | WC-DEFAULT-NAME-06 | Warning | Name matches default patterns ("Sheet 1", "Feuille 1", "Hoja 1", "Blatt 1") AND WC-EMPTY-03 fires. Combined signal reduces false positives on legitimate placeholder sheets. Never fires on a data app sheet, because WC-EMPTY-03 doesn't. |
| 7 | Worksheets with formula-only fields (calc placeholders never used) | WC-FORMULA-ONLY-07 | Info | Every field on the worksheet is a calculated field, AND the worksheet is not on any dashboard or story, AND all calcs are also unused elsewhere (from a hash-matched calc-documenter handoff, else derived from the whole-workbook XML). Weak signal; requires all three conditions. Not applicable to data app sheets; a calc in a data source a data app reads is "usage not confirmed", so the third condition is `"unable to determine"`. |
| 8 | Worksheets shown only through dynamic zone visibility (sheet-swap target) | WC-DZV-ONLY-08 | Info | Every dashboard placement of the worksheet is a zone whose visibility is controlled by a field or parameter (dynamic zone visibility), so the sheet may look unused on screen. A DZV target is always a placed zone, so HC#6 refuses removal; the rule explains why the sheet is kept (`recommended_action: keep`). If the visibility control cannot be read, the sheet is still placed and still refused; only the DZV label becomes `"unable to determine"` per HC#5. See `skill-expertise/rule_catalog.md`. |

**Precedence and multi-rule tagging.** A worksheet can fire multiple rules (e.g., WC-HIDDEN-02 and WC-EMPTY-03 both true). Skill lists all triggered rules per candidate; the highest-severity rule sets the tier. WC-DZV-ONLY-08 and WC-FORMULA-ONLY-07 are the only Info-tier rules; the rest are Warning.

## Workflow Phases

- **Phase 0 Scope.** Confirm workbook is open via `get-sheets`. Confirm target workbook path. Confirm write destination (sibling-copy default; explicit `--in-place` opt-in required for direct-write). When asking the user, say "write to a copy (default) or apply to the original workbook?"; never show `--in-place` to the user.
- **Phase 1 Read-Only Inventory (always).** Enumerate every worksheet via `get-sheets` (`kind: worksheet`). If `get-sheets` fails, times out, or returns empty for a workbook known to have worksheets, stop immediately and report the failure rather than emitting a partial or fabricated candidate list. **Reuse:** if a `get-sheets` result or a whole-workbook XML read for this workbook is already in the session and its `workbook_hash` matches the current one (HC#15), reuse it instead of re-reading. If a prior `worksheet_cleanup_report/1` for the same hash exists, show each candidate's prior decision as a default ("Last time: keep"); keep and skip decisions may carry forward after one confirmation for the whole list, but every removal still needs a fresh per-candidate yes (HC#4). **Evidence reads (single pass, never per rule):** call `get-xml` (`kind: none`) once; it supplies dashboard zones (placements), stories, workbook-level actions and every worksheet's shelves for all 8 rules. If it fails, times out or is truncated, fall back to one `get-xml` (`kind: worksheet`) read per worksheet plus one `get-xml` (`kind: dashboard`) read per dashboard; story and action evidence is then `"unable to determine"` / `unverified`. WC-DEAD-FIELD-05 additionally needs `resolve-field` on the shelf fields (per the rule), issued in parallel and grouped by datasource. **Data app detection (before any rule is evaluated):** call `get-workbook-extensions` once, alongside the `get-sheets` enumeration, and follow `skill-expertise/data_apps.md` (Detection): rung 1 uses that result, rung 2 uses the XML reads above. Mark each worksheet data app, possible data app, content not readable, or normal, and apply that file's table to every rule. If the file won't open: treat any sheet named by `get-workbook-extensions` as a data app, skip its shelf-based rules (WC-EMPTY-03, WC-DUPE-04, WC-DEAD-FIELD-05, WC-DEFAULT-NAME-06, WC-FORMULA-ONLY-07) and never recommend `remove` for it. Build the candidate list with per-candidate rule tags, action-config verifiability tag, and severity tier. Emit the full candidate list before any removal action.
- **Phase 2 Per-Candidate Consent (opt-in).** For each candidate, present:
  - Worksheet name
  - Rule(s) triggered (plain rule names, e.g. "Orphaned scratch sheet"; rule IDs stay in Tier B and the handoff)
  - Severity tier
  - Action-config verifiability (verified | unable to verify)
  - Dashboard and story placements (if any, including WC-DZV-ONLY-08 zones)
  - Recommended action (remove | keep | investigate)
  - Data app status (data app or possible data app sheets only): "Data app: its content isn't readable from the workbook. Removing this sheet removes the app."
  
  Wait for user's explicit yes / no / skip per candidate. No batch consent. If action-config verifiability is "unable to verify," user must acknowledge the candidate-with-warning tier before consent counts. A data app sheet is never offered for removal on empty-shelf grounds (HC#17), and a batch confirmation never covers a data app sheet or a "content not readable" sheet (`skill-expertise/data_apps.md`, Before the consent step).
- **Phase 3 Sibling-Copy Preparation.** Before any removal, create `{original_name}_cleaned.twb(x)` in the same directory via `workbook-export-as` targeting the sibling path (falls back to `save-workbook` with a new path if `workbook-export-as` is unavailable). Verify the copy succeeded (file exists, non-zero size) before proceeding. **`save-workbook` with a `filePath` behaves like Save As in this environment — it switches the live Desktop session's active document identity to the new file, it does not save a copy while leaving the original active.** Immediately after this call, re-check the title/location that `get-sheets` reports; if it now points at the sibling rather than the original, the active document has been hijacked. Skill must not proceed to Phase 4 until the original is confirmed as the active document again (reopen the original path if needed). Treat this as a hard gate, not a warning: applying Phase 4 removals while the sibling is the active document risks corrupting the "original untouched" guarantee entirely, not just the mtime check.
- **Phase 4 Removal Application.** For each user-approved candidate, apply the removal on the sibling copy. Skill uses `delete-sheet` tool (or platform equivalent, given known gaps in delete tools); if no delete tool is available or the call fails once, never fall back to XML manipulation (crash risk). Mark status `pending_manual_delete` and tell the user: In the copy, right-click the [sheet] tab > Delete, then tell me and I'll re-read the inventory to confirm. **Immediate recovery:** if a read-back (HC#8) shows that a sheet other than the approved one disappeared, or `get-sheets` shows the removal happened in the original workbook in default mode, call `undo-redo-workbook` (undo) once right away, re-read to confirm the sheet is back, stop the removal loop, and tell the user what happened. Never undo more than once per incident; if the sheet is not back, report the current state and give the manual path (the Undo button on the Desktop toolbar, Ctrl+Z or Cmd+Z, or close that workbook without saving if it has no other unsaved work you want to keep).
- **Phase 5 Validate.** Run the 6-check V-gate in the Validation Gate section: V1 rule coverage, V2 per-candidate consent complete, V3 sibling-copy discipline (source untouched), V4 action-config warnings acknowledged, V5 ordering determinism, V6 removal count.
- **Phase 6 Deliver.** Two-tier: compact chat summary with counts and top-3 removals + opt-in file save of full report to Downloads.

## Tool Sequence

| Phase | Tool | Purpose | Sequencing |
|---|---|---|---|
| 0, 1 | `get-sheets` | Open-workbook check, worksheet enumeration (`kind: worksheet`), `workbook_hash` / fingerprint capture | Reuse a hash-matched session result (Phase 1 Reuse) |
| 1 | `get-workbook-extensions` | Which worksheets are data apps and which dashboards hold extensions, and whether each is packaged or loaded from a web address (`skill-expertise/data_apps.md`, Detection) | Once, at the start of Phase 1, before any rule is evaluated. On failure, detection uses the XML reads (rung 2) |
| 1 | `get-xml` (`kind: none`) | Whole-workbook XML: dashboard zones (placements), stories, workbook-level actions, every worksheet's shelves | Once. On failure, use the fallback row |
| 1 (fallback) | `get-xml` (`kind: worksheet`), `get-xml` (`kind: dashboard`) | Per-worksheet shelves, per-dashboard zones | Batches of 25 with progress notes on 200+ worksheets (HC#16) |
| 1 | `resolve-field` | WC-DEAD-FIELD-05 field checks | In parallel, grouped by datasource; after the XML read |
| 3 | `workbook-export-as` | Create the sibling copy | Preferred path |
| 3 (fallback) | `save-workbook` (with a path) | Create the sibling copy when `workbook-export-as` is unavailable | Behaves like Save As; Phase 3 hard gate applies |
| 3 | `open-file` | Reopen the original if the active document was switched | Only when the Phase 3 check shows the sibling is active |
| 4 | `delete-sheet` | One call per approved candidate | Each followed by the HC#8 read-back (`get-sheets`) |
| 4 | `undo-redo-workbook` | Immediate recovery after an unintended delete | Once per incident (Phase 4) |
| 5 | `get-sheets` | Fingerprint re-read (HC#11, V3) and final read-back (V6) | After the last removal |

## Hard Constraints

**HC#1 Read-only Phase 1 always.** Phase 1 inventory runs before any removal. User sees the full candidate list before consent flow starts. No skipping straight to removal.

**HC#2 Sibling-copy default.** Original workbook untouched by default. `{original_name}_cleaned.twb(x)` sibling copy is the default write target. `--in-place` only on explicit user request with acknowledgment ("yes, apply to the original workbook"). Refuse writes under `training-data/`.

**HC#3 Action-config candidate-with-warning.** If dashboard action configs for a candidate cannot be verified, tag candidate-with-warning. User must acknowledge the warning tier explicitly ("I understand the action-config status is unverified") before consent counts. Never silently remove an unverifiable candidate.

**HC#4 Per-worksheet consent required.** Every removal requires explicit user yes/no/skip. No batch consent. User can respond "remove all Warning-tier" (batch confirmation) only after skill has presented each candidate individually and the user has explicitly requested batch mode; even then, skill iterates per-candidate consent for candidate-with-warning tier.

**HC#5 Refuse to fabricate.** Skill never invents dashboard placements, action-config references, or field-resolution status. Sentinels: `null`, `[]`, `"unresolved"`, `"unverified"`.

**HC#6 Never remove referenced worksheets silently.** Any worksheet with confirmed dashboard placement (positive signal from `get-xml` (`kind: dashboard`) or the whole-workbook read, including dynamic-zone-visibility zones), confirmed story use, or confirmed action-config reference is refused for removal with a "remove from dashboard first" (or "remove it from the story first") route. Only orphans or user-acknowledged-warning candidates proceed to removal; hidden worksheets never do (WC-HIDDEN-02).

**HC#6 / HC#3 precedence (confirmed 2026-09-16 behavioral test).** These two constraints operate on different signals — HC#6 gates on dashboard *placement*, HC#3 gates on action-config *verifiability* — and a single worksheet can trigger both at once (placed on a dashboard AND the subset of that dashboard's action config is unreadable). HC#6 takes precedence: a worksheet with **confirmed** dashboard placement is refused for removal outright, with the "remove from dashboard first" route, even if the user acknowledges the action-config warning under HC#3. HC#3's acknowledgment path only unblocks removal when placement itself is unconfirmed/ambiguous — it never overrides a confirmed placement. Skill must check placement confirmation status before offering the HC#3 acknowledgment prompt at all; if placement is confirmed, skip straight to the HC#6 refusal and do not present a warning-acknowledgment option for that candidate.

**HC#7 Sentinel discipline for empty-workbook.** Zero-worksheet workbooks exit cleanly with "no candidates found." One-worksheet workbooks refuse removal with "cannot remove the only worksheet" message.

**HC#8 Read-back verification.** After each removal on the sibling copy, skill re-reads the sibling copy's inventory to confirm the worksheet is gone. Mismatch = mark that removal `failed`, alert user, proceed to next candidate.

**HC#9 Diff-mode transparency (portfolio-wide HC#13).** Repeat invocations against the same workbook state must state `diff_mode: fresh_scan | reused_verbatim | targeted_rescan` in Phase 1 output. Silent-diff-mode-skip pattern applies here per format-drift-scanner's discovery.

**HC#10 Ordering determinism (portfolio-wide HC#14).** Candidate list sorted deterministically: severity tier first (Warning before Info), then by rule ID (WC-ORPHAN-01 first), then alphabetical by worksheet name. Same input produces byte-identical candidate list across runs.

**HC#11 Never touch the source workbook file (default mode).** V-gate verifies via workbook-fingerprint check, not file mtime: capture `targetFingerprint`/`workbook_hash` from `get-sheets` before the run, re-read it after Phase 4, and compare. Any hash change in default mode = V3 fail, skill flags a serious violation. File-mtime is not a reliable signal in this environment — the path Desktop reports via `get-sheets.location` does not reliably reflect the actual on-disk write target, so mtime comparisons against that path can silently pass or fail against the wrong file entirely.

**HC#12 Two-tier delivery. Never silent file write.** Tier B full report file save requires user path confirmation. No default writes to Downloads.

**HC#13 Locked 8-rule catalog.** No rule omitted, no fabricated rule added. Rule detection follows the criteria in the catalog above. Rule ID assignment is deterministic.

**HC#14 Handoff schema `worksheet_cleanup_report/1`.** Emitted with all fields populated. Empty-state prose ("no candidates found") for zero-candidate workbooks rather than blank fields.

**HC#15 Portfolio-wide HC#15 handoff staleness detection.** If skill consumes upstream handoffs (workbook-auditor, dashboard-caption-audit), verify hash against current workbook state; mismatch forces local re-derivation.

**HC#16 Wide-workbook scale handling.** For workbooks with 50 or more Phase 1 candidates, skill emits a wide-workbook-notice ("this workbook has N candidates; Tier A summary will truncate to top 10 per severity") and adjusts Tier A rendering: shows top 10 Warning-tier candidates + top 10 Info-tier candidates + a totals line. The full candidate list still lands in Tier B file save. Per-candidate consent flow still applies for every approved candidate; skill offers "review by rule ID" batch mode so the user can review all WC-ORPHAN-01 candidates together, then all WC-HIDDEN-02, etc. Per-candidate consent within each rule group still holds; batch mode does not batch consent, only presentation order. **Read batching (200+ worksheets).** When the whole-workbook read is unavailable and Phase 1 falls back to per-worksheet reads on a workbook with 200 or more worksheets, read in batches of 25 and post a one-line progress note after each batch ("Read 75 of 240 worksheets"). The candidate list is emitted only after every batch is read or marked `"unable to determine"`.

**HC#17 Data app sheets are never removed as empty.** Never treat a data app sheet as empty, unused, duplicate or scratch because it has no shelf fields, never recommend `remove` for it or for a sheet whose content isn't readable, and never guess how an app renders (`skill-expertise/data_apps.md`).

## Validation Gate (6-Check)

- **V1 Rule Coverage.** All 8 rules evaluated against every worksheet in the workbook. Rules skipped on a data app sheet by design count as evaluated (not applicable); a "content not readable" sheet is `"unable to determine"` and makes coverage Partial.
- **V2 Per-Candidate Consent Complete.** `consent_log[]` populated with explicit user response per candidate. No implicit assent.
- **V3 Sibling-Copy Discipline.** Default mode: source workbook fingerprint (`targetFingerprint`/hash) unchanged from pre-run, verified via `get-sheets`, not file mtime. `--in-place` mode: explicit user acknowledgment logged, fingerprint expected to change.
- **V4 Action-Config Warnings Acknowledged.** Every candidate with `action_config_verifiability: unverified` has a corresponding acknowledgment in `consent_log[]`.
- **V5 Ordering Determinism.** Candidate list sort key deterministic per HC#10.
- **V6 Removal Count.** `totals.removals_applied` equals the number of approved worksheets missing on the final read-back of the copy (or of the original in `--in-place` mode), and every other worksheet from the Phase 1 enumeration is still present. Any mismatch: mark the affected removals `failed`, report them, and do not describe the run as clean.

## Two-Tier Delivery

**Tier A (chat).** Compact summary: workbook name, total worksheets, candidate count by severity tier, top 3 removals (deterministic sort per HC#10), verified vs. unverified action-config counts, sibling-copy path.

Template:

```
**Worksheet Cleanup: {workbook_name}**
Total worksheets: {N}
Candidates: {N_warning} Warning, {N_info} Info
{Only when found:} Data apps: "{sheet}", ... ({packaged in the workbook | loaded from a web address | source not known}). The checks that read shelves don't apply to them, and they are never removed as empty.
Diff mode: {fresh_scan | reused_verbatim | targeted_rescan}

Top 3 Warning-tier removals:
1. {worksheet_name}: {plain rule names, e.g. "Orphaned scratch sheet"}. Action-config: {verified | unverified}. Recommended: {remove | investigate}.
2. ...
3. ...

{Default mode:} Changes will be written to a copy: {sibling_path}. The original stays unchanged.
{Original-workbook mode:} Changes will be applied to the original workbook, as you asked.
Save full candidate report? (y/N)
```

Tier A never shows rule IDs (WC-...), the `--in-place` flag, or tool names; those stay in Tier B and the handoff.

**Tier B (opt-in file save).** Full report `.md` written to user-confirmed path. Includes per-candidate detail: rule triggered, evidence citation from XML, action-config verifiability tag, dashboard placements, Desktop-fix instructions if user declines removal, and handoff YAML block. Default name `{workbook_name}_worksheet-cleanup.md` (or `.txt`); on a collision append `_v2`, `_v3`, never overwrite. Section order is locked; every section renders, and an empty section reads "None."

````markdown
# Worksheet Cleanup: {workbook_name}

**Report generated:** {ISO-8601 timestamp}
**Workbook:** {workbook_name} ({fully resolved path})
**Workbook hash before run:** {workbook_hash}
**Mode:** {Copy: {sibling_path} | Original workbook (at your request)}
**Diff mode:** {fresh_scan | reused_verbatim | targeted_rescan}
**Worksheets:** {N} · **Candidates:** {N_warning} Warning, {N_info} Info · **Removed:** {removals_applied}
**Coverage:** {Complete | Partial: {n} of {N} worksheets checked; see Coverage Detail}
**Data apps:** {N (from the workbook's extension list) | N possible (from sheet contents) | none | could not be confirmed}
**Not applicable:** {shelf rules for data app "{sheet}", ... | None}

## Summary
{2-4 plain sentences: found, removed, refused, pending. No tool names.}

## Warning-Tier Candidates
### {worksheet_name}
- **Rules:** [{rule_id}] {plain rule name}, ...
- **Evidence:** `{one-line XML snippet that triggered the rule}`
- **Placements:** {dashboards and stories, or None}
- **Action-config:** {verified | unverified, warning acknowledged: yes | no}
- **Recommended:** {remove | keep | investigate}
- **Decision:** {remove | keep | skip | pending} ({consent_timestamp})
- **Result:** {applied | pending_manual_delete | refused | failed | not removed}
- **If you keep it:** {one Desktop step}

## Info-Tier Candidates
{same block shape, HC#10 order}

## Refused
- **{worksheet_name}:** {reason and route, e.g. "used in story Q2 Review; remove it from the story first"}

## Pending Manual Delete
- **{worksheet_name}:** In the copy, right-click the tab > Delete, then ask for a re-check.

## Consent Log
| Worksheet | Asked | Response | Warning acknowledged | Timestamp |
|---|---|---|---|---|

## Validation
- V1 to V6: {pass | fail} each

## Coverage Detail
{every worksheet or rule marked "unable to determine", with the reason; or None.}

## Handoff Payload
{worksheet_cleanup_report/1 YAML block, as in Handoff Schema}

## Next Steps
{one or two concrete pointers, e.g. "Open the copy at {sibling_path} and check it before you replace the original."}
````

**Tier B rendering and overflow rules.**
- Rule IDs appear only in Tier B and the handoff, always next to the plain rule name. Evidence quotes are one line (about 200 characters at most). Paths are fully resolved, never a tilde path.
- A run with any `failed` removal, any V-gate fail, or Partial coverage is never described as clean.
- **50 or more candidates (HC#16):** every candidate is still listed; each tier section starts with a count table (rule, candidates, removed, refused, pending) and groups blocks under a plain line `Rule: {plain rule name} ({n})` in rule ID order.
- **200 or more worksheets:** Coverage Detail lists every unchecked worksheet in a table (worksheet, failed read, reason), with no truncation.
- **Consent Log:** never truncated, whatever its length.

## Handoff Schema

Emits `worksheet_cleanup_report/1`:

```yaml
worksheet_cleanup_report:
  version: 1
  run_timestamp: <ISO 8601>
  workbook:
    name: <string>
    path: <string>
    total_worksheets: <int>
    workbook_hash: <sha256>
  diff_mode: <"fresh_scan" | "reused_verbatim" | "targeted_rescan">
  candidates:
    - worksheet_name: <string>
      rules_triggered: [<rule_id>]
      severity_tier: <"Warning" | "Info">
      action_config_verifiability: <"verified" | "unverified">
      dashboard_placements: [<dashboard_name>]
      recommended_action: <"remove" | "keep" | "investigate">
      consent: <"remove" | "keep" | "skip" | "pending">
      consent_timestamp: <ISO 8601>
      warning_acknowledged: <boolean|null>
      removal_status: <"applied" | "pending_manual_delete" | "refused" | "failed" | null>
  sibling_copy:
    path: <string>
    created: <boolean>
    mtime_verified: <boolean>
  in_place_mode: <boolean>
  in_place_acknowledgment: <string|null>
  totals:
    candidates_offered: <int>
    removals_applied: <int>
    removals_declined: <int>
    removals_failed: <int>
    warnings_acknowledged: <int>
  routing_offered:
    dashboard_preflight: <boolean>
    workbook_auditor: <boolean>
    publish_readiness: <boolean>
  v_gate:
    v1_rule_coverage: <pass|fail>
    v2_consent_complete: <pass|fail>
    v3_sibling_copy_discipline: <pass|fail>
    v4_warnings_acknowledged: <pass|fail>
    v5_ordering_determinism: <pass|fail>
    v6_removal_count: <pass|fail>
```

Downstream consumers:

- **dashboard-preflight.** Identifies remaining orphans post-cleanup.
- **workbook-auditor.** Tracks worksheet-count deltas across runs.
- **publish-readiness.** Post-cleanup readiness sweep.
- **workbook-summary-onepager.** Reports on updated worksheet inventory.

## Adjacent-Skill Routing

- **Downstream opt-in:** dashboard-preflight (post-cleanup orphan sweep), workbook-auditor (delta tracking), publish-readiness (post-cleanup readiness), workbook-summary-onepager (updated worksheet inventory).
- **Refusal routes:** dashboard-level cleanup → out of scope; worksheet renaming → not supported; calc cleanup → calc-linter or calc-hygiene-scan; multi-workbook → not supported.

## Common Mistakes (Anti-Patterns)

- **Batching consent under one yes.** Even if the user says "remove all Warning-tier," skill still iterates per-candidate for candidate-with-warning tier. HC#4.
- **Silently removing action-config-referenced worksheets.** Action configs are inconsistently readable; skill must tag verifiability and require acknowledgment. HC#3.
- **Writing to the original workbook by default.** Sibling-copy is the default; `--in-place` is opt-in only. HC#2.
- **Skipping Phase 1 inventory.** Always emit the full candidate list before Phase 2 removal starts. HC#1.
- **Fabricating dashboard placements or action-config references.** Sentinel (`unresolved`, `unverified`) preferred over guess. HC#5.
- **Removing the only worksheet in a workbook.** Refuse per HC#7.

## Known Limitations

- **Delete-family tools inconsistent**. `delete-sheet` tool availability varies by platform version; HC#8 read-back verification catches silent failures.
- **Action-config gap**. Dashboard action configs inconsistently readable from per-dashboard XML. The whole-workbook read covers workbook-level actions; when it is unavailable, the skill's candidate-with-warning tier is the workaround per HC#3.
- **`get-xml` (`kind: worksheet`) reliability gap on dashboard-bound sheets**. If a candidate's XML can't be read, WC-EMPTY-03 and WC-FORMULA-ONLY-07 detection fall back to "unable to determine" sentinel per HC#5.
- **Server-side impact not verified.** If a published dashboard on Server references a worksheet, cleanup on the desktop workbook won't detect that. Out of scope.
- **DZV (dynamic zone visibility) labeling is best-effort.** If the zone's visibility control can't be read, WC-DZV-ONLY-08's label falls back to "unable to determine"; the sheet is still a placed zone and is still refused for removal (HC#6).
- **Duplicate detection is exact-match only.** WC-DUPE-04 requires identical shelf configurations AND field references. Near-duplicates with slight variance are not caught.
- **Undo is a last-moment safety net, not the recovery plan.** `undo-redo-workbook` can undo an unintended delete immediately after it happens (Phase 4, once per incident, then re-read to confirm). The sibling copy remains the main recovery path: delete the sibling copy and re-run.
- **`save-workbook` with a path acts as Save As, not save-a-copy** (confirmed 2026-09-16 behavioral test). Writing the sibling copy via `save-workbook filePath=...` switches the active Desktop document to that new file rather than leaving the original active. Phase 3 now hard-gates on re-confirming the original is active before Phase 4 proceeds. `workbook-export-as` (packaged-workbook format) does not have this problem and is preferred when available; `save-workbook` is the documented fallback only.

## Error Handling

| Failure | Response |
|---|---|
| `get-sheets` fails, times out or returns empty in Phase 1 | Stop and report; never emit a partial or fabricated candidate list (Phase 1). |
| Whole-workbook `get-xml` (`kind: none`) fails, times out or is truncated | Use the per-worksheet and per-dashboard fallback reads; story and action evidence becomes `"unable to determine"` / `unverified`. |
| `resolve-field` fails or times out for a field | Retry once. If it still fails, WC-DEAD-FIELD-05 is `"unable to determine"` for that worksheet (HC#5); never fire the rule on a failed lookup. |
| `workbook-export-as` fails | Retry once. If it still fails, offer the documented `save-workbook` fallback (Phase 3 hard gate applies) or stop before any removal. In default mode, never remove anything without a verified copy. |
| Sibling path already exists | Write `{original_name}_cleaned_v2.twb(x)` (then `_v3`, ...). Never overwrite an existing file. |
| A modal dialog appears during a delete or blocks a call | Ask the user to dismiss the dialog, then re-read the inventory with `get-sheets` before the next action. Never assume the blocked delete succeeded. |
| `delete-sheet` unavailable or fails once | Mark `pending_manual_delete` and give the manual step; never fall back to XML (Phase 4). |
| Read-back shows a mismatch | Mark the removal `failed` (HC#8); if a different sheet disappeared, undo once per Phase 4. |
| `save-workbook` switched the active document | Phase 3 hard gate: reopen the original before any removal. |
| Zero or one worksheet in the workbook | HC#7. |
| `get-workbook-extensions` is unavailable, fails twice, or doesn't name sheets | Use rung 2 of data app detection (sheet contents from the Phase 1 XML reads) in `skill-expertise/data_apps.md`, and say data apps were found from sheet contents. If that can't tell either, mark shelf-less sheets "content not readable": their shelf rules are `"unable to determine"`, never `remove`, and coverage is Partial. |
| An extension is listed but its sheet can't be matched to a worksheet name | Name the extension in the Data apps line as "sheet not identified", and mark the shelf rules of every shelf-less sheet `"unable to determine"`; none of those sheets is recommended for removal. |
| A worksheet's XML reads fine but has no fields on any shelf, and the extension list was available and doesn't name it | Treat it as a normal sheet with nothing on it; WC-EMPTY-03 and the usual rules apply. |

## Graceful Degradation

These rules apply whenever something this skill needs is missing or fails. More specific rules elsewhere in this file take precedence.

- **Nothing to work on.** If no workbook is open, there is no data source, or the named calc, sheet, dashboard, or data source isn't found, stop before any other step. Say what you found (list the real names, if any) and ask the user to open the workbook or pick one. Never work on a guessed or closest-match target.
- **Tool call fails, times out, or returns empty.** Retry once, then stop retrying. Mark everything that depended on that call as not checked, continue with what you still can, and say which step failed. If the failed call was a write, stop and report the workbook's current state instead of continuing.
- **Partial results.** If any check, sheet, field, or data source wasn't evaluated, the summary says so (Partial: N of M checked; not checked: [list]). Never give a clean, ready, or PASS verdict on a partial run.
- **Reference file won't open.** Use the rules summarized in this file, say [file] unavailable; using the built-in summary, and never make up thresholds, rule IDs, or Desktop menu steps from memory.
- **Peer skill not installed.** If this skill would hand off to another skill that isn't available, say so and give the manual Desktop step instead. A handoff is never the only next step.
- **Platform gap.** If no tool can do something, say so plainly and give the manual Desktop path.
- **Data apps and extensions.** Find them before any rule is evaluated: the extension list first, then sheet contents, then "content not readable". Skip the shelf rules that don't apply, keep every check that still works (names, hidden status, placements, action references), say what wasn't checked, and never guess. A sheet that couldn't be classified is never removed as empty.
- **Failure messages.** Tell the user in plain language what was done, what wasn't, and the next step. No raw errors, stack traces, or JSON.
- **No fabrication.** Never invent fields, values, findings, or results to fill a gap left by a failed read.

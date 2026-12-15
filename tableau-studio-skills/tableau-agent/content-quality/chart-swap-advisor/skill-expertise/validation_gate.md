# Validation Gate (Read-Only, 4 Checks)

Every recommendation passes all 4 checks before delivery. Any failure blocks delivery per HC#8. Fail-open is NOT applied since the skill is read-only.

A data app sheet that stopped at SKILL.md Phase 0a has no recommendation, so the gate doesn't run on it and that is not a fail (`data_apps.md`).

## V1: Classification Confidence

**Check.** Every question-type classification carries a High / Medium / Low tag with the signals that support it.

**Required per classification.**

- `question_type` from the 9-type taxonomy (one of: Temporal, Categorical, Composition, Distribution, Correlation, Ranking, Geographic, Status/KPI, Sequential) OR `refused_no_match` with rationale.
- `confidence` (`High`, `Medium`, or `Low`).
- `supporting_signals` list (non-empty for High and Medium; may include a single weak-signal note for Low).
- `classification_notes` (required when confidence is Low; explains why the closest match is weak).

**Sentinel values acceptable.** `null` for `classification_notes` when confidence is High or Medium. `"unscanned"` for `confidence` when `get-xml` (`kind: worksheet`) fallback failed and mark type could not be inferred.

**Fail action.** Re-derive the classification from the taxonomy. If a second run still fails, refuse delivery per HC#8. Never leave the confidence blank.

## V2: Anti-Pattern Gate Completeness

**Check.** Every run evaluates the full anti-pattern catalog against the current chart.

**Verification steps.**

1. Every anti-pattern ID in `skill-expertise/anti_patterns.md` (AB-1 through AB-6, W-1 through W-7, I-1 through I-2) is evaluated. Skipped IDs are a V2 fail.
2. Auto-Block anti-patterns cannot be silently downgraded to Warning or Info. HC#11 enforcement is a V2 check.
3. Multiple matching anti-patterns all fire; the verdict is the highest severity.

**Fail action.** Identify the skipped or downgraded anti-pattern. Re-run the gate. If a second run still fails, refuse delivery per HC#8.

## V3: Handoff Completeness

**Check.** Every field in `chart_swap_recommendation/1` populated per `skill-expertise/handoff_schema.md`.

**Verification steps.**

1. Every required field present with a non-blank value or a sentinel (`null`, `[]`, `"unscanned"`).
2. `rebuild_handoff_payload` populated when verdict is Swap Recommended or Anti-Pattern Block; empty (`null`) when verdict is Keep.
3. `anti_patterns_matched` list is empty (`[]`) when no anti-pattern fires, never blank.

**Fail action.** Identify the missing field, populate with the correct value or sentinel, and re-run V3. If a second run still fails, refuse delivery per HC#8.

## V4: Evidence Check

**Check.** Every Auto-Block, Warning or Keep that rests on a count or scale cites the measured number from the SKILL.md Phase 1b `get-summary-data` read.

**Verification steps.**

1. AB-2 (pie with more than 5 slices): the rationale states the measured slice count (for example "8 slices").
2. W-1 Keep condition (more than 10x scale difference): the rationale states the measured scale ratio, or states that the units differ (no ratio needed).
3. More than 10,000 marks (Correlation): the rationale states the measured mark count.
4. If the number was not read (Phase 1b skipped, failed or empty), the entry is UNSCANNED: it neither fires nor clears, it is listed as not checked, and the run is reported as partial.
5. A truncated read counts as a lower bound; it may fire a rule (lower bound above the threshold) but never clears one.

**Fail action.** Remove any count- or scale-based entry with no measured number and mark it UNSCANNED. Re-run V4. Never fill the number from the XML or from memory.

## Gate Execution Order

1. V1 (classification confidence) first. Cheapest to run; catches most failures.
2. V2 (anti-pattern gate completeness) next. Validates the recommendation logic ran.
3. V4 (evidence check) next. Confirms every count- or scale-based verdict has a measured number before the handoff is assembled.
4. V3 (handoff completeness) last. Depends on V1, V2 and V4 passing to have complete data.

## What V-Gate Does NOT Check

Unlike calc-family's 8-check gate, this gate does NOT check:

- Whether the recommended chart type will render correctly in Desktop (runtime; `worksheet-builder` owns this).
- Whether the user will accept the recommendation (user-side decision).
- Whether the current chart's underlying data is correct (route to `data-quality-review`).
- Whether the recommended chart's calc dependencies exist (route to `calc-orchestrator`).
- Format-string drift on the current chart (route to `format-drift-scanner`).

## Refuse to Fabricate

If the V-gate cannot pass after one retry, refuse delivery and diagnose. Never fake a V-gate pass. Never invent a supporting signal to reach a Medium or High confidence tag.

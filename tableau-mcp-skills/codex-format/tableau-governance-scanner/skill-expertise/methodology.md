# Governance methodology

## Policy profiles

These defaults are starting points. Echo them and allow the user to override them.

| Rule | Light | Standard | Strict |
|---|---:|---:|---:|
| Modification-age candidate | 365 days | 180 days | 90 days |
| New-content grace period | 30 days | 14 days | 7 days |
| Owner concentration review | 60% | 50% | 30% |
| Sandbox workbook review | 250 | 150 | 100 |
| Workbook sheet-count candidate | 40 | 25 | 15 |

Modification age is not data freshness. A rule match says “review this content,” not “remove it.” Usage thresholds are intentionally absent because a meaningful threshold requires a documented time window and local expectations.

## Domains and classification

### 1. Modification age

Use a documented content modification timestamp. Exempt content within the grace period. Reduce priority for an explicitly identified archive, sandbox, training, or periodic-report context, but preserve the observation.

- beyond threshold: MEDIUM review candidate;
- beyond twice threshold plus documented recent windowed use: HIGH maintenance risk;
- do not escalate from cumulative usage alone.

### 2. Adoption

Prefer usage telemetry with an explicit window. Report metric name, start/end, timezone, and whether it counts views, sessions, users, or another event.

- zero events in a defined, representative window: MEDIUM review candidate;
- high reliance on content with another verified governance gap: HIGH;
- cumulative totals are observations only unless paired with a valid recent window.

### 3. Trust and lineage

- explicitly uncertified published data source required to be certified by the selected policy: LOW; otherwise an unscored observation;
- assess missing datasource descriptions only under metadata, avoiding a duplicate penalty in trust;
- explicit warning or deprecated status: MEDIUM;
- policy-required uncertified source with verified broad downstream lineage: HIGH only when the local breadth threshold is defined;
- active warning affecting verified relied-upon content: CRITICAL only with direct evidence.

Do not treat every uncertified source as a defect; many organizations certify only shared authoritative sources.

### 4. Naming

Run case-insensitive candidate patterns against returned display names:

| Rule ID | Candidate pattern | Default severity |
|---|---|---|
| `default-sheet` | `^Sheet\s*\d+$` | MEDIUM |
| `copy-prefix` | `^Copy\s+of\s+` | MEDIUM |
| `test-token` | `\btest\b` | HIGH |
| `default-workbook` | `^(New Workbook|Book\d+|Untitled)$` | MEDIUM |
| `collision-suffix` | `\(\d+\)\s*$` | MEDIUM |
| `temporary-token` | `\b(tmp|temp|draft)\b` | MEDIUM |
| `lifecycle-token` | `\b(delete|archive|old|deprecated)\b` | HIGH |

Reduce `test-token` or `temporary-token` to LOW in a clearly identified QA, testing, sandbox, or personal project. Treat lifecycle tokens as evidence to review intent, not permission to remove content. Do not flag “Dashboard 1” unless the user supplies a rule that does.

### 5. Structure and ownership

- content in a project explicitly named Default: MEDIUM organization candidate;
- sandbox count over the selected policy threshold: MEDIUM systemic candidate;
- owner share over threshold: MEDIUM continuity risk; over 60% may be HIGH;
- many projects relative to workbooks: unscored observation unless a local policy defines a ratio.

Never attach blame to an owner. State the portfolio concentration and continuity implication.

### 6. Performance-risk indicators

- sheet count above policy threshold: MEDIUM design-review candidate;
- large file size, live connections, or many sheets plus defined high recent use: HIGH investigation candidate;
- measured latency or failures may support stronger findings when the telemetry and window are explicit.

Do not call a workbook slow from its size, connection type, or sheet count alone.

### 7. Metadata completeness

- observed empty workbook or datasource description: LOW;
- observed empty tags: LOW only if a tagging policy is in scope;
- description/tag coverage below a user-defined target: MEDIUM systemic candidate; usage adoption belongs in adoption.

Absence of a property from the response is a coverage gap, not empty metadata.

## Context and compound findings

Use one-level escalation only when two independently evidenced domains combine into materially higher risk. Never escalate above HIGH from hygiene signals alone. Reserve CRITICAL for an evidenced active trust, availability, security, or decision risk requiring prompt attention.

Aggregate repetitive findings for presentation, but retain item-level evidence in JSON or the inventory. Aggregation must not change the normalized score.

## Scoring

Scoring is optional. Prefer counts and coverage when data is partial or policy maturity is low.

For each fully assessed content item, each applicable domain begins at 100 and takes the score associated with its most severe validated finding:

| Worst severity | Domain score |
|---|---:|
| none | 100 |
| LOW | 90 |
| MEDIUM | 75 |
| HIGH | 50 |
| CRITICAL | 0 |

An item's score is the mean of its applicable domain scores. The overall score is the mean of included, fully assessed item scores. Domain scores are means over included, fully assessed items for which that domain applies. This normalization prevents a larger inventory from receiving a lower score merely because it contains more items.

Exclude partial and failed items from scores and show them in coverage. Exclude systemic observations from the score unless they map to explicit assessed entities. Use `skill-expertise/score_governance.py` to calculate consistently.

Grade mapping: A+ 97–100, A 93–96.99, A- 90–92.99, B+ 87–89.99, B 83–86.99, B- 80–82.99, C+ 77–79.99, C 73–76.99, C- 70–72.99, D+ 67–69.99, D 63–66.99, D- 60–62.99, F below 60.

## Scoring preflight

The helper is an arithmetic validator, not an evidence verifier. Before setting an entity to `assessed`, reconcile every applicable domain with the checks actually performed and the returned evidence. Retain the property, value, observation time, content ID, and source for each finding. If any applicable domain lacks required evidence, mark the entity `partial` and exclude it from the composite; list the gap. A domain with no finding earns 100 only after its applicable checks were performed. Reject unsupported findings before invoking the helper. Numeric output never establishes complete coverage by itself.

## Deterministic rule contract

Select applicable domains and required rules BEFORE inspecting results; record them in the effective policy and each entity's assessment ledger. Lack of a tool/field never makes an otherwise selected rule inapplicable. It makes that check not assessed and the entity partial. Do not drop unavailable domains to raise scores.

- Age: calculate elapsed seconds / 86400 at the scan's fixed UTC observation time; match strictly greater than the policy threshold, not greater-or-equal. Grace applies while age since documented creation is strictly below the grace threshold. If creation time is unavailable, report age as an observation until grace eligibility is resolved. Invalid, timezone-free, or future dates are not assessed; never clamp them to zero.
- Naming: apply the published patterns with case-insensitive Unicode matching to trimmed display names. Preserve the original name in evidence. Python-style word boundaries treat underscores as word characters; do not silently replace underscores. Match scope: default-sheet on views, default-workbook on workbooks, other patterns on workbooks/views/published datasources. Explicit user naming rules override defaults and must be recorded. A known legitimate business title (e.g. "Clinical Test Results") is an explained exception, not proof of a HIGH governance defect.
- Context: use explicit project purpose or user context, not a project-name substring alone. QA/test/personal context reduces test/temporary naming candidates to LOW. Explicit archive/training/periodic context reduces modification-age priority one level (HIGH to MEDIUM, MEDIUM to LOW); retain the evidence and reason. Overrides never erase coverage gaps.
- Ownership: count unique in-scope workbooks and published datasources once each, excluding views to avoid parent-child duplication. Compute each owner's share over all those entities, disclose missing-owner count, and do not score concentration if owner coverage is incomplete. Match strictly greater than policy percentage; HIGH only above max(policy percentage, 60%). Portfolio concentration is systemic and unscored by default.
- Sandbox: count unique workbooks only in explicitly identified sandbox projects; match strictly greater than policy limit. Keep systemic, unscored, with the exact denominator.
- Performance: sheet-count rule requires a documented full sheet count; a count of published views is not interchangeable. Strictly greater than threshold is MEDIUM. File size requires a user-supplied byte threshold; connection type alone is an observation.
- Missing description: a returned empty or whitespace-only string is LOW; null counts as empty only if the response schema defines it that way. Missing tags require an explicit tagging policy. An absent property stays unknown.
- Undefined terms: "representative window", "high reliance", "broad downstream", "large file", latency/failure targets and security impact require explicit local definitions, units, denominators and evidence. If unavailable, retain an observation and skip escalation; do not invent a threshold or silently call the check passed.
- Compound risk: retain component rule IDs, values and the explicit interaction rationale. Adjust one designated primary finding by at most one level, capped at HIGH for hygiene; do not create additional scored findings for the same condition. CRITICAL requires direct active-impact evidence and an explicit reason, never a count of naming issues.

Stable non-naming rule IDs: modification-age, zero-window-use, reliance-gap, certification-required, active-warning, certification-lineage, warning-impact, default-project, sandbox-size, owner-concentration, sheet-count, performance-proxy, measured-performance, missing-description, missing-tags. When a local rule replaces a rule's semantics, record a policy/version change.

## Score interpretation

The score is a hygiene index, not a security/compliance certification, measured performance result, or deletion recommendation. A type with more children can dominate an inventory average: by default score workbooks and published datasources; include projects/views only on explicit policy selection. Keep other records and findings visible but excluded with reasons. Report per-type counts and scores for mixed portfolios and compare like cohorts.

Use exact arithmetic through aggregation; round displayed scores to two decimals, ties to even, then assign every displayed grade from that same rounded score. An empty scan or no eligible entities returns null score and null grade, never 100. Partial and intentionally excluded entities remain in coverage with reasons. Domain averages use only entities eligible for the composite; separately shown partial-domain observations are not composite scores.

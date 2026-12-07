# Reporting and baseline contract — schema 2

## Compact report

Lead with scope, fixed observation timestamp, effective policy and visibility. Put partial-coverage warnings before any score. Give the score's included/total denominator, one-sentence verdict, domain coverage, up to five quick wins, and up to three longer-term actions. Findings follow in CRITICAL/HIGH/MEDIUM/LOW order, with unscored observations separate. Sort ties by content type, ID, domain, and rule ID.

Finding columns: content type/name/ID or validated URL; domain and rule; severity; observed property/value/time/source; calibrated inference; observed owner; next step. Keep full item evidence in a requested artifact if chat aggregates repetitions. A candidate is not a verified defect. Describe excluded entities and failed enumeration ranges separately. No total means unknown, not zero.

## Normalized JSON

[example-scan.txt](example-scan.txt) is a complete, synthetic, executable example: one workbook, one metadata check, a LOW finding and expected score 90/A-. Its .txt extension satisfies the skill uploader; its content is JSON. It is not live evidence and must never be merged into a user scan.

Schema 2 is a single-server, single-site scan. Make separate scans for different sites; site-relative IDs cannot be joined across them. Fields:

| Record | Required fields and semantics |
|---|---|
| Root | schema_version = 2; scan_metadata; entities array; findings array; coverage; observations array recommended |
| scan_metadata | server_id, site_id, observed_at (ISO timestamp with timezone), scope object, policy name, nonempty effective_policy object, methodology_version, visibility_note |
| scope | type and stable ID(s), included descendants, filters, selected content types; use site as scope when appropriate |
| effective_policy | selected domains; required rule IDs by type/domain; exact thresholds, units and exceptions; included content types; usage semantics/windows; local definitions or their absence |
| entity | id, type, name, status (assessed/partial/failed), include_in_score boolean, applicable_domains array, assessments object keyed by those domains |
| excluded entity | Also exclusion_reason, including partial/failed, summary-only, or deliberately excluded types |
| domain assessment | status (assessed/partial/not_assessed); checks array; reason when incomplete |
| check | rule_id, status (pass/fail/not_assessed/not_applicable); evidence for pass/fail, reason otherwise |
| evidence | property, observed_value (key required even when null), observed_at with timezone no later than scan observation, source locator/reference; add units, window, denominator or linked evidence as needed |
| finding | entity_type, entity_id, domain, rule_id, severity, summary, recommendation; optional inference/owner/URL and compound rationale |
| coverage | inventory_complete_for_visible_scope boolean, limitations array; retain per-type enumerated/assessed/partial/failed/excluded counts and failed pages as additional fields |

Every failed check has exactly one matching finding. Every finding references one failed check, which carries its evidence; do not duplicate or contradict that evidence elsewhere. No findings is a passing result only when all selected required checks have been performed. Match the ledger against effective_policy before scoring: the helper validates the ledger's structure, not whether you chose every required rule or interpreted evidence correctly.

An assessed entity must have every applicable domain assessed. An assessed domain needs checks and cannot contain not_assessed checks. not_applicable requires a real scope/policy reason, never a missing capability. A domain with only inapplicable rules should be removed from applicability with a documented reason before scoring; it must not earn a synthetic 100. Entities with no applicable domains must be excluded. Missing properties remain not assessed even if all visible findings are LOW.

Use `python <skill-directory>/skill-expertise/score_governance.py <scan-file> --require-current --pretty`. The helper emits structural errors to stderr and exits 2; success exits 0. It accepts UTF-8 (with or without BOM), rejects duplicate JSON keys and non-finite values, and never writes the input. Resolve paths for the current host. If Python is unavailable, deliver unscored findings and coverage.

Legacy schema 1 (or an unversioned scan) remains readable for arithmetic checks with a warning. It is not eligible for a new governance grade or baseline comparison. Recollect missing evidence and identity; do not mechanically stamp schema_version = 2 on old data.

## Baselines and comparisons

Save only when requested, to the user's chosen workspace, preserving an existing baseline unless replacement is authorized. Save normalized input and calculated summary plus scan start/end, capability/schema notes, permission/visibility description, coverage and package version. Use relative evidence references when possible; never embed access tokens or unnecessary personal data.

For repeat scans, check server/site, scope filters/descendants/types, policy definitions, methodology version, metric windows and identity visibility. Only compare compatible assessments. Key each finding by server + site + type + ID + domain + rule. Classify: new, still present, severity changed, resolved by a fresh passing check, or unverified/no longer visible. Lack of an entity or check never proves resolution. A not_applicable result is a scope/policy change, not remediation.

For different projects/sites, compare distributions and matching content-type/domain cohorts rather than pairing equal IDs. Report cohort size and missingness beside scores; no overall ranking when policies or coverage differ materially. A changed portfolio mix is not evidence that the original entities improved.

## Output safety and usability

- Markdown: escape inserted labels and validate link schemes (http/https).
- XLSX: Summary, Findings, Coverage, Inventory; freeze headers, label severities in text as well as color. Write all metadata as literal text, not formulas, including strings starting =, +, -, @.
- DOCX: executive summary, findings, coverage, methodology, appendix; use available document tooling and verification.
- HTML: self-contained, escaped, keyboard accessible, no external dependencies or mutable action controls. Filters must work locally.
- JSON: schema above plus computed summary; preserve null/unknown versus empty strings and zero.

Use the available artifact workflow for the requested format. If unavailable, deliver a clearly labeled supported format without pretending to have generated the requested file. No invented effort estimates or projected benefits. A hypothetical score requires a named set of assumed resolved findings and a projection label.

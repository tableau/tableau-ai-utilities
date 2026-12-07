# Tableau Governance Scanner for Codex

An evidence-first Codex skill for governance audits and explicitly requested remediation of Tableau Cloud and Tableau Server through a connected Tableau MCP server.

## What it does

- Inventories visible projects, workbooks, views, and published data sources.
- Reviews modification age, adoption evidence, trust and lineage, naming, organization, ownership concentration, performance-risk indicators, and metadata completeness.
- Produces compact findings with stable IDs, observed evidence, calibrated inference, and next steps.
- Supports project/site comparisons and user-approved baselines.
- Uses normalized scoring so larger sites are not penalized merely for containing more content.

## What it does not do

- It does not equate content modification time with data freshness.
- It does not treat cumulative view counts as recent adoption.
- It does not claim measured performance from structural proxies.
- It does not audit row-level data quality, visual design, or permissions completeness.
- It does not mutate Tableau content during a scan.

## Requirements

- Codex with a connected Tableau MCP server.
- Read access to the intended Tableau scope.
- Optional artifact capabilities for XLSX, DOCX, or HTML outputs.

The available Tableau MCP implementation determines which domains can be assessed. The skill discovers tool schemas at runtime and reports coverage gaps.

## Install

Place the `tableau-governance-scanner` directory in a Codex skills location, then restart or refresh Codex so it discovers the skill.

## Example prompts

```text
Use $tableau-governance-scanner to audit the Finance project with the Standard policy.
```

```text
Run a read-only Strict governance scan for the visible Tableau site and return JSON plus a concise executive summary.
```

```text
Compare these two Tableau projects for governance health. Do not rank them if coverage differs.
```

## Package contents

- `SKILL.md` — Codex operating instructions.
- `skill-expertise/methodology.md` — policies, domains, severity, and normalized scoring.
- `skill-expertise/mcp-and-evidence.md` — capability discovery and evidence semantics.
- `skill-expertise/reporting.md` — report, JSON, comparison, and baseline contract.
- `skill-expertise/score_governance.py` — deterministic validation and scoring helper.
- `skill-expertise/test_score_governance.py` — unit tests.

## Scoring helper

```bash
python skill-expertise/score_governance.py scan.json --require-current --pretty
```

The helper validates scoring inputs, excludes partial/failed entities, rejects duplicate findings, and calculates item-, domain-, and overall scores. Schema 2 also checks evidence structure, typed identity, and consistency between failed checks and findings. The caller must still independently validate source truth, selected rules, and coverage. Legacy scans are accepted only for arithmetic with a warning; --require-current rejects them.

## Safety

Audits remain read-only. Explicitly requested, bounded remediation can follow in the same run when the runtime exposes the necessary tools. Existing authorization is sufficient; ask only for unresolved scope or impact. Destructive actions are never inferred from audit findings.

## Validation status

Local structure, unit, and static checks can validate the package. A true forward test requires a separate Codex session connected to Tableau MCP; do not interpret local tests as proof of live connector compatibility.

## License

No license is asserted by this conversion. Add one only if you have the right to do so.

## Version 2.0.0

Adds an evidence ledger, type/site-aware identities, exact score arithmetic, safe malformed-input handling, explicit policy boundaries, cohort-aware comparisons, and regression cases. New scans use schema 2; old baselines must be reassessed before comparison, not relabeled as current.

Additional resources: [example scan](skill-expertise/example-scan.txt), [behavioral cases](skill-expertise/behavioral-cases.md), and skill-expertise/test_scan_contract.py.

The .tskill archive contains root SKILL.md and README.md plus only .md, .py, and .txt expertise files. No cache files, directory entries, JSON files, or YAML UI metadata are shipped. This preserves the observed uploader restriction; local ZIP checks do not prove listing acceptance.

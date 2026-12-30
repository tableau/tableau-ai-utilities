# Tableau Scribe General

**Version 2.1.5**

A shared Tableau skill for producing evidence-grounded Tableau dashboard documentation and datasource dictionaries.

## Shared Tableau MCP release

For resource URIs and how the helper runs, see [Running through MCP](SKILL.md#running-through-mcp) and the Tableau tool plan in SKILL.md.

Use the same skill identifier and complete .tskill revision in Claude and Codex. A provider must expose discovery and retrieval of the entry point and required resources. In a fresh session on each client, record the provider, skill ID, revision and complete resource retrieval before running the same scoped task. A local attachment, successful Python test or Tableau data read proves only that specific step. If the provider cannot serve the skill or a client cannot access its helper, mark the affected check Unverified.

## What it provides

- concise or detailed dashboard help content;
- business-friendly metric and field dictionaries;
- documentation updates against accessible current Tableau state;
- runtime discovery of Tableau MCP capabilities and identifiers;
- explicit separation of observed, inferred, and unknown claims;
- opt-in, bounded sample-data enrichment;
- validated Markdown, DOCX, or XLSX deliverables.

## Example prompts

- `Document this Tableau dashboard for our sales managers.`
- `Create a brief help-page description for this view.`
- `Build a metric dictionary for measures and calculations in this datasource.`
- `Create an XLSX data dictionary for all accessible fields.`
- `Update this existing dashboard guide against the current Tableau view.`
- `Write these approved descriptions back to the specified Tableau fields if the runtime supports it.`

## Package layout

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Core routing, workflows, evidence, and authority boundaries |
| `skill-expertise/tableau-evidence.md` | MCP discovery, target resolution, evidence limits, and failures |
| `skill-expertise/dashboard-documentation.md` | Brief and detailed dashboard structures |
| `skill-expertise/datasource-dictionary.md` | Field/calculation documentation guidance |
| `skill-expertise/evidence-contract.md` | Evidence-ledger schema |
| `skill-expertise/output-formats.md` | Markdown, DOCX, XLSX, and update validation |
| `skill-expertise/validate_evidence.py` | Deterministic evidence-ledger validator, including provenance, query-scope and coverage checks (a single self-contained file since 2.1.5) |
| `skill-expertise/review-and-update.md` | Conflict handling, updates, partial write-back, and acceptance scenarios |
| `skill-expertise/test_validate_evidence.py` | Success, authorization, integrity, and portability tests |

## Local validation

```bash
python -m unittest discover -s skill-expertise -v
python -m py_compile skill-expertise/validate_evidence.py
```

Validate a ledger from any working directory using absolute paths:

```bash
python /absolute/path/to/tableau-scribe-general/skill-expertise/validate_evidence.py /absolute/path/to/ledger.json --pretty --require-complete
```

The skill does not query sample values automatically. Value enrichment requires explicit authorization and remains bounded to the documented purpose.

Version 2.1.0 supports inventory-level receipts and ordered calculation inputs beyond 20 fields. Embedded metadata lookup and incomplete value-query reporting are documented.

Version 2.0.0 adds strict input handling, finite-number checks, source locators and timestamps, site-qualified identity, conflict records, scoped query evidence, and inventory reconciliation. Existing 1.0 ledgers remain readable but are not labeled complete without evidence-backed migration. See the evidence contract for the current schema and exit codes.

The `.tskill` file is a ZIP package with `SKILL.md` at its root. For local installation, extract the complete package. For MCP resource delivery, follow the sandbox steps in SKILL.md. Python 3.10+ and the standard library are sufficient for ledger checks. No plugin installation or live Tableau modification is performed by these helpers.

Local tests check the ledger contract; they do not establish source authenticity, business correctness, live Tableau write-back, or artifact rendering. Use the active document/spreadsheet workflows for requested DOCX/XLSX output and verify those actual deliverables.

Release validation for 2.0.0: 41 local tests passed on Windows with Python 3.12.16, including malformed inputs, scoped query evidence, conflicts, identity/coverage reconciliation, normalized-output round trips, and a synthetic 5,000-field ledger. This is helper coverage, not a live Tableau scale/performance benchmark or cross-platform certification.

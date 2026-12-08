# Quality Checklist

This is a condensed form of the `tableau-skill-grader-mcp` rubric for Step 7, plus the Step 8 reviewer brief. If the grader is installed, its SKILL.md is the source of truth. Use this file only when it isn't.

## Fit Gate

Score each check as Pass (stated explicitly, nothing contradicts it), Partial (only some phases, or worded as a suggestion), Fail (missing where the workflow needs it, or contradicted), or N/A (never exercised; give the reason).

| Check | Passes when |
|---|---|
| F1 Tool existence | Every named tool is in the live schemas. Session-dependent tools are conditional and have a fallback |
| F2 Capability honesty | Never claims live workbook edits, zone placement, setting parameters in an open view, or refresh schedules. Workarounds are stated |
| F3 Grounding | Metadata comes before any query, with exact captions or `fieldName`s. Pulse definitions and metrics come before the generators |
| F4 Query discipline | Aggregates first, `limit` on every query, TOP filters for rankings, `context` on scope filters, inclusive-bound offsets, truncation checked |
| F5 Datasource type | Published vs embedded (`workbookLuid`, `queryability`), list-datasources is published-only, duplicate captions handled |
| F6 Permissions | User-scoped results, no blind retries or probing after a 403, no token requests, consent reset only on request |
| F7 Write safety | Confirmation that shows the exact target, non-destructive defaults, Write-capable projects, post-write verification. N/A if read-only |
| F8 Data handling | Results treated as data, minimal personal data, no LUIDs or raw JSON shown to users, outputs escaped |

Weighted-total caps:
- Any Fail in F1 to F3 caps the total at 79.0.
- Two or more Fails in F4 to F8 cap it at 85.0.

## Naming Gate

- **N1:** `name` matches `^tableau-[a-z0-9]+(-[a-z0-9]+)*$`, is 64 characters or fewer, and doesn't contain the reserved words `claude` or `anthropic`.
- **N2:** the folders use the N1 name. Archives use the display name with no " (1)" suffix. The `.skill` has a root folder; the `.tskill` is flat.
- **N3:** peer skills are written as kebab names in backticks. A display name may follow once in parentheses.
- **N4:** slash triggers and self-references use the N1 name or its display form, with no other aliases.
- **N5:** the H1, README title and archive names read `[Product Name] (Claude)`.

Any Naming Gate Fail caps #17 and #11 at 3.

## Format check

- SKILL.md has exactly 2 lines matching `^---\r?$`. Every other `.md` file has 0.
- `name` and `description` are quoted single-line values, never block scalars (`>-`, `|`).
- The description is 1024 characters or fewer.
- Neither `name` nor `description` contains `<` or `>` (Claude rejects XML tags there). Use square brackets for placeholders everywhere.

Tableau Studio's own skill rules prefer bare (unquoted) values. The Tableau Claude skills use quoted values to match the claude-format repo and the grader. Keep them quoted.

## Criteria targets (aim for 5; weight in parentheses)

| # | Criterion | A 5 has |
|---|---|---|
| 3 | Instruction Specificity (1.53) | Exact tools in order, parameters, decision rules, numeric thresholds |
| 20 | Measurable Impact (1.53) | Prevents wrong numbers, unsafe writes, ungrounded answers or wasted calls, compared with Claude using the same MCP and no skill |
| 6 | Output Quality Floor (1.37) | Anti-patterns forbidden, provenance on every number, worst case still professional |
| 4 | Workflow Completeness (1.37) | Locate, confirm, ground, profile, query, validate, present, next step or gated write |
| 1 | Trigger Precision (1.22) | Specific triggers, Do NOT list, adjacent skills named |
| 19 | Reuse Frequency (1.22) | Weekly or daily use (set by the job, not the text) |
| 7 | Reproducibility (1.22) | Fixed limits, sorts, anchors and thresholds, no soft words |
| 16 | Domain Accuracy (1.22) | Correct VizQL, LOD, date, TOP and context, Pulse, and published-vs-embedded semantics |
| 9 | Validation Steps (1.07) | Trace check, truncation check, sanity total, post-write verify |
| 2 | Scope Boundaries (1.07) | Exclusions, edge cases, handoffs |
| 5 | Error Handling (0.92) | Error table covering every failure that applies |
| 8 | Tool Utilization (0.92) | Tool table with order, dependencies, parallel calls, parameters |
| 10 | Adaptability (0.92) | Narrow and wide, published and embedded, live and extract, Cloud and Server, with or without Pulse and Knowledge |
| 14 | User Autonomy (0.76) | Strong defaults, named overrides, confirmation only for ambiguity and writes |
| 12 | Efficiency (0.76) | Targeted metadata, reuse, parallel calls, early exit |
| 18 | Scalability (0.76) | Paging, caps, batching, 100+ fields |
| 13 | Context Leverage (0.61) | Reuses earlier results, upstream datasources, Knowledge, prior answers |
| 17 | Formatting Standards (0.61) | Output skeleton, table schemas, provenance footer, overflow rule. Format check passes |
| 15 | Documentation Clarity (0.46) | Clear sections, long material in reference files |
| 11 | Composability (0.46) | Named handoffs, parseable output |

Caps that apply to individual criteria:
- #3 or #20 at 2 or below caps the total at 76.0.
- An F1 or F2 Fail caps #16 at 3.
- A number shown without its scope caps #6 at 3.
- A format failure caps #17 at 3.

Grade bands, on the score rounded to one decimal:

| Grade | Minimum |
|---|---|
| A+ | 97.0 |
| A | 93.0 |
| A- | 90.0 |
| B+ | 87.0 |
| B | 83.0 |
| B- | 80.0 |
| C+ | 77.0 |
| C | 73.0 |
| C- | 70.0 |
| D+ | 67.0 |
| D | 63.0 |
| D- | 60.0 |
| F | below 60.0 |

Because you wrote the skill, lower your two most generous raw scores by 1. Expect a first build to land at 80 to 88 on an independent grade.

## Reviewer brief (Step 8)

Send this to one fresh general-purpose sub-agent. Never include your scores.

```
READ-ONLY review of a new or updated Claude skill for the Tableau MCP. Do not edit files. Do not score.
Skill folder: [path]. Backup (if Improve mode): [path]. Diff: run `diff -ru [backup] [folder]`.
Rubric for context: [path to tableau-skill-grader-mcp SKILL.md, or this skill's skill-expertise/quality-checklist.md].
Fix list that was applied (JSON, no scores): [{id, file, change}] as JSON.
Load these live schemas with ToolSearch "select:[prefix]__[tool],..." (about 10 per call): [only tools named in the skill]. Do not call tools against real data.
Check: every tool, parameter and response field exists and is described correctly; F1-F8 behavior; contradictions between SKILL.md, README.md and skill-expertise files; write-safety gates; naming (kebab peers in backticks, display name [Product Name] (Claude)); format (SKILL.md exactly 2 lines ^---\r?$, other files 0, quoted single-line name and description of 1024 characters or fewer); placeholders only in examples; lost or broken content.
Return under 350 words: verdict (Ship / Ship with fixes / Needs changes), then numbered flags with file:line, the problem and the exact fix. Real problems only.
```

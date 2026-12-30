# Ranking contract — version 2.1.2 / schema 2

The helper reads metadata and calculates a lexical relevance index. It never calls Tableau, verifies provenance, checks permissions, interprets negation, or establishes business coverage. Read the search strategy for those decisions.

## Input

[example-input.txt](example-input.txt) is complete synthetic JSON, stored as .txt to satisfy the uploader. It yields one High result at 85, with an incomplete-search warning. It is not Tableau evidence.

| Field | Contract |
|---|---|
| schema_version | Integer 2 for new inputs; absent/1 accepted only for legacy arithmetic with warning |
| as_of | Required in v2: YYYY-MM-DD, UTC calendar date of observation; no current-clock default |
| query.terms | Nonempty strings representing required concepts, not every word in the sentence; multiple terms mean multiple required concepts |
| query.synonyms | Optional related retrieval terms; do not establish required-concept coverage |
| query.implied_terms | Optional inferred field concepts; weak evidence only |
| query.concept_synonyms | Optional map from a primary term to equivalent phrases; only use confirmed business equivalence |
| query.temporal | Optional boolean, default false; date capability is not evidence of the requested period, grain or calendar |
| search | v2 requires scope string, complete boolean, limitations string array; incomplete search requires a reason |
| max_per_tier | Optional integer 1–3, default 3; report total/hidden/displayed counts |
| candidates | Array, possibly empty; each identity must be unique within server/site/type |

Candidate required strings: id, type, name; v2 additionally server_id, site_id, source (traceable tool-result/export locator) and observed_at (timezone-aware ISO timestamp with UTC date no later than as_of). A source string is an evidence reference, not authentication. Preserve full observation precision; as_of is day-granularity for the recency policy only.

Types: view, workbook, datasource, project, pulse_metric, pulse_definition. Do not collapse a metric instance and its definition. Keep returned definition_id, metric_filters and time_context as optional concise strings when relevant.

Optional strings: description, project, project_id, workbook, owner, url, pulse_definition. Optional lists: tags (strings); fields (strings or objects with a string name); conflicts (nonempty explanations of contradictory or mismatching metadata). Optional booleans: has_date_field, certified. Optional count: usage_count, a nonnegative integer or null. updated_at is an optional timezone-aware ISO timestamp; naive timestamps are rejected, not assumed UTC.

Field evidence in v2 requires fields_scope = candidate or upstream when fields are nonempty. Only candidate fields earn points. An upstream datasource field inventory does not establish fields used in a view or workbook; enrich only through explicit lineage/use evidence or keep it upstream. has_date_field means a returned capability on this candidate, not a guessed column-name inference. An upstream scope suppresses temporal points too.

URL must be an observed http/https URL without embedded credentials, controls or whitespace. Never synthesize an unavailable link. The parser validates shape, not server authenticity. Escape labels and text in rendered Markdown/HTML. Omit unrelated metadata and personal details not needed for discovery.

## Usage evidence

Usage points require a view with server_id, site_id, project_id, usage_count and a usage_semantics object:

- metric: exact documented count meaning, e.g. view events;
- period: cumulative or windowed;
- cohort: source snapshot/collection identifier shared by observations made comparably;
- start and end: timezone-aware ISO timestamps, start < end, required for windowed metrics.

Only views sharing the complete identity/metric/cohort/window tuple are compared. At least four observed views are needed. Sort counts descending and take the count at ceil(n/4); ties may receive the bonus. Zero never earns a bonus, including an all-zero cohort. This is a quartile of observed candidates, not all project/site views. Search selection can bias it. Cumulative counts are not recent adoption; their small bonus does not establish correctness. Missing semantics omits usage from ranking with a warning. Raw counts never break ties across cohorts.

## Score and confidence

| Signal | Points |
|---|---:|
| Primary name phrase at normalized token boundary | 30 |
| Primary name substring, when no boundary match | 15 |
| Synonym name boundary, when no stronger name signal | 15 |
| Direct field primary phrase | 25 |
| Direct field implied/synonym phrase, without primary field match | 15 |
| Description concept match | 20 |
| Tag concept match | 10 |
| Distinct returned Pulse definition concept match | 20 |
| Returned candidate date capability for temporal request | 10 |
| Qualified observed usage quartile | 5 |
| Modification date 0–90 UTC calendar days before as_of, inclusive | 5 |

Name contributes only its strongest signal; fields contribute primary or related, not both. Field phrases never span distinct fields. Pulse's definition bonus requires actual definition text distinct from the full normalized name, description, tags and field names; never copy or paraphrase those merely to obtain points. The helper catches exact duplicate text, not semantic duplication.

At least one substantive name/field/description/tag/definition signal is required: date, usage and recency alone cannot qualify content. Sum points, capped at 100. Then cap at 59 when any required primary concept lacks direct/mapped-synonym evidence, requested date capability is unavailable, or conflicts are recorded. Return raw_score, applied score, matched/missing concepts, conflicts and cap_reason. High 60–100; Medium 35–59; Low 15–34; below 15 hidden. The tier is heuristic relevance, never a probability or proof of suitability.

Normalize with Unicode NFKC and case folding; letters/numbers remain Unicode, punctuation/underscores become separators. Accents remain significant; supply meaningful variants rather than stripping them indiscriminately. No stemming, translation, or language-specific word segmentation is performed. Substrings retain spaces, avoiding invented words across separate tokens. Phrase boundaries and multilingual semantics still need review.

Sort by score descending, qualified usage-bonus flag, valid modification timestamp descending, case-folded name, then server/site/type/ID. Future modification timestamps and dates without as_of never affect recency or tie order. Certification is not a relevance signal or tie-breaker. Reordered candidates/query-term arrays yield the same ranking and matched evidence (the original query is echoed).

A window ending after the candidate’s observed_at cannot enter the cohort or earn points. A modification later than the candidate observation (including later on the same UTC day) cannot earn recency points or break a tie. Warnings explain omissions. Only documented query and search keys are returned.

## Output and invocation

Run Python 3.10+ using absolute paths: rank_content.py INPUT --require-current. Default output is stdout. Optional --output PATH creates a new file; --force authorizes replacing that output. The input can never be overwritten, including a hardlink alias. Outputs contain minimal identity/context, evidence signal summaries, counts and warnings, not raw fields or arbitrary candidate properties.

JSON input accepts UTF-8 with/without BOM, rejects duplicate keys and nonfinite values, and gives controlled JSON errors on stderr with exit 2. Success exits 0. Output path failures are reported rather than claimed successful. If Python is unavailable, present a qualitative shortlist without numeric scores or invented tiers.

The ranker reports hidden and truncated counts but does not preserve all hidden evidence in its public output; keep the original input/search ledger for traceability during this task. Save it only when requested. Legacy inputs are read for compatibility, not silently upgraded: recollect missing provenance and scope for schema 2. Do not compare versions' scores as if the scoring methodology were unchanged.

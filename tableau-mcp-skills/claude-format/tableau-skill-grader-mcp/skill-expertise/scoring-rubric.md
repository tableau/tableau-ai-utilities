# Scoring Rubric

Anchor descriptions for the 20 weighted criteria, used in Step 4 of `tableau-skill-grader-mcp`. Weights, caps and the report format stay in SKILL.md. Scale: 5 Exceptional, 4 Strong, 3 Adequate, 2 Weak, 1 Missing; whole numbers only.

## Tier 1 — Core capability

**3. Instruction Specificity** — Would two sessions produce near-identical results?
- 1 vague platitudes ("query the data", "find insights"); 2 some specifics, most decisions open; 3 core flow specified, thresholds or tool sequences vague; 4 most decisions explicit; 5 every decision explicit: exact tools in order, filter types, aggregation choices, thresholds, field-resolution rules.
- Specific means naming the tool, the key parameters (`limit`, filter type, `context`, function), and the decision rule for choosing among them. "Use Tableau to get sales" scores 2 at most.

**20. Measurable Impact** — Is the output clearly better than Claude with the MCP and no skill?
- Control test: imagine Claude with the same MCP tools and no skill. 1 identical; 2 minor formatting gains; 3 one dimension better; 4 multiple dimensions better; 5 transformative (prevents wrong numbers, unsafe publishes, ungrounded answers, or wasted queries).
- Skills that only say "call query-datasource and summarize" score 1-2.

## Tier 2 — Quality assurance

**6. Output Quality Floor** — Is there a guaranteed minimum bar?
- 1 varies wildly; 3 consistent shape, accuracy can vary; 5 worst case still professional, with multiple gates.
- Look for these anti-patterns being forbidden: guessing field names, fabricating numbers when a query fails or truncates, presenting truncated data as complete, mixing datasources without saying so, leaking tool names, LUIDs, or raw JSON to end users unless asked.

**4. Workflow Completeness** — Entry to exit.
- Expected MCP phases: (1) locate content (`search-content` or list tools), (2) confirm the right datasource or view with the user when more than one plausible match, (3) ground in metadata, (4) profile volume, (5) query, (6) validate, (7) present with provenance, (8) offer next steps or gated writes.
- 1 improvises most; 3 happy path only; 5 entry, branches, alternatives, and exit all defined.

## Tier 3 — Reliability and activation

**1. Trigger Precision** — When it fires and when it should not.
- 1 generic; 3 positive triggers only; 5 specific positive triggers, negative boundaries, and explicit disambiguation from named adjacent skills (for example tableau-content-viewer, tableau-workbook-authoring, tableau-data-quality-sentinel, tableau-dashboard-advisor, tableau-viz-critique, tableau-data-app-authoring, and Desktop skills). Generic phrases that would match many skills ("help with data", "audit") lower the score.
- Check frontmatter validity and that the description stays under about 1024 characters.

**19. Reuse Frequency** — 1 one-off; 2 a few times a year; 3 monthly; 4 weekly; 5 daily.

**7. Reproducibility** — Same input, same result across sessions?
- Soft language ("looks unusual", "consider") lowers it. Locked rules raise it: fixed filters, fixed date anchors (`anchorDate`), fixed `limit`, fixed sort, fixed thresholds.
- Calibration: "Flag fields with many nulls" scores 3. "Flag any field where the ONLY_NULL count divided by total COUNT exceeds 10%; above 50% is high severity" scores 4.

**16. Domain Accuracy** — Is the Tableau knowledge correct?
- Verify: VizQL query structure; aggregation vs row-level behavior; COUNT vs COUNTD; FIXED/INCLUDE/EXCLUDE in ad hoc calcs; date semantics (TRUNC_* vs part functions, relative date filters, week start); TOP filter and context-filter order of operations; Pulse concepts (definition vs metric vs subscription, bundle types vs brief, period rules); published vs embedded semantics; TWB XML validity if the skill edits workbooks.

## Tier 4 — Robustness

**9. Validation Steps** — Self-checks before delivery.
- 1 none; 3 vague checklist; 5 multiple gates: every figure traces to a tool result in this session; row counts reconciled against a COUNT profile; truncation flag checked; totals sanity-checked against `get-view-data` or a second query where cheap; post-publish verification with `get-workbook` or `list-workbooks`.

**2. Scope Boundaries** — What is in, what is out, handoffs.
- 1 undefined; 3 positive scope only; 5 explicit exclusions (no live workbook editing, no RLS bypass, no row-level extraction beyond need), edge cases (embedded sources, multi-table models, Pulse-only sites), and handoffs to adjacent skills.

## Tier 5 — Execution depth

**5. Error Handling** — Anticipates MCP failure modes. 1 happy path only; 3 handles 2-3 of the list below; 5 a playbook covering all that apply:
- Auth expired or consent needed (guide the user to re-authorize; never ask for tokens)
- 403 or empty results from permissions (say access is limited; do not guess)
- Field not found or wrong caption (re-fetch metadata, use `search`, use `fieldName`)
- Query error on filter or calc syntax (fix once, then explain)
- Truncation or admin cap (narrow or aggregate; disclose)
- Timeout or large result (profile, aggregate, filter)
- Embedded datasource not queryable (`queryability.reason`, owner contact)
- Pulse not enabled, or `exploration` bundle on Tableau Server
- Publish validation errors, name collision with `overwrite: false`, or missing project permissions
- Partial success across multiple queries

**8. Tool Utilization** — Right tool, right phase, right parameters.
- 1 none; 3 names tools without sequencing; 5 tool table with purpose, ordering, dependencies, batching of independent calls, and parameter guidance.
- Dependencies to check: metadata before query; `get-workbook` before querying an embedded datasource; `request-workbook-upload` before `publish-workbook` in hosted clients; `list-projects` before choosing `projectId`; `inspect-knowledge-context` before `manage-knowledge-context` update or delete; Pulse definitions before Pulse generators; list tools with paging rather than `search-content` when the skill needs a complete inventory.
- Prefer `get-view-data` for numbers behind an existing view and `query-datasource` for a new cut. Dock for quoting precise numbers read off `get-view-image`.

**10. Adaptability** — Variation in inputs and environments.
- 1 one narrow case; 3 common cases (single published datasource, typical width) with others improvised; 5 explicit branches for narrow and wide, single and multi-table, published and embedded, live and extract, small and large, Cloud and Server, and sites with and without Pulse or Knowledge.

## Tier 6 — User experience

**14. User Autonomy** — Defaults vs control.
- 1 asks about everything or decides everything silently; 3 reasonable defaults, asks when ambiguous; 5 strong defaults plus named override points (time window, filters, top N, output detail) and confirmation only for ambiguous targets and writes.

**12. Efficiency** — Minimal calls and tokens.
- 1 redundant calls throughout; 3 lean main path, waste in edge cases; 5 every call purposeful: targeted metadata (`fieldNames` or `search`) on wide sources, parallel independent calls, aggregation instead of row pulls, slim Pulse output where available, early exit, no repeated lookups of the same LUID.

**18. Scalability** — Size range.
- 1 works for one size; 3 small and moderate, extremes improvised; 5 explicit handling for narrow (<10 fields) through very wide (100+), tiny through very large row counts, and many datasources or workbooks (paging, filters in list tools).

## Tier 7 — Polish

**13. Context Leverage** — Uses what is known.
- 1 ignores context; 3 uses conversation input only; 5 reuses prior results, `get-workbook` upstream datasources, Knowledge rules (`query-knowledge-context` ground), Pulse definitions, and earlier answers instead of re-asking or re-querying.

**17. Formatting Standards** — Output shape.
- 1 undefined; 3 consistent sections, no templates; 5 explicit report skeleton, table schemas, severity labels, provenance footer (datasource, filters, date range, as-of), and overflow handling.
- Format check (failure caps #17 at 3): exactly 2 lines matching `^---\r?$` in SKILL.md (frontmatter open and close; body rules use `***`); 0 such lines in reference files without frontmatter; `name` and `description` quoted on single lines, no `description: >-` block scalars, and no `<` or `>` in either (Claude rejects XML tags in frontmatter; placeholders such as `[schema name]` use square brackets).

## Tier 8 — Ecosystem

**15. Documentation Clarity** — Maintainability.
- 1 chaotic; 3 logical sections, slow to navigate; 5 clear headers, consistent per-section format, long reference material in separate files, easy to extend.

**11. Composability** — Works with other skills.
- 1 conflicts with other skills; 3 independent, no handoffs (baseline); 5 named handoffs (for example tableau-workbook-authoring for edits, tableau-viz-critique for design review), no name collisions, and output in a shape other skills or agents can parse.

# Documentation Template (Locked, Chat + File)

Every `calc-documenter` delivery follows this shape. Compact Tier A chat + opt-in Tier B file. Never deviate from the section order; never rename headers.

## Tier A: Compact Chat Summary

```markdown
**Calc Documentation: {workbook_name}**
Datasources: {N} · Total calcs: {N} · Graph shape: {linear | tree | DAG | cyclic}
{Scope banner if not a full run, one line, e.g.: "Scope: single calc {X} and its direct uses / used-by neighbors."}
{Since last run banner if a prior calc_documentation/1 was in context, one line, e.g.: "Since last run: {N} added, {N} removed, {N} formula changed."}
{Cycle banner if CD-CYCLE-01 fired, one line, e.g.: "Cycle detected (CD-CYCLE-01): {A} → {B} → {A}. See full report."}
{PARTIAL-EXTRACT banner if HC#9 fired, one line, e.g.: "Datasource {DS} returned partial calc list; documented calcs shown."}

Per-datasource TL;DR:
- {DS-A}: {N} calcs, {N} row-level, {N} aggregate, {N} LOD, {N} table-calc, {N} with author captions
- {DS-B}: same shape

Top 3 most-referenced calcs (used-by count):
1. {calc_name}: used by {N} other calcs ({D} dependents at all levels), on {M} sheets
2. {calc_name}: used by {N} ({D} at all levels), on {M}
3. {calc_name}: used by {N} ({D} at all levels), on {M}

Dead calcs (used by no calc, on no sheet or dashboard): {N}. {first 5 names, alphabetical}{, +N more}
{Data apps line if data apps, dashboard extensions or content-not-readable sheets were found, one line, e.g.: "Data apps: "{sheet}" (from the workbook's extension list). {N} calcs are usage not confirmed (may be used by data app "{sheet}"), not dead. Check the app before deleting any of them."}

Save the full dictionary to Downloads? (.md default, .txt option, or skip)
```

**Compact summary rules.**

- Target under 25 lines total.
- Datasources line always shown.
- Scope, Since last run, Cycle and PARTIAL-EXTRACT banners render only if they apply; one line each.
- Per-datasource TL;DR renders in `get-datasources` enumeration order per HC#15. LOD counts LOD-fixed, LOD-include and LOD-exclude together.
- Top 3 selection locked: sort by used-by count descending, then by sheet count descending, then by calc name ascending; take the first 3. Ties never depend on judgment. "Dependents at all levels" counts every calc that reaches it through used-by links.
- Dead calcs line: render `Dead calcs: 0.` when there are none; add "(partial: some sheets unreadable)" if any sheet's XML couldn't be read or a sheet's content isn't readable. Calcs a data app may use are never counted here; they go on the Data apps line as usage not confirmed.
- **300+ calcs in scope:** Tier A is an index only: header, banners, TL;DR lines, top 3, and the dead-calc count without names.
- Save-file offer is the last line.

**Never in Tier A.**

- Per-calc formula.
- Full field-reference list.
- Full reference graph.
- Author captions (preserved in Tier B).
- Handoff schema payload.

## Tier B: Full Dictionary File

Path: `{Downloads}/{workbook_name}_calc-documentation.md` (or `.txt`). Fresh-filename discipline: increment `_v2`, `_v3` on collision.

```markdown
# Calc Documentation: {workbook_name}

**Report generated:** {ISO-8601 timestamp}
**Workbook:** {workbook_name}
**Datasources:** {N}
**Total calcs:** {N}
**Graph shape:** {linear | tree | DAG | cyclic}
**Cycles detected:** {N or none}
**PARTIAL-EXTRACT datasources:** {list or none}
{Only when found: **Data apps:** the Tier A Data apps line}

## Summary

{One paragraph summarizing calc-family structure. Cite total counts, graph shape, most-referenced calcs, and any cycles or partial extracts. Tone: neutral-technical.}

## Cycle Warnings

{Render only if CD-CYCLE-01 fired. Otherwise omit section entirely.}

- **[CD-CYCLE-01] Circular Dependency**
  - **Chain:** {A} → {B} → {C} → {A}
  - **Affected calcs marked `in_cycle: true`:** {list}
  - **Impact:** Reference graph does not render a valid dependency chain for these calcs. Aggregation context is best-effort.
  - **Desktop fix:** Break the cycle by rewriting one calc in the chain to not reference the others. Route to `calc-debugger` for cycle-breaking guidance.

## Per-Datasource Sections

### Datasource: {datasource_name}

**Calc count:** {N}
**Type breakdown:** {N row-level, N aggregate, N LOD, N table-calc}
**Documented (with author caption):** {N}

{Per-calc entries in dependency order per HC#15: base calcs before the calcs that use them, by level ascending, alphabetical within a level, cycle members last. Format:}

#### {calc_name}

- **Type:** {row-level | aggregate | LOD-fixed | LOD-include | LOD-exclude | table-calc}
- **Formula:**
  ```
  {formula from XML, with any internal Calculation_NNNN... tokens that reference other calcs substituted for their resolved caption/name per HC#16; unresolvable tokens left raw and flagged "unresolved: <raw_token>"}
  ```
  {If any substitution occurred, append directly below the code block: "(stored internally as [<raw_token>, ...]; captions shown above)"}
- **Fields referenced:** {list of resolved field names, or "unresolved: <raw>" per HC#7}
- **Uses:** {list of other calcs this depends on, or "none"}
- **Used by:** {list of other calcs that depend on this, or "none"}
- **Dependents (all levels):** {N}
- **On sheets:** {list of worksheet names, or "not on any shelf"}{; usage not confirmed (may be used by data app "X"), when the calc is on no shelf and a data app reads this datasource}
- **On dashboards:** {list of dashboard names via filter or parameter, or "none"}
- **Aggregation pattern cited:** {short pattern description that fired the classification}
- **Cross-datasource references:** {list or none}
- **Author caption:** {field comment (the column's `<desc>`) verbatim if present, or "none"}
- **Author annotation:** {`//` comment lines from the formula verbatim, or "none"}
- **Cycle status:** {in_cycle: true | omitted}

{Repeat per calc within the datasource. Repeat per datasource.}

## Handoff Payload

{The `calc_documentation/1` YAML block, exactly as defined in `handoff_schema.md` (the only schema). Do not restate or rename its keys here.}

## Next Steps

{One or two-line concrete pointer based on the graph shape and cycle count. Never generic.}

## Reference

- Aggregation pattern classification: `aggregation_patterns.md` in the skill directory.
- Handoff schema: `handoff_schema.md`.
```

## Section Rendering Rules (Tier B)

**Header block.** Always renders skill version, timestamp, workbook name, datasource count, total calc count, graph shape, cycles-detected count, and PARTIAL-EXTRACT list.

**Summary section.** 1 paragraph. Plain-language. Neutral-technical tone.

**Cycle Warnings.** Renders only if CD-CYCLE-01 fired. If empty, section omitted entirely.

**Per-datasource sections.** Every datasource renders a section, even those with zero calcs (renders "No calculated fields in this datasource"). Never omit a datasource that appears in `get-datasources`.

**Per-calc entries.** All 5 required dimensions rendered per HC#4. Author caption and annotation preserved verbatim per HC#11. Dependency-order sort per HC#15.

**Handoff Payload.** Always rendered as a YAML block per `handoff_schema.md`.

**Next Steps.** Concrete pointer per graph shape. Cyclic → route to calc-debugger. Undocumented calcs → route to calc-linter. Never generic.

## Overflow Handling

- **Many calcs (100-299).** No inline cap in Tier B; every calc renders. Dependency-order sort preserves scan-ability. Consider a summary index at the top listing calc names in order.
- **Very many calcs (300+).** Split Tier B into an index file (`{workbook_name}_calc-documentation.md`: header, Summary, Cycle Warnings, and a per-datasource table of contents listing each calc and its part file) plus part files (`{workbook_name}_calc-documentation_part{N}.md`) of up to 100 calcs each. Keep a datasource in one part unless it alone exceeds 100 calcs. The Handoff Payload goes in the index file. Confirm the folder and all file names once before writing.
- **Many datasources (10+).** Every datasource renders a section, in enumeration order.
- **Long formulas (multi-line).** Preserved verbatim in the code block. No sanitization.

## File-Write Confirmation Flow

1. Tier A chat summary renders with save-file offer.
2. If user opts in:
   - Confirm format (.md default, .txt option).
   - Resolve Downloads folder OS-agnostically. Windows: `%USERPROFILE%\Downloads\`. macOS: `$HOME/Downloads/`.
   - Confirm the exact save path before writing.
   - Write per Tier B shape.
   - Report path back in chat.
3. If user declines, no file is written. Handoff schema still emits to session context.

Never write silently. HC#12 non-override.

Fresh-filename discipline: append `_v2`, `_v3` on collision.

## Refuse to Fabricate

Never render a calc entry without its verbatim formula. Never invent a field reference not present in the formula. Never invent an aggregation classification unsupported by the aggregation_patterns.md pattern set. Never suppress an author caption or annotation. Never render the full dictionary in Tier A chat.

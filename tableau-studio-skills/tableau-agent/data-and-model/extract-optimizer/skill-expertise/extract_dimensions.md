# Extract Dimensions Catalog (Locked)

Four locked audit dimensions. Never invent D5. Every finding cites its dimension ID.

## D1. Incremental Refresh Key

**Signature.** Extract is configured as Full refresh, but the underlying data source has a monotonically increasing datetime or bigint field that would support incremental refresh.

**Detection.**
- Read the extract's current refresh mode (Full vs. Incremental, and the key if incremental) from the workbook XML read in SKILL.md Phase 1b (`get-xml`, `kind: none`). If it already shows incremental refresh, D1 does not fire: render None and cite the current key. If the XML does not show the mode, say so; do not claim to have checked it.
- Scan fields for incremental-refresh-key candidates: datatypes datetime, date, or bigint; name patterns like `_at`, `updated_at`, `created_at`, `id`, `sequence`, `event_time`.
- Sample via `get-summary-data` MIN + MAX for the key's range, used in the impact estimate. MIN/MAX cannot prove a key only increases. A strong candidate is one whose name and type mark it as an insert timestamp or sequence and whose rows the user confirms are only ever appended.
- Report the finding as "candidate key identified". If Phase 1b could not show the current refresh mode, note explicitly that the user should verify it via Data → [datasource] → Extract → Edit before applying.

**Incremental refresh caveat (always include in a D1 finding).** Incremental refresh only appends rows whose key is higher than the highest value already in the extract. Rows updated or deleted at the source are not reflected until a full refresh, so recommend a periodic full refresh when the source updates or deletes rows. A last-updated key (such as `updated_at`) appends a second copy of every updated row instead of replacing it.

**Severity.** Warning if a strong candidate exists. Note if candidates exist but coverage across the fact table is unclear.

**Fix path.** Data → [datasource] → Extract → Edit → All rows / Incremental refresh → New rows identified by [field].

**Impact.** Estimate refresh-time reduction as `(1 - new-rows / total-rows)` percentage.

## D2. Aggregation

**Signature.** Extract is row-level, but every sheet aggregates on the same small set of dimensions (typically 2-4 dimensions plus a date grain).

**Detection.**
- Enumerate every sheet's dimension shelf (rows, columns and encodings from each sheet's `get-xml`, `kind: worksheet`).
- Identify the intersection: dimensions used on every sheet.
- If intersection is small (2-4 dimensions) and consistent, aggregation-on-extract is a candidate.
- Data app sheets are not part of "every sheet"; if a data app may read this data source, the finding carries the data app line (`data_apps.md`).

**Severity.** Note (aggregation trades granularity for size; may not fit every use case).

**Non-additive caveat (always include in a D2 finding).** An aggregated extract stores measures already rolled up to the visible dimensions. COUNTD, MEDIAN, percentiles, row-level calcs on measures, and any LOD or table calc at a finer grain than those dimensions then return different results. Name any calc in the `list-available-fields` read that uses these, so the user can judge the trade.

**Fix path.** Data → [datasource] → Extract → Edit → Aggregation → Aggregate data for visible dimensions.

**Impact.** Estimate row reduction as `1 - (row-count post-aggregation / row-count pre-aggregation)`. Sample via `get-summary-data` COUNTD on the aggregation dimensions.

## D3. Hidden-Field Pruning

**Signature.** Extract contains fields never referenced by any sheet's shelves, encodings, filters, or tooltips, or by any calc.

**Detection.**
- Enumerate all fields in the data source.
- Enumerate all field placements across all sheets (shelves, encodings, tooltips, filters) from each sheet's `get-xml` (`kind: worksheet`).
- Fields in the data source but not in any placement are possible candidates.
- Remove any field referenced by a calc formula (`list-available-fields`, full verbosity), including indirect references through other calcs. What remains are the pruning candidates.
- A data app sheet adds no placements. If a data app may read this data source, every candidate is "may be used by data app "X"; check the app before hiding", never just unused (`data_apps.md`).

**Severity.** Warning if >20% of total fields are candidates. Note if 5-20%. Info if <5%.

**Fix path.** Data → [datasource] → Extract → Edit → Hide All Unused Fields (or right-click each field → Hide).

**Impact.** Estimate file-size reduction as `(unused-field-count / total-field-count)` percentage. Not exact (some fields are wider than others).

## D4. Filter-at-Extract

**Signature.** A filter used on every sheet with the same value or range. Currently applied at query time on each sheet rather than at extract-creation time.

**Detection.**
- Enumerate every filter on every sheet from each sheet's `get-xml` (`kind: worksheet`).
- Group filters by field. If a field is filtered on every sheet with the same value/range, it's a candidate.
- Skip any filter the workbook XML (Phase 1b) shows is already an extract filter.
- Data app sheets are not part of "every sheet"; if a data app may read this data source, the finding carries the data app line, because an extract filter removes rows for the app too (`data_apps.md`).

**Severity.** Warning if row-reduction estimate >30%. Note if 10-30%. Info if <10%.

**Fix path.** Data → [datasource] → Extract → Edit → Add [field] filter with the same value/range currently applied per sheet.

**Impact.** Estimate row reduction via `get-summary-data` count with vs. without the filter. Report the percent reduction.

## Refuse to Fabricate

If an optimization idea doesn't fit D1-D4 (e.g., custom SQL rewrites, materialized views, source-side denormalization), report "outside current audit scope; consult source-side optimization docs" and do not render it as a D1-D4 finding.

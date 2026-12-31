# Field check rules

## FC-01 — Map the request to evidence

Separate measures, dimensions, dates, population and grain. Match captions and internal field names within the intended logical table. Check types, formulas and parameters when available. Resolve duplicate captions before using them. Do not infer coverage from a dashboard export or a field name alone.

Use one exact status label per metric. Never substitute synonyms such as “Ready” or “Yes”. A blocking uncertainty takes precedence over a successful query.

- **Verified** — A successful read-only query tested the stated calculation at the requested grain and breakdowns. Say exactly what it tested, including any sample or time limit.
- **Metadata only** — Visible fields or a supported derivation appear sufficient. The requested calculation or grouping remains untested, even if a different query succeeded.
- **Needs clarification** — A business definition, identity, field choice or relationship could change the result. Name the decision.
- **Missing** — A required input has no match or defensible derivation in the accessible metadata inspected. State which input is needed.
- **Unable to verify** — Permissions, incomplete metadata or a tool failure prevent a conclusion. Do not treat a failed lookup, narrow search or empty result as proof of absence.

If the metadata read fails for the entire source, use **Unable to verify** for every requested metric and breakdown. Report what discovery confirmed, the reason the fields could not be checked and how to retry. A queryable flag or knowledge of a sample dataset cannot establish field availability. Ask any outstanding definition questions separately. For partial metadata, apply this rule only to affected requirements.

## FC-02 — Define the metric

A missing precomputed field may still be derivable. For a survey measure, require a recorded response or documented equivalent. Purchase behavior alone cannot establish satisfaction.

For retention, explicitly ask which customers enter the denominator, what counts as returning, and over which interval. For example, does a prior-month buyer count if they buy again this month in a different category or region? Respect the requested time grain. Clarify whether the cohort is all active buyers or first-time buyers. Check prior-period coverage and incomplete periods before reporting rates. Do not select a definition silently.

## FC-03 — Check identity and relationships

Require a stable identifier at the intended entity grain. Names can collide or change. A distinct count of labels measures distinct labels, even if every sampled label looks unique. Report the counted field as such everywhere, including summaries. An order key identifies an order, not a person.

Before suggesting a join, establish shared keys, grain and expected cardinality on both sides. A name plus a time bucket does not establish identity. Check for unmatched keys and row multiplication that could inflate totals. If evidence is missing, request a reliable key or mapping and describe what must be checked before combining sources. Never recommend joining on a key you have flagged as unreliable.

## FC-04 — Check aggregation and time grain

Match the date to the business event. State any assumption when order and shipment dates coexist. Keep year and month together for multi-year trends. Check whether a numeric field is a measure, identifier or bin. Inspect the calculation before aggregating it. For an overall profit margin, use the documented ratio of summed profit to summed sales when appropriate. Avoid averaging row percentages or summing a pre-aggregated ratio. Flag zero denominators and distinguish untested risks from observed problems. Separate cost or discount fields alone do not establish what profit includes.

## FC-05 — Validate only what the evidence supports

For metadata-only checks, inspect field definitions without querying values, including counts or samples. When data access is authorized and a check will resolve a material question, use `query-datasource` with the smallest relevant aggregate query, scoped filters and an explicit row limit. Avoid raw customer records. If the user requests a sample, label its scope. If authorization is unclear, offer a check first.

Compare the actual query fields, date function, dimensions and filters with each requested metric. Use the requested grain directly when possible. For a derived ratio, either query the ratio itself or compute it from aggregates at that exact grain and check the denominator. Retrieving the inputs alone does not verify the ratio.

For example, a request for monthly results by category and region needs a year-preserving month such as `TRUNC_MONTH`, category and region in the same query. A `YEAR` grouping or separate counts of categories and regions only support preliminary checks. If authorized and useful, run the matching aggregate query. Otherwise keep supported monthly metrics at **Metadata only** and state what is still untested.

Inspect errors, truncation and date coverage. Counts or date ranges alone do not validate a grouped metric. A queryable source does not guarantee a working calculation, reuse rights or freshness. Distinguish workbook modification time from data refresh time and observed date range.

## FC-06 — Reconcile the recommendation

Before replying, compare the table, verdict and next steps row by row.

1. Check that each status is in the FC-01 list and that unresolved blockers take precedence.
2. For each **Verified** claim, identify the matching successful query and result. Distinguish a tested sample from full coverage. If only a coarser grouping was tested, downgrade the supported metric to **Metadata only**. Do not remove a valid caveat to make a label fit.
3. Retain only claims supported by that evidence. State which requested checks remain open and reflect them in the verdict and next steps.

Read the verdict and proposed next steps against every warning. Do not call an estimate an exact count, imply that unavailable inputs were checked, or recommend a workaround that reintroduces a flagged risk. Separate work that can proceed from blocked metrics. Ask for the missing evidence or definition in plain language.

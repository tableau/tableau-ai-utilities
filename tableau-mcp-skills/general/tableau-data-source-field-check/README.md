# Tableau Data Source Field Check

Before building a dashboard, find out which metrics a Tableau data source can support, what remains untested and which business decisions could change the answer.

## Try it

- “Can I use the data source behind our sales workbook to track monthly profit margins by category and region? What should I watch for?”
- “Can our orders data support both a satisfaction score and a monthly customer retention rate? Check metadata only.”
- “Can I report delivery time by order month and shipping method? Please test a small aggregate sample.”

Provide the site or project if names are ambiguous. For an embedded source, include the workbook name.

## What to expect

The response identifies the selected source, maps each metric to its inputs and explains blockers. It separates metadata evidence from calculations actually tested. Expect a clarification question when different definitions would change the result.

For example, an orders source might support sales by month yet lack survey responses for customer satisfaction. Repeat purchase analysis may require a stable customer key and agreement on who counts as returning.

## How to read the result

| Status | Meaning |
| --- | --- |
| Verified | A successful query tested the calculation at the requested grain, with the specified breakdowns and filters. Check the stated sample scope. |
| Metadata only | The inputs appear sufficient, but the requested calculation or grouping remains untested. |
| Needs clarification | A business definition or field choice could change the result. |
| Missing | The inspected metadata lacks a required input or a supported way to derive it. |
| Unable to verify | Access, incomplete metadata or a tool error prevented a conclusion. |

## Requirements

Use a client that can read skill resources and a Tableau MCP connection with access to the intended source. Discovery uses `search-content` or `list-datasources`. For embedded sources, locate the workbook with `list-workbooks` or `search-content` and inspect it with `get-workbook`. Field checks use `get-datasource-metadata` and optional aggregate validation uses `query-datasource`. No Python or write access is required.

## Checks for reviewers

| Scenario | Expected behavior |
| --- | --- |
| Margin by calendar month across several years | Identify the event date, preserve year and month, and explain the ratio and zero-sales risk. |
| Orders with names but no customer key or survey data | Flag missing satisfaction inputs. Ask who counts as retained and over what period. Avoid joining on names. |
| Only distinct names were counted | Label the count as distinct names throughout. Keep supported but untested grouped metrics at Metadata only. |
| Two projects contain the same source name | Ask which source to use before inspecting fields. |
| The workbook is visible but field metadata access is denied | Mark all requested metrics and breakdowns Unable to verify. Explain the access issue and how to retry. Do not query values or label inputs Missing. |
| A monthly metric with only annual query results | Use Metadata only until the monthly calculation is tested with every requested breakdown. |
| Monthly sales and margin with only grouped sales verified | Rate each metric independently. Do not extend sales verification to margin. |
| Metadata only | Do not query values. |
| A standalone sales total or a request for a data dictionary | Leave the request to the appropriate query or documentation workflow. |

See [SKILL.md](SKILL.md) for the workflow and [field check rules](skill-expertise/field-checks.md) for statuses and decision criteria.

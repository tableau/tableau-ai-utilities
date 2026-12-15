# Tooltip Catalog (T1-T6)

Locked rule set for caption-and-tooltip-advisor. Every Audit finding cites one of these.

## Severity legend

- **FAIL.** Ships broken. Fix before stakeholder sees it.
- **NEEDS ATTENTION.** Works but reads badly. Fix in next revision.
- **PASS.** Reads well.

**Verdict mapping.** Any FAIL → "Ships broken". No FAIL but any NEEDS ATTENTION → "Needs attention". No findings → "Reads well" (never on a partial run).

**Where the text lives.** Tooltip templates, worksheet captions, worksheet titles and axis titles are in `get-xml` (`kind: worksheet`), read once per contained sheet. Only the dashboard title, dashboard text zones and the dashboard context caption are in `get-xml` (`kind: dashboard`).

## T1. Uninformative measure labels

**Severity.** NEEDS ATTENTION.

**Rule.** Axis labels, tooltip rows, or caption references of the form `SUM(X)`, `AVG(X)`, `COUNTD(X)`, `AGG(X)` left in the raw field format rather than rewritten to plain-language headers.

**Evidence signal.** `get-xml` (`kind: worksheet`) tooltip label text, caption text or axis title matches regex `(SUM|AVG|COUNTD?|MIN|MAX|MEDIAN|AGG)\\([^)]+\\)`. Check only literal label text, not inserted field tokens (a token like `<SUM(Sales)>` renders as the value).

**Rewrite pattern.**
- Executive: `SUM(Sales)` → `Total revenue`.
- Analyst: `SUM(Sales)` → `Sales total` (keep "sales" since the analyst audience knows the term).
- Operations: `SUM(Sales)` → `Sales this period`.
- External: `SUM(Sales)` → `Total sales for the window shown`.

**Desktop step.** Pick the one that matches the surface:
1. Axis title: right-click the axis → Edit Axis → in Axis Titles, clear Automatic and type the new title.
2. Tooltip label: Worksheet menu → Tooltip (or the Tooltip button on the Marks card) → retype the label text in front of the field token.
3. Everywhere the field appears: right-click the field in the Data pane → Rename.

## T2. Raw field names in tooltips

**Severity.** NEEDS ATTENTION.

**Rule.** The literal label text in a tooltip template (the words in front of an inserted field) is a raw technical field name or a default auto-label, so the viewer reads database names instead of plain words. Inserted field tokens (shown as `<Field>` in Edit Tooltip) render as values, not names, and are never flagged on their own. Aggregation syntax in a label (`SUM(Sales):`) is T1.

**Evidence signal.** `get-xml` (`kind: worksheet`) tooltip template label text that matches any of:
- snake_case or underscores: `^[A-Za-z0-9]+(_[A-Za-z0-9]+)+:?$` (e.g., `cust_nm:`)
- camelCase: contains `[a-z][A-Z]` (e.g., `orderDate:`)
- all caps of 4+ letters with no spaces (e.g., `ORDERDT:`)
- a default auto-label: `Number of Records`, `{Table} (Count)`, `Measure Names`, `Measure Values`

**Rewrite pattern.** Replace the label, keep the token: `cust_nm: <cust_nm>` → `Customer: <cust_nm>`; `order_dt: <order_dt>` → `Ordered on <order_dt>`; `Orders (Count): <Orders (Count)>` → `Orders: <Orders (Count)>`.

**Desktop step.** Worksheet menu → Tooltip (or the Tooltip button on the Marks card) → retype the label text; leave the field token in place.

## T3. Missing dashboard-level context caption

**Severity.** FAIL for External and C-suite audiences; NEEDS ATTENTION otherwise. "C-suite" means the Executive profile in `audience-voice-rules.md`.

**Rule.** The dashboard has no caption text explaining what it answers. External and C-suite (Executive) audiences cannot infer context from field names.

**Evidence signal.** `get-xml` (`kind: dashboard`) returns no caption zone, or the caption zone is empty, on the dashboard root.

**Rewrite pattern.** Compose a 1-2-sentence caption in audience voice: "This dashboard shows [measure] by [dimensions] for [time window]."

**Desktop step.** Dashboard menu → Show Title → Edit Title. Or add a Text zone to the top of the dashboard with the caption.

## T4. Missing worksheet caption on complex views

**Severity.** NEEDS ATTENTION.

**Rule.** A worksheet has 3 or more pills on Rows + Columns combined and no caption. Dense views need captions to orient the viewer.

**Evidence signal.** `get-xml` (`kind: worksheet`) pill count on Rows + Columns at or above 3 AND the worksheet caption is empty or absent. Not applicable to a data app sheet; not checked on a "content not readable" sheet (`data_apps.md`).

**Rewrite pattern.** 1 sentence naming what the chart shows structurally: "Revenue by region, broken out by product category, over the last 4 quarters."

**Desktop step.** Right-click the sheet → Caption → Show Caption. Then edit the caption text in the view.

## T5. Tooltip-field mismatch

**Severity.** NEEDS ATTENTION.

**Rule.** The tooltip template references a field that is no longer anywhere in the view: not on Rows, Columns, Filters or any Marks-card property (Color, Size, Label, Detail, Tooltip, Shape, Path). This is usually a stale reference left after the field was removed. Fields on the Tooltip shelf are an intentional, standard way to add hover context and are never flagged.

**Evidence signal.** `get-xml` (`kind: worksheet`): tooltip-template field references vs. every field used in the sheet, including the Tooltip shelf. Flag only references with no match. Not applicable to a data app sheet (no shelf fields to compare); not checked on a "content not readable" sheet (`data_apps.md`).

**Rewrite pattern.** Either (a) remove the stale reference from the tooltip, or (b) put the field back on the Tooltip shelf if the author still wants it in the hover.

**Desktop step.** Worksheet menu → Tooltip (or the Tooltip button on the Marks card) → delete the stale field reference. Or drag the field onto Tooltip on the Marks card to include it on purpose.

## T6. Placeholder text

**Severity.** FAIL.

**Rule.** Any of the following literal strings appear in dashboard, worksheet, or text-object text:
- "Insert title here"
- "Double-click to edit"
- "Click to add text"
- Default sheet names: `Sheet \\d+`, `Dashboard \\d+`, `Story \\d+`
- "TODO," "TBD," "FIXME," "placeholder"

**Evidence signal.** Dashboard title, caption or text-zone text from `get-xml` (`kind: dashboard`), and worksheet title or caption text from `get-xml` (`kind: worksheet`), matches any of the above (case-insensitive).

**Rewrite pattern.** Replace with real content in audience voice. If the author truly intends an empty slot, hide the title zone instead of leaving placeholder text.

**Desktop step.** Click the title → Edit Title → type real text. Or right-click → Hide Title.

## Rule interactions

- T1 and T2 often fire together on the same tooltip. Rewrite in one pass.
- T3 and T4 are distinct: T3 is dashboard-level, T4 is worksheet-level. Both can fire on the same dashboard.
- T5 can mask T4: if a worksheet has pills only on Marks card (not Rows/Columns), T4 may pass trivially while T5 catches real issues.
- T6 overrides everything else: if placeholder text is present, that is the headline finding regardless of other T-rules.

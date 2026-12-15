# XML Extraction Patterns

Where each text category lives in a Tableau `.twb` or `.twbx` file. The same locations apply to the whole-workbook `get-xml` (`kind: none`) read (the SKILL.md Step 3 default), to per-sheet reads, and to disk parsing when Tier 1 fails.

## File structure primer

- A `.twb` is raw XML.
- A `.twbx` is a ZIP archive. Inside it, the `.twb` lives at the root (name matches the file, extension `.twb`). Unzip first, then parse.

To unzip a `.twbx` from bash:
```
unzip -q workbook.twbx -d unpacked/
```

The `.twb` is at `unpacked/<workbook-name>.twb`.

## Text category → XML location

| Category | XPath-equivalent | Attribute or child |
|---|---|---|
| Worksheet title | `//worksheet[@name='X']/layout-options/title/formatted-text/run` | text() of `<run>` |
| Worksheet caption | `//worksheet[@name='X']/layout-options/caption/formatted-text/run` | text() of `<run>` |
| Dashboard title | `//dashboard[@name='X']/layout-options/title/formatted-text/run` | text() of `<run>` |
| Dashboard text object | `//dashboard[@name='X']//zone[@type-v2='text' or @type='text']/formatted-text/run` | text() of `<run>` (current versions write `type-v2='text'`; older files write `type='text'`) |
| Tooltip text | `//worksheet[@name='X']//pane/customized-tooltip/formatted-text/run` | text() of `<run>` (custom tooltips are stored per pane under `customized-tooltip`) |
| Annotation text | `//worksheet[@name='X']//annotation/formatted-text/run` | text() of `<run>` |
| Field alias (column rename) | `//datasource//column[@caption]` | `@caption` attribute |
| Member alias (renamed dimension value) | `//datasource//column/aliases/alias` | `@value` attribute (the displayed label; `@key` is the original value and is not user-facing) |
| Calc name | `//datasource//column[calculation][@caption]` | `@caption` attribute (calcs carry a child `<calculation>` element, not a `calculation` attribute) |
| Parameter display name | `//datasource[@name='Parameters']//column[@caption]` | `@caption` attribute |
| Parameter value labels | `//datasource[@name='Parameters']//column/members/member[@alias]` | `@alias` attribute (members without `@alias` display their `@value`, which is data, not authored copy) |

## Formatted-text quirks

- Text runs are frequently split across multiple `<run>` elements when the user applied formatting mid-string. Concatenate all sibling `<run>` text content in document order to reconstruct the visible string.
- Trailing `<run/>` with no text content is common; ignore.
- `<run>` may contain HTML entities (`&amp;`, `&lt;`, `&#8217;`). Decode before running the dictionary check.
- Curly quotes are stored as their literal Unicode characters, not as entities. Preserve them for the typography drift check.

## Field aliases specifically

The `<column>` element inside a datasource has two relevant attributes:

- `name` — the internal Tableau name, wrapped in brackets (e.g., `[Customer Segment]`). NOT user-facing.
- `caption` — the user-facing rename. This is what to check.

Only `caption` is stakeholder-visible. Skip `name`.

Member aliases are separate from the column rename: a `<column>` may contain `<aliases><alias key='...' value='...'/></aliases>`, where `@value` is the label shown in the view for the original value `@key`. Check `@value`; skip `@key`.

## Dashboard-bound worksheet detection

Sheets that are placed on any dashboard are "dashboard-bound." These are the sheets where `get-xml` (`kind: worksheet`) documented as flaky. Detect them by:

```
//dashboard//zone[@name] → the @name values are the dashboard-bound sheets
```

When Tier 1 fails, you can predict this list up front and go straight to Tier 2 for those sheets.

## What NOT to extract

- `<column name="...">` — internal names, not user-visible
- `<column-instance>` `@caption` fields that duplicate a parent column's caption already checked — do not double-count
- Field/column **descriptions** (the `desc` child element on a `<column>`, shown in the Data pane hover, not a category in Step 1) — never scan or report on these, even though they contain natural-language text
- Anything inside `<style>` blocks — formatting metadata
- `<repository-location>` — server paths
- `<connection>` blocks — connection strings, credentials, paths
- Any element under `<preferences>` — user prefs, not workbook content

## Two-tier decision logic

```
Default: try get-xml(kind=none) once (whole workbook).
  If it succeeds: extract every category from it; skip the per-sheet loop below.
  If it fails, times out or is truncated: run the per-sheet loop below.

For each worksheet W in inventory:
  If W is dashboard-bound:
    Try get-xml(kind=worksheet, sheetId=W)
    If fails:
      Add W to "needs disk fallback" list
    Else:
      Extract text via XML tool response
  Else (standalone):
    Use get-xml(kind=worksheet, sheetId=W). This path is reliable.

For each dashboard D in inventory:
  Try get-xml(kind=dashboard, sheetId=D)
  If fails:
    Add D to "needs disk fallback" list

If "needs disk fallback" list is non-empty:
  If get-xml(kind=none) was not tried yet: try it once and take those entries from it.
  If still non-empty: ask user for .twb or .twbx file path (once).
  If provided: unzip if needed, parse XML directly for all entries in the list.
  If not provided: mark all entries as "Not Scanned" in the report.
```

## Encoding

Tableau writes UTF-8. When reading from disk, open with `encoding='utf-8'`. Some older workbooks use `utf-8-sig` (BOM). If UTF-8 fails, retry with `utf-8-sig` before giving up.

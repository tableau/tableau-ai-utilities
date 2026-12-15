# Drift Catalog (Locked, 7 Drift Types)

Every finding cites one of these rule IDs. No fabricated rules; no severity reassignment; no drift type outside this catalog.

## Severity Baselines

Every drift type has a locked severity baseline. Cross-DS drift follows HC#12 (see the Cross-DS rule below); within-DS drift follows the tier assigned below. No rule in this catalog produces Blocking.

## Where Format Strings Live

- **Explicit override (per worksheet).** A number format set on a field in a worksheet is stored in that worksheet's style rules as a `<format attr='text-format' field='...' value='...'/>` entry. Match the entry's `field` to the placement's pill.
- **Inherited default.** A placement with no `text-format` entry for its field inherits the field's default format, the `default-format` attribute on the field's `<column>` in the datasource XML (Automatic if absent).
- **Number format prefixes.** The `value` starts with a type letter: `c` currency, `n` number, `p` percentage (for example `c"$"#,##0.00;("$"#,##0.00)`, `n#,##0`, `p0.0%`). Read the currency symbol from the quoted text after `c`; decimals, separator and the negative section (after `;`) from the pattern. Any other prefix, or a value these rules can't read, is recorded raw and marked `unparsed` (SKILL.md Error Handling).

| Rule ID | Drift Type | Baseline Severity |
|---|---|---|
| F-CURRENCY-01 | Currency-Symbol Mismatch | Warning |
| F-DECIMAL-02 | Decimal-Places Mismatch | Warning |
| F-DATE-03 | Date-Format Mismatch | Warning |
| F-SEPARATOR-04 | Thousands-Separator Mismatch | Warning |
| F-FONT-FAMILY-05 | Font-Family Drift | Info |
| F-FONT-SIZE-06 | Font-Size Drift | Info |
| F-NEGATIVE-07 | Negative-Number-Treatment Drift | Warning |

## F-CURRENCY-01 Currency-Symbol Mismatch

**Check:** every measure placement within the same data source that carries a currency-formatted format string uses the same currency symbol AND the same currency-format convention (Currency (Standard) vs Currency (Custom)).

**Signals evaluated:**

- Extract the format string from the worksheet's `text-format` style-rule value for the measure placement (or the inherited `default-format`; see Where Format Strings Live).
- Detect the currency symbol from a `c`-prefixed value's quoted text, or at the start or end of the pattern (`$`, `€`, `£`, `¥`, `CHF`, `kr`, etc.). A `n`- or `p`-prefixed value is plain-number or percentage formatting.
- Compare against the baseline currency symbol for that measure within the DS (baseline per HC#11).

**Fires when:** two or more placements of the same measure within the same DS use different currency symbols, OR one placement is currency-formatted and another is plain-number for the same measure.

**Cross-DS behavior:** different currency symbols across DS boundaries follow HC#12: Info with rationale text, Warning without. Multi-currency reporting is legitimate.

**Severity:** Warning within DS. Cross-DS per HC#12.

**Desktop fix:** right-click the field on the affected worksheet > Format > Numbers > Currency (Custom) > match the baseline symbol.

## F-DECIMAL-02 Decimal-Places Mismatch

**Check:** every measure placement within the same DS uses the same decimal-place count for the same measure.

**Signals evaluated:**

- Extract decimal-place count from the format string (e.g., `#,##0` = 0, `#,##0.00` = 2, `#,##0.0` = 1).
- Compare against the baseline decimal count for that measure within the DS.

**Fires when:** two or more placements of the same measure within the same DS use different decimal-place counts.

**Severity:** Warning within DS. Cross-DS per HC#12.

**Desktop fix:** right-click the field on the affected worksheet > Format > Numbers > adjust decimal places.

## F-DATE-03 Date-Format Mismatch

**Check:** every date-pill placement of the same date field at the same date level uses the same date-format string.

**Signals evaluated:**

- Extract date-format string from worksheet XML for each date pill.
- Group date pills by field AND date level (the pill's date part or truncation, such as YEAR, QUARTER, MONTH, or exact date, read from the pill's derivation in the worksheet XML). A YEAR pill showing `2024` and an exact-date pill showing `1/15/2024` are different levels, not drift.
- Compare only within the same field and level, against that group's baseline (HC#11) within the DS.

**Fires when:** two or more date-pill placements of the same date field at the same level use different format strings (MM/DD/YYYY vs DD-MMM-YYYY vs YYYY-MM-DD).

**Severity:** Warning within DS. Cross-DS per HC#12 (legitimate for multi-region reporting when rationale text exists).

**Desktop fix:** right-click the date pill on the affected worksheet > Format > Dates > match the baseline pattern.

## F-SEPARATOR-04 Thousands-Separator Mismatch

**Check:** every measure placement within the same DS uses the same thousands-separator convention.

**Signals evaluated:**

- Extract separator character from the format string (`,` = 1,234, `.` = 1.234, space = 1 234, none = 1234).
- Compare against the baseline separator for that measure within the DS.

**Fires when:** two or more placements of the same measure within the same DS use different thousands separators, OR one placement uses a separator and another does not.

**Severity:** Warning within DS. Cross-DS per HC#12.

**Desktop fix:** right-click the field on the affected worksheet > Format > Numbers > Currency (Custom) > match the baseline separator convention.

## F-FONT-FAMILY-05 Font-Family Drift

**Check:** every text element within a workbook-scope element category (worksheet titles, axis labels, tooltip labels, dashboard text objects) uses the same font family.

**Signals evaluated:**

- Extract font-family declaration from worksheet or dashboard XML for each text element.
- Group text elements by category (title, axis, tooltip, dashboard-text).
- Compare within each category against the baseline font family (HC#11).

**Fires when:** two or more text elements within the same category use different font families.

**Severity:** Info by default (fonts are often intentional per design system). Upgrades to Warning when the drift is undocumented AND a dashboard title, dashboard text object or worksheet caption references a design system that specifies one font (Tableau dashboards have no caption).

**Desktop fix:** right-click the text element > Format > Font > select the baseline family.

## F-FONT-SIZE-06 Font-Size Drift

**Check:** every text element within a workbook-scope element category uses the same font size.

**Signals evaluated:**

- Extract font-size declaration from worksheet or dashboard XML.
- Group by category (title, axis, tooltip, dashboard-text).
- Compare within each category against the baseline size.

**Fires when:** two or more text elements within the same category use different font sizes.

**Severity:** Info by default. Upgrades to Warning when the drift is greater than 4 points (e.g., 9pt vs 14pt in tooltip labels) OR the drift affects axis labels specifically (axis-label size drift breaks visual hierarchy).

**Desktop fix:** right-click the text element > Format > Font > size > adjust to baseline.

## F-NEGATIVE-07 Negative-Number-Treatment Drift

**Check:** every measure placement of the same measure within the same DS uses the same negative-number treatment.

**Signals evaluated:**

- Extract negative-number treatment from the negative section of the format string (after the `;`): parentheses `(1,234)` or minus-sign `-1,234`. Color is not part of a Tableau number format, so it is never a treatment here.
- Compare against the baseline for that measure within the DS.

**Fires when:** two or more placements of the same measure within the same DS use different negative-number treatments.

**Severity:** Warning within DS. Cross-DS per HC#12.

**Desktop fix:** right-click the field > Format > Numbers > Currency (Custom) > negative-number panel > match baseline.

## Inherited vs. Explicit Format Strings

A placement with no explicit format override inherits the field's default format string. An inherited default is not a divergent value — do not compare it against an explicit override as if both were authored choices. Before firing any of F-CURRENCY-01, F-DECIMAL-02, F-DATE-03, F-SEPARATOR-04, or F-NEGATIVE-07 on a given pair of placements, confirm at least one of the differing values is an explicit override (a `text-format` style-rule entry for that field on that specific worksheet; see Where Format Strings Live). If a placement has no explicit override, record it as `inherited_default` in the finding's `differing_format_strings` list rather than treating it as a competing baseline candidate, and do not let it become the HC#11 baseline over a placement with an explicit override.

## Cross-DS Rule (HC#12)

For F-CURRENCY-01, F-DECIMAL-02, F-DATE-03, F-SEPARATOR-04, and F-NEGATIVE-07, one rule applies: a cross-DS difference is **Info** when the workbook contains rationale text, and **Warning** when it doesn't. Rationale text is a worksheet caption, dashboard title or dashboard text object that explains the difference (for example "figures in local currency", or a currency or region label). Multi-currency, multi-region, or multi-locale reporting produces legitimate cross-DS format differences; the finding is still listed so the user can confirm it.

## Sentinel Discipline

If a check cannot run (e.g., `get-xml` (`kind: worksheet`) fails on a dashboard-bound sheet, or `search-workbook-fields` fails), record the affected placements as `"unscanned"` with a rationale in the notes field. Never silently omit a placement. Data app sheets are different: their number and date rules are not applicable, not unscanned (`data_apps.md`).

## Refuse to Fabricate

Every finding cites one of the 7 rule IDs. Never invent a rule. Never reassign severity. Never mark a check "passed" without evaluating its signals against the baseline. Never establish a synthetic baseline; every baseline is an observed format or a user-named standard, chosen per HC#11.

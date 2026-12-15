# Question Classification

Maps author's natural-language what-if question to the right W-mechanism (W1-W6) or the honest-limitation path (parameter-only).

## Classification rules

Check the question against every rule and collect all rules that match. If exactly one rule matches, use it. If 2 or more match, ask the locked clarifier in "Ambiguous questions" and classify on the answer. If none match, use "Non-standard questions". Rule 6's "if" plus formula-shape signal is a fallback: it counts only when no other rule matches (almost every what-if contains "if"); Rule 6's phrase signals always count.

### Rule 1. Single-value reference

**Match signals (locked exact-match list, case-insensitive).** "line," "target," "mark," "break-even," "breakeven," "threshold," "benchmark," "goal."

**Example.** "Add a line at $1M so I can see which months hit target."

**Classification.** W1 reference line.

### Rule 2. Range reference

**Match signals (locked exact-match list, case-insensitive).** "band," "range," "zone," "corridor," "between," "tolerance."

**Example.** "Shade the forecast corridor on the trend."

**Classification.** W2 reference band.

### Rule 3. Projection or extension

**Match signals (locked exact-match list, case-insensitive).** "project," "extend," "extended," "where will this be," "if we keep going," "at this rate," "at the current rate."

**Example.** "Project this sales trend out six months."

**Classification.** W3 trend line extension. Always flag as projection, not prediction (HC-6).

### Rule 4. Membership-shift

**Match signals (locked exact-match list, case-insensitive).** "who would be in," "which would move to," "members of," "top-n if," "cutoff," "move into," "fall below," "fall out of."

**Example.** "Which accounts would move into the top-20 if they grew 15%."

**Classification.** W4 set-based scenario.

### Rule 5. Side-by-side overlay

**Match signals (locked exact-match list, case-insensitive).** "overlay," "compare to," "actual vs," "side by side," "on the same chart as."

**Example.** "Overlay actual sales vs. sales if we grew 10%." ("Show actual revenue vs. what revenue would be at target" also matches Rule 1 "target", so it gets the W1 or W5 clarifier.)

**Classification.** W5 dual-axis overlay.

### Rule 6. Baked-in hypothetical as a reusable field

**Match signals (locked exact-match list, case-insensitive).** "a field for," "a calc for," "a measure that," "add it to the data," "create a calc," "create a field." Also matches the word "if" co-occurring with a formula shape ("if every customer spent 20% more").

**Example.** "Revenue if every customer spent 20% more."

**Classification.** W6 scenario calc. Handed off to calc-writer.

### Rule 7. Parameter-authoring-required (honest limitation)

**Match signals (locked exact-match list, case-insensitive).** "slider," "dropdown," "let the user pick," "when i change the input," "interactive scenario," "user-selected value," "let the user choose."

**Example.** "Let the user pick a growth rate from 0 to 50% and update the chart."

**Classification.** Parameter-only. Offer the parameter route as an option (HC-3): the manual Desktop parameter path, or the built-in authoring skill (`tableau-desktop-authoring`), which can create the parameter after the author confirms but cannot change its value afterward. Also offer a fixed-value W1-W6 fallback if one fits.

### Rule 8. Monte Carlo or probabilistic

**Match signals (locked exact-match list, case-insensitive).** "simulate," "probability," "distribution of outcomes," "monte carlo," "random."

**Example.** "Simulate revenue outcomes for churn from 5 to 15%." (With "between", it also matches Rule 2 and gets the W2 or simulation clarifier.)

**Classification.** Out of scope. Emit honest-limitation verdict. Recommend external modeling (R, Python, Excel) and import results back into Tableau.

### Rule 9. Causality or prediction (not supported)

**Match signals (locked exact-match list, case-insensitive).** "cause," "predict," "forecast with," "confidence," "machine learning prediction."

**Example.** "Predict next quarter's revenue with 95% confidence."

**Classification.** Out of scope. The skill does not support predictive modeling. Recommend proper forecasting tools (Tableau's built-in Forecast feature via Analytics pane is close but should be flagged with its own uncertainty bounds).

## Ambiguous questions

When the author's question matches two or more rules:

1. Ask one clarifying question using the locked wording below, so the same ambiguous question always gets the same clarifier.
2. Classify based on the answer.
3. Do not pick for the author.

**Locked clarifier.** Two rules: "Do you want {A} ({label A}), or {B} ({label B})?" Three or more: "Do you want {A} ({label A}), {B} ({label B}), or {C} ({label C})?" List the matched rules in rule-number order, using these locked phrases:

| Rule | Phrase | Label |
|---|---|---|
| 1 | a line at a specific value | W1 |
| 2 | a shaded band between two values | W2 |
| 3 | the current trend projected forward | W3 |
| 4 | a comparison of which members would move in or out of a group | W4 |
| 5 | actual and hypothetical side by side on the same chart | W5 |
| 6 | a reusable calculated field with the hypothetical built in | W6 |
| 7 | a value the viewer can change themselves | needs a parameter |
| 8 | a simulation of many possible outcomes | out of scope |
| 9 | a statistical prediction with confidence bounds | Tableau Forecast |

Example (Rules 1 and 3): "Do you want a line at a specific value (W1), or the current trend projected forward (W3)?"

## Non-standard questions

If the question doesn't match any rule and isn't obviously parameter-only, Monte Carlo, or predictive, state the skill cannot classify it in-scope and ask the author to rephrase or declare the mechanism manually.

Example response: "I cannot map this question to a mechanism in my catalog. Could you tell me more specifically what you want to see on the chart? For example: a line at a value, a band showing a range, a projection extending the trend, or an overlay comparing two scenarios."

## Examples by classification

| Author's question | Classification | Reasoning |
|---|---|---|
| "Add a $1M target line" | W1 | Single value, "line" |
| "Shade the 25th-75th percentile" | W2 | Range, "shade" |
| "Where will revenue be in a year" | W3 | Projection, "where will" |
| "Who moves into the top-10 if they grow 20%" | W4 | Membership, "moves into" |
| "Overlay a 10% lift on actuals" | W5 | Overlay, "overlay" |
| "Overlay target on actuals" | W1 or W5 (clarifier) | "target" (Rule 1) and "overlay" (Rule 5) both match |
| "Create a calc for revenue +20%" | W6 | Baked-in field, "create a calc" |
| "Let the user choose growth 0-50%" | Parameter-only | Slider / user choice |
| "Simulate outcomes with random churn" | Out of scope | Monte Carlo |
| "Predict Q4 at 95% confidence" | Out of scope | Statistical prediction |

## Audience note

The question classification is audience-agnostic. The author's audience shapes nothing in the W-mechanism choice. (Compare: stakeholder-translator and caption-and-tooltip-advisor are audience-aware; what-if-advisor is not.)

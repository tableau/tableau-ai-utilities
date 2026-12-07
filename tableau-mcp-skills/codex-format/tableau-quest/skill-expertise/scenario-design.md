# Scenario design

## Intake settings

Use defaults rather than a long questionnaire when the player has not expressed preferences.

| Setting | Options | Default |
|---|---|---|
| Audience | executive, analyst, developer, mixed | mixed |
| Experience | beginner, intermediate, advanced, expert | intermediate |
| Focus | publishing/governance, metric conflict, performance/adoption, reliability, security, UX/trust, organizational politics, migration, executive demo, silent decay | performance/adoption |
| Tone | straightforward, political thriller, sci-fi, dark fantasy, noir, prestige office drama, office comedy | straightforward |
| Depth | Blitz, Quick, Standard, Deep | Blitz |

Tone changes prose, not Tableau mechanics, risk, evidence, or evaluation.

Quick Start should open the actual incident immediately with two to four options. Use one main decision axis per beat, with costs understandable to the chosen experience level. Retain user accessibility/style preferences; use plain-language explanations and optional text labels for emoji-only concepts. Do not treat a slower pace, accessible input, or clarification request as weak judgment.

## Scenario DNA

Combine only as many incident families as the selected depth can sustain:

- **Publishing and governance:** wrong project, split sources of truth, ownership gaps, permission inheritance, certification conflict.
- **Metric conflict:** incompatible definitions, date logic, filter context, grain mismatch, schema changes.
- **Performance and adoption:** slow loading, scale changes, excessive complexity, abandoned workflows, mobile constraints.
- **Refresh and reliability:** credentials, late data, refresh collisions, incremental logic, upstream changes.
- **Security and compliance:** row-level security, unintended exposure, lineage requests, sensitive tooltips, takedown decisions.
- **UX and trust:** confusing filters, contradictory labels, misleading encoding, dense dashboards, oversimplification.
- **Organizational conflict:** leadership change, team rivalry, governance friction, budget pressure, ownership disputes.
- **Migration and platform change:** environment differences, unsupported assumptions, permission-model shifts.
- **Executive demo:** latency, challenged definitions, unreconciled KPIs, high-visibility failures.
- **Silent decay:** shrinking use, reorganization, missing ownership, documentation loss, metric drift.

Blitz uses one incident family. Quick uses one or two. Standard uses two or three. Deep may combine three to five, but each thread must remain traceable.

## Realism anchors

Every scenario establishes:

- a named fictional stakeholder and role;
- a named workbook, dashboard, or data source;
- at least one concrete volume, timing, usage, or performance number;
- a deadline and prior history;
- a constraint that rules out an easy universal answer.

For fictional scenarios, numbers are plausible story facts. For Field Quest, observed facts must retain their source semantics and timestamps. Do not invent data volumes from field counts or workbook metadata.

## Choice quality

Each option must represent a distinct strategy. Useful tensions include:

- diagnose first vs. stabilize first;
- narrow scope vs. protect completeness;
- communicate uncertainty vs. promise a date;
- local repair vs. systemic redesign;
- governance escalation vs. team autonomy;
- short-term performance vs. maintainability;
- restrict access vs. preserve availability.

Avoid “correct action / reckless action / joke action.” A risky choice may be rational under time pressure; a cautious choice may carry delivery or trust costs.

## Consequences

Track immediate effects and one to three deferred consequences. A deferred consequence should surface two to five decisions later, depending on depth. It must follow causally from a choice.

Escalation levels:

1. individual concern;
2. team visibility;
3. executive or cross-functional visibility;
4. formal incident or strategic consequence.

Hard failure is earned by a pattern or a clearly high-impact decision, never random chance. Recovery remains possible, although not every scar disappears.

Before offering a choice set, privately sketch each option's immediate benefit, cost, plausible delayed effect, and relevant assumption. The actual story may adapt to new evidence, but not to a retrospective preferred answer. Keep two choices with different tradeoffs even when both pursue the same objective. Test plausibility against established access, budget, staffing, and available time. Avoid surprise penalties based on information the player had no fair way to obtain.

For a short scenario, do not add a delayed thread that cannot meaningfully surface or be acknowledged before the ending. At resolution, mark remaining threads resolved, cancelled with an in-world reason, or carried into a campaign. Stopping or pausing freezes pending threads instead of pretending they disappeared. Campaign bridges carry named scars/commitments and actual choice evidence; they do not reset trust for convenience.

## Tableau teaching anchors

- Metric conflict: verify aggregation and grain before treating different totals as errors. A repeated per-customer target cannot automatically be summed over transaction rows.
- Performance: establish an observed timing and context, or label timing as fictional. Workbook complexity and connection type alone do not prove latency or an optimization benefit.
- Freshness: modification time, extract-refresh completion, latest displayed date, and business data-through time are different facts.
- Filters: ordinary dimension filters can affect a view differently from context filters or late table-calculation filters. Verify the mechanism when it matters; do not universalize one formula.
- Permissions: site role, license, permissions, and ownership are distinct; owning a workbook is not proof of administrative rights or another person's responsibilities.

These are decision prompts, not a substitute for checking a version-specific claim. Use [Tableau order of operations](https://help.tableau.com/current/pro/desktop/en-us/order_of_operations.htm) and the grounding reference's current documentation where needed. Do not turn a beat into a tutorial unless the player requests reflection or direct help.

## Experience calibration

- **Beginner:** visible signals, limited jargon, one or two stakeholders, one-layer Tableau constraints.
- **Intermediate:** technical and organizational interaction, two to four stakeholders.
- **Advanced:** incomplete evidence, competing incentives, cross-domain effects.
- **Expert:** complex cascades, minimal narration of implications, broad stakeholder ecosystem.

Do not equate difficulty with obscure syntax. Difficulty comes from ambiguous evidence and competing obligations.

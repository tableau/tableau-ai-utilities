# Tableau Studio Agent: Known Limitations

Comprehensive reference of confirmed platform constraints. Every item below was verified through live testing (July through August 2026), not assumed from documentation. This informs what this skill (and any Desktop skill) can and cannot do.

***

## Dashboard Assembly

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| No zone-move/reparent command | Sheets can only be appended via default auto-tiling. No control over specific placement, columns, or rows. | Provide manual Desktop instructions with ASCII wireframes. |
| No view-fit command | Cannot set Standard / Fit Width / Fit Height / Entire View programmatically. | Give recommendations by chart type with exact menu paths (right-click sheet on dashboard > Fit > [value]). |
| Canvas size only through dashboard XML | No dedicated command. Setting a fixed size in the dashboard XML and applying it worked on 2026-12-03 (read back correctly), but this skill is read-only. The current size is readable with `get-xml` (`kind: dashboard`). | Manual instruction: Dashboard > Size > Fixed > [dimensions], or the agent can set it through the dashboard XML with a read-back (route documented in Viz Planner) on the user's yes. |
| Screenshots of the Desktop window only | `capture-window-screenshot` shows what's on screen, so obvious spacing or clipping problems are visible. Subtle contrast, other states (hover, selections, filters) and anything off screen aren't. | Use a screenshot spot check, and still ask the user to verify visual results. |
| Raw dashboard XML is not a safe workaround | `get-xml` with no kind (whole workbook), `apply-workbook` and `apply-dashboard` are available, but dashboard applies can silently drop containers, headers and zone names, and there's a documented hard-crash risk that can wipe the workbook. | Don't build or rearrange dashboards through XML. Give step-by-step Studio instructions instead. (The single allowed exception, in Viz Planner only, is a size-only canvas edit confirmed by read-back.) |

**Result:** All dashboard assembly is instructions-only, with no exception for even simple "just place these existing sheets" requests.

***

## Object Lifecycle Gaps

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| No delete-field / delete-calc command | Any diagnostic or scratch calc created is permanent unless the user deletes it manually. | State upfront before creating anything; get user approval. |
| Filters shelf placement only through worksheet XML | `add-field` has no Filters target. Editing and applying the worksheet XML places a filter (confirmed 2026-12-03), but this skill is read-only and never does it. | Send the fix to Worksheet Builder, or give a manual drag instruction. |
| Context promotion only through worksheet XML | Setting `context='true'` on a filter in the worksheet XML works (confirmed 2026-12-03); this read-only skill doesn't apply it. Context status is readable with `get-xml` (`kind: worksheet`). | Send the fix to Worksheet Builder, or give a manual right-click instruction. |
| Sets invisible to field-resolution and shelf-placement tools | `resolve-field` and `list-available-fields` don't surface sets regardless of how they were created. Unreliable for automated use. | Prefer calculated fields; manual set-creation instructions when sets are truly needed. |
| `author-parameter` no longer crashes on Windows | The old `spawn ps ENOENT` failure didn't recur on Desktop 2026.3.1 (2026-12-03). This read-only skill still never calls it. | Send parameter creation to Worksheet Builder, or give exact Desktop instructions. |
| `author-set` in top-n mode produces broken sets | Set can be broken even in the native Desktop UI, not just unverifiable. | Route to a RANK-based calc workaround instead. |
| No COUNT/COUNTD binding onto dimensions via chart templates | `bind-template` cannot produce COUNTD(Dimension). | Author a SUM(1) helper calc and use SUM instead. |
| Dual-axis merge not programmable | Requires one manual Desktop click even when everything else is automated. | Provide click instruction: right-click right axis > Synchronize Axis. |

***

## Reliability Gaps

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| `get-xml` (`kind: worksheet`) on dashboard-bound sheets (no longer reproduces) | Earlier tests saw repeated 500/operation-failed errors on sheets placed on a dashboard; the 2026-12-03 re-test on Desktop 2026.3.1 did not reproduce them. | Call it on every sheet, including dashboard-bound ones. Keep the fallback: if a call fails, retry once, then use field-usage inference and note "not checked" for that sheet. |
| One-shot template build-and-apply causes calc corruption | Confirmed across 3 independent test runs on datasources with parameter-referencing calcs. Corruption is invisible to formula-text readback (formula reads back unchanged while live behavior is broken). | Hard-stop: never call worksheet-shelf-mutating tools on datasources with parameter-referencing calcs. |
| Whole-workbook preflight validation returns cached errors | Can produce a static error list unrelated to what's being built. A KPI bound to an unrelated datasource produced errors referencing fields from a different datasource. | Test against an unrelated datasource before concluding workbook corruption. Suspected validator bug. |
| `apply-worksheet` intermittently flaky | Can hang behind a blocked Desktop dialog, not just fail cleanly. | Use one-shot builds (`bind-template` with `auto_apply: true`) as default; batch as fallback. Check for blocking modal if call hangs. |

***

## Interaction / Behavioral Testing

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| No tool sets an existing parameter's value | Cannot empirically trigger or verify parameter-driven behavior. `author-parameter` is create-only and errors on existing captions ("caption collision"). | Detect wiring structurally ("parameter referenced in calc on shelf"). Report "cannot verify, manual check required." |
| No tool simulates mark selection | Filter actions and set actions fire on mark selection, which cannot be programmatically triggered. | Detect that filter/set action sources and targets exist. Cannot verify they respond. Manual click instructions. |
| Dynamic zone visibility: detection-only | Can spot candidate boolean parameter/calc by name pattern. Cannot confirm zone binding or trigger toggle. | Report "candidate detected" with low confidence. Manual verification via Layout pane. |
| No action-configuration read | Cannot see which sheets a filter action targets or which fields are mapped. | Report symptoms ("Sheet X did not respond") not root cause. Append probable causes from known-patterns table. |

***

## Environment-Wide

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| Blocking modal dialogs during operations | Tableau Studio shows modal popups during many agent operations (worksheet creation, field placement, calc authoring, template binding) that must be manually dismissed. Cosmetic only (not failures), but disruptive. Cannot be suppressed. | Skill instructions note that users should expect to dismiss popups. If a tool call hangs, ask user to check Desktop for a blocking dialog. |
| No REST API access | Anything requiring Server/Cloud site-wide operations is out of scope: governance scans, Pulse, published-datasource content search, permissions, refresh schedules. | Desktop-only scope. Post-publish items are reminder checklists, not tool-verified findings. |
| No document-conversion tool | Output files limited to `.txt` and `.md`. Cannot produce `.docx`, `.pdf`, or `.pptx`. | Write markdown/text output. User can convert if needed. |

## Data Apps and Extensions

| Limitation | Impact | Workaround |
|-----------|--------|------------|
| Data app and viz extension sheets have no shelf content | Shelf-based checks (field usage, mark count, FIXED LOD context) can't read them, so they look empty. | Detect them first (`data_apps.md`), skip those checks for them, and report a data app Note. Never call them empty or unused. |
| Extensions render only after publish | No Desktop tool can show how an app will look on Tableau Cloud. Packaged extensions are a Cloud beta (as of 2026-12-15) and don't work on Tableau Server. | Give the manual publish checks: browser check after publishing, site admin allow-list, viewer data access. |

***

## Implications for This Skill (Publish Readiness)

Given the above, this skill:

1. **Cannot verify any interactivity** (filter actions, parameter behavior, set actions, dynamic zones). These are user-verified reminder items only.
2. **Can't verify formatting from data** (colors, fonts, tooltips, borders, chart labels, axis visibility). A `capture-window-screenshot` spot check catches obvious problems; the rest still needs human eyes.
3. **Cannot test performance empirically** (no timing, no Performance Recorder access). Performance checks detect known risk patterns from structure, not measured load times.
4. **Cannot inspect most filter configuration** (scope, "Only Relevant Values", "Show Apply Button"). Context filter status is readable from `get-xml` (`kind: worksheet`) as the filter's `context` attribute; other filter checks are limited to field/count detection.
5. **Doesn't check dashboard layout** (container structure, zone positions, sizing). It calls `get-xml` (`kind: dashboard`) only to count filter cards per dashboard; layout and size checks belong to Dashboard Preflight. Canvas size can be read and set through dashboard XML, but this skill never changes it.
6. **Cannot verify export formatting** (PDF, PPT, Excel output). User must test manually.
7. **Cannot set post-publish configuration** (refresh schedules, permissions, RLS, descriptions). These are reminders only.
8. **Cannot delete anything it finds.** Every finding is a suggestion with a manual instruction, never an autonomous fix.
9. **Cannot check data apps or extensions beyond finding them.** It skips their shelf checks and gives manual publish checks instead (`data_apps.md`).

The skill's design accounts for all of this by clearly separating tool-verified findings from user-verified reminders, and by never claiming to have checked something it structurally cannot inspect.

# Testability Scope

| Interaction Type | Testable? | Method |
|---|---|---|
| Dashboard filter actions (select mark on source → target filters) | **Behavior: No. Configuration: Yes** | Filter actions fire on mark selection, not on a Filters-shelf filter. No tool simulates a mark click, and the Filters shelf is reachable only by editing and applying worksheet XML, which this read-only skill doesn't do. Report behavior as "cannot verify, manual check required" rather than attempting a filter-on-source approximation. The action's source, targets and field setting are read from the workbook XML (`get-xml` with no `kind`) in the Structural Check. |
| Parameter changes → sheet response | **No** | `author-parameter` only creates parameters — calling it again on an existing caption errors with "caption collision" rather than updating the value, and no tool sets an existing parameter's current value. Report "cannot verify, manual check required." |
| Set actions (mark selection → set membership → downstream calc/filter) | **Behavior: No. Configuration: Yes** | Same mark-selection gap as filter actions — a Change Set Values action fires on Select, and nothing here can simulate that. Report "cannot verify, manual check required." The action's source and target set are read in the Structural Check; set membership stays unverifiable. |
| Highlight actions | **Behavior: No. Configuration: Yes** | Highlighting fires on select or hover, which no tool simulates, and it has no data signature. Source and targets are read in the Structural Check; flag the behavior "visual-only, not empirically verifiable." |
| Tooltip interactions | Partial | Can confirm tooltip field is present on Detail shelf via summary data, but cannot verify visual rendering. Report: "Tooltip field [X] present on Detail — likely visible on hover, but visual confirmation requires manual check." |
| URL actions | No | No browser/web tool in Desktop. Report "cannot verify, manual check required." |
| Cross-datasource filter behavior | **Behavior: No. Field names: Yes** | Inherits the same filter-simulation gap as dashboard filter actions above — can still flag likely same-concept/different-name dimension pairs by inspection and compare them with the action's field setting (All Fields needs matching names; Selected Fields can map different names), but cannot confirm active/inactive behavior. |
| Go-to-sheet actions | No | No navigation tool available. Report as untestable. |
| Dynamic zone visibility (parameter/field-driven zone show/hide) | **Toggle: No. Binding: Yes** | The zone's visibility binding is read from the dashboard XML (`get-xml` `kind: dashboard`) in the Structural Check; if none is found or the read fails, fall back to spotting a candidate boolean parameter/calc by name. The parameter-value-set gap still blocks triggering the toggle, so require a manual flip of the control in Desktop. |

## Known Limitations

1. Behavior findings are symptoms (target didn't respond). Configuration
   problems (missing source or target sheet, unmapped field, zone bound to a
   missing field) are read from the action and zone XML in the Structural
   Check and quoted with their evidence; whether a click actually responds
   still needs a manual test.
2. Highlight actions can't be empirically verified through data diffing alone.
3. Tooltip interactions are only verifiable at the field-presence level, not
   visual rendering.
4. URL and go-to-sheet actions are untestable in this environment.
5. Sets don't surface in the field inventory. Set detection depends on set
   actions (target set named in the action) or calc formulas. If neither names
   one, the user has to name the set.
6. Filter-action sweeps are O(source sheets x target sheets) — capped at 6
   source sheets per dashboard (user-overridable) to keep test time reasonable.
7. **None of the three primary interaction types (parameter, filter action, set action) can be empirically triggered in this environment** (see SKILL.md Platform Status):
   - No tool can update an existing parameter's current value. `author-parameter` is create-only; calling it again on an existing caption throws "caption collision" instead of setting the value, and no other tool sets it.
   - The Filters-shelf approximation of a filter-action source selection is out of reach for this skill. `add-field` has no Filters target, and the worksheet XML route mutates the sheet, which this read-only skill never does. The skill's Phase 2 method (`"Apply a filter isolating one member of that dimension on the source sheet"`) requires exactly that shelf.
   - No tool simulates a mark click/selection, which is what both filter actions and Change Set Values actions actually fire on — applying a Filters-shelf filter is not equivalent to a selection event even where the shelf were reachable.
   - **Practical consequence:** Phases 1-3 as written cannot execute as designed. Report all three interaction types per-instance as "cannot verify, manual check required" rather than attempting the described diff method, and do not conclude dead wiring from a lack of tool-driven response. Dead Wiring comes only from the Structural Check's configuration evidence or from the user's manual test.

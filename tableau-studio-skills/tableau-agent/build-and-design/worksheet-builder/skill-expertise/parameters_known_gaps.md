# Parameters: Creating and Verifying

**Status (re-tested 2026-12-03, Desktop 2026.3.1, Windows):** `author-parameter` works. A string list parameter was created in place and appeared in the Parameters datasource with the right members and default. The old Windows failure (parameter staged into `param-stage-N.twb` but never merged, `spawn ps ENOENT`) did not recur. The re-test also produced two new rules, below.

## Rules

- **Get approval first.** No tool deletes a parameter, so a wrong one stays in the workbook. Propose the name, data type, allowable values (list or range) and default, and wait for a yes before calling `author-parameter`.
- **Pass the datasource by internal id when the workbook has more than one.** With several datasources, `author-parameter` refuses until you pass the target by its internal id (for example `federated.10nnk...`), not its caption. Look it up with `get-datasources` (or in the workbook XML).
- **Verify after every call.** The tool's success message alone isn't proof. Check with `resolve-field` for the parameter's caption, or `list-available-fields`, before telling the user it's ready to use.
- **Create-only.** `author-parameter` can't change an existing parameter; calling it again on an existing caption errors with "caption collision". Check for the caption with `resolve-field` (or `list-available-fields`) before creating, and never call it twice for the same caption.

## Safe path

1. Check whether a suitable parameter already exists (`resolve-field` or `list-available-fields`). Reuse it if so.
2. Propose the parameter and wait for approval.
3. If the workbook has more than one datasource, get the target's internal id from `get-datasources`.
4. Call `author-parameter` once.
5. Verify it landed: `resolve-field` for the parameter's caption, or check `list-available-fields`.
6. If the parameter isn't there, stop. Don't retry. Check whether the old reopen failure is back (an orphaned `param-stage-N.twb` under `.../My Tableau Repository/Workbooks/`, or a `spawn ps ENOENT` message), tell the user plainly, and give the manual steps below. Wait for their confirmation before continuing.
7. Once verified, reference the parameter in calcs via `author-calc`, following the parameter reference rule in SKILL.md (bare name, then verify the stored formula).
8. To show the control to viewers, give the manual step: right-click the parameter in the Data pane → **Show Parameter**.

**Builds over parameter-referencing calcs:** the older report that a one-shot worksheet build corrupted calcs referencing parameters was not reproduced on 2026-12-03, but it was only narrowly tested. After any build on a datasource that has parameter-referencing calcs, re-read those calcs' formulas with `list-available-fields` (full verbosity) and confirm they're unchanged before reporting success.

## Manual fallback (Desktop UI)

Data pane → dropdown arrow → **Create Parameter...** → set name, type, default and allowable values → OK. Then reference the parameter in calcs via `author-calc` as usual.

## History

2026-08-03 and earlier: on Windows, `author-parameter` staged the parameter into `param-stage-N.twb` and the reopen step failed (`Failed to inspect Tableau Studio process: spawn ps ENOENT`), so the parameter never merged. Reproduced on a string `Measure Selector` parameter (values Sales/Profit). Not reproduced on 2026-12-03 (Desktop 2026.3.1). If it comes back, follow step 6 of the safe path.

## Related

- Project memory: `project_author_parameter_reopen_broken` — the old error signature and machine context.
- `number_formatting.md` — a similar "don't guess, verify, escalate to manual" discipline for a different weak spot.

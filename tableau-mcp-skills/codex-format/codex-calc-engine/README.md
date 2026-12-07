# Codex Calc Engine

Codex Calc Engine helps Codex create, debug, translate, and optimize Tableau calculated fields. It combines field discovery, grain analysis, safe authoring, stored-formula read-back, and behavioral checks so a successful API response is not mistaken for a correct calculation.

## When to use it

- Turn a business definition into a Tableau calculated field.
- Repair mixed-aggregation, LOD, null, or table-calculation problems.
- Translate supported SQL expressions into Tableau semantics.
- Review an expensive calculation without changing its meaning.
- Author a dependency-ordered batch of calculations.

Use a workbook-authoring skill for dashboard layout, visual styling, or broad `.twb`/`.twbx` changes.

## Requirements

- Codex with this skill installed or available.
- A Tableau Desktop agent or MCP runtime for live discovery, authoring, and behavioral verification.
- Python 3.10+ for the optional local formula checker.

Without Tableau access, the skill can still draft formulas, but it will label storage and behavior as unverified.

## Installation

Install the entire `codex-calc-engine` directory through your normal Codex skill or plugin workflow. Keep `SKILL.md` and `skill-expertise/` together. The `.tskill` package is a ZIP archive with `SKILL.md` at its root.

## Example prompts

```text
Use $codex-calc-engine to create a 90-day retention rate using [User ID], [Order Date], and [First Order Date].
```

```text
Debug this Tableau calculation. It returns “cannot mix aggregate and non-aggregate”: SUM([Sales]) / [Customer Target].
```

```text
Translate this SQL window calculation into Tableau and explain the required table-calculation addressing.
```

## Local formula checks

Normalize a candidate formula for comparison:

```bash
python skill-expertise/calc_checks.py normalize --file formula.txt
```

Check a stored formula for common transport problems:

```bash
python skill-expertise/calc_checks.py check --file stored-formula.txt --expected-file intended-formula.txt --expect-operator '<'
```

Version 2.0.0 checks code tokens separately from comments, strings, bracketed identifiers, and date literals. It detects lexical/transport defects and compares the original intended formula with read-back text. Normalization produces a comparison key; do not submit it as a replacement formula. This version changes normalized spacing, so regenerate old comparison keys from their original formulas.

The checker is side-effect free and uses only Python's standard library. Tableau remains the authority for grammar, types, function availability, aggregation, and behavior. Exit codes: 0 = checks passed, 1 = formula checks failed, 2 = input/usage failure. Formula/file errors return JSON; argparse usage errors use standard CLI diagnostics. Check output is not evidence of live Tableau execution.

## Verification model

The skill distinguishes three outcomes:

1. **Drafted** — a formula was produced without live authoring.
2. **Stored** — Tableau's stored definition was read back and matched.
3. **Behaviorally verified** — representative workbook results were checked at the intended grain.

Blocked checks remain blocked; the skill does not infer success from missing runtime access.

`skill-expertise/verification-cases.md` supplies hand-calculated cases and acceptance criteria; `runtime-safety.md` covers runtime checks, ambiguous writes, and scratch cleanup. These support live testing without claiming it has already occurred.

## Development

Run the helper tests and active Codex skill validator before release:

```bash
python -m unittest discover -s skill-expertise -v
```

The 2.0.0 helper suite covers 28 tests, including code-versus-literal discrimination, exact operators, comparison/normalization, incomplete text, parameter qualification, and CLI errors. Verified on Windows/Python 3.12.16. Live Tableau persistence, numerical evaluation, cleanup, and other host/Python versions remain untested by this package. The synthetic reference cases are test specifications, not recorded Tableau results.

## License

No license has been assigned by this package. Add one before public redistribution.

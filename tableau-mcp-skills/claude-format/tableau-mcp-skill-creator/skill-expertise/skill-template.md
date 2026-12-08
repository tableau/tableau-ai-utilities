# Skill Template

These are the skeletons for a new Tableau MCP skill. Placeholders use square brackets because Claude rejects XML tags (angle brackets) in `name` and `description`. Replace every `[...]` placeholder and delete any section that doesn't apply (for example Write Safety in a read-only skill).

In the SKILL.md skeleton, `[DASHES]` stands for a line of exactly three hyphens with nothing else on it. Write that literal line in the real SKILL.md at the two places shown. It is spelled out here as `[DASHES]` so this reference file contains no such line.

## SKILL.md skeleton

```
[DASHES]
name: "tableau-[name]"
description: "[What it does, in one sentence]. [One sentence on the main modes or outputs]. Triggers on '[phrase 1]', '[phrase 2]', '[phrase 3]', '[phrase 4]', 'tableau [name]'. Do NOT use for [case] (use [peer-skill]), [case] (use [peer-skill]), or [case]."
[DASHES]

# [Product Name] (Claude)

[Two or three sentences: the job, who it is for, and what it does better than asking Claude directly.]

***

## Tools

| Step | Tool | Key parameters | Depends on |
|---|---|---|---|
| 1 | `[tool]` | `[param]`, `limit: [n]` | none |
| 2 | `get-datasource-metadata` | `datasourceLuid`, `fieldNames` or `search`; `workbookLuid` if embedded | step 1 |
| 3 | `query-datasource` | `limit`, filters; see Query Rules | step 2 |

Run steps marked "parallel" together. Conditional tools: [tool], used only if available; otherwise [fallback].

***

## Scope

In scope: [cases]. Out of scope: [cases], with handoffs to [peer-skill] (offer them only if installed; otherwise give the manual step).

***

## Workflow

### Step 1: [Locate]
[Exact tool, filter and limit.] If more than one plausible match, list up to 5 with project and owner and ask; never pick silently.

### Step 2: Ground
[Metadata call; exact captions; embedded handling.]

### Step 3: Profile
[COUNT query with the scope filters before any large or row-level query; rule from the F4 block (over 10,000 rows: aggregate or ask).]

### Step 4: [Query or analyze]
[Each query: fields, functions, filters, limit, sort; thresholds as numbers.]

### Step 5: Validate
[The Validation block from mcp-design-patterns.md: truncation, COUNT reconciliation, cross-check total, every number traced to a call.]

### Step 6: Present
[Output template below; provenance footer; next-step offers.]

***

## Query Rules

[Paste the F4 block from mcp-design-patterns.md and trim it to what this skill uses.]

***

## Error Handling

| Failure | Recovery |
|---|---|
| [rows from the Error table in mcp-design-patterns.md] | [recovery] |

***

## Write Safety

[Paste the F7 block for each write this skill does. Delete this section for a read-only skill.]

***

## Output Template

[Exact skeleton: headings, table columns, severity labels, length limit, overflow rule.]

Source: [Datasource or View] · Filters: [...] · Period: [...] · As of [YYYY-MM-DD]

***

## Defaults You Can Override

[Time window, top N, filters, detail level, output format.]

***

## Validation Checklist

1. Every field name came from metadata in this session.
2. Every number traces to a tool result and carries the provenance line.
3. No truncated result is presented as complete.
4. [Skill-specific checks.]

***

## Reference Files

| File | Read when |
|---|---|
| `skill-expertise/[file].md` | [condition] |
```

## README.md skeleton

```
# [Product Name] (Claude)

[One paragraph: what it does and for whom.]

## What it does
- [capability]

## Tableau MCP tools used
[tool list; conditional tools marked "if available"]

## Example prompts
- "[prompt]"

## Limitations
- [what the MCP can't do; what stays manual]

## Works with
- `[peer-skill]`: [handoff]

## Changelog
- [YYYY-MM-DD]: [change]
```

## Reference file skeleton

```
# [Topic]

[One line: what this file holds and when the skill reads it.]

## [Section]
[Tables, templates, enums, long examples.]
```

Reference files have no frontmatter and no three-hyphen lines. Use `***` for dividers.

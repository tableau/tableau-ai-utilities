# Tableau Skill Grader MCP (Claude)

Grades a Claude skill (Cowork, Claude Code, Claude.ai) for how well it fits the Tableau MCP server and how good it is overall. After you approve, it applies every fix in one pass, then has an independent sub-agent review the changes.

## What it checks
- **Tableau MCP Fit Gate (F1-F8):**
  - the tools exist
  - capabilities are described honestly
  - metadata is read before querying
  - queries follow the rules
  - published and embedded datasources are handled
  - permissions and auth are handled
  - writes are safe
  - data is handled carefully

  A Fail in F1-F3 caps the score at 79.
- **Naming Gate (N1-N5):** `tableau-` kebab names with no reserved words (`claude`, `anthropic`), matching folders and archives, kebab-case peer references, and a display name of "[Product Name] (Claude)".
- **Format check:** exactly 2 frontmatter delimiter lines in SKILL.md and none in the other files; `name` and `description` quoted on single lines, with no `<` or `>`.
- **20 weighted criteria:** scored out of 100, with caps and lower-inclusive grade bands.

## Modes
- **Full report:** the default.
- **Quick grade:** the score and fix list only.
- **Batch mode:** several skills, or a plugin bundle.

## Files
- `SKILL.md`: the workflow, the gates, weights, caps, the report format, fixes and review.
- `skill-expertise/scoring-rubric.md`: 1-5 anchors for each criterion.
- `skill-expertise/mcp-capabilities.md`: the Tableau MCP capability reference, used when the live server isn't connected.

## Tableau MCP tools used
It loads tool schemas only, through ToolSearch, to check the graded skill against them. It never queries your data.

## Works with
- `tableau-mcp-skill-creator`: builds and improves skills against the same gates.
- `tableau-skill-grader-desktop`: grades Tableau Desktop agent skills.
- `skill-creator`: trigger evals and skills that don't use Tableau.

Some sessions install this grader as `skill-grader-tableau-mcp`.

## Changelog
- 2026-12-08: Moved the criterion anchors into `skill-expertise/scoring-rubric.md`, which takes SKILL.md from 317 to 227 lines. Moved `references/` to `skill-expertise/` and added this README, for the `.tskill` layout. Added the reserved-word rule and the no-angle-bracket rule for frontmatter. The handoff for writing new Tableau skills now points to `tableau-mcp-skill-creator`.

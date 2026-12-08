# Tableau MCP Skill Creator (Claude)

Creates new Claude skills that work on the Tableau MCP server, or reworks existing ones, so they grade well from the first version. It checks the live Tableau MCP tools, plans every call, drafts the files to the `tableau-[name]` convention, self-grades against the Tableau MCP Fit and Naming gates, applies every fix in one pass, has an independent sub-agent review the result, and packages it for Tableau Studio, Claude and git.

## What it does
- **Create:** one intake round, a summary card to approve, a draft from tested patterns, a walkthrough, a self-grade, an independent review, then packaging.
- **Improve:** takes a folder, `.skill` or `.tskill`, backs it up, grades it, fixes the gaps in one pass, reviews and repackages it. It keeps the skill's name unless the name breaks the convention.
- **Fast path:** small read-only skills skip the walkthrough and the review but still pass the gates.

## Tableau MCP tools used
- **While authoring:** it loads schemas only and never queries your data. At most one read-only call with `limit` 1 or 2 confirms a response field, and it never quotes values from that call.
- **What the skills it builds can use:** discovery and list tools, metadata, `query-datasource`, view and workbook tools, Pulse, and, where available, Knowledge context, `publish-workbook`, `move-workbook` and `scaffold-data-app`. Tools that depend on the session are built as conditional, with a fallback.

## Example prompts
- "Create a Tableau skill that finds stale extracts in a project and drafts a cleanup note."
- "Turn what we just did into a Tableau MCP skill."
- "Improve this .tskill so it handles embedded datasources."

## Output
For each skill:
- `[Product Name] (Claude).tskill`: a flat package for Tableau Studio.
- `[Product Name] (Claude).skill`: for Claude.
- `[Product Name] (Claude).md`: a single-file edition.
- `tableau-[name]/`: a plain folder for git.
- `[Product Name] (Claude) - Build Report.md`: the gates, self-grade, reviewer findings and open items.

If your selected folder has a `Reviewed Skills` folder, the `.tskill` goes in its root and everything else goes in `Reviewed Skills\[Product Name] (Claude)\`.

## Limitations
- It doesn't run trigger-eval benchmarks or description optimization; hand off to `skill-creator` for those.
- It doesn't build Tableau Desktop agent or Studio agent skills. Use the skill creator inside Tableau Studio and `tableau-skill-grader-desktop` for those. For hybrid skills, it builds only the MCP half.
- It doesn't build Codex-format skills.
- Its self-grade is not independent. Run `tableau-skill-grader-mcp` for an independent score.
- Tool availability varies by site role, settings and server version, so a skill built in one session may need its conditional tools re-checked in another.
- Frontmatter values are quoted to match the claude-format repo and the grader. Tableau Studio's own skill rules prefer bare values.

## Works with
- `tableau-skill-grader-mcp`: independent grading, using the same gates. Some sessions install it as `skill-grader-tableau-mcp`, and `tableau-skill-grader-desktop` as `skill-grader-desktop`.
- `skill-creator`: trigger evals, benchmarks, and non-Tableau skills.
- `tableau-skill-grader-desktop`: Desktop agent skills.

## Changelog
- 2026-12-08: Applied the rescore fixes:
  - fixed query limits and a 10,000-row COUNT rule, plus `LAST` for the previous complete period
  - Profile and Confirm steps in the template
  - a run-target question (Claude vs Studio or Desktop agent)
  - a Validation block
  - extract-freshness and multi-table rules
  - confirmation before replacing existing packages, and a Save-to line on the card
  - the build script now skips hidden and cache folders
- 2026-12-08: Renamed from `tableau-mcp-skill-creator-claude` to `tableau-mcp-skill-creator`, because Claude rejects the reserved words `claude` and `anthropic` in `name`. Removed angle-bracket placeholders (Claude rejects XML tags in `name` and `description`), switched every placeholder to square brackets, and added both rules to the gates, the checklist and the build script's format check.
- 2026-12-08: First version. Built from the Studio skill-creator workflow (summary card, scan conventions, validation checklist, Mac-safe dividers), the Claude `skill-creator` (progressive disclosure, explaining the why, packaging and save rules), and the lessons from grading eight Tableau MCP skills.

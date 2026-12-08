# Memory File Templates

Exact formats for the audit cache and delivered blueprints memory files.

Each file starts with standard YAML frontmatter: a line of three hyphens, then the `name`, `description`, and `type` lines shown below, then another line of three hyphens. (The delimiters are described rather than written out here so this file keeps no such lines.)

**`tableau-pulse-blueprint-audit-cache.md`** stores the last audit results.

Frontmatter fields:
- `name: tableau-pulse-blueprint-audit-cache`
- `description: Last Pulse audit scores and findings for delta comparison`
- `type: project`

Body:
```markdown
## Last Audit: [date]
| Definition ID | Name | Score | Top Issues |
...
```

**`tableau-pulse-blueprint-delivered.md`** stores delivered blueprints.

Frontmatter fields:
- `name: tableau-pulse-blueprint-delivered`
- `description: Pulse metric blueprints previously delivered (avoid duplication)`
- `type: project`

Body:
```markdown
## Delivered Blueprints
| Date | Metric Name | Datasource | Measure |
...
```

**Migration from the old names:** if `tableau-pulse-blueprint-audit-cache.md` or `tableau-pulse-blueprint-delivered.md` doesn't exist but `pulse-blueprint-audit-cache.md` or `pulse-blueprint-delivered.md` does, read the old file once, write its content to the new name, and use the new name from then on.

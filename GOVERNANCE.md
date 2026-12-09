# Governance

## Review

Pull requests that touch `tableau-studio-skills/**` or `tableau-mcp-skills/**` should be reviewed by someone who can
confirm the skill still matches its `description` (when it fires) and that
supporting files stay referenced from `SKILL.md` rather than duplicated.

Root [`CODEOWNERS`](./CODEOWNERS) is the compliance header. The public GitHub repo
([tableau/tableau-ai-utilities](https://github.com/tableau/tableau-ai-utilities))
keeps `#ECCN:Open Source` and `#GUSINFO:Open Source,Open Source Workflow`,
including its reserved comment line.

## Publishing

- Merging to `main` runs [`.github/workflows/validate.yml`](./.github/workflows/validate.yml). When it passes, [`.github/workflows/pages.yml`](./.github/workflows/pages.yml) builds the site with live Help links (`npm run build:prod`) and deploys it to GitHub Pages through GitHub Actions.

## Quality gates

Every PR must pass CI (`.github/workflows/validate.yml`):

1. **Schema validation** of `SKILL.md` frontmatter (`name` + `description` when
   YAML is present; folder name is kebab-case).
2. **Site build** — regenerates catalog pages, skill zip downloads, and the
   Docusaurus site.

# Website

This website is built using [Docusaurus](https://docusaurus.io/), a modern static website generator.

## Installation

```bash
yarn
```

## Local Development

```bash
yarn start
```

This command starts a local development server and opens up a browser window. Most changes are reflected live without having to restart the server.

## Build

```bash
yarn build
```

This command generates static content into the `build` directory and can be served using any static contents hosting service.

## Deployment

Merging to `main` runs the validate workflow; when it passes, [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) builds the site with `npm run build:prod` and deploys it to GitHub Pages through GitHub Actions.

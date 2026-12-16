---
title: The site
description: The generated web app and how to run it.
---

`strava-collections` generates a complete [Astro](https://astro.build) site under `site/`:

```
site/
  astro/    the copied Astro site template
  source/   the generated collection pages and Plotly assets
```

The pages use the app layout of [maxpages](https://github.com/max-models/maxpages): the same
colours, fonts and dark mode as these docs, with a full-width page for maps and the comparison
workspace. Plotly figures take their colours from the same tokens.

## Preview

```sh
strava-collections -i examples/taiwan.yml
cd site/astro
npm ci
npm run dev
```

The dev server syncs `site/source/` into the app when the generated files change, so you can
rerun `strava-collections` in another terminal and refresh.

## Static build

```sh
npm ci
npm run build:from-generated
npm run preview
```

The result is in `site/astro/dist/`. The base path is `/strava-collections/` for GitHub Pages, with the docs below it at `/strava-collections/docs/`;
to test at the server root, build with `ASTRO_BASE_PATH=/ npm run build:from-generated`.

---
title: Building the site
description: Preview and build these docs.
---

These docs are an Astro + Starlight site in `docs/`, on the shared
[maxpages](https://github.com/max-models/maxpages) setup.

```sh
cd docs
npm install
npm run dev
```

The site is at `http://localhost:4321/strava-collections/docs/`. `npm run build` builds it; CI does
the same on every pull request.

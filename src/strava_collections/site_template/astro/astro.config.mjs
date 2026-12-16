import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://max-models.github.io",
  // the app is the root of the site, the docs are at /strava-collections/docs/; ASTRO_BASE_PATH=/ for a local root
  base: process.env.ASTRO_BASE_PATH || "/strava-collections",
  markdown: {
    remarkRehypeOptions: {
      allowDangerousHtml: true,
    },
  },
});

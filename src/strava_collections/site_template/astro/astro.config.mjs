import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://max-models.github.io",
  // the docs are at /strava-collections/, the app below them; ASTRO_BASE_PATH=/ for a local root
  base: process.env.ASTRO_BASE_PATH || "/strava-collections/app",
  markdown: {
    remarkRehypeOptions: {
      allowDangerousHtml: true,
    },
  },
});

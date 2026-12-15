/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ["selector", '[data-theme="dark"]'],
  content: ["./src/**/*.{astro,html,js,ts}"],
  theme: {
    extend: {
      colors: {
        strava: "#FC4C02",
        "mm-text": "var(--mm-text)",
        "mm-muted": "var(--mm-text-muted)",
        "mm-card": "var(--mm-bg-raised)",
        "mm-line": "var(--mm-hairline-strong)",
      },
      fontFamily: {
        sans: [
          "Inter",
          "ui-sans-serif",
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};

import js from "@eslint/js";
import globals from "globals";

// Games are JavaScript with Jekyll front matter on top. Blank those lines out
// (rather than cutting them) so reported line numbers match the file.
const jekyllFrontMatter = {
  meta: { name: "jekyll-front-matter", version: "1.0.0" },
  supportsAutofix: false,
  preprocess: (text) => [text.replace(/^---\n[\s\S]*?\n---\n/, (block) => block.replace(/[^\n]/g, ""))],
  postprocess: (messages) => messages.flat(),
};

export default [
  {
    ignores: [
      "_site/**",
      "_generated/**",
      "node_modules/**",
      "vendor/**",
      "tutor_src/.build/**",
      "**/*.min.js",
      "**/third_party/**",
      "assets/js/search/**",
      // The unpublished room listing has its own workstream (docs/build-validation.md).
      "assets/rcg/**",
      "scripts/rcg-export-public-model.mjs",
      // Liquid templates as much as JavaScript. check_site.rb syntax-checks the built result.
      "_games/blog-viewer.js",
      "_games/blog-viewer-v2.js",
      // Copied from tutor_src/engine by tutor_src/build.py.
      "etc/tutor/assets/**",
    ],
  },
  js.configs.recommended,
  {
    rules: {
      eqeqeq: ["error", "always", { null: "ignore" }],
      "no-var": "error",
      "prefer-const": "error",
      "no-unused-vars": ["error", { argsIgnorePattern: "^_", caughtErrors: "none" }],
      "no-empty": ["error", { allowEmptyCatch: true }],
      "no-eval": "error",
      "no-implied-eval": "error",
      "no-debugger": "error",
      "no-console": ["error", { allow: ["warn", "error"] }],
    },
  },
  {
    files: ["assets/js/**/*.js", "tutor_src/engine/**/*.js", "_games/**/*.js"],
    languageOptions: { sourceType: "script", globals: globals.browser },
  },
  {
    // Defined by theme.js, which every page loads first, or by a library.
    files: ["assets/js/*.js"],
    ignores: ["assets/js/theme.js"],
    languageOptions: {
      globals: {
        determineComputedTheme: "readonly",
        setThemeSetting: "readonly",
        setSearchTheme: "readonly",
        addBackToTop: "readonly",
        mediumZoom: "readonly",
      },
    },
  },
  {
    files: ["assets/js/jquery-widgets.js"],
    languageOptions: { globals: { $: "readonly", Toc: "readonly" } },
  },
  {
    // Its functions are called from other files, and it restyles libraries that
    // only some pages load.
    files: ["assets/js/theme.js"],
    languageOptions: {
      globals: { d3: "readonly", mermaid: "readonly", Diff2HtmlUI: "readonly", echarts: "readonly", vegaEmbed: "readonly", medium_zoom: "readonly" },
    },
    rules: { "no-unused-vars": "off" },
  },
  {
    // Written for older browsers on purpose, and published as is.
    files: ["tutor_src/engine/**/*.js"],
    rules: { "no-var": "off", eqeqeq: "off", "no-prototype-builtins": "off" },
  },
  {
    files: ["_games/**/*.js"],
    processor: jekyllFrontMatter,
  },
  {
    files: ["etc/tutor/flashcards/**/*.{js,mjs}"],
    languageOptions: { sourceType: "module", globals: { ...globals.browser, ...globals.node } },
  },
  {
    files: ["*.mjs", "scripts/**/*.mjs", "tests/**/*.mjs"],
    languageOptions: { sourceType: "module", globals: globals.node },
    rules: { "no-console": "off" },
  },
  {
    // Holds functions that puppeteer runs inside the page.
    files: ["scripts/check_pages.mjs"],
    languageOptions: { globals: globals.browser },
  },
];

// Strips the CSS rules no built page uses. bin/build runs this after Jekyll:
//
//   node scripts/optimize.mjs [destination, default _site]
//
// Bootstrap is mostly unused, and main.css carries rules for unpublished layouts.
// bin/serve skips this step, so a rule that is missing only from a full build is
// one PurgeCSS couldn't see: add its class to SAFELIST.
import { createHash } from "node:crypto";
import { readdir, readFile, writeFile } from "node:fs/promises";
import { join, relative, resolve, sep } from "node:path";

import { PurgeCSS } from "purgecss";

const STYLESHEETS = ["assets/css/bootstrap.min.css", "assets/css/main.css"];

// Classes added by scripts that aren't scanned (see isContent), or built up from
// pieces, which a text scan can't recognize.
const SAFELIST = {
  standard: [
    // Bootstrap's scripts and nav.js
    ...["show", "fade", "collapse", "collapsing", "collapsed", "dropdown-menu", "active", "disabled"],
    // Theme switch, tables, code blocks and page motion
    ...["dark", "transition", "table-dark", "table-hover", "code-display-wrapper", "copy"],
    ...["is-in", "is-open", "home--animate"],
  ],
  greedy: [/^medium-zoom/],
};

const root = resolve(process.argv[2] ?? "_site");
const files = (await readdir(root, { recursive: true, withFileTypes: true }))
  .filter((entry) => entry.isFile())
  .map((entry) => join(entry.parentPath, entry.name));

// Bootstrap's bundle names every component it supports, which would keep the CSS
// for all of them. The search component styles its own shadow DOM.
const isContent = (file) => {
  const path = relative(root, file).split(sep).join("/");
  return /\.(html|js|mjs)$/.test(path) && !/^assets\/js\/(bootstrap[^/]*\.min\.js|search\/)/.test(path);
};

const results = await new PurgeCSS().purge({
  content: files.filter(isContent),
  css: STYLESHEETS.map((path) => join(root, path)),
  safelist: SAFELIST,
});

const hashes = new Map();
for (const { css, file } of results) {
  const before = (await readFile(file)).length;
  const path = relative(root, file).split(sep).join("/");
  if (!css) throw new Error(`Nothing left of ${path} after removing unused rules`);
  await writeFile(file, css);
  hashes.set(path, createHash("md5").update(css).digest("hex"));
  console.log(`${path}: ${Math.round(before / 1024)} KB -> ${Math.round(Buffer.byteLength(css) / 1024)} KB`);
}
if (hashes.size !== STYLESHEETS.length) throw new Error(`Expected ${STYLESHEETS.join(" and ")} in ${root}`);

// What is left depends on every page, so the ?hash Jekyll wrote no longer matches.
const link = /(href="[^"?]*\/(assets\/css\/(?:bootstrap\.min|main)\.css))(?:\?[^"]*)?"/g;
await Promise.all(
  files
    .filter((file) => file.endsWith(".html"))
    .map(async (file) => {
      const html = await readFile(file, "utf8");
      const updated = html.replace(link, (_match, href, path) => `${href}?${hashes.get(path)}"`);
      if (updated !== html) await writeFile(file, updated);
    })
);

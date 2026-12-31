#!/usr/bin/env node
// Page-weight limits for the built site, checked without a browser so the result
// is the same on every machine.
//
//   node scripts/check_budgets.mjs [_site]            check
//   node scripts/check_budgets.mjs [_site] --tighten  lower ceilings to today's size
//
// Ceilings live in scripts/page_budgets.json and work like the Tutor word-count
// ratchet: pages may shrink freely, but growing past a ceiling fails until the
// page is trimmed or the ceiling is raised on purpose in the same commit.
import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { extname, join, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { gzipSync } from "node:zlib";

export const BUDGET_PATH = fileURLToPath(new URL("./page_budgets.json", import.meta.url));
const KINDS = ["html", "css", "js", "images"];
const HEADROOM = 1.05;
const IMAGES = new Set([".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"]);
const FONTS = new Set([".woff", ".woff2", ".ttf", ".otf", ".eot"]);

const walk = (directory) =>
  readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const path = join(directory, entry.name);
    return entry.isDirectory() ? walk(path) : [path];
  });

export const attributes = (tag) => {
  const found = {};
  for (const [, name, double, single, bare] of tag.matchAll(/\s([a-zA-Z-:]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g)) {
    found[name.toLowerCase()] = (double ?? single ?? bare ?? "").replaceAll("&amp;", "&");
  }
  return found;
};

// "/blog/*/*/" matches one path segment per star; "/etc/tutor/**" matches any depth.
export const matches = (pattern, route) => {
  const source = pattern
    .split(/(\*\*|\*)/)
    .map((part) => (part === "**" ? ".*" : part === "*" ? "[^/]+" : part.replace(/[.+?^${}()|[\]\\]/g, "\\$&")))
    .join("");
  return new RegExp(`^${source}$`).test(route);
};

export function measure(site) {
  const sizes = new Map();
  const size = (path, zip) => {
    const key = `${zip}:${path}`;
    if (!sizes.has(key))
      sizes.set(key, existsSync(path) && statSync(path).isFile() ? (zip ? gzipSync(readFileSync(path)).length : statSync(path).size) : 0);
    return sizes.get(key);
  };
  const files = walk(site);

  const pages = files
    .filter((path) => path.endsWith(".html") && !relative(site, path).startsWith(`assets${sep}`))
    .map((path) => {
      const route =
        "/" +
        relative(site, path)
          .split(sep)
          .join("/")
          .replace(/index\.html$/, "");
      const source = readFileSync(path, "utf8");
      const html = source.replace(/<!--[\s\S]*?-->/g, "").replace(/(<script\b[^>]*>)[\s\S]*?<\/script>/gi, "$1");
      const page = { route, html: gzipSync(source).length, css: 0, js: 0, images: 0, external: new Set(), unsized: [] };
      const local = (url) => (url.startsWith("/") && !url.startsWith("//") ? join(site, decodeURI(url.split(/[?#]/)[0])) : null);
      const seen = new Set();

      const add = (kind, url, zip) => {
        if (!url || url.startsWith("data:") || seen.has(url)) return;
        seen.add(url);
        const file = local(url);
        if (file) page[kind] += size(file, zip);
        else if (/^(https?:)?\/\//.test(url) && kind !== "images") page.external.add(url);
      };

      for (const [tag, name] of html.matchAll(/<(script|link|img)\b(?:"[^"]*"|'[^']*'|[^'">])*>/gi)) {
        const attribute = attributes(tag);
        if (name.toLowerCase() === "script") add("js", attribute.src, true);
        else if (name.toLowerCase() === "link") {
          const rel = (attribute.rel ?? "").toLowerCase().split(/\s+/);
          if (rel.includes("stylesheet")) add("css", attribute.href, true);
          if (rel.includes("modulepreload")) add("js", attribute.href, true);
        } else {
          if (attribute.src && local(attribute.src) && !(attribute.width && attribute.height)) page.unsized.push(attribute.src);
          if (attribute.loading !== "lazy") add("images", attribute.src, false);
        }
      }
      return page;
    });

  return {
    pages,
    images: files.filter((path) => IMAGES.has(extname(path).toLowerCase())).map((path) => ({ path: relative(site, path), bytes: size(path, false) })),
    fonts: files.filter((path) => FONTS.has(extname(path).toLowerCase())).map((path) => ({ path: relative(site, path), bytes: size(path, false) })),
  };
}

const kb = (bytes) => `${(bytes / 1024).toFixed(1)} KB`;

export function check({ pages, images, fonts }, budgets) {
  const errors = [];
  const fail = (message, fix) => errors.push(`${message}\n    fix: ${fix}`);

  for (const page of pages) {
    const group = budgets.pages.find((candidate) => matches(candidate.match, page.route));
    if (!group) {
      fail(`No page budget covers ${page.route}`, 'add a matching entry to "pages" in scripts/page_budgets.json');
      continue;
    }
    for (const kind of KINDS) {
      if (page[kind] > group[kind]) {
        fail(
          `${page.route} has ${kb(page[kind])} of ${kind}; the limit for ${group.match} is ${kb(group[kind])}`,
          `trim it, or raise "${kind}" for "${group.match}" in scripts/page_budgets.json in the same commit and say why`
        );
      }
    }
    const allowed = [...budgets.external, ...(group.external ?? [])];
    for (const url of page.external) {
      if (!allowed.some((prefix) => url.startsWith(prefix))) {
        fail(
          `${page.route} loads an unlisted third-party file: ${url}`,
          'self-host or drop it, or add its URL prefix to "external" in scripts/page_budgets.json'
        );
      }
    }
    for (const src of page.unsized) {
      fail(
        `${page.route} has an image without width and height: ${src}`,
        "give the <img> both attributes, or check why _plugins/image_dimensions.rb skipped it"
      );
    }
  }

  for (const image of images) {
    if (image.bytes > budgets.maxImageBytes) {
      fail(
        `${image.path} is ${kb(image.bytes)}; the limit per image is ${kb(budgets.maxImageBytes)}`,
        "resize it to at most 1400px wide and save it as WebP"
      );
    }
  }
  const fontBytes = fonts.reduce((sum, font) => sum + font.bytes, 0);
  if (fontBytes > budgets.maxFontBytes) {
    fail(
      `The site ships ${kb(fontBytes)} of font files; the limit is ${kb(budgets.maxFontBytes)} (${fonts.map((font) => font.path).join(", ")})`,
      "draw icons as SVG in _sass/_icons.scss instead of shipping an icon font"
    );
  }
  return errors;
}

export function tighten({ pages }, budgets) {
  const next = structuredClone(budgets);
  for (const group of next.pages) {
    const covered = pages.filter((page) => budgets.pages.find((candidate) => matches(candidate.match, page.route))?.match === group.match);
    if (!covered.length) continue;
    for (const kind of KINDS) {
      const wanted = Math.ceil((Math.max(...covered.map((page) => page[kind])) * HEADROOM) / 256) * 256;
      group[kind] = Math.min(group[kind], wanted);
    }
  }
  return next;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const site = process.argv.slice(2).find((argument) => !argument.startsWith("--")) ?? "_site";
  if (!existsSync(join(site, "index.html"))) {
    console.error(`No built site in ${site}\n    fix: run bash bin/build first`);
    process.exit(1);
  }
  const budgets = JSON.parse(readFileSync(BUDGET_PATH, "utf8"));
  const measured = measure(site);
  if (process.argv.includes("--tighten")) {
    writeFileSync(BUDGET_PATH, JSON.stringify(tighten(measured, budgets), null, 2) + "\n");
    console.log("Lowered the ceilings in scripts/page_budgets.json to today's sizes plus 5%.");
  }
  const errors = check(measured, process.argv.includes("--tighten") ? JSON.parse(readFileSync(BUDGET_PATH, "utf8")) : budgets);
  if (errors.length) {
    console.error(errors.join("\n"));
    console.error(`\n${errors.length} page-weight problem${errors.length === 1 ? "" : "s"}.`);
    process.exit(1);
  }
  const home = measured.pages.find((page) => page.route === "/");
  console.log(`Page weights passed for ${measured.pages.length} pages. Home: ${KINDS.map((kind) => `${kind} ${kb(home[kind])}`).join(", ")}.`);
}

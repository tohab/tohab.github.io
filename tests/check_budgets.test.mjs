import assert from "node:assert/strict";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach, beforeEach, test } from "node:test";
import { check, matches, measure, tighten } from "../scripts/check_budgets.mjs";

let site;
const write = (path, content) => {
  mkdirSync(dirname(join(site, path)), { recursive: true });
  writeFileSync(join(site, path), content);
};
const budgets = (page = {}, rest = {}) => ({
  maxImageBytes: 1000,
  maxFontBytes: 0,
  external: ["https://fonts.example/"],
  pages: [{ match: "/**", html: 5000, css: 5000, js: 5000, images: 5000, ...page }],
  ...rest,
});
const run = (limits = budgets()) => check(measure(site), limits);

beforeEach(() => {
  site = mkdtempSync(join(tmpdir(), "budgets-"));
  write("assets/main.css", "body{color:red}".repeat(20));
  write("assets/site.js", "console.log(1);");
  write("assets/photo.webp", "x".repeat(900));
  write(
    "index.html",
    `<link rel="stylesheet" href="/assets/main.css?abc"><link rel=stylesheet href="https://fonts.example/a.css">
     <script defer src="/assets/site.js"></script><script>const s = '<img src="/assets/nope.webp">';</script>
     <!-- <script src="https://old.example/x.js"></script> -->
     <img src="/assets/photo.webp" width="3" height="2" alt="a > b">`
  );
});
afterEach(() => rmSync(site, { recursive: true, force: true }));

test("a page inside its limits passes", () => assert.deepEqual(run(), []));

test("route patterns match whole segments", () => {
  assert.ok(matches("/blog/*/*/", "/blog/2024/a-post/"));
  assert.ok(!matches("/blog/*/*/", "/blog/2024/"));
  assert.ok(matches("/etc/tutor/**", "/etc/tutor/book/chapter-1/"));
  assert.ok(!matches("/", "/blog/"));
});

for (const kind of ["html", "css", "js", "images"]) {
  test(`too much ${kind} fails and names the limit`, () => {
    const errors = run(budgets({ [kind]: 10 }));
    assert.equal(errors.length, 1);
    assert.match(errors[0], new RegExp(`of ${kind}; the limit for /\\*\\*`));
    assert.match(errors[0], /fix:/);
  });
}

test("lazy images don't count towards the first load", () => {
  write("index.html", '<img src="/assets/photo.webp" width="3" height="2" loading="lazy" alt="">');
  assert.deepEqual(run(budgets({ images: 0 })), []);
});

test("an unlisted third-party script fails unless its page group allows it", () => {
  write("index.html", '<script src="https://cdn.example/jquery.js"></script>');
  assert.match(run()[0], /unlisted third-party file: https:\/\/cdn\.example/);
  assert.deepEqual(run(budgets({ external: ["https://cdn.example/"] })), []);
});

test("an image without dimensions fails", () => {
  write("index.html", '<img src="/assets/photo.webp" alt="">');
  assert.match(run()[0], /without width and height: \/assets\/photo\.webp/);
});

test("an oversized image and any font file fail", () => {
  write("assets/huge.png", "x".repeat(1001));
  write("assets/icons.woff2", "font");
  const errors = run();
  assert.equal(errors.length, 2);
  assert.match(errors[0], /huge\.png/);
  assert.match(errors[1], /icons\.woff2/);
});

test("a page no budget covers fails", () => {
  write("other/index.html", "<p>hi</p>");
  assert.match(run(budgets({ match: "/" }))[0], /No page budget covers \/other\//);
});

test("tightening lowers ceilings and never raises them", () => {
  const measured = measure(site);
  const loose = tighten(measured, budgets({ html: 999999 }));
  assert.ok(loose.pages[0].html < 5000);
  assert.deepEqual(check(measured, loose), []);
  assert.equal(tighten(measured, budgets({ html: 10 })).pages[0].html, 10);
});

#!/usr/bin/env node
// Browser checks on the built site: accessibility (axe) in both themes and at
// phone and desktop widths, page errors, and Lighthouse scores on a simulated phone.
//
//   node scripts/check_pages.mjs [_site] [--only=axe|lighthouse] [/route/ ...]
//
// Chrome comes from CHROME_PATH, or the usual install locations.
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import axe from "axe-core";
import lighthouse from "lighthouse";
import puppeteer from "puppeteer-core";
import { serve } from "./lib/serve.mjs";

const ROUTES = [
  "/",
  "/blog/",
  "/blog/2026/2026-06-07-the-root-of-the-ai-crisis/",
  "/blog/2023/2023-10-penghu-islands/",
  "/work/",
  "/music/",
  "/resume/",
  "/etc/",
  "/etc/games/",
  "/etc/games/conway-life/",
  "/etc/tutor/",
];
const LIGHTHOUSE_ROUTES = ["/", "/blog/", "/blog/2023/2023-10-penghu-islands/", "/work/"];

// Floors, not targets: low enough that a busy CI machine doesn't fail a good page.
const FLOORS = { performance: 0.8, accessibility: 0.95, "best-practices": 0.9, seo: 0.9 };
const MAX_LAYOUT_SHIFT = 0.1;

const VIEWS = [
  { name: "phone, light", width: 390, height: 844, theme: "light" },
  { name: "phone, dark", width: 390, height: 844, theme: "dark" },
  { name: "desktop, light", width: 1280, height: 900, theme: "light" },
  { name: "desktop, dark", width: 1280, height: 900, theme: "dark" },
];

function findChrome() {
  const playwright = join(homedir(), ".cache/ms-playwright");
  const downloaded = existsSync(playwright)
    ? readdirSync(playwright)
        .filter((name) => /^chromium-\d+$/.test(name))
        .sort()
        .reverse()
        .map((name) => join(playwright, name, "chrome-linux64/chrome"))
    : [];
  const candidates = [
    process.env.CHROME_PATH,
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ...downloaded,
  ];
  const chrome = candidates.find((path) => path && existsSync(path));
  if (!chrome) throw new Error("Chrome not found\n    fix: install Chrome, or set CHROME_PATH to its executable");
  return chrome;
}

async function audit(browser, origin, route, view) {
  const page = await browser.newPage();
  const problems = [];
  const report = (message) => problems.push(`${route} (${view.name}): ${message}`);
  try {
    page.on("pageerror", (error) => report(`script error: ${error.message ?? error}`));
    page.on("response", (response) => {
      if (response.status() >= 400 && response.url().startsWith(origin)) report(`${response.status()} for ${response.url().slice(origin.length)}`);
    });
    await page.setViewport({ width: view.width, height: view.height });
    // Reduced motion shows everything at once, so nothing is tested half faded in.
    await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
    await page.evaluateOnNewDocument((theme) => localStorage.setItem("theme", theme), view.theme);
    await page.goto(origin + route, { waitUntil: "load", timeout: 30_000 });
    // Theme colours cross-fade for half a second after load.
    // (Polled on a timer: background tabs don't get animation frames.)
    await page.waitForFunction(() => !document.documentElement.classList.contains("transition"), { timeout: 10_000, polling: 100 });

    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    if (overflow > 1) report(`page is ${overflow}px wider than the screen`);

    await page.evaluate(axe.source);
    const { violations } = await page.evaluate(() =>
      // Embedded players and other iframes belong to someone else.
      window.axe.run({ exclude: [["iframe"]] }, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"], iframes: false })
    );
    for (const violation of violations) {
      const where = violation.nodes.slice(0, 3).map((node) => node.target.join(" "));
      report(
        `${violation.id}: ${violation.help} [${where.join(" | ")}${violation.nodes.length > 3 ? ` and ${violation.nodes.length - 3} more` : ""}] ${
          violation.helpUrl
        }`
      );
    }
  } catch (error) {
    report(`could not be checked: ${error.message}`);
  } finally {
    await page.close();
  }
  return problems;
}

async function runAxe(browser, origin, routes) {
  const jobs = routes.flatMap((route) => VIEWS.map((view) => [route, view]));
  const total = jobs.length;
  const problems = [];
  const worker = async () => {
    while (jobs.length) {
      const [route, view] = jobs.shift();
      problems.push(...(await audit(browser, origin, route, view)));
    }
  };
  await Promise.all(Array.from({ length: 4 }, worker));
  console.log(`axe: ${total} page views checked, ${problems.length} problem(s).`);
  return problems.sort();
}

// One page at a time: parallel runs compete for the CPU and skew the timings.
async function runLighthouse(browser, origin, routes) {
  const problems = [];
  const port = Number(new URL(browser.wsEndpoint()).port);
  for (const route of routes) {
    const { lhr } = await lighthouse(origin + route, { port, logLevel: "error", onlyCategories: Object.keys(FLOORS) });
    const shift = lhr.audits["cumulative-layout-shift"].numericValue;
    const scores = Object.entries(lhr.categories).map(([id, { score }]) => [id, score]);
    console.log(
      `lighthouse ${route}: ${scores.map(([id, score]) => `${id} ${Math.round(score * 100)}`).join(", ")}, LCP ${
        lhr.audits["largest-contentful-paint"].displayValue
      }, layout shift ${shift.toFixed(3)}`
    );
    for (const [id, score] of scores) {
      if (score >= FLOORS[id]) continue;
      const causes = lhr.categories[id].auditRefs
        .filter(({ id: audit, weight }) => weight > 0 && lhr.audits[audit].score !== null && lhr.audits[audit].score < 0.9)
        .map(({ id: audit }) => audit);
      problems.push(`${route}: Lighthouse ${id} is ${Math.round(score * 100)}, below ${FLOORS[id] * 100} (${causes.join(", ")})`);
    }
    if (shift > MAX_LAYOUT_SHIFT) problems.push(`${route}: layout shift is ${shift.toFixed(3)}, above ${MAX_LAYOUT_SHIFT}`);
  }
  return problems;
}

const args = process.argv.slice(2);
const only = args.find((argument) => argument.startsWith("--only="))?.slice("--only=".length);
const routes = args.filter((argument) => argument.startsWith("/") && argument.endsWith("/") && !existsSync(argument));
const site = args.find((argument) => !argument.startsWith("--") && !routes.includes(argument)) ?? "_site";

const server = await serve(site);
const browser = await puppeteer.launch({ executablePath: findChrome(), args: ["--no-sandbox"] });
try {
  const problems = [];
  if (only !== "lighthouse") problems.push(...(await runAxe(browser, server.origin, routes.length ? routes : ROUTES)));
  if (only !== "axe") problems.push(...(await runLighthouse(browser, server.origin, routes.length ? routes : LIGHTHOUSE_ROUTES)));
  if (problems.length) {
    console.error(problems.join("\n"));
    process.exitCode = 1;
  } else {
    console.log("Browser checks passed.");
  }
} finally {
  await browser.close();
  server.close();
}

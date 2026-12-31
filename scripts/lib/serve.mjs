// A static server for the browser checks. It gzips text like GitHub Pages does,
// so transfer sizes and Lighthouse numbers resemble the live site.
import { readFile, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize, resolve, sep } from "node:path";
import { gzipSync } from "node:zlib";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".pdf": "application/pdf",
};
const TEXT = new Set([".html", ".css", ".js", ".mjs", ".json", ".xml", ".txt", ".svg"]);

export async function serve(directory, port = 0) {
  const root = resolve(directory);
  const cache = new Map();

  const load = async (urlPath) => {
    if (cache.has(urlPath)) return cache.get(urlPath);
    let file = normalize(join(root, decodeURIComponent(urlPath)));
    if (file !== root && !file.startsWith(root + sep)) return null;
    try {
      if ((await stat(file)).isDirectory()) file = join(file, "index.html");
      const extension = extname(file);
      const raw = await readFile(file);
      const zipped = TEXT.has(extension);
      const entry = { body: zipped ? gzipSync(raw) : raw, zipped, type: TYPES[extension] ?? "application/octet-stream" };
      cache.set(urlPath, entry);
      return entry;
    } catch {
      return null;
    }
  };

  const server = createServer(async (request, response) => {
    const { pathname } = new URL(request.url, "http://localhost");
    const entry = await load(pathname);
    if (!entry) {
      response.writeHead(404, { "content-type": "text/plain" }).end("Not found");
      return;
    }
    const headers = { "content-type": entry.type, "cache-control": "max-age=600", "content-length": entry.body.length };
    if (entry.zipped) headers["content-encoding"] = "gzip";
    response.writeHead(200, headers).end(entry.body);
  });

  await new Promise((ready) => server.listen(port, "127.0.0.1", ready));
  return { origin: `http://127.0.0.1:${server.address().port}`, close: () => server.close() };
}

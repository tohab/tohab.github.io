const ALLOWED_TAGS = new Set([
  "p", "br", "strong", "em", "b", "i", "code", "pre", "ul", "ol", "li",
  "span", "div", "img", "blockquote", "h3", "h4", "hr", "a",
  "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline",
  "polygon", "text", "tspan", "title", "desc",
]);

const ALLOWED_ATTRS = new Set([
  "class", "alt", "title", "src", "href", "width", "height", "viewBox", "viewbox",
  "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin",
  "d", "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2",
  "points", "transform", "xmlns", "role", "aria-hidden", "aria-label",
  "opacity", "font-size", "font-family", "text-anchor", "dx", "dy", "rel",
]);

const SAFE_URL = /^(https?:\/\/|\/|\.\/|\.\.\/|data:image\/(?:png|jpeg|gif|webp|svg\+xml)[;,])/i;

export function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function safeUrl(url) {
  const trimmed = String(url ?? "").trim();
  if (!trimmed || trimmed.startsWith("//")) return "";
  if (/^\s*javascript:/i.test(trimmed) || /^\s*data:text\/html/i.test(trimmed)) return "";
  if (SAFE_URL.test(trimmed) || /^[a-z0-9_./#-]+$/i.test(trimmed)) return trimmed;
  return "";
}

function renderInline(text) {
  let out = escapeHtml(text);
  out = out.replace(/`([^`]+)`/g, "<code>$1</code>");
  out = out.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>");
  out = out.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, (_m, alt, url) => {
    const src = safeUrl(url.replaceAll("&amp;", "&"));
    if (!src) return alt;
    return `<img src="${escapeHtml(src)}" alt="${alt}">`;
  });
  out = out.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_m, label, url) => {
    const href = safeUrl(url.replaceAll("&amp;", "&"));
    if (!href) return label;
    return `<a href="${escapeHtml(href)}" rel="noopener noreferrer">${label}</a>`;
  });
  return out;
}

export function markdownToHtml(source) {
  const text = String(source ?? "").replaceAll("\r\n", "\n");
  const blocks = text.split(/\n{2,}/);
  return blocks
    .map((block) => {
      const trimmed = block.trim();
      if (!trimmed) return "";
      if (/^---+$/.test(trimmed)) return "<hr>";
      const lines = trimmed.split("\n");
      if (lines.every((line) => /^\s*[-*]\s+/.test(line))) {
        const items = lines
          .map((line) => `<li>${renderInline(line.replace(/^\s*[-*]\s+/, ""))}</li>`)
          .join("");
        return `<ul>${items}</ul>`;
      }
      return `<p>${lines.map(renderInline).join("<br>")}</p>`;
    })
    .join("");
}

function sanitizeWithDom(html) {
  const parser = new DOMParser();
  const doc = parser.parseFromString(`<div id="root">${html}</div>`, "text/html");
  const root = doc.getElementById("root");
  const walk = (node) => {
    [...node.childNodes].forEach((child) => {
      if (child.nodeType === Node.TEXT_NODE) return;
      if (child.nodeType !== Node.ELEMENT_NODE) {
        child.remove();
        return;
      }
      const tag = child.tagName.toLowerCase();
      if (!ALLOWED_TAGS.has(tag)) {
        child.replaceWith(...child.childNodes);
        walk(node);
        return;
      }
      [...child.attributes].forEach((attr) => {
        const name = attr.name.toLowerCase();
        const value = attr.value;
        if (name.startsWith("on") || name === "style" || name === "srcset") {
          child.removeAttribute(attr.name);
          return;
        }
        if (name === "href" || name === "src") {
          const safe = safeUrl(value);
          if (!safe) child.removeAttribute(attr.name);
          else child.setAttribute(attr.name, safe);
          return;
        }
        if (!ALLOWED_ATTRS.has(name)) child.removeAttribute(attr.name);
      });
      if (tag === "a") child.setAttribute("rel", "noopener noreferrer");
      walk(child);
    });
  };
  walk(root);
  return root.innerHTML;
}

function sanitizeFallback(html) {
  return String(html ?? "")
    .replace(/<script[\s\S]*?>[\s\S]*?<\/script>/gi, "")
    .replace(/\son[a-z]+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi, "")
    .replace(/javascript:/gi, "");
}

export function sanitizeHtml(html) {
  if (typeof DOMParser !== "undefined") return sanitizeWithDom(html);
  return sanitizeFallback(html);
}

export function renderCardHtml(source) {
  const tokens = String(source ?? "")
    .replaceAll("[[CLOZE_BLANK]]", "%%CLOZE_BLANK%%")
    .replaceAll("[[/CLOZE_BLANK]]", "%%CLOZE_BLANK_END%%")
    .replaceAll("[[CLOZE_REVEAL]]", "%%CLOZE_REVEAL%%")
    .replaceAll("[[/CLOZE_REVEAL]]", "%%CLOZE_REVEAL_END%%");
  let html = markdownToHtml(tokens);
  html = html
    .replaceAll("%%CLOZE_BLANK%%", '<span class="cloze-blank">')
    .replaceAll("%%CLOZE_BLANK_END%%", "</span>")
    .replaceAll("%%CLOZE_REVEAL%%", '<span class="cloze-reveal">')
    .replaceAll("%%CLOZE_REVEAL_END%%", "</span>");
  return sanitizeHtml(html);
}

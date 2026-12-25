const CLOZE_RE = /\{\{c(\d+)::([\s\S]*?)(?:::([\s\S]*?))?\}\}/g;

export function parseCloze(text) {
  const source = String(text ?? "");
  const deletions = [];
  const indices = new Set();
  let match;
  const re = new RegExp(CLOZE_RE.source, "g");
  while ((match = re.exec(source))) {
    const index = Number(match[1]);
    if (!Number.isInteger(index) || index < 1) continue;
    deletions.push({
      index,
      answer: match[2],
      hint: match[3] ?? "",
      raw: match[0],
    });
    indices.add(index);
  }
  return {
    deletions,
    indices: [...indices].sort((a, b) => a - b),
  };
}

export function clozeIndices(text) {
  return parseCloze(text).indices;
}

export function renderCloze(text, activeIndex, revealed) {
  const source = String(text ?? "");
  return source.replace(CLOZE_RE, (_raw, n, answer, hint) => {
    const index = Number(n);
    const isActive = index === Number(activeIndex);
    if (!isActive) return answer;
    if (revealed) return `[[CLOZE_REVEAL]]${answer}[[/CLOZE_REVEAL]]`;
    const shown = hint && hint.trim() ? hint : "…";
    return `[[CLOZE_BLANK]]${shown}[[/CLOZE_BLANK]]`;
  });
}

export function clozePlain(text, activeIndex, revealed) {
  return renderCloze(text, activeIndex, revealed)
    .replaceAll("[[CLOZE_REVEAL]]", "")
    .replaceAll("[[/CLOZE_REVEAL]]", "")
    .replaceAll("[[CLOZE_BLANK]]", "[")
    .replaceAll("[[/CLOZE_BLANK]]", "]");
}

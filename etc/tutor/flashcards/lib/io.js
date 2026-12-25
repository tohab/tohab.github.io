import { cardsForNote, createNote, defaultDeck } from "./model.js";
import { migrateState } from "./storage.js";

export function exportBackup(state) {
  return {
    format: "tutor-flashcards-backup",
    version: 1,
    exportedAt: new Date().toISOString(),
    settings: state.settings,
    decks: state.decks,
    notes: state.notes,
    cards: state.cards,
    reviewLog: state.reviewLog,
    daily: state.daily,
  };
}

export function parseBackup(text) {
  const data = JSON.parse(text);
  if (!data || typeof data !== "object") throw new Error("Backup is not an object");
  if (data.format && data.format !== "tutor-flashcards-backup") {
    throw new Error("Unrecognized backup format");
  }
  return migrateState(data);
}

export function mergeBackup(current, incoming) {
  const deckIds = new Set(current.decks.map((deck) => deck.id));
  const noteIds = new Set(current.notes.map((note) => note.id));
  const cardIds = new Set(current.cards.map((card) => card.id));
  const logIds = new Set(current.reviewLog.map((log) => log.id));
  return {
    ...current,
    settings: { ...incoming.settings, ...current.settings },
    decks: [...current.decks, ...incoming.decks.filter((deck) => !deckIds.has(deck.id))],
    notes: [...current.notes, ...incoming.notes.filter((note) => !noteIds.has(note.id))],
    cards: [...current.cards, ...incoming.cards.filter((card) => !cardIds.has(card.id))],
    reviewLog: [...current.reviewLog, ...incoming.reviewLog.filter((log) => !logIds.has(log.id))],
    daily: { ...incoming.daily, ...current.daily },
    undo: null,
    seeded: true,
  };
}

function splitDelimitedLine(line, delimiter) {
  const cells = [];
  let current = "";
  let quoted = false;
  for (let i = 0; i < line.length; i += 1) {
    const ch = line[i];
    if (ch === '"') {
      if (quoted && line[i + 1] === '"') {
        current += '"';
        i += 1;
      } else quoted = !quoted;
    } else if (ch === delimiter && !quoted) {
      cells.push(current);
      current = "";
    } else current += ch;
  }
  cells.push(current);
  return cells.map((cell) => cell.trim());
}

export function parseDeckTable(text) {
  const lines = String(text ?? "")
    .replace(/^\uFEFF/, "")
    .split(/\r?\n/)
    .map((line) => line.trimEnd())
    .filter((line) => line.trim() && !line.trim().startsWith("#"));
  if (!lines.length) return [];
  const delimiter = lines[0].includes("\t") ? "\t" : ",";
  const rows = lines.map((line) => splitDelimitedLine(line, delimiter));
  const header = rows[0].map((cell) => cell.toLowerCase());
  const hasHeader = header.includes("front") || header.includes("back") || header.includes("tags");
  const body = hasHeader ? rows.slice(1) : rows;
  const frontIdx = hasHeader ? Math.max(0, header.indexOf("front")) : 0;
  const backIdx = hasHeader ? (header.indexOf("back") >= 0 ? header.indexOf("back") : 1) : 1;
  const tagsIdx = hasHeader ? header.indexOf("tags") : 2;
  return body
    .filter((row) => row.some(Boolean))
    .map((row) => ({
      front: row[frontIdx] || "",
      back: row[backIdx] || "",
      tags: tagsIdx >= 0 ? row[tagsIdx] || "" : "",
    }));
}

export function importRowsIntoDeck(state, deckId, rows, now = new Date()) {
  const created = [];
  rows.forEach((row) => {
    const isCloze = /\{\{c\d+::/.test(row.front) || /\{\{c\d+::/.test(row.back);
    const note = createNote({
      deckId,
      type: isCloze ? "cloze" : "basic",
      front: isCloze ? "" : row.front,
      back: isCloze ? "" : row.back,
      clozeText: isCloze ? row.front || row.back : "",
      extra: isCloze ? row.back : "",
      tags: row.tags,
      createdAt: now.toISOString(),
    });
    state.notes.push(note);
    const cards = cardsForNote(note, [], now);
    state.cards.push(...cards);
    created.push(note);
  });
  return created;
}

export function ensureDeck(state, name) {
  let deck = state.decks.find((item) => item.name === name);
  if (!deck) {
    deck = defaultDeck({ name });
    state.decks.push(deck);
  }
  return deck;
}

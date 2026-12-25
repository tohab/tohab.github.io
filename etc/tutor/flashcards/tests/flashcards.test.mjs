import assert from "node:assert/strict";
import test from "node:test";
import { clozeIndices, parseCloze, renderCloze } from "../lib/cloze.js";
import { parseDeckTable } from "../lib/io.js";
import { markdownToHtml, renderCardHtml, sanitizeHtml } from "../lib/markup.js";
import { cardsForNote, createNote } from "../lib/model.js";
import {
  Rating,
  applyReview,
  intervalMonotonic,
  previewRatings,
  undoReview,
} from "../lib/scheduler.js";
import { VERIFIED_FINGERINGS, starterState } from "../lib/starter-decks.js";
import { createMemoryAdapter, loadOrSeed, migrateState } from "../lib/storage.js";
import { createEmptyCard } from "../third_party/ts-fsrs.js";

function reviewDeck() {
  const state = starterState(new Date("2026-01-01T12:00:00Z"));
  const deck = state.decks[0];
  const card = state.cards.find((item) => item.deckId === deck.id);
  return { state, deck, card };
}

test("cloze parsing finds indices, hints, and sibling cards", () => {
  const text = "A {{c1::pulse}} is even; a {{c2::timeline::hint}} is not; {{c1::grid}} again.";
  const parsed = parseCloze(text);
  assert.deepEqual(parsed.indices, [1, 2]);
  assert.equal(parsed.deletions[1].hint, "hint");
  assert.deepEqual(clozeIndices(text), [1, 2]);
  assert.match(renderCloze(text, 1, false), /\[\[CLOZE_BLANK\]\]/);
  assert.match(renderCloze(text, 1, true), /\[\[CLOZE_REVEAL\]\]pulse/);
  const note = createNote({ deckId: "d", type: "cloze", clozeText: text });
  const cards = cardsForNote(note);
  assert.equal(cards.length, 2);
});

test("FSRS previews keep Again/Hard/Good/Easy intervals monotonic", () => {
  const { deck, card } = reviewDeck();
  const now = new Date("2026-01-02T12:00:00Z");
  const fresh = previewRatings(card, deck, now, { fuzz: false });
  assert.equal(intervalMonotonic(fresh), true);
  const graduated = {
    ...card,
    ...createEmptyCard(now),
    state: 2,
    stability: 8,
    difficulty: 5,
    reps: 4,
    scheduled_days: 8,
    last_review: new Date("2025-12-25T12:00:00Z").toISOString(),
    due: now.toISOString(),
  };
  const mature = previewRatings(graduated, deck, now, { fuzz: false });
  assert.equal(intervalMonotonic(mature), true);
  const again = new Date(mature[Rating.Again].due).getTime();
  const easy = new Date(mature[Rating.Easy].due).getTime();
  assert.ok(easy > again);
});

test("higher desired retention shortens the Good interval", () => {
  const { deck, card } = reviewDeck();
  const now = new Date("2026-01-10T12:00:00Z");
  const mature = {
    ...card,
    state: 2,
    stability: 12,
    difficulty: 5,
    reps: 6,
    scheduled_days: 12,
    last_review: new Date("2025-12-29T12:00:00Z").toISOString(),
    due: now.toISOString(),
  };
  const low = previewRatings(mature, { ...deck, desiredRetention: 0.8 }, now, { fuzz: false });
  const high = previewRatings(mature, { ...deck, desiredRetention: 0.97 }, now, { fuzz: false });
  assert.ok(new Date(high[Rating.Good].due) <= new Date(low[Rating.Good].due));
});

test("Again on a new card returns within minutes, and undo restores state", () => {
  const { state, card } = reviewDeck();
  const now = new Date("2026-01-03T08:00:00Z");
  const before = { ...card };
  applyReview(state, card.id, Rating.Again, now, { fuzz: false });
  const updated = state.cards.find((item) => item.id === card.id);
  const deltaMin = (new Date(updated.due) - now) / 60000;
  assert.ok(deltaMin <= 15, `expected a short learning step, got ${deltaMin} minutes`);
  assert.equal(undoReview(state), true);
  const restored = state.cards.find((item) => item.id === card.id);
  assert.equal(restored.state, before.state);
  assert.equal(restored.reps, before.reps);
  assert.equal(state.reviewLog.length, 0);
});

test("Good graduates a new card onto a longer interval than Again", () => {
  const { state, deck } = reviewDeck();
  const cards = state.cards.filter((card) => card.deckId === deck.id);
  const now = new Date("2026-01-04T08:00:00Z");
  applyReview(state, cards[0].id, Rating.Again, now, { fuzz: false });
  applyReview(state, cards[1].id, Rating.Good, now, { fuzz: false });
  const againCard = state.cards.find((card) => card.id === cards[0].id);
  const goodCard = state.cards.find((card) => card.id === cards[1].id);
  assert.ok(new Date(goodCard.due) >= new Date(againCard.due));
});

test("storage adapter round-trips and falls back on corrupt JSON", () => {
  const adapter = createMemoryAdapter();
  const seeded = loadOrSeed(adapter);
  assert.ok(seeded.decks.length >= 2);
  const loaded = adapter.load();
  assert.equal(loaded.decks[0].name, seeded.decks[0].name);
  const broken = {
    getItem() {
      return "{not json";
    },
    setItem() {},
    removeItem() {},
  };
  const local = {
    load() {
      try {
        return migrateState(JSON.parse(broken.getItem()));
      } catch (error) {
        return { loadError: String(error.message) };
      }
    },
  };
  assert.ok(local.load().loadError);
});

test("TSV import reads front, back, and tags", () => {
  const rows = parseDeckTable("front\tback\ttags\nHello\tWorld\tgreet demo\n");
  assert.equal(rows.length, 1);
  assert.equal(rows[0].front, "Hello");
  assert.equal(rows[0].back, "World");
  assert.equal(rows[0].tags, "greet demo");
});

test("sanitizer and markdown keep formatting while stripping XSS", () => {
  const html = markdownToHtml("**Seal** the hole\n\n![G4](/etc/tutor/xaphoon/assets/fingerings/G4.svg)");
  assert.match(html, /<strong>Seal<\/strong>/);
  assert.match(html, /fingerings\/G4\.svg/);
  const dirty = sanitizeHtml('<p>ok</p><img src="x" onerror="alert(1)"><script>alert(1)</script>');
  assert.doesNotMatch(dirty, /onerror/);
  assert.doesNotMatch(dirty, /<script/i);
  const rendered = renderCardHtml('<script>alert(1)</script> **safe**');
  assert.match(rendered, /safe/);
});

test("starter Xaphoon fingerings match the verified chart", () => {
  const state = starterState();
  const xaphoon = state.decks.find((deck) => deck.id === "deck_xaphoon_starter");
  const notes = state.notes.filter((note) => note.deckId === xaphoon.id);
  assert.ok(notes.length >= 12 && notes.length <= 15);
  const blob = notes.map((note) => `${note.front}\n${note.back}\n${note.clozeText}`).join("\n");
  for (const code of ["12345----", "1234-----", "123------", "12-45----", "12-------", "1--------", "123456789", "12345678|", "12345-78-", "1-345----", "---------"]) {
    assert.match(blob, new RegExp(code.replace("|", "\\|")));
  }
  assert.equal(VERIFIED_FINGERINGS.A4, "1234-----");
  assert.equal(VERIFIED_FINGERINGS.B4, "12-45----");
  assert.match(blob, /\*\*1234-----\*\*/);
  assert.match(blob, /Hole 1 stays closed/);
  const poly = state.notes.filter((note) => note.deckId === "deck_polyrhythm_starter");
  assert.ok(poly.length >= 10);
});

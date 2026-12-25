import { clozeIndices } from "./cloze.js";
import { uid } from "./time.js";

export const CARD_NEW = 0;
export const CARD_LEARNING = 1;
export const CARD_REVIEW = 2;
export const CARD_RELEARNING = 3;

export function defaultDeck(overrides = {}) {
  return {
    id: uid("deck"),
    name: "New deck",
    description: "",
    newPerDay: 20,
    desiredRetention: 0.9,
    learningSteps: ["1m", "10m"],
    relearningSteps: ["10m"],
    starter: false,
    createdAt: new Date().toISOString(),
    ...overrides,
  };
}

export function emptyFsrsCard(now = new Date()) {
  return {
    due: now.toISOString(),
    stability: 0,
    difficulty: 0,
    elapsed_days: 0,
    scheduled_days: 0,
    learning_steps: 0,
    reps: 0,
    lapses: 0,
    state: CARD_NEW,
    last_review: null,
  };
}

export function createNote(fields) {
  const now = new Date().toISOString();
  return {
    id: fields.id || uid("note"),
    deckId: fields.deckId,
    type: fields.type || "basic",
    front: fields.front || "",
    back: fields.back || "",
    extra: fields.extra || "",
    clozeText: fields.clozeText || "",
    tags: Array.isArray(fields.tags)
      ? fields.tags
      : String(fields.tags || "")
          .split(/[,\s]+/)
          .map((tag) => tag.trim())
          .filter(Boolean),
    createdAt: fields.createdAt || now,
    updatedAt: now,
  };
}

export function cardsForNote(note, existingCards = [], now = new Date()) {
  const previous = existingCards.filter((card) => card.noteId === note.id);
  const byOrd = new Map(previous.map((card) => [card.ord, card]));
  const ords = [];
  if (note.type === "basic-reversed") ords.push(0, 1);
  else if (note.type === "cloze") {
    const indices = clozeIndices(note.clozeText || note.front);
    (indices.length ? indices : [1]).forEach((index) => ords.push(index));
  } else ords.push(0);

  return ords.map((ord) => {
    const prior = byOrd.get(ord);
    if (prior) {
      return { ...prior, deckId: note.deckId, noteId: note.id, ord };
    }
    return {
      id: uid("card"),
      noteId: note.id,
      deckId: note.deckId,
      ord,
      suspended: false,
      buriedUntil: null,
      ...emptyFsrsCard(now),
    };
  });
}

export function serializeFsrsCard(card) {
  return {
    due: card.due instanceof Date ? card.due.toISOString() : card.due,
    stability: card.stability,
    difficulty: card.difficulty,
    elapsed_days: card.elapsed_days,
    scheduled_days: card.scheduled_days,
    learning_steps: card.learning_steps ?? card.learning_steps ?? 0,
    reps: card.reps,
    lapses: card.lapses,
    state: card.state,
    last_review: card.last_review
      ? card.last_review instanceof Date
        ? card.last_review.toISOString()
        : card.last_review
      : null,
  };
}

export function toFsrsCard(card) {
  return {
    due: card.due,
    stability: card.stability || 0,
    difficulty: card.difficulty || 0,
    elapsed_days: card.elapsed_days || 0,
    scheduled_days: card.scheduled_days || 0,
    learning_steps: card.learning_steps || 0,
    reps: card.reps || 0,
    lapses: card.lapses || 0,
    state: card.state || 0,
    last_review: card.last_review || undefined,
  };
}

export function cardPrompt(note, card) {
  if (note.type === "cloze") {
    return { kind: "cloze", text: note.clozeText || note.front, extra: note.extra, clozeIndex: card.ord };
  }
  if (note.type === "basic-reversed" && card.ord === 1) {
    return { kind: "basic", front: note.back, back: note.front, extra: note.extra };
  }
  return { kind: "basic", front: note.front, back: note.back, extra: note.extra };
}

export function noteSearchText(note) {
  return [note.front, note.back, note.extra, note.clozeText, (note.tags || []).join(" ")]
    .join(" ")
    .toLowerCase();
}

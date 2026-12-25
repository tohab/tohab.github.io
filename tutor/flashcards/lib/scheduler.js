import { fsrs, Rating, State } from "../third_party/ts-fsrs.js";
import { CARD_LEARNING, CARD_NEW, CARD_RELEARNING, CARD_REVIEW, serializeFsrsCard, toFsrsCard } from "./model.js";
import { todayBucket } from "./storage.js";
import { endOfLocalDay, formatInterval, localDateKey, nextLocalMidnight, uid } from "./time.js";

export { Rating, State };

export function schedulerForDeck(deck, { fuzz = true } = {}) {
  const retention = Math.min(0.97, Math.max(0.8, Number(deck?.desiredRetention) || 0.9));
  return fsrs({
    request_retention: retention,
    enable_fuzz: fuzz,
    enable_short_term: true,
    learning_steps: deck?.learningSteps || ["1m", "10m"],
    relearning_steps: deck?.relearningSteps || ["10m"],
  });
}

export function previewRatings(card, deck, now = new Date(), options = {}) {
  const scheduler = schedulerForDeck(deck, options);
  const preview = scheduler.repeat(toFsrsCard(card), now);
  const out = {};
  for (const rating of [Rating.Again, Rating.Hard, Rating.Good, Rating.Easy]) {
    const next = preview[rating].card;
    out[rating] = {
      card: next,
      log: preview[rating].log,
      label: formatInterval(now, next.due),
      due: next.due,
    };
  }
  return out;
}

function isBuried(card, now) {
  return Boolean(card.buriedUntil && new Date(card.buriedUntil) > now);
}

export function isStudyable(card, now = new Date()) {
  return !card.suspended && !isBuried(card, now);
}

export function deckCounts(state, deckId, now = new Date()) {
  const deck = state.decks.find((item) => item.id === deckId);
  const today = todayBucket(state, now);
  const introduced = today.newIntroduced[deckId] || 0;
  const newLimit = Math.max(0, (deck?.newPerDay ?? 20) - introduced);
  const end = endOfLocalDay(now);
  let neu = 0;
  let learn = 0;
  let due = 0;
  state.cards.forEach((card) => {
    if (card.deckId !== deckId || !isStudyable(card, now)) return;
    if (card.state === CARD_NEW) neu += 1;
    else if (card.state === CARD_LEARNING || card.state === CARD_RELEARNING) {
      if (new Date(card.due) <= end) learn += 1;
    } else if (card.state === CARD_REVIEW && new Date(card.due) <= end) due += 1;
  });
  return { new: Math.min(neu, newLimit), newTotal: neu, learn, due, newLimit };
}

export function buildQueue(state, deckId, now = new Date()) {
  const counts = deckCounts(state, deckId, now);
  const learn = [];
  const due = [];
  const fresh = [];
  state.cards.forEach((card) => {
    if (card.deckId !== deckId || !isStudyable(card, now)) return;
    if (card.state === CARD_LEARNING || card.state === CARD_RELEARNING) learn.push(card);
    else if (card.state === CARD_REVIEW && new Date(card.due) <= endOfLocalDay(now)) due.push(card);
    else if (card.state === CARD_NEW) fresh.push(card);
  });
  learn.sort((a, b) => new Date(a.due) - new Date(b.due));
  due.sort((a, b) => new Date(a.due) - new Date(b.due));
  return [...learn, ...due, ...fresh.slice(0, counts.newLimit)];
}

export function nextCard(state, deckId, now = new Date(), { learnAhead = true } = {}) {
  const queue = buildQueue(state, deckId, now);
  const ready = queue.find((card) => {
    if (card.state === CARD_LEARNING || card.state === CARD_RELEARNING) {
      return new Date(card.due) <= now || learnAhead;
    }
    return true;
  });
  return ready || null;
}

function burySiblings(state, card, now) {
  if (!state.settings?.burySiblings) return [];
  const until = nextLocalMidnight(now).toISOString();
  const buried = [];
  state.cards.forEach((sibling) => {
    if (sibling.noteId === card.noteId && sibling.id !== card.id && !sibling.suspended) {
      sibling.buriedUntil = until;
      buried.push(sibling.id);
    }
  });
  return buried;
}

export function applyReview(state, cardId, rating, now = new Date(), options = {}) {
  const card = state.cards.find((item) => item.id === cardId);
  if (!card) throw new Error("Card not found");
  const deck = state.decks.find((item) => item.id === card.deckId);
  const scheduler = schedulerForDeck(deck, options);
  const before = JSON.parse(JSON.stringify(card));
  const wasNew = card.state === CARD_NEW;
  const result = scheduler.next(toFsrsCard(card), now, rating);
  Object.assign(card, serializeFsrsCard(result.card));
  const buried = burySiblings(state, card, now);
  const log = {
    id: uid("log"),
    cardId: card.id,
    noteId: card.noteId,
    deckId: card.deckId,
    rating,
    state: before.state,
    due: before.due,
    stability: result.log.stability,
    difficulty: result.log.difficulty,
    scheduled_days: result.log.scheduled_days,
    review: now.toISOString(),
  };
  state.reviewLog.push(log);
  const bucket = todayBucket(state, now);
  bucket.reviewed += 1;
  if (rating === Rating.Again) bucket.again += 1;
  else bucket.passed += 1;
  if (wasNew) {
    bucket.newIntroduced[card.deckId] = (bucket.newIntroduced[card.deckId] || 0) + 1;
  }
  state.undo = {
    card: before,
    logId: log.id,
    buried,
    wasNew,
    deckId: card.deckId,
    dateKey: localDateKey(now),
  };
  return { card, log, previewLabel: formatInterval(now, card.due) };
}

export function undoReview(state) {
  if (!state.undo) return false;
  const snapshot = state.undo;
  const index = state.cards.findIndex((card) => card.id === snapshot.card.id);
  if (index >= 0) state.cards[index] = snapshot.card;
  state.reviewLog = state.reviewLog.filter((log) => log.id !== snapshot.logId);
  (snapshot.buried || []).forEach((id) => {
    const sibling = state.cards.find((card) => card.id === id);
    if (sibling) sibling.buriedUntil = null;
  });
  const bucket = state.daily[snapshot.dateKey];
  if (bucket) {
    bucket.reviewed = Math.max(0, (bucket.reviewed || 0) - 1);
    if (snapshot.wasNew) {
      bucket.newIntroduced[snapshot.deckId] = Math.max(0, (bucket.newIntroduced[snapshot.deckId] || 0) - 1);
    }
  }
  state.undo = null;
  return true;
}

export function buryCard(state, cardId, now = new Date()) {
  const card = state.cards.find((item) => item.id === cardId);
  if (!card) return false;
  card.buriedUntil = nextLocalMidnight(now).toISOString();
  return true;
}

export function toggleSuspend(state, cardId) {
  const card = state.cards.find((item) => item.id === cardId);
  if (!card) return false;
  card.suspended = !card.suspended;
  return card.suspended;
}

export function resetCard(card, now = new Date()) {
  card.due = now.toISOString();
  card.stability = 0;
  card.difficulty = 0;
  card.elapsed_days = 0;
  card.scheduled_days = 0;
  card.learning_steps = 0;
  card.reps = 0;
  card.lapses = 0;
  card.state = CARD_NEW;
  card.last_review = null;
  card.buriedUntil = null;
}

export function intervalMonotonic(preview) {
  const again = new Date(preview[Rating.Again].due).getTime();
  const hard = new Date(preview[Rating.Hard].due).getTime();
  const good = new Date(preview[Rating.Good].due).getTime();
  const easy = new Date(preview[Rating.Easy].due).getTime();
  return again <= hard && hard <= good && good <= easy;
}

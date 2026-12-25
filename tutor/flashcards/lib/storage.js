import { starterState } from "./starter-decks.js";
import { localDateKey } from "./time.js";

export const STORAGE_KEY = "tutor.flashcards.v1";
export const SCHEMA_VERSION = 1;

export function emptyState() {
  return {
    version: SCHEMA_VERSION,
    settings: {
      theme: "system",
      burySiblings: true,
    },
    decks: [],
    notes: [],
    cards: [],
    reviewLog: [],
    daily: {},
    undo: null,
    seeded: false,
  };
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

export function migrateState(raw) {
  if (!raw || typeof raw !== "object") return emptyState();
  const state = { ...emptyState(), ...raw };
  state.version = SCHEMA_VERSION;
  state.settings = { ...emptyState().settings, ...(raw.settings || {}) };
  state.decks = Array.isArray(raw.decks) ? raw.decks : [];
  state.notes = Array.isArray(raw.notes) ? raw.notes : [];
  state.cards = Array.isArray(raw.cards) ? raw.cards : [];
  state.reviewLog = Array.isArray(raw.reviewLog) ? raw.reviewLog : [];
  state.daily = raw.daily && typeof raw.daily === "object" ? raw.daily : {};
  state.undo = raw.undo ?? null;
  state.seeded = Boolean(raw.seeded);
  return state;
}

export function createMemoryAdapter(initial = null) {
  let memory = initial ? clone(initial) : null;
  return {
    name: "memory",
    load() {
      return memory ? migrateState(clone(memory)) : null;
    },
    save(state) {
      memory = clone(state);
      return { ok: true };
    },
    clear() {
      memory = null;
    },
  };
}

export function createLocalStorageAdapter(storage = globalThis.localStorage, key = STORAGE_KEY) {
  return {
    name: "localStorage",
    load() {
      try {
        const raw = storage.getItem(key);
        if (!raw) return null;
        return migrateState(JSON.parse(raw));
      } catch (error) {
        try {
          storage.setItem(`${key}.corrupt`, storage.getItem(key) || "");
        } catch {
          /* ignore quota issues while recording the corrupt payload */
        }
        return { ...emptyState(), loadError: String(error && error.message ? error.message : error) };
      }
    },
    save(state) {
      try {
        const payload = { ...state, version: SCHEMA_VERSION, savedAt: new Date().toISOString() };
        storage.setItem(key, JSON.stringify(payload));
        return { ok: true };
      } catch (error) {
        return { ok: false, error: String(error && error.message ? error.message : error) };
      }
    },
    clear() {
      storage.removeItem(key);
    },
  };
}

export function loadOrSeed(adapter) {
  const loaded = adapter.load();
  if (loaded && loaded.decks && loaded.decks.length) return loaded;
  if (loaded && loaded.seeded) return loaded;
  const seeded = starterState();
  adapter.save(seeded);
  return seeded;
}

export function todayBucket(state, date = new Date()) {
  const key = localDateKey(date);
  if (!state.daily[key]) {
    state.daily[key] = { reviewed: 0, newIntroduced: {}, again: 0, passed: 0 };
  }
  if (!state.daily[key].newIntroduced) state.daily[key].newIntroduced = {};
  return state.daily[key];
}

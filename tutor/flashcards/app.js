import { clozePlain, renderCloze } from "./lib/cloze.js";
import { exportBackup, importRowsIntoDeck, mergeBackup, parseBackup, parseDeckTable } from "./lib/io.js";
import { renderCardHtml } from "./lib/markup.js";
import { cardPrompt, cardsForNote, createNote, defaultDeck, noteSearchText } from "./lib/model.js";
import {
  Rating,
  applyReview,
  buryCard,
  deckCounts,
  nextCard,
  previewRatings,
  resetCard as resetCardFields,
  toggleSuspend,
  undoReview,
} from "./lib/scheduler.js";
import { dueTodayCount, forecast, retentionEstimate, reviewedToday, stateBreakdown, streakDays } from "./lib/stats.js";
import { resetStarterDecks } from "./lib/starter-decks.js";
import { createLocalStorageAdapter, loadOrSeed } from "./lib/storage.js";

const storageAdapter = createLocalStorageAdapter();
const app = document.getElementById("app");
const modalRoot = document.getElementById("modal-root");
const studyDock = document.getElementById("study-dock");
const themeToggle = document.getElementById("theme-toggle");
const moreBtn = document.getElementById("more-btn");
const moreMenu = document.getElementById("more-menu");

let state = loadOrSeed(storageAdapter);
let route = parseRoute();
let review = { deckId: null, cardId: null, revealed: false };
let browse = { q: "", deckId: "all", tag: "all", state: "all" };
let addDraft = emptyDraft();

function emptyDraft(deckId) {
  return {
    id: "",
    deckId: deckId || state.decks[0]?.id || "",
    type: "basic",
    front: "",
    back: "",
    extra: "",
    clozeText: "",
    tags: "",
  };
}

function parseRoute() {
  const raw = location.hash.replace(/^#/, "");
  const hash = raw.replace(/^\//, "") || "decks";
  const parts = hash.split("/").filter(Boolean);
  if (parts[0] === "study" && parts[1]) return { name: "study", deckId: decodeURIComponent(parts[1]) };
  if (parts[0] === "review" && parts[1]) return { name: "study", deckId: decodeURIComponent(parts[1]) };
  if (parts[0] === "add") return { name: "add", noteId: parts[1] ? decodeURIComponent(parts[1]) : "" };
  if (parts[0] === "browse") return { name: "browse" };
  if (parts[0] === "stats") return { name: "stats" };
  if (parts[0] === "options" && parts[1]) return { name: "options", deckId: decodeURIComponent(parts[1]) };
  return { name: "decks" };
}

function go(hash) {
  if (location.hash !== hash) location.hash = hash;
  else {
    route = parseRoute();
    render();
  }
}

function persist() {
  storageAdapter.save(state);
}

function applyTheme() {
  const setting = state.settings.theme || "system";
  const dark = setting === "dark" || (setting === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.themeSetting = setting;
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  themeToggle.textContent = dark ? "☾" : "☀";
  themeToggle.setAttribute("aria-label", `Theme: ${setting}`);
}

function cycleTheme() {
  const order = ["system", "light", "dark"];
  const current = state.settings.theme || "system";
  state.settings.theme = order[(order.indexOf(current) + 1) % order.length];
  persist();
  applyTheme();
}

function deckById(id) {
  return state.decks.find((deck) => deck.id === id);
}
function noteById(id) {
  return state.notes.find((note) => note.id === id);
}
function cardById(id) {
  return state.cards.find((card) => card.id === id);
}

function escapeAttr(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;");
}

function setNav(active) {
  document.querySelectorAll(".anki-nav a").forEach((link) => {
    if (link.dataset.nav === active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
}

function closeMenus() {
  moreMenu.hidden = true;
  moreBtn.setAttribute("aria-expanded", "false");
  document.querySelectorAll(".dock-more .menu").forEach((menu) => {
    menu.hidden = true;
  });
}

function renderDecks() {
  const rows = state.decks
    .map((deck) => {
      const counts = deckCounts(state, deck.id);
      return `<tr data-study="${escapeAttr(deck.id)}">
        <td><a class="deck-link" href="#study/${encodeURIComponent(deck.id)}">${escapeAttr(deck.name)}</a></td>
        <td class="n-new">${counts.new}</td>
        <td class="n-learn">${counts.learn}</td>
        <td class="n-due">${counts.due}</td>
        <td><a class="gear" href="#options/${encodeURIComponent(deck.id)}" aria-label="Deck options for ${escapeAttr(deck.name)}">⚙</a></td>
      </tr>`;
    })
    .join("");
  app.innerHTML = `
    <table class="deck-table">
      <thead><tr><th>Deck</th><th>New</th><th>Learn</th><th>Due</th><th>⚙</th></tr></thead>
      <tbody>${rows || `<tr><td colspan="5" class="empty">No decks yet.</td></tr>`}</tbody>
    </table>
    <div class="action-row">
      <button type="button" data-action="new-deck">+ Create Deck</button>
      <button type="button" class="secondary" data-action="import-file">Import File</button>
    </div>
    <p class="status-line">Studied ${reviewedToday(state)} card${reviewedToday(state) === 1 ? "" : "s"} today · Saved in this browser</p>
  `;
}

function currentReviewCard() {
  if (!review.deckId) return null;
  if (review.cardId) {
    const existing = cardById(review.cardId);
    if (existing && existing.deckId === review.deckId) return existing;
  }
  const next = nextCard(state, review.deckId);
  review.cardId = next ? next.id : null;
  review.revealed = false;
  return next;
}

function queueClass(card) {
  if (!card) return "";
  if (card.state === 0) return "new";
  if (card.state === 1 || card.state === 3) return "learn";
  return "due";
}

function renderStudy() {
  const deck = deckById(route.deckId);
  if (!deck) {
    app.innerHTML = `<p class="empty">That deck is missing. <a href="#decks">Back to decks</a></p>`;
    studyDock.hidden = true;
    return;
  }
  review.deckId = deck.id;
  const counts = deckCounts(state, deck.id);
  const card = currentReviewCard();
  const active = queueClass(card);
  const head = `
    <div class="study-head">
      <a href="#decks">← Decks</a>
      <span class="deck-name">${escapeAttr(deck.name)}</span>
    </div>
    <div class="queue" aria-label="New, learn, and due counts">
      <span class="new ${active === "new" ? "active" : ""}">New ${counts.new}</span>
      <span class="learn ${active === "learn" ? "active" : ""}">Learn ${counts.learn}</span>
      <span class="due ${active === "due" ? "active" : ""}">Due ${counts.due}</span>
    </div>`;
  if (!card) {
    app.innerHTML = `${head}<div class="card-face"><p>Congratulations! No more cards are ready in this deck right now.</p></div>`;
    studyDock.hidden = false;
    studyDock.innerHTML = `<div class="dock-inner"><div class="dock-strip">
      <a class="dock-link" href="#decks">Decks</a>
      <span class="center">Session complete</span>
      <span class="right"><button type="button" class="dock-link" data-action="undo">Undo</button></span>
    </div></div>`;
    return;
  }
  const note = noteById(card.noteId);
  const prompt = cardPrompt(note, card);
  let frontHtml = "";
  let backHtml = "";
  if (prompt.kind === "cloze") {
    frontHtml = renderCardHtml(renderCloze(prompt.text, prompt.clozeIndex, review.revealed));
    backHtml = "";
  } else {
    frontHtml = renderCardHtml(prompt.front);
    backHtml = renderCardHtml(prompt.back);
  }
  const extra = prompt.extra ? `<div class="extra">${renderCardHtml(prompt.extra)}</div>` : "";
  app.innerHTML = `${head}
    <article class="card-face" aria-live="polite">
      <div class="front">${frontHtml}</div>
      ${review.revealed && prompt.kind !== "cloze" ? `<hr>${backHtml}${extra}` : ""}
      ${review.revealed && prompt.kind === "cloze" ? extra : ""}
    </article>`;
  const preview = previewRatings(card, deck, new Date(), { fuzz: false });
  const ratings = review.revealed
    ? `<div class="rating-bar" role="group" aria-label="Rate recall">
        <div class="rate-col"><span class="ival">${preview[Rating.Again].label}</span><button type="button" class="rate again" data-rate="1">Again</button></div>
        <div class="rate-col"><span class="ival">${preview[Rating.Hard].label}</span><button type="button" class="rate hard" data-rate="2">Hard</button></div>
        <div class="rate-col"><span class="ival">${preview[Rating.Good].label}</span><button type="button" class="rate good" data-rate="3">Good</button></div>
        <div class="rate-col"><span class="ival">${preview[Rating.Easy].label}</span><button type="button" class="rate easy" data-rate="4">Easy</button></div>
      </div>`
    : `<button type="button" class="show-answer" data-action="reveal">Show Answer</button>`;
  studyDock.hidden = false;
  studyDock.innerHTML = `<div class="dock-inner">
    ${ratings}
    <div class="dock-strip">
      <button type="button" class="dock-link" data-action="edit-current">Edit</button>
      <span class="center">Space show · 1–4 rate · Z undo</span>
      <span class="right dock-more">
        <button type="button" class="dock-link" data-action="toggle-dock-more" aria-haspopup="true">More ▾</button>
        <div class="menu" hidden>
          <button type="button" data-action="undo">Undo (Z)</button>
          <button type="button" data-action="bury">Bury (B)</button>
          <button type="button" data-action="suspend">${card.suspended ? "Unsuspend" : "Suspend"} (S)</button>
          <button type="button" data-action="options" data-deck="${escapeAttr(deck.id)}">Deck Options</button>
        </div>
      </span>
    </div>
  </div>`;
}

function cardStateLabel(card) {
  if (card.suspended) return "Suspended";
  if (card.buriedUntil && new Date(card.buriedUntil) > new Date()) return "Buried";
  return ["New", "Learning", "Review", "Relearning"][card.state] || "New";
}

function renderBrowse() {
  const tags = [...new Set(state.notes.flatMap((note) => note.tags || []))].sort();
  const rows = state.cards
    .map((card) => ({ card, note: noteById(card.noteId), deck: deckById(card.deckId) }))
    .filter(({ card, note, deck }) => {
      if (!note || !deck) return false;
      if (browse.deckId !== "all" && card.deckId !== browse.deckId) return false;
      if (browse.tag !== "all" && !(note.tags || []).includes(browse.tag)) return false;
      const label = cardStateLabel(card);
      if (browse.state !== "all" && label !== browse.state && !(browse.state === "Learning" && label === "Relearning")) return false;
      if (browse.q && !noteSearchText(note).includes(browse.q.toLowerCase())) return false;
      return true;
    });
  app.innerHTML = `
    <div class="filter-row">
      <input id="browse-q" type="search" placeholder="Search text" value="${escapeAttr(browse.q)}" aria-label="Search cards">
      <select id="browse-deck" aria-label="Filter by deck">
        <option value="all">All decks</option>
        ${state.decks.map((deck) => `<option value="${escapeAttr(deck.id)}" ${browse.deckId === deck.id ? "selected" : ""}>${escapeAttr(deck.name)}</option>`).join("")}
      </select>
      <select id="browse-tag" aria-label="Filter by tag">
        <option value="all">All tags</option>
        ${tags.map((tag) => `<option value="${escapeAttr(tag)}" ${browse.tag === tag ? "selected" : ""}>${escapeAttr(tag)}</option>`).join("")}
      </select>
      <select id="browse-state" aria-label="Filter by state">
        ${["all", "New", "Learning", "Review", "Suspended", "Buried"].map((label) => `<option value="${label}" ${browse.state === label ? "selected" : ""}>${label === "all" ? "All states" : label}</option>`).join("")}
      </select>
    </div>
    <p class="muted">${rows.length} card${rows.length === 1 ? "" : "s"}</p>
    ${rows
      .map(({ card, note, deck }) => {
        const prompt = cardPrompt(note, card);
        const preview = prompt.kind === "cloze" ? clozePlain(prompt.text, prompt.clozeIndex, false) : prompt.front;
        return `<article class="browser-row">
          <div class="browser-meta">${escapeAttr(deck.name)} · ${escapeAttr(note.type)} · ${cardStateLabel(card)} · ${(note.tags || []).join(", ") || "no tags"}</div>
          <p>${escapeAttr(preview).slice(0, 220)}</p>
          <div class="row-actions">
            <button type="button" data-action="edit-note" data-note="${escapeAttr(note.id)}">Edit</button>
            <button type="button" data-action="toggle-suspend" data-card="${escapeAttr(card.id)}">${card.suspended ? "Unsuspend" : "Suspend"}</button>
            <button type="button" data-action="reset-card" data-card="${escapeAttr(card.id)}">Reset progress</button>
            <button type="button" data-action="delete-note" data-note="${escapeAttr(note.id)}">Delete</button>
          </div>
        </article>`;
      })
      .join("") || '<p class="empty">No cards match these filters.</p>'}
  `;
}

function renderStats() {
  const bars = forecast(state, 14);
  const max = Math.max(1, ...bars.map((bar) => bar.count));
  const breakdown = stateBreakdown(state);
  const retention = retentionEstimate(state);
  app.innerHTML = `
    <div class="grid-2">
      <article class="stat-card"><span class="muted">Due today</span><strong>${dueTodayCount(state)}</strong></article>
      <article class="stat-card"><span class="muted">Reviewed today</span><strong>${reviewedToday(state)}</strong></article>
      <article class="stat-card"><span class="muted">Streak</span><strong>${streakDays(state)} day${streakDays(state) === 1 ? "" : "s"}</strong></article>
      <article class="stat-card"><span class="muted">Review retention</span><strong>${retention == null ? "—" : `${Math.round(retention * 100)}%`}</strong></article>
    </div>
    <section class="panel">
      <h2>14-day forecast</h2>
      <div class="forecast" role="img" aria-label="Upcoming review counts for the next 14 days">
        ${bars.map((bar) => `<div class="bar-wrap"><div class="bar" style="height:${Math.round((bar.count / max) * 110)}px"></div>${bar.count}<br>${bar.key.slice(5)}</div>`).join("")}
      </div>
    </section>
    <section class="panel">
      <h2>Card states</h2>
      ${Object.entries(breakdown)
        .map(([label, count]) => `<span class="pill ${label === "New" ? "new" : label === "Learning" ? "learn" : "due"}">${label} ${count}</span>`)
        .join("")}
    </section>
  `;
}

function previewHtml(draft) {
  if (draft.type === "cloze") {
    const text = draft.clozeText || "{{c1::answer}}";
    return {
      front: renderCardHtml(renderCloze(text, 1, false)),
      back: renderCardHtml(renderCloze(text, 1, true)),
    };
  }
  return {
    front: renderCardHtml(draft.front || "Front preview"),
    back: renderCardHtml(draft.back || "Back preview"),
  };
}

function renderAdd() {
  if (route.noteId) {
    const note = noteById(route.noteId);
    if (note && addDraft.id !== note.id) {
      addDraft = {
        id: note.id,
        deckId: note.deckId,
        type: note.type,
        front: note.front,
        back: note.back,
        extra: note.extra,
        clozeText: note.clozeText,
        tags: (note.tags || []).join(", "),
      };
    }
  } else if (addDraft.id) {
    addDraft = emptyDraft(addDraft.deckId);
  }
  const preview = previewHtml(addDraft);
  const cloze = addDraft.type === "cloze";
  app.innerHTML = `
    <form id="note-form" class="add-grid">
      <div>
        <input type="hidden" name="id" value="${escapeAttr(addDraft.id)}">
        <label>Deck
          <select name="deckId">${state.decks.map((deck) => `<option value="${escapeAttr(deck.id)}" ${addDraft.deckId === deck.id ? "selected" : ""}>${escapeAttr(deck.name)}</option>`).join("")}</select>
        </label>
        <label>Type
          <select name="type" id="note-type">
            <option value="basic" ${addDraft.type === "basic" ? "selected" : ""}>Basic</option>
            <option value="basic-reversed" ${addDraft.type === "basic-reversed" ? "selected" : ""}>Basic (and reversed)</option>
            <option value="cloze" ${addDraft.type === "cloze" ? "selected" : ""}>Cloze</option>
          </select>
        </label>
        <div id="basic-fields" ${cloze ? "hidden" : ""}>
          <label>Front <textarea name="front">${escapeAttr(addDraft.front)}</textarea></label>
          <label>Back <textarea name="back">${escapeAttr(addDraft.back)}</textarea></label>
        </div>
        <div id="cloze-fields" ${cloze ? "" : "hidden"}>
          <label>Cloze text <textarea name="clozeText" placeholder="The capital is {{c1::Paris}}.">${escapeAttr(addDraft.clozeText)}</textarea></label>
        </div>
        <label>Extra <textarea name="extra">${escapeAttr(addDraft.extra)}</textarea></label>
        <label>Tags <input name="tags" value="${escapeAttr(addDraft.tags)}"></label>
        <div class="action-row">
          <button class="btn" type="submit">${addDraft.id ? "Save" : "Add"}</button>
        </div>
      </div>
      <div>
        <div class="preview-label">Front preview</div>
        <div class="add-preview" id="preview-front">${preview.front}</div>
        <div class="preview-label">Back preview</div>
        <div class="add-preview" id="preview-back">${preview.back}</div>
      </div>
    </form>
  `;
}

function renderOptions() {
  const deck = deckById(route.deckId);
  if (!deck) {
    app.innerHTML = `<p class="empty">Deck not found. <a href="#decks">Back to decks</a></p>`;
    return;
  }
  const retention = Number(deck.desiredRetention || 0.9);
  app.innerHTML = `
    <p><a href="#decks">← Decks</a></p>
    <h1>Deck options</h1>
    <form id="deck-options-form">
      <input type="hidden" name="id" value="${escapeAttr(deck.id)}">
      <label>Name <input name="name" value="${escapeAttr(deck.name)}" required></label>
      <label>Description <input name="description" value="${escapeAttr(deck.description || "")}"></label>
      <label>New cards / day <input name="newPerDay" type="number" min="0" max="999" value="${deck.newPerDay ?? 20}"></label>
      <label>Desired retention <input id="retention" name="desiredRetention" type="range" min="0.80" max="0.97" step="0.01" value="${retention}"></label>
      <p class="help">Current: <span id="retention-label">${Math.round(retention * 100)}%</span>. Default 90%.</p>
      <p class="warn-note" id="retention-warn" ${retention > 0.95 ? "" : "hidden"}>Retention above 95% sharply increases review load.</p>
      <label><input type="checkbox" name="burySiblings" ${state.settings.burySiblings ? "checked" : ""}> Bury sibling cards until tomorrow</label>
      <div class="action-row">
        <button class="btn" type="submit">Save</button>
        <a class="btn secondary" href="#decks">Cancel</a>
      </div>
    </form>
  `;
}

function render() {
  applyTheme();
  closeMenus();
  const studying = route.name === "study";
  document.body.classList.toggle("studying", studying);
  if (!studying) {
    studyDock.hidden = true;
    studyDock.innerHTML = "";
  }
  const nav = route.name === "study" || route.name === "options" ? "decks" : route.name;
  setNav(nav);
  if (route.name === "study") renderStudy();
  else if (route.name === "browse") renderBrowse();
  else if (route.name === "stats") renderStats();
  else if (route.name === "add") renderAdd();
  else if (route.name === "options") renderOptions();
  else renderDecks();
}

function closeModal() {
  modalRoot.innerHTML = "";
}

function openModal(html) {
  modalRoot.innerHTML = `<div class="modal-backdrop" data-action="close-modal"><div class="modal" role="dialog" aria-modal="true">${html}</div></div>`;
}

function download(filename, text, type) {
  const blob = new Blob([text], { type });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function pickFile(accept) {
  return new Promise((resolve) => {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = accept;
    input.addEventListener("change", () => resolve(input.files && input.files[0]));
    input.click();
  });
}

async function importJson() {
  const file = await pickFile("application/json,.json");
  if (!file) return;
  const incoming = parseBackup(await file.text());
  openModal(`<h2>Import JSON backup</h2>
    <p>Replace everything in this browser, or merge new decks and cards into the current collection?</p>
    <div class="action-row">
      <button class="btn" type="button" data-action="import-replace">Replace</button>
      <button class="btn secondary" type="button" data-action="import-merge">Merge</button>
      <button class="btn secondary" type="button" data-action="close-modal">Cancel</button>
    </div>`);
  modalRoot.dataset.pendingImport = JSON.stringify(incoming);
}

async function importTable() {
  const file = await pickFile(".tsv,.csv,text/tab-separated-values,text/csv");
  if (!file) return;
  const rows = parseDeckTable(await file.text());
  const deck = deckById(browse.deckId !== "all" ? browse.deckId : state.decks[0]?.id) || defaultDeck({ name: "Imported deck" });
  if (!state.decks.find((item) => item.id === deck.id)) state.decks.push(deck);
  importRowsIntoDeck(state, deck.id, rows);
  persist();
  render();
}

async function importFile() {
  const file = await pickFile(".json,.tsv,.csv,application/json,text/csv");
  if (!file) return;
  const text = await file.text();
  if (file.name.endsWith(".json") || text.trim().startsWith("{")) {
    const incoming = parseBackup(text);
    openModal(`<h2>Import JSON backup</h2>
      <p>Replace everything in this browser, or merge new decks and cards into the current collection?</p>
      <div class="action-row">
        <button class="btn" type="button" data-action="import-replace">Replace</button>
        <button class="btn secondary" type="button" data-action="import-merge">Merge</button>
        <button class="btn secondary" type="button" data-action="close-modal">Cancel</button>
      </div>`);
    modalRoot.dataset.pendingImport = JSON.stringify(incoming);
    return;
  }
  const rows = parseDeckTable(text);
  const deck = deckById(state.decks[0]?.id) || defaultDeck({ name: "Imported deck" });
  if (!state.decks.find((item) => item.id === deck.id)) state.decks.push(deck);
  importRowsIntoDeck(state, deck.id, rows);
  persist();
  render();
}

function readAddForm(form) {
  const data = new FormData(form);
  addDraft = {
    id: String(data.get("id") || ""),
    deckId: String(data.get("deckId") || ""),
    type: String(data.get("type") || "basic"),
    front: String(data.get("front") || ""),
    back: String(data.get("back") || ""),
    extra: String(data.get("extra") || ""),
    clozeText: String(data.get("clozeText") || ""),
    tags: String(data.get("tags") || ""),
  };
}

function refreshAddPreview() {
  const form = document.getElementById("note-form");
  if (!form) return;
  readAddForm(form);
  const preview = previewHtml(addDraft);
  const front = document.getElementById("preview-front");
  const back = document.getElementById("preview-back");
  if (front) front.innerHTML = preview.front;
  if (back) back.innerHTML = preview.back;
}

function saveNoteFromForm(form) {
  readAddForm(form);
  const fields = { ...addDraft, tags: addDraft.tags };
  if (addDraft.id) {
    const note = noteById(addDraft.id);
    Object.assign(note, createNote({ ...note, ...fields, id: addDraft.id }));
    const nextCards = cardsForNote(note, state.cards);
    state.cards = state.cards.filter((card) => card.noteId !== note.id).concat(nextCards);
  } else {
    const note = createNote(fields);
    state.notes.push(note);
    state.cards.push(...cardsForNote(note, [], new Date()));
  }
  persist();
  addDraft = emptyDraft(fields.deckId);
  if (route.noteId) go("#browse");
  else render();
}

function handleAction(action, el) {
  if (action === "close-modal") closeModal();
  if (action === "new-deck") {
    const deck = defaultDeck({ name: `Deck ${state.decks.length + 1}` });
    state.decks.push(deck);
    persist();
    go(`#options/${encodeURIComponent(deck.id)}`);
  }
  if (action === "options") go(`#options/${encodeURIComponent(el.dataset.deck)}`);
  if (action === "edit-note") go(`#add/${encodeURIComponent(el.dataset.note)}`);
  if (action === "edit-current") {
    const card = cardById(review.cardId);
    if (card) go(`#add/${encodeURIComponent(card.noteId)}`);
  }
  if (action === "reveal") {
    review.revealed = true;
    render();
  }
  if (action === "undo") {
    const restoredId = state.undo?.card?.id || null;
    if (undoReview(state)) {
      persist();
      review.cardId = restoredId;
      review.revealed = false;
      if (route.name !== "study") go("#decks");
      else render();
    }
  }
  if (action === "bury" && review.cardId) {
    buryCard(state, review.cardId);
    persist();
    review.cardId = null;
    render();
  }
  if (action === "suspend" && review.cardId) {
    toggleSuspend(state, review.cardId);
    persist();
    review.cardId = null;
    render();
  }
  if (action === "toggle-suspend") {
    toggleSuspend(state, el.dataset.card);
    persist();
    render();
  }
  if (action === "reset-card") {
    const card = cardById(el.dataset.card);
    if (card) resetCardFields(card);
    persist();
    render();
  }
  if (action === "delete-note") {
    const noteId = el.dataset.note;
    if (confirm("Delete this note and its cards?")) {
      state.notes = state.notes.filter((note) => note.id !== noteId);
      state.cards = state.cards.filter((card) => card.noteId !== noteId);
      persist();
      render();
    }
  }
  if (action === "export") download("tutor-flashcards-backup.json", JSON.stringify(exportBackup(state), null, 2), "application/json");
  if (action === "import-json") importJson().catch((error) => alert(error.message));
  if (action === "import-table") importTable().catch((error) => alert(error.message));
  if (action === "import-file") importFile().catch((error) => alert(error.message));
  if (action === "import-replace" || action === "import-merge") {
    const incoming = JSON.parse(modalRoot.dataset.pendingImport || "null");
    if (!incoming) return;
    state = action === "import-replace" ? incoming : mergeBackup(state, incoming);
    persist();
    closeModal();
    render();
  }
  if (action === "reset-starters") {
    if (confirm("Reset starter decks and their progress? Your own decks stay.")) {
      state = resetStarterDecks(state);
      persist();
      render();
    }
  }
  if (action === "toggle-dock-more") {
    const menu = el.parentElement.querySelector(".menu");
    const open = menu.hidden;
    closeMenus();
    menu.hidden = !open;
  }
}

function rateCurrent(rating) {
  if (!review.revealed || !review.cardId) return;
  applyReview(state, review.cardId, rating, new Date(), { fuzz: true });
  persist();
  review.cardId = null;
  review.revealed = false;
  render();
}

document.addEventListener("click", (event) => {
  if (!event.target.closest(".menu-wrap") && !event.target.closest(".dock-more")) closeMenus();
  const actionEl = event.target.closest("[data-action]");
  if (actionEl) {
    if (actionEl.classList.contains("modal-backdrop") && event.target !== actionEl) return;
    handleAction(actionEl.dataset.action, actionEl);
  }
  const rateEl = event.target.closest("[data-rate]");
  if (rateEl) rateCurrent(Number(rateEl.dataset.rate));
  const row = event.target.closest("tr[data-study]");
  if (row && !event.target.closest("a, button")) go(`#study/${encodeURIComponent(row.dataset.study)}`);
});

moreBtn.addEventListener("click", (event) => {
  event.stopPropagation();
  const open = moreMenu.hidden;
  closeMenus();
  moreMenu.hidden = !open;
  moreBtn.setAttribute("aria-expanded", String(open));
});

document.addEventListener("input", (event) => {
  if (event.target.id === "browse-q") {
    browse.q = event.target.value;
    renderBrowse();
    document.getElementById("browse-q")?.focus();
  }
  if (event.target.id === "retention") {
    const value = Number(event.target.value);
    const label = document.getElementById("retention-label");
    const warn = document.getElementById("retention-warn");
    if (label) label.textContent = `${Math.round(value * 100)}%`;
    if (warn) warn.hidden = value <= 0.95;
  }
  if (event.target.closest("#note-form")) refreshAddPreview();
});

document.addEventListener("change", (event) => {
  if (event.target.id === "browse-deck") {
    browse.deckId = event.target.value;
    renderBrowse();
  }
  if (event.target.id === "browse-tag") {
    browse.tag = event.target.value;
    renderBrowse();
  }
  if (event.target.id === "browse-state") {
    browse.state = event.target.value;
    renderBrowse();
  }
  if (event.target.id === "note-type") {
    const cloze = event.target.value === "cloze";
    document.getElementById("basic-fields").hidden = cloze;
    document.getElementById("cloze-fields").hidden = !cloze;
    refreshAddPreview();
  }
  if (event.target.closest("#note-form")) refreshAddPreview();
});

document.addEventListener("submit", (event) => {
  if (event.target.id === "note-form") {
    event.preventDefault();
    saveNoteFromForm(event.target);
  }
  if (event.target.id === "deck-options-form") {
    event.preventDefault();
    const data = new FormData(event.target);
    const deck = deckById(String(data.get("id")));
    deck.name = String(data.get("name"));
    deck.description = String(data.get("description") || "");
    deck.newPerDay = Number(data.get("newPerDay") || 0);
    deck.desiredRetention = Math.min(0.97, Math.max(0.8, Number(data.get("desiredRetention") || 0.9)));
    state.settings.burySiblings = Boolean(event.target.querySelector("[name=burySiblings]")?.checked);
    persist();
    go("#decks");
  }
});

document.addEventListener("keydown", (event) => {
  const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName);
  if (event.key === "Escape") {
    closeModal();
    closeMenus();
  }
  if (typing) return;
  if (event.key === "z" || event.key === "Z") {
    if (route.name === "study") {
      event.preventDefault();
      handleAction("undo");
    }
  }
  if (route.name !== "study") return;
  if (event.key === " " || event.key === "Enter") {
    event.preventDefault();
    if (!review.revealed) handleAction("reveal");
  }
  if (review.revealed && ["1", "2", "3", "4"].includes(event.key)) rateCurrent(Number(event.key));
  if (event.key === "b" || event.key === "B") handleAction("bury");
  if (event.key === "s" || event.key === "S") handleAction("suspend");
  if (event.key === "e" || event.key === "E") handleAction("edit-current");
});

window.addEventListener("hashchange", () => {
  route = parseRoute();
  if (route.name === "study") review = { deckId: route.deckId || null, cardId: null, revealed: false };
  render();
});

themeToggle.addEventListener("click", cycleTheme);
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if ((state.settings.theme || "system") === "system") applyTheme();
});

if (!location.hash) history.replaceState(null, "", "#decks");
route = parseRoute();
persist();
render();

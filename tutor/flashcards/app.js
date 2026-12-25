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
const saveStatus = document.getElementById("save-status");
const themeToggle = document.getElementById("theme-toggle");

let state = loadOrSeed(storageAdapter);
let route = parseRoute();
let review = { deckId: null, cardId: null, revealed: false };
let browse = { q: "", deckId: "all", tag: "all", state: "all" };

function parseRoute() {
  const hash = location.hash.replace(/^#/, "") || "/";
  const parts = hash.split("/").filter(Boolean);
  if (parts[0] === "review" && parts[1]) return { name: "review", deckId: decodeURIComponent(parts[1]) };
  if (parts[0] === "browse") return { name: "browse" };
  if (parts[0] === "stats") return { name: "stats" };
  return { name: "decks" };
}

function persist(message) {
  const result = storageAdapter.save(state);
  saveStatus.textContent = result.ok
    ? message || "Saved in this browser · Export to back up or move devices"
    : `Could not save: ${result.error}`;
}

function applyTheme() {
  const setting = state.settings.theme || "system";
  const dark = setting === "dark" || (setting === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.themeSetting = setting;
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  themeToggle.textContent = setting === "system" ? "Theme: auto" : setting === "dark" ? "Theme: dark" : "Theme: light";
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

function navTabs(active) {
  const items = [
    ["decks", "./#/", "Decks"],
    ["browse", "./#/browse", "Browse"],
    ["stats", "./#/stats", "Stats"],
  ];
  return `<div class="tabs" role="navigation" aria-label="Flashcard views">${items
    .map(([name, href, label]) => `<a class="tab" href="${href}" ${active === name ? 'aria-current="page"' : ""}>${label}</a>`)
    .join("")}</div>`;
}

function renderDecks() {
  const cards = state.decks
    .map((deck) => {
      const counts = deckCounts(state, deck.id);
      return `<article class="deck-card">
        <span class="kicker">${deck.starter ? "Starter deck" : "Deck"}</span>
        <h2>${escapeAttr(deck.name)}</h2>
        <p class="muted">${escapeAttr(deck.description || "No description yet.")}</p>
        <div class="counts" aria-label="New, learn, and due counts">
          <span class="pill new">New ${counts.new}</span>
          <span class="pill learn">Learn ${counts.learn}</span>
          <span class="pill due">Due ${counts.due}</span>
        </div>
        <div class="btn-row">
          <a class="btn" href="./#/review/${encodeURIComponent(deck.id)}">Study now</a>
          <button type="button" class="ghost" data-action="options" data-deck="${escapeAttr(deck.id)}">Deck options</button>
          <button type="button" class="ghost" data-action="add-card" data-deck="${escapeAttr(deck.id)}">Add card</button>
        </div>
      </article>`;
    })
    .join("");
  app.innerHTML = `
    ${navTabs("decks")}
    <header class="hero">
      <span class="kicker">Spaced repetition</span>
      <h1>Flashcards</h1>
      <p class="lead">Anki-style review with FSRS-6. Progress stays in this browser until you export a backup.</p>
    </header>
    <div class="toolbar">
      <button type="button" class="btn" data-action="new-deck">+ New deck</button>
      <button type="button" class="ghost" data-action="add-card">+ Add card</button>
      <button type="button" class="ghost" data-action="export">Export JSON backup</button>
      <button type="button" class="ghost" data-action="import-json">Import JSON backup</button>
      <button type="button" class="ghost" data-action="import-table">Import TSV/CSV</button>
      <button type="button" class="ghost" data-action="reset-starters">Reset starter decks</button>
    </div>
    <p class="help">Shortcuts while studying: Space/Enter reveal, 1–4 rate, Z undo, B bury, S suspend, E edit.</p>
    ${cards || '<p class="empty">No decks yet. Create one to begin.</p>'}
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

function renderReview() {
  const deck = deckById(route.deckId);
  if (!deck) {
    app.innerHTML = `${navTabs("decks")}<p class="empty">That deck is missing. <a href="./#/">Back to decks</a></p>`;
    return;
  }
  review.deckId = deck.id;
  const counts = deckCounts(state, deck.id);
  const card = currentReviewCard();
  if (!card) {
    app.innerHTML = `
      ${navTabs("decks")}
      <header class="hero"><span class="kicker">${escapeAttr(deck.name)}</span><h1>Session complete</h1>
      <p class="lead">No more cards are ready in this deck right now.</p></header>
      <div class="btn-row"><a class="btn" href="./#/">Back to decks</a>
      <button type="button" class="ghost" data-action="undo">Undo last review</button></div>`;
    return;
  }
  const note = noteById(card.noteId);
  const prompt = cardPrompt(note, card);
  let frontHtml = "";
  let backHtml = "";
  if (prompt.kind === "cloze") {
    frontHtml = renderCardHtml(renderCloze(prompt.text, prompt.clozeIndex, review.revealed));
    backHtml = renderCardHtml(renderCloze(prompt.text, prompt.clozeIndex, true));
  } else {
    frontHtml = renderCardHtml(prompt.front);
    backHtml = renderCardHtml(prompt.back);
  }
  const extra = prompt.extra ? `<div class="muted">${renderCardHtml(prompt.extra)}</div>` : "";
  const preview = previewRatings(card, deck, new Date(), { fuzz: false });
  const ratings = review.revealed
    ? `<div class="rating-bar" role="group" aria-label="Rate recall">
        <button type="button" class="rate again" data-rate="1"><span>Again</span><small>${preview[Rating.Again].label}</small></button>
        <button type="button" class="rate hard" data-rate="2"><span>Hard</span><small>${preview[Rating.Hard].label}</small></button>
        <button type="button" class="rate good" data-rate="3"><span>Good</span><small>${preview[Rating.Good].label}</small></button>
        <button type="button" class="rate easy" data-rate="4"><span>Easy</span><small>${preview[Rating.Easy].label}</small></button>
      </div>`
    : `<div class="btn-row"><button type="button" class="btn" data-action="reveal">Show Answer</button></div>`;
  app.innerHTML = `
    ${navTabs("decks")}
    <div class="review-top">
      <div>
        <span class="kicker">${escapeAttr(deck.name)}</span>
        <div class="counts">
          <span class="pill new">New ${counts.new}</span>
          <span class="pill learn">Learn ${counts.learn}</span>
          <span class="pill due">Due ${counts.due}</span>
        </div>
      </div>
      <div class="btn-row">
        <button type="button" class="ghost" data-action="undo">Undo</button>
        <button type="button" class="ghost" data-action="bury">Bury</button>
        <button type="button" class="ghost" data-action="suspend">${card.suspended ? "Unsuspend" : "Suspend"}</button>
        <button type="button" class="ghost" data-action="edit-current">Edit</button>
      </div>
    </div>
    <article class="panel card-face" aria-live="polite">
      <div class="front">${frontHtml}</div>
      ${review.revealed ? `<div class="back">${prompt.kind === "cloze" ? "" : backHtml}${extra}</div>` : ""}
    </article>
    ${ratings}
    <p class="help">Space/Enter show answer · 1 Again · 2 Hard · 3 Good · 4 Easy · Z undo</p>
  `;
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
    ${navTabs("browse")}
    <header class="hero"><span class="kicker">Card browser</span><h1>Browse cards</h1>
    <p class="lead">Search, filter, edit, suspend, or reset progress.</p></header>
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
          <div class="meta">${escapeAttr(deck.name)} · ${escapeAttr(note.type)} · ${cardStateLabel(card)} · ${(note.tags || []).join(", ") || "no tags"}</div>
          <p>${escapeAttr(preview).slice(0, 220)}</p>
          <div class="btn-row">
            <button type="button" class="ghost" data-action="edit-note" data-note="${escapeAttr(note.id)}">Edit</button>
            <button type="button" class="ghost" data-action="toggle-suspend" data-card="${escapeAttr(card.id)}">${card.suspended ? "Unsuspend" : "Suspend"}</button>
            <button type="button" class="ghost" data-action="reset-card" data-card="${escapeAttr(card.id)}">Reset progress</button>
            <button type="button" class="ghost" data-action="delete-note" data-note="${escapeAttr(note.id)}">Delete</button>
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
    ${navTabs("stats")}
    <header class="hero"><span class="kicker">Progress</span><h1>Stats</h1>
    <p class="lead">Today’s load, streak, and a 14-day forecast from cards already scheduled.</p></header>
    <div class="grid-2">
      <article class="stat-card"><span class="muted">Due today</span><strong>${dueTodayCount(state)}</strong></article>
      <article class="stat-card"><span class="muted">Reviewed today</span><strong>${reviewedToday(state)}</strong></article>
      <article class="stat-card"><span class="muted">Streak</span><strong>${streakDays(state)} day${streakDays(state) === 1 ? "" : "s"}</strong></article>
      <article class="stat-card"><span class="muted">Review retention</span><strong>${retention == null ? "—" : `${Math.round(retention * 100)}%`}</strong></article>
    </div>
    <section class="panel">
      <h2>14-day forecast</h2>
      <div class="forecast" role="img" aria-label="Upcoming review counts for the next 14 days">
        ${bars
          .map((bar) => `<div class="bar-wrap"><div class="bar" style="height:${Math.round((bar.count / max) * 110)}px"></div>${bar.count}<br>${bar.key.slice(5)}</div>`)
          .join("")}
      </div>
    </section>
    <section class="panel">
      <h2>Card states</h2>
      <div class="counts">
        ${Object.entries(breakdown)
          .map(([label, count]) => `<span class="pill ${label === "New" ? "new" : label === "Learning" ? "learn" : "due"}">${label} ${count}</span>`)
          .join("")}
      </div>
    </section>
  `;
}

function render() {
  applyTheme();
  if (route.name === "review") renderReview();
  else if (route.name === "browse") renderBrowse();
  else if (route.name === "stats") renderStats();
  else renderDecks();
}

function closeModal() {
  modalRoot.innerHTML = "";
}

function openModal(html) {
  modalRoot.innerHTML = `<div class="modal-backdrop center" data-action="close-modal"><div class="modal" role="dialog" aria-modal="true">${html}</div></div>`;
  const first = modalRoot.querySelector("input, textarea, select, button");
  if (first) first.focus();
}

function deckOptionsForm(deck) {
  const retention = Number(deck.desiredRetention || 0.9);
  return `<h2>Deck options</h2>
    <form id="deck-options-form">
      <input type="hidden" name="id" value="${escapeAttr(deck.id)}">
      <label>Name <input name="name" value="${escapeAttr(deck.name)}" required></label>
      <label>Description <input name="description" value="${escapeAttr(deck.description || "")}"></label>
      <label>New cards / day <input name="newPerDay" type="number" min="0" max="999" value="${deck.newPerDay ?? 20}"></label>
      <label>Desired retention <input id="retention" name="desiredRetention" type="range" min="0.80" max="0.97" step="0.01" value="${retention}"></label>
      <p class="help">Current: <span id="retention-label">${Math.round(retention * 100)}%</span>. Default 90%.</p>
      <p class="warn-note" id="retention-warn" ${retention > 0.95 ? "" : "hidden"}>Retention above 95% sharply increases review load.</p>
      <label><input type="checkbox" name="burySiblings" ${state.settings.burySiblings ? "checked" : ""}> Bury sibling cards until tomorrow</label>
      <div class="btn-row">
        <button class="btn" type="submit">Save</button>
        <button class="ghost" type="button" data-action="close-modal">Cancel</button>
      </div>
    </form>`;
}

function noteForm(note, deckId) {
  const current = note || createNote({ deckId: deckId || state.decks[0]?.id, type: "basic" });
  return `<h2>${note ? "Edit card" : "Add card"}</h2>
    <form id="note-form">
      <input type="hidden" name="id" value="${note ? escapeAttr(note.id) : ""}">
      <label>Deck
        <select name="deckId">${state.decks.map((deck) => `<option value="${escapeAttr(deck.id)}" ${current.deckId === deck.id ? "selected" : ""}>${escapeAttr(deck.name)}</option>`).join("")}</select>
      </label>
      <label>Type
        <select name="type" id="note-type">
          <option value="basic" ${current.type === "basic" ? "selected" : ""}>Basic</option>
          <option value="basic-reversed" ${current.type === "basic-reversed" ? "selected" : ""}>Basic (and reversed)</option>
          <option value="cloze" ${current.type === "cloze" ? "selected" : ""}>Cloze</option>
        </select>
      </label>
      <div id="basic-fields" ${current.type === "cloze" ? "hidden" : ""}>
        <label>Front <textarea name="front">${escapeAttr(current.front)}</textarea></label>
        <label>Back <textarea name="back">${escapeAttr(current.back)}</textarea></label>
      </div>
      <div id="cloze-fields" ${current.type === "cloze" ? "" : "hidden"}>
        <label>Cloze text <textarea name="clozeText" placeholder="The capital is {{c1::Paris}}.">${escapeAttr(current.clozeText)}</textarea></label>
      </div>
      <label>Extra note <textarea name="extra">${escapeAttr(current.extra)}</textarea></label>
      <label>Tags <input name="tags" value="${escapeAttr((current.tags || []).join(", "))}"></label>
      <p class="help">Markdown supported: **bold**, *italic*, lists, and images. HTML is sanitized.</p>
      <div class="btn-row">
        <button class="btn" type="submit">Save card</button>
        <button class="ghost" type="button" data-action="close-modal">Cancel</button>
      </div>
    </form>`;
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
    <div class="btn-row">
      <button class="btn" type="button" data-action="import-replace">Replace</button>
      <button class="ghost" type="button" data-action="import-merge">Merge</button>
      <button class="ghost" type="button" data-action="close-modal">Cancel</button>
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
  persist(`Imported ${rows.length} rows into ${deck.name}`);
  render();
}

function saveNoteFromForm(form) {
  const data = new FormData(form);
  const id = String(data.get("id") || "");
  const fields = {
    deckId: String(data.get("deckId")),
    type: String(data.get("type")),
    front: String(data.get("front") || ""),
    back: String(data.get("back") || ""),
    extra: String(data.get("extra") || ""),
    clozeText: String(data.get("clozeText") || ""),
    tags: String(data.get("tags") || ""),
  };
  if (id) {
    const note = noteById(id);
    Object.assign(note, createNote({ ...note, ...fields, id }));
    const nextCards = cardsForNote(note, state.cards);
    state.cards = state.cards.filter((card) => card.noteId !== note.id).concat(nextCards);
  } else {
    const note = createNote(fields);
    state.notes.push(note);
    state.cards.push(...cardsForNote(note, [], new Date()));
  }
  persist("Card saved in this browser · Export to back up or move devices");
  closeModal();
  render();
}

function handleAction(action, el) {
  if (action === "close-modal") closeModal();
  if (action === "new-deck") {
    const deck = defaultDeck({ name: `Deck ${state.decks.length + 1}` });
    state.decks.push(deck);
    persist();
    openModal(deckOptionsForm(deck));
    render();
  }
  if (action === "options") openModal(deckOptionsForm(deckById(el.dataset.deck)));
  if (action === "add-card") openModal(noteForm(null, el.dataset.deck || state.decks[0]?.id));
  if (action === "edit-note") openModal(noteForm(noteById(el.dataset.note)));
  if (action === "edit-current") {
    const card = cardById(review.cardId);
    if (card) openModal(noteForm(noteById(card.noteId)));
  }
  if (action === "reveal") {
    review.revealed = true;
    render();
  }
  if (action === "undo") {
    if (undoReview(state)) {
      persist("Undid last review · Saved in this browser");
      review.cardId = null;
      render();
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
  if (action === "export") {
    download("tutor-flashcards-backup.json", JSON.stringify(exportBackup(state), null, 2), "application/json");
  }
  if (action === "import-json") importJson().catch((error) => alert(error.message));
  if (action === "import-table") importTable().catch((error) => alert(error.message));
  if (action === "import-replace" || action === "import-merge") {
    const incoming = JSON.parse(modalRoot.dataset.pendingImport || "null");
    if (!incoming) return;
    state = action === "import-replace" ? incoming : mergeBackup(state, incoming);
    persist("Backup imported · Saved in this browser");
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
  const actionEl = event.target.closest("[data-action]");
  if (actionEl) {
    if (actionEl.classList.contains("modal-backdrop") && event.target !== actionEl) return;
    handleAction(actionEl.dataset.action, actionEl);
  }
  const rateEl = event.target.closest("[data-rate]");
  if (rateEl) rateCurrent(Number(rateEl.dataset.rate));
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
  }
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
    closeModal();
    render();
  }
});

document.addEventListener("keydown", (event) => {
  const typing = ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName);
  if (event.key === "Escape") closeModal();
  if (typing) return;
  if ((event.key === "z" || event.key === "Z") && (event.ctrlKey || event.metaKey || !event.ctrlKey)) {
    if (route.name === "review") {
      event.preventDefault();
      handleAction("undo");
    }
  }
  if (route.name !== "review") return;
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
  review = { deckId: route.deckId || null, cardId: null, revealed: false };
  render();
});

themeToggle.addEventListener("click", cycleTheme);
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if ((state.settings.theme || "system") === "system") applyTheme();
});

if (state.loadError) {
  saveStatus.textContent = "Previous save was unreadable, so a fresh local copy was started. Export often.";
}

persist();
render();

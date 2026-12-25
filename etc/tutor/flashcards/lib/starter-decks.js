import { cardsForNote, createNote, defaultDeck } from "./model.js";

export const VERIFIED_FINGERINGS = {
  C4: "123456789",
  "C#4": "12345678|",
  D4: "12345678-",
  "D#4": "1234567-9",
  E4: "1234567--",
  F4: "123456---",
  "F#4": "12345-78-",
  G4: "12345----",
  "G#4": "1234-67--",
  A4: "1234-----",
  Bb4: "123------",
  B4: "12-45----",
  C5: "12-------",
  "C#5": "1-345----",
  D5: "1--------",
  Eb5: "-2345----",
  E5: "-2-------",
  F5: "---------",
};

const FINGERING_IMG = {
  G4: "/etc/tutor/xaphoon/assets/fingerings/G4.svg",
  A4: "/etc/tutor/xaphoon/assets/fingerings/A4.svg",
  Bb4: "/etc/tutor/xaphoon/assets/fingerings/Bf4.svg",
  B4: "/etc/tutor/xaphoon/assets/fingerings/B4.svg",
  C5: "/etc/tutor/xaphoon/assets/fingerings/C5.svg",
  D5: "/etc/tutor/xaphoon/assets/fingerings/D5.svg",
  C4: "/etc/tutor/xaphoon/assets/fingerings/C4.svg",
  "C#4": "/etc/tutor/xaphoon/assets/fingerings/Cs4.svg",
  "F#4": "/etc/tutor/xaphoon/assets/fingerings/Fs4.svg",
  "C#5": "/etc/tutor/xaphoon/assets/fingerings/Cs5.svg",
  F5: "/etc/tutor/xaphoon/assets/fingerings/F5.svg",
};

function fingeringBack(note, extra) {
  const code = VERIFIED_FINGERINGS[note];
  const img = FINGERING_IMG[note];
  const picture = img ? `\n\n![${note} fingering](${img})` : "";
  return `**${code}**${picture}${extra ? `\n\n${extra}` : ""}`;
}

export const XAPHOON_NOTES = [
  {
    type: "basic",
    tags: ["xaphoon", "transfer", "starter"],
    front: "On the Standard C Xaphoon, what pitch does a written C sound?",
    back: "Concert C. A written C sounds C. Leave B♭ and E♭ saxophone habits behind for this horn.",
  },
  {
    type: "basic",
    tags: ["xaphoon", "transfer", "starter"],
    front: "Does the Standard C Xaphoon have an octave key? What is hole 2?",
    back: "No octave key. Hole 2 is the left thumb on the back, and it is a tone hole. If hole 2 leaks, the left-hand register sags.",
  },
  {
    type: "basic",
    tags: ["xaphoon", "transfer", "starter"],
    front: "The Xaphoon bore is cylindrical. At what interval does the first overblow speak?",
    back: "At the **12th**, like a clarinet, not at the octave.",
  },
  {
    type: "basic-reversed",
    tags: ["xaphoon", "fingering", "starter"],
    front: "G4 fingering on Standard C Xaphoon?",
    back: fingeringBack("G4", "Left-hand home. Cover each hole with the pad of the finger, not the tip."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "What is the verified A4 fingering, and which hole stays closed?",
    back: fingeringBack("A4", "Hole 1 stays closed. The chromatic list that printed `A234-----` dropped hole 1; trust the official chart."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "B♭4 fingering?",
    back: fingeringBack("Bb4"),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "B4 fingering, and what is the gesture from B♭4?",
    back: fingeringBack("B4", "From B♭4 `123------`, open **3** and close **4 and 5** as one gesture. Lifting 3 alone gives B♭."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "C5 fingering?",
    back: fingeringBack("C5", "Release 4 and 5 from B4."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "D5 fingering? What happens to thumb hole 2?",
    back: fingeringBack("D5", "Thumb off. Hole 2 is a moving tone hole, not a speaker key."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "Low C4 fingering? Which holes usually leak?",
    back: fingeringBack("C4", "Right ring **8** and pinky **9** are the usual leak. Squeeze breaks the seal on open holes."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "C♯4 fingering, and how should the half-hole be treated?",
    back: fingeringBack("C#4", "Half-hole on 9. Roll, slide, or flick — pick **one** landing and keep it. A wandering half-hole makes a quarter-tone."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "F♯4 fingering?",
    back: fingeringBack("F#4", "Cross-fingering. Have the accidental under the finger before the beat."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "C♯5 fingering? Which hole is open?",
    back: fingeringBack("C#5", "Hole **2 is open**. If C♯5 cracks, the thumb uncovered late or the index leaked."),
  },
  {
    type: "basic",
    tags: ["xaphoon", "fingering", "starter"],
    front: "F5 fingering?",
    back: fingeringBack("F5", "All holes open. Top of the first-register C4–F5 map."),
  },
  {
    type: "cloze",
    tags: ["xaphoon", "transfer", "starter"],
    clozeText:
      "On open holes, squeeze {{c1::breaks}} the seal. Cover with the {{c2::pad}} of the finger and feel the rim. The right thumb should {{c3::support only}}.",
    extra: "Starter card from the Xaphoon method book transfer notes. Edit or delete freely.",
  },
];

export const POLYRHYTHM_NOTES = [
  {
    type: "basic",
    tags: ["polyrhythm", "starter"],
    front: "In this starter deck, what is a **pulse**?",
    back: "The regular, evenly spaced time unit that other rhythms are counted against. In 12/8 the pulse is often the eighth-note subdivision.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "starter"],
    front: "What is a **timeline** in West African ensemble music?",
    back: "An asymmetric ostinato, often played on a bell, that organizes the ensemble. Dancers and other parts lock to the timeline rather than to a generic metronome pulse alone.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "bell", "starter"],
    front: "Write the widely taught **standard 12/8 bell pattern** as 12 pulses, using `x` for a stroke and `.` for a rest.",
    back: "`x . x . x x . x . x . x`\n\nOnsets fall on pulses 1, 3, 5, 6, 8, 10, and 12.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "bell", "starter"],
    front: "How many strokes are in that standard 12/8 bell pattern?",
    back: "**Seven** strokes across twelve pulses. The grouping is asymmetric: 2-2-1-2-2-2-1 if you count distances to the next stroke.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "starter"],
    front: "How can 12/8 be felt as four beats?",
    back: "As four dotted-quarter beats. Each dotted quarter holds three eighth-note pulses: 12 ÷ 3 = 4.",
  },
  {
    type: "basic-reversed",
    tags: ["polyrhythm", "hemiola", "starter"],
    front: "What does a **3:2 hemiola** mean?",
    back: "Three equal pulses in the same time as two. The two streams coincide at the start of the shared span and meet again at its end.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "tubs", "starter"],
    front: "What does **TUBS** stand for, and what does a box show?",
    back: "**Time Unit Box System**. Each box is one pulse. An `x` marks an onset; a `.` or empty box marks a rest.",
  },
  {
    type: "cloze",
    tags: ["polyrhythm", "tubs", "starter"],
    clozeText:
      "In TUBS, the standard 12/8 bell can be written {{c1::x . x . x x . x . x . x}}. The {{c2::timeline}} is the repeating asymmetric pattern; the {{c3::pulse}} is the even grid underneath.",
    extra: "Starter cloze. Sibling cards stay buried together when sibling burying is on.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "starter"],
    front: "Why is the 7-stroke bell pattern called asymmetric?",
    back: "The seven strokes are not spaced evenly across the twelve pulses. Adjacent gaps alternate between two pulses and one pulse, so the pattern has a directed shape rather than a uniform tick.",
  },
  {
    type: "basic",
    tags: ["polyrhythm", "starter"],
    front: "Starter-card note: are these polyrhythm cards a complete tradition-specific lesson?",
    back: "No. They are concise, editable foundations: pulse, timeline, the common 12/8 bell, 3:2 hemiola, and TUBS. Delete or rewrite any card that does not match the repertoire you study.",
  },
];

function materializeDeck(meta, noteSpecs, now) {
  const deck = defaultDeck({ ...meta, starter: true, createdAt: now.toISOString() });
  const notes = [];
  const cards = [];
  noteSpecs.forEach((spec) => {
    const note = createNote({ ...spec, deckId: deck.id, createdAt: now.toISOString() });
    notes.push(note);
    cards.push(...cardsForNote(note, [], now));
  });
  return { deck, notes, cards };
}

export function starterState(now = new Date()) {
  const xaphoon = materializeDeck(
    {
      id: "deck_xaphoon_starter",
      name: "C Xaphoon — Fingerings & Transfer",
      description: "Verified Standard C fingerings and saxophone-transfer rules from the tutor method book.",
      newPerDay: 10,
      desiredRetention: 0.9,
    },
    XAPHOON_NOTES,
    now,
  );
  const rhythm = materializeDeck(
    {
      id: "deck_polyrhythm_starter",
      name: "West African Polyrhythms — Core Concepts",
      description: "Editable starter cards on pulse, timeline, the 12/8 bell, 3:2 hemiola, and TUBS.",
      newPerDay: 10,
      desiredRetention: 0.9,
    },
    POLYRHYTHM_NOTES,
    now,
  );
  return {
    version: 1,
    settings: { theme: "system", burySiblings: true },
    decks: [xaphoon.deck, rhythm.deck],
    notes: [...xaphoon.notes, ...rhythm.notes],
    cards: [...xaphoon.cards, ...rhythm.cards],
    reviewLog: [],
    daily: {},
    undo: null,
    seeded: true,
  };
}

export function resetStarterDecks(state, now = new Date()) {
  const starterIds = new Set(state.decks.filter((deck) => deck.starter).map((deck) => deck.id));
  const fresh = starterState(now);
  const keepDecks = state.decks.filter((deck) => !deck.starter);
  const keepNotes = state.notes.filter((note) => !starterIds.has(note.deckId));
  const keepCards = state.cards.filter((card) => !starterIds.has(card.deckId));
  const keepLogs = state.reviewLog.filter((log) => !starterIds.has(log.deckId));
  return {
    ...state,
    decks: [...fresh.decks, ...keepDecks],
    notes: [...fresh.notes, ...keepNotes],
    cards: [...fresh.cards, ...keepCards],
    reviewLog: keepLogs,
    undo: null,
    seeded: true,
  };
}

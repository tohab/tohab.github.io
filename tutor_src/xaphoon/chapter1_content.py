"""Chapter 1: left-hand reset for an experienced saxophonist."""

from __future__ import annotations

CHAPTER = {
    "id": "chapter-1",
    "number": 1,
    "title": "Left Hand Reset, Sealing & G4–D5",
    "kicker": "LEFT HAND · G4–D5",
    "range": "G4–D5",
    "range_low": "G4",
    "range_high": "D5",
    "workout": "25–30 min",
    "focus": "seal, B4 cross-fingering",
    "lead": "You already hear pitch. This chapter retrains the **left hand** for open holes, then locks **G4–D5**.",
    "sections": [
        ("transfer", "Transfer"),
        ("seal", "Seal"),
        ("tone", "Tone"),
        ("b4", "B4"),
        ("etudes", "Etudes"),
        ("practice", "Practice"),
    ],
    "blocks": [
        {"type": "h2", "id": "transfer", "text": "What actually changes from saxophone"},
        {
            "type": "prose",
            "text": "The horn is in **concert C**. A written C sounds C. Leave the B♭ and E♭ habits at the door for a page or two.",
        },
        {
            "type": "prose",
            "text": "There is **no octave key**. Hole 2 is the left thumb on the back, and it is a tone hole. The bore is cylindrical, so the first overblow speaks at the **12th**, like a clarinet, not the octave.",
        },
        {
            "type": "sax_trap",
            "text": "Your left thumb wants to hunt for a speaker key. On this instrument that thumb **is** the speaker of pitch. If hole 2 leaks, the whole left-hand register sags.",
        },
        {
            "type": "pull_quote",
            "text": "Pads used to forgive you. Skin does not.",
        },
        {"type": "h2", "id": "seal", "text": "Seal first, then finger"},
        {
            "type": "prose",
            "text": "Cover each hole with the **pad of the finger**, not the tip. Feel the rim. Extra squeeze spreads the flesh and opens a leak at the edge.",
        },
        {
            "type": "cards",
            "notes": [
                {"note": "G4", "caption": "LH home"},
                {"note": "A4", "caption": "keep 1 down"},
                {"note": "Bb4", "caption": "123------"},
                {"note": "B4", "caption": "cross"},
                {"note": "C5", "caption": "1+2"},
                {"note": "D5", "caption": "thumb off"},
            ],
            "from_previous": True,
        },
        {
            "type": "check",
            "text": "Play **G4** [[G4 · 12345----]]. If the tone is airy, roll the left ring and pinky onto holes **4** and **5**. Those holes sit twisted; a sax-flat finger misses the rim.",
        },
        {
            "type": "try_this",
            "text": "Hold G4 against a drone. Bend the pitch down a quarter-step with the jaw, then return. If you cannot bend, you are biting. If the note cracks upward, a hole is leaking.",
        },
        {"type": "h2", "id": "tone", "text": "Langey tone, then the left-hand map"},
        {
            "type": "prose",
            "text": "Long tones first. Four counts. Then the taper.",
        },
        {
            "type": "prose",
            "text": "Play **p < f > p** on G4, A4, and D5 against a tuner. Then **ff > pp** on B♭4. Keep the pitch still while the dynamic moves. Breath attack, then a clean tongue: the air starts the note; the tongue only shapes it.",
        },
        {
            "type": "score",
            "slug": "ch1-dorian-walk",
            "title": "Dorian walk · G4–D5",
            "notes": "Sixteen bars. Concert G Dorian: **G A B♭ C D**. Tongue lightly. Keep hole 1 closed on A4 [[A4 · 1234-----]].",
            "abc": """X:1
T:Dorian Walk
M:4/4
L:1/8
Q:1/4=80
K:Gdor
"Gm"G2 A2 _B2 c2| "Gm"d2 c2 _B2 A2| "Cm"G2 _B2 d2 c2| "Gm"_B2 A2 G4|
"Gm"G3A _B2 AG| "F"A2 G2 A2 GA| "Gm"_B2 c2 d2 c2| "Gm"_B2 A2 G4|
"Cm"c2 _B2 A2 G2| "Gm"A2 _B2 c2 d2| "F"c2 A2 G2 A2| "Gm"_B4 A4|
"Gm"G2 A2 _Bc d2| "Cm"c2 _B2 A2 G2| "Gm"A2 G2 A2 G2| "Gm"G8|
""",
        },
        {
            "type": "check",
            "text": "A4 is **1234-----**. The chromatic list on xaphoon.com once printed `A234-----` and dropped hole 1. The official two-page chart keeps **hole 1 closed**. Trust the chart.",
        },
        {"type": "h2", "id": "b4", "text": "B4 is a timed cross-fingering"},
        {
            "type": "prose",
            "text": "B♭4 is [[Bb4 · 123------]]. B4 is [[B4 · 12-45----]]. Open **3**, close **4 and 5**, and do it as one gesture.",
        },
        {
            "type": "cards",
            "notes": [
                {"note": "Bb4", "caption": "hole 3 down"},
                {"note": "B4", "caption": "cross 3 / 4+5", "from": "Bb4"},
                {"note": "C5", "caption": "release 4+5", "from": "B4"},
            ],
        },
        {
            "type": "sax_trap",
            "text": "On sax, B is a simple left-hand lift. Here, lifting **3** alone gives B♭. If B4 sags or squeaks, holes **4 and 5** arrived late.",
        },
        {
            "type": "score",
            "slug": "ch1-b4-neighbors",
            "title": "B♭4 ↔ B4 ↔ C5 neighbors",
            "notes": "Slow pairs, then the turn. Watch the **3 versus 4+5** timing on every B4.",
            "swing": False,
            "abc": """X:1
T:B4 Neighbors
M:4/4
L:1/8
Q:1/4=72
K:C
"C"_B2 =B2 _B2 =B2| "C"=B2 c2 =B2 c2| "Am"A2 =B2 A2 =B2| "C"_B=B c2 =B_B A2|
"C"_B2 =B2 c2 =B2| "G"A2 =B2 c2 d2| "C"=B2 _B2 A2 G2| "C"G8|
""",
        },
        {
            "type": "score",
            "slug": "ch1-intervals",
            "title": "Langey fixed and mixed intervals",
            "notes": "Seconds through fifths. B♭4 and B4 arrive without warning. Name the fingering before you play it.",
            "abc": """X:1
T:Fixed and Mixed Intervals
M:4/4
L:1/4
Q:1/4=76
K:C
"C"G A B c| "C"A B c d| "G"B c d c| "C"c B A G|
"C"G B A c| "Am"_B =B c A| "C"G c A d| "G"=B d c G|
"C"A c _B d| "C"G d A c| "G"=B c G B| "C"A G G2|
""",
        },
        {"type": "h2", "id": "etudes", "text": "Three studies, no nursery tunes"},
        {
            "type": "score",
            "slug": "ch1-lyric-etude",
            "title": "Langey lyric etude",
            "notes": "Twenty-four bars in G / C phrasing. Slur the long lines. Tongue the marked turns. Stay inside **G4–D5**.",
            "abc": """X:1
T:Lyric Etude
M:4/4
L:1/8
Q:1/4=84
K:G
"G"G2 A2 B2 c2| "C"d2 c2 B2 A2| "G"B2 d2 c2 A2| "D"B2 A2 G4|
"G"G2 B2 d2 c2| "C"d2 c2 B2 A2| "G"A2 B2 c2 A2| "D"G4 G2 A2|
"C"c2 B2 A2 G2| "G"B2 c2 d2 B2| "D"A2 G2 A2 B2| "G"G4 d4|
"G"d2 c2 B2 A2| "C"G2 A2 B2 c2| "D"d2 B2 A2 G2| "G"A4 G4|
"C"c2 d2 c2 B2| "G"A2 B2 c2 A2| "D"B2 A2 G2 A2| "G"B4 d4|
"G"d2 B2 c2 A2| "C"B2 G2 A2 G2| "D"G2 A2 B2 A2| "G"G8|
""",
        },
        {
            "type": "score",
            "slug": "ch1-swing-riff",
            "title": "G Dorian swing riff",
            "notes": "Swing the 8ths. Accent the offbeats. B♭4 is the blue third; B4 is the leading snap into C5.",
            "swing": True,
            "abc": """X:1
T:G Dorian Swing Riff
M:4/4
L:1/8
Q:1/4=108
K:Gdor
"Gm"G2 _B2 d2 c2| "Gm"_B2 A2 G2 A2| "Cm"c2 _B2 A2 G2| "Gm"_B2 =B2 c4|
"Gm"d2 c2 _B2 A2| "F"A2 G2 A2 c2| "Gm"_B2 d2 c2 =B2| "Gm"c2 A2 G4|
"Cm"c2 c2 _B2 A2| "Gm"G2 _B2 d2 c2| "D7"A2 =B2 c2 A2| "Gm"G4 G2 A2|
"Gm"G2 A2 _B2 c2| "Cm"d2 c2 _B2 A2| "Gm"G2 _B2 =B2 c2| "Gm"G8|
""",
        },
        {
            "type": "score",
            "slug": "ch1-six-eight",
            "title": "6/8 agility study",
            "notes": "Two-in-a-bar feel. Keep the B4 cross-fingering inside the lilt, not after it.",
            "abc": """X:1
T:Six Eight Agility
M:6/8
L:1/8
Q:3/8=112
K:G
"G"GAB cBA| "C"BAG A2 G| "D"=Bcd cBA| "G"G3 G3|
"G"d2 B c2 A| "C"B2 G A2 G| "D"A2 =B c2 A| "G"G3 G3|
"C"cBA GAB| "G"c2 d B2 G| "D"A2 G A2 =B| "G"G3 G3|
"G"GAB d2 B| "C"c2 A B2 G| "D"A2 =B c2 A| "G"G6|
""",
        },
        {
            "type": "try_this",
            "text": "Sing a B♭ concert phrase you know, then play the same sounding pitches here. Concert C means the shape in your ear is the shape on the page.",
        },
        {
            "type": "exit_check",
            "items": [
                "G4 and A4 speak without an air leak; hole **1** stays down on A4.",
                "B♭4 to B4 is one gesture: **3** up, **4 and 5** down.",
                "The Dorian walk stays in tune on B♭4 against a drone.",
            ],
        },
        {
            "type": "practice",
            "title": "25–30 minute workout",
            "tempos": ["♩=66", "♩=80", "♩=96"],
            "items": [
                "6 min — long-tone tapers on G4, A4, B♭4, D5. **p < f > p**, then **ff > pp**.",
                "5 min — seal check on holes **4 and 5**, then the pitch-bend headroom test.",
                "6 min — B♭4 ↔ B4 ↔ C5 neighbors, three tempo steps.",
                "8 min — one etude slowly, then the swing riff with accents.",
                "4 min — Dorian walk from memory, tuner on the stand.",
            ],
            "note": "Stop while the seal is still honest. Tired fingers leak first.",
        },
    ],
}

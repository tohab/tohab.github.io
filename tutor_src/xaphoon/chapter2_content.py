"""Chapter 2: right hand, low register, and public-domain songs in F."""

from __future__ import annotations

CHAPTER = {
    "id": "chapter-2",
    "number": 2,
    "title": "Right Hand, Low Register & Subtone",
    "kicker": "RIGHT HAND · C4–G4",
    "range": "C4–D5",
    "range_low": "C4",
    "range_high": "D5",
    "workout": "25–30 min",
    "focus": "low seal, half-hole, subtone",
    "lead": "The left hand can already sing. Now the **right hand** has to seal, including the low pinky.",
    "sections": [
        ("descent", "Descent"),
        ("seal", "Low seal"),
        ("half", "Half-hole"),
        ("songs", "Songs"),
        ("practice", "Practice"),
    ],
    "blocks": [
        {"type": "h2", "id": "descent", "text": "One hole at a time, G4 down to C4"},
        {
            "type": "prose",
            "text": "Leave the left hand down. Add **6**, then **7**, then **8**, then **9**. The highlighted rings show only what changed.",
        },
        {
            "type": "cards",
            "notes": [
                {"note": "G4", "caption": "start"},
                {"note": "F4", "caption": "close 6", "from": "G4"},
                {"note": "E4", "caption": "close 7", "from": "F4"},
                {"note": "D4", "caption": "close 8", "from": "E4"},
                {"note": "C4", "caption": "close 9", "from": "D4"},
            ],
        },
        {
            "type": "score",
            "slug": "ch2-descent",
            "title": "Stepwise descent and return",
            "notes": "Slur down. Tongue the return. If C4 jumps to the 12th, cover **every** hole and ease the lip.",
            "abc": """X:1
T:Descent to Low C
M:4/4
L:1/4
Q:1/4=72
K:C
"C"G F E D| "C"C2 D2| "G"E F G F| "C"E D C2|
"C"C D E F| "G"G F E D| "C"C2 G2| "C"C4|
""",
        },
        {"type": "h2", "id": "seal", "text": "Twisted holes, pinky, and the open palm"},
        {
            "type": "prose",
            "text": "Holes **4 and 5** are already old news from Chapter 1, but low notes punish a lazy seal. Right ring **8** and pinky **9** are the usual leak on C4 [[C4 · 123456789]].",
        },
        {
            "type": "sax_trap",
            "text": "A saxophonist squeezes when a low note fails. On open holes, squeeze **breaks** the seal. Flatten the pad, feel the rim, and let the right thumb only support.",
        },
        {
            "type": "check",
            "text": "Play C4, then lift only hole 9. If D4 was already leaking, the C was never closed. Check the pinky from the side: the hole should disappear.",
        },
        {"type": "h2", "id": "half", "text": "Half-hole C♯4 and the D♯4 lip release"},
        {
            "type": "cards",
            "notes": [
                {"note": "D4", "caption": "open 9"},
                {"note": "C#4", "caption": "half-hole", "from": "D4"},
                {"note": "C4", "caption": "close 9", "from": "C#4"},
                {"note": "Eb4", "caption": "less lip", "from": "D4"},
            ],
        },
        {
            "type": "prose",
            "text": "C♯4 is [[C#4 · 12345678|]]. Roll, slide, or flick — pick **one** landing and keep it. A half-hole that wanders makes a quarter-tone, not a leading tone.",
        },
        {
            "type": "tip",
            "text": "D♯4 / E♭4 is [[D#4 · 1234567-9]]. Close the pinky on an otherwise E4 fingering, then use **slightly less lip pressure**. The chart says so, and the tuner will agree.",
        },
        {
            "type": "score",
            "slug": "ch2-neighbors",
            "title": "Low neighbors · C4 D4 C♯4 E♭4",
            "notes": "Same landing every time on the half-hole. Do not scoop into C♯4.",
            "abc": """X:1
T:Low Neighbors
M:4/4
L:1/8
Q:1/4=69
K:C
"C"C2 D2 ^C2 D2| "C"D2 _E2 D2 C2| "Am"^C2 D2 _E2 D2| "C"C4 C2 D2|
"C"C2 ^C2 D2 _E2| "G"D2 C2 ^C2 C2| "C"D2 _E2 D2 ^C2| "C"C8|
""",
        },
        {
            "type": "prose",
            "text": "Low notes want a warmer voicing. **Subtone** is air with less core, not a collapsed embouchure. Keep the pitch from going sharp as you soften, and do not choke the reed when you return to a full tone.",
        },
        {
            "type": "try_this",
            "text": "Hold C4 on a drone. Play **pp** subtone, then open to **mf** without a scoop. If the tuner jumps sharp on the crescendo, the jaw closed.",
        },
        {"type": "h2", "id": "songs", "text": "Public-domain songs in range"},
        {
            "type": "prose",
            "text": "Amazing Grace in **F** sits from **C4 to C5** and uses the B♭ of the key signature. Loch Lomond in **F** spans a ninth, **C4 to D5**.",
        },
        {
            "type": "score",
            "slug": "ch2-amazing-grace-f",
            "title": "Amazing Grace in F",
            "notes": "Public-domain New Britain tune. Chords **F, B♭, C7, Dm**. One octave, C4–C5.",
            "abc": """X:1
T:Amazing Grace
M:3/4
L:1/4
Q:1/4=76
K:F
"F"C | F2 A/F/ | A2 G | "Bb"F2 D | "F"C2 C | F2 A/F/ | A2 G | "C7"c3- | c2 A |
"Dm"c2 A/F/ | A2 G | "Bb"F2 D | "F"C2 C | F2 A/F/ | "C7"A2 G | "F"F3- | F3 |
""",
        },
        {
            "type": "score",
            "slug": "ch2-loch-lomond-f",
            "title": "Loch Lomond in F",
            "notes": "Public-domain melody. Chords **F, Dm, B♭, C7**. Range **C4–D5**. The pickup is C–E.",
            "abc": """X:1
T:Loch Lomond
M:4/4
L:1/8
Q:1/4=92
K:F
"F"CE | F2 F>G A2 GF | "C7"G2 G>F "F"D2 CE | "F"F2 F2 F2 Ac | "Bb"d4 "F"c3 c |
"Bb"d2 dc "F"A2 Ac | "Dm"BA GF "F"D2 CE | "F"FF A2 "Bb"d2 cA | "C7"G4 "F"F2 C2 |
"F"F2 F>G A2 A>G | "Bb"F2 F>D "F"C2 "C7"C>E | "F"F2 FF "Dm"F2 Ac | "Bb"d4 "F"c3 c |
"Bb"d2 dc "F"A2 Ac | "Dm"BA GF "F"D2 "C7"CE | "F"FF A2 "Bb"d2 cA | "C7"G4 "F"F4 |
""",
        },
        {
            "type": "tip",
            "text": "A short **G-major** Amazing Grace excerpt sits at **D4–D5**. The key signature asks for F♯, even though this phrase never lands on it. Chapter 3 teaches the F♯4 cross-fingering [[F#4 · 12345-78-]].",
        },
        {
            "type": "score",
            "slug": "ch2-amazing-grace-g-excerpt",
            "title": "Amazing Grace excerpt in G",
            "notes": "First phrase only. Range **D4–D5**. Read the F♯ in the signature before Chapter 3 asks you to finger it.",
            "abc": """X:1
T:Amazing Grace in G
M:3/4
L:1/4
Q:1/4=76
K:G
"G"D | G2 B/G/ | B2 A | "C"G2 E | "G"D2 D | G2 B/G/ | "D7"B2 A | "G"G3- | G3 |
""",
        },
        {
            "type": "score",
            "slug": "ch2-six-eight-low",
            "title": "Lyric low-register 6/8",
            "notes": "Twenty-four bars. Breathe at the commas of the phrase, not in the middle of a slur. Dynamics stay inside the seal.",
            "abc": """X:1
T:Low Register Six Eight
M:6/8
L:1/8
Q:3/8=100
K:F
"F"CDE F2 E| "Bb"D2 C C2 D| "F"C3 F3| "C7"G2 F E2 D|
"F"F2 A G2 F| "Dm"E2 D C2 D| "Bb"F2 E D2 C| "F"C3 C3|
"F"A2 G F2 E| "C7"D2 E F2 G| "F"A2 c B2 A| "Bb"G2 F E2 D|
"F"C2 D E2 F| "Dm"G2 F E2 D| "C7"C2 E G2 E| "F"F3 F3|
"Bb"d2 c B2 A| "F"G2 F E2 D| "C7"C2 F A2 G| "F"F2 E D2 C|
"Dm"D2 F A2 G| "Bb"F2 D C2 E| "C7"G2 E C2 D| "F"C6|
""",
        },
        {
            "type": "score",
            "slug": "ch2-blues-groove",
            "title": "C minor / blues low-end groove",
            "notes": "C4, E♭4, F4, G4, with C♯4 as a passing tone. Swing the 8ths. Keep the low notes from cracking sharp.",
            "swing": True,
            "abc": """X:1
T:Low End Blues Groove
M:4/4
L:1/8
Q:1/4=96
K:Cmin
"Cm"C2 _E2 F2 G2| "Cm"F2 _E2 C2 ^C2| "Fm"D2 C2 C2 _E2| "G7"F2 G2 F2 D2|
"Cm"C2 _E2 G2 F2| "Bb"_E2 D2 C2 ^C2| "G7"D2 F2 _E2 C2| "Cm"C4 C2 G2|
"Cm"G2 F2 _E2 C2| "Fm"F2 _E2 D2 C2| "G7"^C2 D2 F2 G2| "Cm"C8|
"Cm"C2 C2 _E2 F2| "Bb"G2 F2 _E2 D2| "G7"C2 ^C2 D2 F2| "Cm"C8|
""",
        },
        {
            "type": "try_this",
            "text": "Drone C4. Play E♭4, F4, and G4 against it. Then sing Amazing Grace and play only the roots of **F, B♭, C7, Dm**.",
        },
        {
            "type": "exit_check",
            "items": [
                "C4 holds for four counts without jumping to the 12th.",
                "C♯4 lands the same way four times in a row.",
                "Amazing Grace in F stays on pitch through the C5 peak.",
            ],
        },
        {
            "type": "practice",
            "title": "25–30 minute workout",
            "tempos": ["♩=60", "♩=72", "♩=88"],
            "items": [
                "5 min — descend G4 to C4, then subtone swell on C4 and D4.",
                "5 min — half-hole C♯4 and E♭4 lip release, tuner on.",
                "6 min — low neighbors and the blues groove, swung.",
                "8 min — Amazing Grace in F, then Loch Lomond in F.",
                "4 min — G-major Amazing Grace excerpt, reading the signature.",
            ],
            "note": "If the pinky fatigues, stop. A tired hole 9 is an open hole.",
        },
    ],
}

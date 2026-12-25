"""Chapter 3: the break, full C4–F5 compass, multi-key fluency, scales."""

from __future__ import annotations

CHAPTER = {
    "id": "chapter-3",
    "number": 3,
    "title": "The Break, Intervals & Multi-Key Fluency",
    "kicker": "THE BREAK · C4–F5",
    "range": "C4–F5",
    "range_low": "C4",
    "range_high": "F5",
    "workout": "30 min",
    "focus": "thumb 2, sharps, scales",
    "lead": "The first register finishes here. **Thumb hole 2** becomes a moving tone hole, and the sharp keys stop being a surprise.",
    "sections": [
        ("map", "Compass"),
        ("break", "Break"),
        ("keys", "Sharps"),
        ("scales", "Scales"),
        ("songs", "Songs"),
        ("practice", "Practice"),
    ],
    "blocks": [
        {"type": "h2", "id": "map", "text": "Finish the C4–F5 map"},
        {
            "type": "prose",
            "text": "New colors: **F♯4, G♯4, C♯5, E♭5, E5, F5**. C♯5 is [[C#5 · 1-345----]] — hole **2 is open**. D5 is [[D5 · 1--------]]. E♭5 is [[Eb5 · -2345----]] — hole **1** lifts and the thumb returns.",
        },
        {
            "type": "cards",
            "notes": [
                {"note": "F#4", "caption": "cross", "from": "F4"},
                {"note": "G#4", "caption": "cross", "from": "G4"},
                {"note": "C#5", "caption": "thumb off", "from": "C5"},
                {"note": "Eb5", "caption": "1 off, 2 on", "from": "D5"},
                {"note": "E5", "caption": "-2-------", "from": "Eb5"},
                {"note": "F5", "caption": "all open", "from": "E5"},
            ],
        },
        {
            "type": "sax_trap",
            "text": "Left thumb leaves hole 2 **as a tone hole**. It is not hunting for a phantom octave key. If C♯5 or D5 cracks, the thumb uncovered late or the index leaked.",
        },
        {"type": "h2", "id": "break", "text": "Intervals across the break"},
        {
            "type": "prose",
            "text": "Octaves first: **C4–C5, D4–D5, E4–E5, F4–F5**. Same air, new length of tube. Then thirds, fourths, fifths, and sixths, straight and swung, slurred and crisp.",
        },
        {
            "type": "score",
            "slug": "ch3-octaves",
            "title": "Octaves across the break",
            "notes": "Slur each octave, then tongue it. No octave key. Thumb 2 moves on C5–D5 and returns for E♭5–E5.",
            "abc": """X:1
T:Octaves Across the Break
M:4/4
L:1/4
Q:1/4=76
K:C
"C"C c C c| "G"D d D d| "Am"E e E e| "F"F f F f|
"C"C E c G| "F"F A f c| "G"D G d B| "C"c G E C|
""",
        },
        {
            "type": "score",
            "slug": "ch3-break-etude",
            "title": "Langey break and interval etude",
            "notes": "Crosses G4–E5. Varied articulation. Keep every pitch inside **C4–F5**.",
            "abc": """X:1
T:Break and Interval Etude
M:4/4
L:1/8
Q:1/4=88
K:C
"C"G2 c2 e2 d2| "G"c2 B2 A2 G2| "Am"A2 c2 e2 c2| "F"d2 c2 A2 F2|
"C"E2 G2 c2 e2| "Dm"d2 A2 F2 D2| "G"G2 B2 d2 B2| "C"c4 G4|
"F"F2 A2 c2 f2| "C"e2 c2 G2 E2| "G"D2 G2 B2 d2| "C"c2 G2 E2 C2|
"Am"A2 c2 e2 d2| "F"c2 A2 F2 A2| "G"B2 d2 c2 B2| "C"c4 e4|
"C"e2 d2 c2 G2| "F"A2 c2 f2 e2| "G"d2 B2 G2 A2| "C"G2 E2 C2 E2|
"Dm"F2 A2 d2 c2| "G"B2 G2 D2 G2| "C"E2 G2 c2 d2| "C"c8|
""",
        },
        {"type": "h2", "id": "keys", "text": "Multi-key sharps and accidentals workout"},
        {
            "type": "prose",
            "text": "Read the signature before the first note. **C** has none. **G** adds F♯. **D** adds C♯. **A** adds G♯. **F** asks for B♭. **B♭** asks for B♭ and E♭.",
        },
        {
            "type": "cards",
            "notes": [
                {"note": "F#4", "caption": "12345-78-"},
                {"note": "G#4", "caption": "1234-67--"},
                {"note": "C#4", "caption": "half-hole"},
                {"note": "C#5", "caption": "1-345----"},
                {"note": "Eb4", "caption": "1234567-9"},
                {"note": "Eb5", "caption": "-2345----"},
            ],
        },
        {
            "type": "tip",
            "text": "Finger-pad fluency means the accidental is already under the finger before the beat. Cross-fingerings fail when the hand waits to see the sharp.",
        },
        {
            "type": "score",
            "slug": "ch3-sharp-g",
            "title": "Sharp-key fluency · G major",
            "notes": "One sharp: **F♯4**. Keep the cross-fingering [[F#4 · 12345-78-]] inside the pulse.",
            "abc": """X:1
T:G Major Sharps
M:4/4
L:1/8
Q:1/4=84
K:G
"G"G2 A2 ^F2 G2| "D"A2 ^F2 E2 D2| "G"G2 B2 d2 ^c2| "C"B2 A2 G4|
""",
        },
        {
            "type": "score",
            "slug": "ch3-sharp-d",
            "title": "Sharp-key fluency · D major",
            "notes": "Two sharps: **F♯4** and **C♯5**. Thumb 2 leaves on C♯5 [[C#5 · 1-345----]].",
            "abc": """X:1
T:D Major Sharps
M:4/4
L:1/8
Q:1/4=84
K:D
"D"D2 ^F2 A2 ^c2| "A"d2 ^c2 A2 ^F2| "G"G2 ^F2 E2 D2| "D"D4 A4|
""",
        },
        {
            "type": "score",
            "slug": "ch3-sharp-a",
            "title": "Sharp-key fluency · A major",
            "notes": "Three sharps: **F♯4, C♯5, G♯4**. G♯4 is [[G#4 · 1234-67--]].",
            "abc": """X:1
T:A Major Sharps
M:4/4
L:1/8
Q:1/4=84
K:A
"A"A2 ^c2 e2 ^c2| "E"B2 ^G2 A2 E2| "F#m"^F2 A2 ^c2 A2| "A"A4 e4|
""",
        },
        {
            "type": "score",
            "slug": "ch3-sharp-emin",
            "title": "Sharp-key fluency · E minor",
            "notes": "E minor uses **F♯4**. This drill also touches **C♯4** [[C#4 · 12345678|]] and **D♯5** [[Eb5 · -2345----]].",
            "abc": """X:1
T:E Minor Sharps
M:4/4
L:1/8
Q:1/4=84
K:Emin
"Em"E2 ^F2 G2 A2| "B"^F2 E2 D2 ^C2| "Em"E2 G2 B2 ^d2| "Em"e2 B2 E4|
""",
        },
        {
            "type": "try_this",
            "text": "Take a B♭ or E♭ sax shape you know by heart and name the **concert** pitches. Then play those concert pitches here, from C4 to F5. The page is already sounding.",
        },
        {"type": "h2", "id": "scales", "text": "Pentatonics and the three minor scales"},
        {
            "type": "prose",
            "text": "Every engraved pitch stays inside **C4–F5**. Where a full octave would climb past F5, the fragment is labeled.",
        },
        {
            "type": "score",
            "slug": "ch3-pentatonic-g-em",
            "title": "G major / E minor pentatonic",
            "notes": "G major pentatonic fragment **G4–E5** (the upper G5 waits for the overblow). E minor pentatonic **E4–E5**. Chords **G, Em, C, D**. Cells of 3 and 4, then broken thirds.",
            "abc": """X:1
T:G and E Pentatonic
M:4/4
L:1/8
Q:1/4=92
K:G
"G"G2 A2 B2 d2| "Em"e2 d2 B2 A2| "C"G2 B2 d2 e2| "D"B2 A2 G2 A2|
"Em"E2 G2 A2 B2| "G"d2 e2 d2 B2| "D"A2 G2 E2 G2| "Em"E4 E4|
"G"G2 B2 d2 e2| "C"e2 d2 B2 G2| "D"A2 d2 B2 G2| "G"G8|
""",
        },
        {
            "type": "score",
            "slug": "ch3-pentatonic-a-fs",
            "title": "A major / F♯ minor pentatonic fragment",
            "notes": "A major pentatonic would need F♯5. This fragment stays **A4–E5**: A B C♯ E. F♯ minor pentatonic **F♯4–E5**: F♯ A B C♯ E. Chords **A, F♯m, D, E**.",
            "abc": """X:1
T:A and F Sharp Pentatonic
M:4/4
L:1/8
Q:1/4=88
K:A
"A"A2 B2 ^c2 e2| "F#m"^c2 B2 A2 ^F2| "D"A2 ^c2 e2 ^c2| "E"B2 A2 ^F2 E2|
"A"A2 B2 ^c2 e2| "F#m"^c2 B2 A2 ^F2| "D"e2 ^c2 B2 A2| "A"A4 A4|
"E"E2 ^F2 A2 B2| "A"^c2 B2 A2 ^F2| "E"E2 A2 ^c2 B2| "A"A8|
""",
        },
        {
            "type": "score",
            "slug": "ch3-pentatonic-f-dm",
            "title": "F major / D minor pentatonic",
            "notes": "F major pentatonic **F4–F5**: F G A C D F. D minor pentatonic **D4–D5**: D F G A C D. Chords **F, Dm, B♭, C**. Swung 8ths on the second half.",
            "swing": True,
            "abc": """X:1
T:F and D Pentatonic
M:4/4
L:1/8
Q:1/4=96
K:F
"F"F2 G2 A2 c2| "Dm"d2 c2 A2 F2| "Bb"F2 A2 c2 d2| "C"c2 A2 G2 F2|
"Dm"D2 F2 G2 A2| "F"c2 A2 G2 F2| "C"D2 G2 A2 c2| "Dm"D4 D4|
"F"F2 G2 A2 c2| "Bb"d2 c2 A2 G2| "C"F2 A2 c2 d2| "F"A2 G2 F4|
""",
        },
        {
            "type": "score",
            "slug": "ch3-e-minor-three",
            "title": "E minor · natural, harmonic, melodic",
            "notes": "Full octave **E4–E5**. Natural: F♯4. Harmonic adds **D♯5**. Melodic adds **C♯5 and D♯5**. Those raised 6th and 7th accidentals are the point.",
            "abc": """X:1
T:E Minor Three Forms
M:4/4
L:1/8
Q:1/4=80
K:Emin
"Em"E2 ^F2 G2 A2| "Em"B2 c2 d2 e2| "Em"e2 d2 c2 B2| "Em"A2 G2 ^F2 E2|
"Em"E2 ^F2 G2 A2| "Em"B2 c2 ^d2 e2| "Em"e2 ^d2 c2 B2| "Em"A2 G2 ^F2 E2|
"Em"E2 ^F2 G2 A2| "Em"B2 ^c2 ^d2 e2| "Em"e2 ^d2 ^c2 B2| "Em"A2 G2 ^F2 E2|
""",
        },
        {
            "type": "score",
            "slug": "ch3-a-minor-three",
            "title": "A minor · labeled fragment A4–F5",
            "notes": "A full octave would need A5. This fragment is **A4–F5**. Harmonic color uses **G♯4** below the tonic. Melodic color uses **F♯4 and G♯4** under A4; F♯5 waits for the overblow. Natural minor keeps F4 and G4.",
            "abc": """X:1
T:A Minor Fragment
M:4/4
L:1/8
Q:1/4=80
K:Amin
"Am"A2 B2 c2 d2| "Am"e2 f2 e2 d2| "Am"c2 B2 A2 G2| "Am"A4 A4|
"Am"A2 B2 c2 d2| "E"e2 f2 e2 d2| "Am"c2 B2 A2 ^G2| "Am"A4 e4|
"Am"A2 B2 c2 d2| "Am"e2 f2 e2 d2| "Am"c2 B2 A2 ^G2| "Am"^F2 ^G2 A4|
""",
        },
        {
            "type": "score",
            "slug": "ch3-d-minor-three",
            "title": "D minor · natural, harmonic, melodic",
            "notes": "Full octave **D4–D5**. Natural: B♭4. Harmonic adds **C♯5**. Melodic adds **B4 and C♯5**. Watch the cross-finger into C♯5 [[C#5 · 1-345----]].",
            "abc": """X:1
T:D Minor Three Forms
M:4/4
L:1/8
Q:1/4=80
K:Dmin
"Dm"D2 E2 F2 G2| "Dm"A2 _B2 c2 d2| "Dm"d2 c2 _B2 A2| "Dm"G2 F2 E2 D2|
"Dm"D2 E2 F2 G2| "Dm"A2 _B2 ^c2 d2| "Dm"d2 ^c2 _B2 A2| "Dm"G2 F2 E2 D2|
"Dm"D2 E2 F2 G2| "Dm"A2 =B2 ^c2 d2| "Dm"d2 ^c2 =B2 A2| "Dm"G2 F2 E2 D2|
""",
        },
        {
            "type": "check",
            "text": "On E harmonic minor, **D♯5** is E♭5 [[Eb5 · -2345----]]: hole 1 open, thumb 2 closed. If it sounds like D5, the thumb never returned.",
        },
        {"type": "h2", "id": "songs", "text": "Songs that use the new sharps"},
        {
            "type": "score",
            "slug": "ch3-amazing-grace-a",
            "title": "Amazing Grace in A",
            "notes": "Public-domain tune. Range **E4–E5**. Key signature: **F♯, C♯, G♯**. Chords **A, D, E7, F♯m**. The melody itself uses F♯4 and C♯5; G♯4 lives in the signature.",
            "abc": """X:1
T:Amazing Grace in A
M:3/4
L:1/4
Q:1/4=76
K:A
"A"E | A2 ^c/A/ | ^c2 B | "D"A2 ^F | "A"E2 E | A2 ^c/A/ | ^c2 B | "E7"e3- | e2 ^c |
"F#m"e2 ^c/A/ | ^c2 B | "D"A2 ^F | "A"E2 E | A2 ^c/A/ | "E7"^c2 B | "A"A3- | A3 |
""",
        },
        {
            "type": "score",
            "slug": "ch3-loch-lomond-g",
            "title": "Loch Lomond in G",
            "notes": "Public-domain melody. Range **D4–E5**, with **F♯4** and **E5**. Chords **G, Em, C, D7**.",
            "abc": """X:1
T:Loch Lomond in G
M:4/4
L:1/8
Q:1/4=92
K:G
"G"DF | G2 G>A B2 AG | "D7"A2 A>G "C"E2 DF | "G"G2 G2 G2 Bd | "C"e4 "G"d3 d |
"C"e2 ed "G"B2 Bd | "Am"cB AG "C"E2 DF | "G"GG B2 "C"e2 dB | "D7"A4 "G"G2 D2 |
"G"G2 G>A B2 B>A | "C"G2 G>E "G"D2 "D7"D>F | "G"G2 GG "Em"G2 Bd | "C"e4 "G"d3 d |
"C"e2 ed "G"B2 Bd | "Am"cB AG "C"E2 "D7"DF | "G"GG B2 "C"e2 dB | "D7"A4 "G"G4 |
""",
        },
        {
            "type": "prose",
            "text": "Danny Boy in F does **not** stay inside C4–F5. The published climax is **A5**. The first strain below stays **D4–D5**. The upper strain waits for Chapters 5 and 8.",
        },
        {
            "type": "score",
            "slug": "ch3-danny-boy-strain",
            "title": "Danny Boy · first strain in F",
            "notes": "Public-domain Londonderry Air, 1855 printing. First strain only. Chords **C7, F, F7, B♭, Gm, C**. Range **D4–D5**. Full climax A5 is upper-register work.",
            "abc": """X:1
T:Danny Boy first strain
M:4/4
L:1/8
Q:1/4=72
K:F
"C7"z2 EF | "F"A3 G Ad "F7"cA | "Bb"GF D2 "C7"zF AB | "F"c3 d cA FA | "C"G4 z2 EF |
"F"A3 G Ad "F7"cA | "Bb"GF "Gm"D2 "C7"zE FG | "F"A3 B AG "C"FG | "F"F8 |
""",
        },
        {
            "type": "shelf",
            "title": "Play-by-ear and personal lead-sheet shelf",
            "text": "These heads stay off the page. Use a legal lead sheet you already own.\n\n**My Little Suede Shoes** (Charlie Parker) sits well in E♭ major, about **E♭4–F5**, once Chapter 3’s compass is steady. The value is the crisp Latin / bebop **ii–V–I** motion.\n\n**What a Wonderful World** (Louis Armstrong) fits **F major, C4–F5**. Practice the low-to-top connection and the long lyric line.\n\n**The Moon Represents My Heart** (月亮代表我的心) wants **F major, C4–A5**, or **G major, D4–B5**. Save it until Chapter 5 unlocks the upper register.",
        },
        {
            "type": "score",
            "slug": "ch3-funk-crossing",
            "title": "Syncopated funk / swing crossing study",
            "notes": "Twenty-four bars. Mix **B♭4/B4, C♯4/C♯5, E♭4/E♭5, F♯4**. Accents off the beat. Ties across the barline.",
            "swing": True,
            "abc": """X:1
T:Crossing Study
M:4/4
L:1/8
Q:1/4=100
K:C
"C"_B2 =B2 ^c2 d2| "F"_e2 d2 ^c2 =c2| "G"f2 e2 d2 c2| "C"e2 c2 G4|
"Am"A2 ^c2 e2 d2| "Dm"_e2 d2 ^c2 A2| "G"=B2 _B2 A2 ^F2| "C"G4 C4|
"F"F2 ^F2 G2 A2| "C"_B2 =B2 c2 ^c2| "G"d2 _e2 d2 =B2| "C"c4 G4|
"Dm"D2 ^C2 D2 F2| "G"A2 _B2 =B2 d2| "C"^c2 d2 _e2 d2| "C"c8|
"C"G2 c2 ^c2 d2| "F"f2 e2 d2 c2| "G"=B2 d2 ^c2 A2| "C"G2 E2 C4|
"Am"A2 c2 e2 ^d2| "Dm"d2 A2 F2 D2| "G"G2 =B2 d2 B2| "C"c8|
""",
        },
        {
            "type": "exit_check",
            "items": [
                "C5 to C♯5: thumb **2** leaves, holes **3 4 5** arrive together.",
                "E harmonic minor speaks **D♯5** in tune, with hole 1 open.",
                "Amazing Grace in A keeps F♯4 and C♯5 inside the chord changes.",
            ],
        },
        {
            "type": "practice",
            "title": "30 minute workout",
            "tempos": ["♩=66", "♩=80", "♩=100"],
            "items": [
                "5 min — octaves C4–C5 through F4–F5, slurred then tongued.",
                "6 min — sharp-key fluency in G, D, A, and E minor.",
                "6 min — one pentatonic pair, then E minor in all three forms.",
                "8 min — Amazing Grace in A and Loch Lomond in G.",
                "5 min — crossing study, swung, accents off the beat.",
            ],
            "note": "Roadmap next: Chapter 4 takes Greensleeves and Auld Lang Syne into sharper minor keys. Chapter 5 opens the overblow for Shenandoah.",
        },
    ],
}

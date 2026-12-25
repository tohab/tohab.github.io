"""Chapter 1 pedagogy, drills, and public-domain melodies.

Every pitch below was checked against the tune's standard contour.
Fingerings come from fingerings.py, which follows the official chart.
"""

from __future__ import annotations

# LilyPond music bodies. Concert pitch, treble clef, written as sounded.

# Absolute concert pitches. Relative mode would lift C after G up an octave.
# Absolute pitches with explicit octaves: c' = C4, c'' = C5.
DRILL_GAB = r"""
{
  \clef treble
  \key g \major
  \time 4/4
  g'4 a' b' a' | g' a' b'2 | b'4 a' g' a' | b' a' g'2 |
  g'8 a' b' a' g' a' b'4 | a'8 g' a' b' a' g' a'4 | g'2. r4 |
}
"""

HOT_CROSS_BUNS = r"""
{
  \clef treble
  \key g \major
  \time 4/4
  b'4 a' g'2 | b'4 a' g'2 | g'8 g' g' g' a' a' a' a' | b'4 a' g'2 |
}
"""

DRILL_G_TO_D = r"""
{
  \clef treble
  \key g \major
  \time 4/4
  g'4 a' b' c'' | d'' c'' b' a' | g' b' d'' c'' | b' a' g'2 |
  d''4 c'' b' c'' | d''2 c'' | b'4 c'' d'' c'' | b' a' g'2 |
}
"""

ODE_TO_JOY = r"""
{
  \clef treble
  \key g \major
  \time 4/4
  b'4 b' c'' d'' | d'' c'' b' a' | g' g' a' b' | b'4. a'8 a'2 |
  b'4 b' c'' d'' | d'' c'' b' a' | g' g' a' b' | a'4. g'8 g'2 |
}
"""

DRILL_RIGHT_HAND = r"""
{
  \clef treble
  \key c \major
  \time 4/4
  g'4 f' e' f' | g' f' e'2 | e'4 f' g' f' | e' f' g'2 |
  g'8 f' e' f' g' f' e'4 | f'8 e' f' g' f' e' f'4 | e'2. r4 |
}
"""

MARY_LAMB = r"""
{
  \clef treble
  \key f \major
  \time 4/4
  a'4 g' f' g' | a' a' a'2 | g' g' g'2 | a' c'' c''2 |
  a'4 g' f' g' | a' a' a' a' | g' g' a' g' | f'2. r4 |
}
"""

DRILL_DOWN_TO_C = r"""
{
  \clef treble
  \key c \major
  \time 4/4
  g'4 f' e' d' | c'2 d' | e'4 f' g' f' | e' d' c'2 |
  c'4 d' e' f' | g' f' e' d' | c'2. r4 |
}
"""

# Public-domain spiritual. Contour: C E F G / C E F G / C E F G E C E D /
# E E D C C E G G G F / F E F G E C D C. Range C4–G4.
SAINTS = r"""
{
  \clef treble
  \key c \major
  \time 4/4
  c'4 e' f' g' | c' e' f' g' | c'8 e' f' g' e' c' e' d' | d'2. r4 |
  e'4 e' d' c' | c' e' g' g' | g'4 f'2. | f'4 e' f' g' | e'4 c' d' c' | c'2. r4 |
}
"""

CHAPTER = {
    "id": "chapter-1",
    "number": 1,
    "title": "First Notes, First Tunes",
    "intro": (
        "You can already make a sound and read treble clef. This chapter adds "
        "Xaphoon fingerings a few notes at a time, starting on G4 so the first "
        "tunes come quickly. Low C4 waits until your seal is ready."
    ),
    "tips": [
        "Rest the upper teeth on the mouthpiece and cushion the reed with the lower lip. Do not bite.",
        "Take about an inch of mouthpiece. The reed tip must vibrate freely.",
        "Seal each hole by feeling the rim. Extra finger squeeze does not help.",
        "Hole 2 is the left thumb on the back. It is a tone hole, not an octave key.",
        "If a note sounds fuzzy, a hole is leaking. If low notes crack, ease lip pressure a little.",
    ],
    "steps": [
        {
            "id": "step-1",
            "title": "Step 1 — G4, A4, B4",
            "new_notes": ["G4", "A4", "B4"],
            "also_show": ["Bb4"],
            "body": [
                "G4 is 12345----: left hand down, right hand relaxed, pinky supporting the instrument.",
                "A4 is 1234-----. Keep hole 1 closed. The chromatic list on xaphoon.com once prints A234-----, omitting 1; the official two-page chart and the C-scale both keep hole 1 closed.",
                "B4 is the first cross-fingering: 12-45----. Opening hole 3 alone gives B♭, 123------. From B♭ to B, uncover 3 and cover 4 and 5.",
            ],
            "drill_title": "G–A–B facility",
            "drill_ly": DRILL_GAB,
            "drill_notes": "Tongue each note lightly (too). Keep the air moving through the B4 cross-fingering.",
            "song_title": "Hot Cross Buns",
            "song_key": "G major",
            "song_ly": HOT_CROSS_BUNS,
            "song_notes": "Public-domain nursery tune. In G it is B4–A4–G4, then repeated eighth notes on G and A.",
        },
        {
            "id": "step-2",
            "title": "Step 2 — Add C5 and D5",
            "new_notes": ["C5", "D5"],
            "also_show": [],
            "body": [
                "C5 is 12-------: left index and thumb only. D5 is 1--------: left index alone.",
                "These two notes sit in the easy upper left hand. Practice crossing B4–C5–D5 without tightening the jaw.",
            ],
            "drill_title": "G4 to D5 crossings",
            "drill_ly": DRILL_G_TO_D,
            "drill_notes": "Watch the B4 to C5 change: uncover 4 and 5, keep 1 and 2 closed.",
            "song_title": "Ode to Joy",
            "song_key": "G major, first 8 bars",
            "song_ly": ODE_TO_JOY,
            "song_notes": "Beethoven, 1824, public domain. In G: B4 B4 C5 D5 | D5 C5 B4 A4 | G4 G4 A4 B4 | B4. A4 A4, then the same with the close A4. G4 G4. No accidentals.",
        },
        {
            "id": "step-3",
            "title": "Step 3 — Add F4 and E4",
            "new_notes": ["F4", "E4"],
            "also_show": [],
            "body": [
                "F4 is 123456---. E4 is 1234567--. The right-hand fingers now join the seal.",
                "Keep the right thumb behind the instrument for support. Cover hole 6 with a slightly curved index, and 7 with a flatter pad.",
            ],
            "drill_title": "Right-hand seal",
            "drill_ly": DRILL_RIGHT_HAND,
            "drill_notes": "Move only the right hand. Left hand stays down through G4–F4–E4.",
            "song_title": "Mary Had a Little Lamb",
            "song_key": "F major",
            "song_ly": MARY_LAMB,
            "song_notes": "Public-domain nursery tune. In F it uses A4 G4 F4 and C5, with no B♭. Twinkle in C waits until low C and D are steady.",
        },
        {
            "id": "step-4",
            "title": "Step 4 — Low D4 and low C4",
            "new_notes": ["D4", "C4"],
            "also_show": [],
            "body": [
                "D4 is 12345678-. C4 is 123456789, every hole closed. Low C is the hardest seal for most beginners.",
                "Relax the jaw and use a little less lip pressure as you descend. Feel the rim of holes 8 and 9. The right pinky must cover 9 completely for C4.",
            ],
            "drill_title": "Descending G to C",
            "drill_ly": DRILL_DOWN_TO_C,
            "drill_notes": "Play G–F–E–D–C slowly. If C4 jumps up an octave, cover every hole and ease the lip.",
            "song_title": "When the Saints Go Marching In",
            "song_key": "C major",
            "song_ly": SAINTS,
            "song_notes": "Public-domain spiritual. Contour in C: C E F G, C E F G, C E F G E C E D, then E E D C C E G G G F, and F E F G E C D C.",
        },
    ],
    "practice": [
        "2 min — long tones on G4, A4, B4. Steady air, quiet tongue.",
        "1 min — B♭ then B: 123------ to 12-45----, four slow pairs.",
        "3 min — the drill from the step you are on.",
        "3 min — the tune from that step, first slowly, then at a walking tempo.",
        "1 min — descend as far as your seal allows, stopping on the lowest clean note.",
    ],
}

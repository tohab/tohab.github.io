"""Verified Standard C Xaphoon fingerings.

Source of truth: the official two-page chart
https://cdn.shopify.com/s/files/1/0267/3777/0547/files/fingeringchart.pdf
linked from https://xaphoon.com/pages/fingering-charts

Each pattern is 9 characters for holes 1–9:
  digit  closed
  -      open
  |      half-hole

Hole 2 is the left-thumb hole on the back of the instrument.
A4 is 1234----- (hole 1 stays closed). The chromatic list on
https://xaphoon.com/pages/xaphoon-fingering-instructions prints
A234-----, omitting hole 1; the C-scale section and the official
two-page chart both keep hole 1 closed.
"""

from __future__ import annotations

# Concert-pitch names used in Chapter 1 and on the chart.
FINGERINGS: dict[str, str] = {
    "C4": "123456789",
    "C#4": "12345678|",
    "Db4": "12345678|",
    "D4": "12345678-",
    "D#4": "1234567-9",
    "Eb4": "1234567-9",
    "E4": "1234567--",
    "F4": "123456---",
    "F#4": "12345-78-",
    "Gb4": "12345-78-",
    "G4": "12345----",
    "G#4": "1234-67--",
    "Ab4": "1234-67--",
    "A4": "1234-----",
    "A#4": "123------",
    "Bb4": "123------",
    "B4": "12-45----",
    "C5": "12-------",
    "C#5": "1-345----",
    "Db5": "1-345----",
    "D5": "1--------",
    "D#5": "-2345----",
    "Eb5": "-2345----",
    "E5": "-2-------",
    "F5": "---------",
    # Upper register (overblow). Same hole shapes as the official chart.
    "F#5": "-23456789",
    "Gb5": "-23456789",
    "G5": "-23456789",
    "G#5": "-2345678|",
    "Ab5": "-2345678|",
    "A5": "-2345678-",
    "A#5": "1234567--",
    "Bb5": "1234567--",
    "B5": "123456---",
    "C6": "12345----",
}

UPPER_REGISTER = {"F#5", "Gb5", "G5", "G#5", "Ab5", "A5", "A#5", "Bb5", "B5", "C6"}

# Display order for the Page-1 chart.
CHART_LOW = [
    "C4", "C#4", "D4", "D#4", "E4", "F4",
    "F#4", "G4", "G#4", "A4", "Bb4", "B4",
    "C5", "C#5", "D5", "Eb5", "E5", "F5",
]
CHART_UPPER = ["F#5", "G5", "G#5", "A5", "Bb5", "B5", "C6"]

NOTE_LABELS = {
    "C4": "C",
    "C#4": "C♯ / D♭",
    "D4": "D",
    "D#4": "D♯ / E♭",
    "E4": "E",
    "F4": "F",
    "F#4": "F♯ / G♭",
    "G4": "G",
    "G#4": "G♯ / A♭",
    "A4": "A",
    "Bb4": "B♭ / A♯",
    "B4": "B",
    "C5": "C",
    "C#5": "C♯ / D♭",
    "D5": "D",
    "Eb5": "E♭ / D♯",
    "E5": "E",
    "F5": "F",
    "F#5": "F♯ / G♭",
    "G5": "G",
    "G#5": "G♯ / A♭",
    "A5": "A",
    "Bb5": "B♭ / A♯",
    "B5": "B",
    "C6": "C",
}

REGISTER_NOTE = {
    "D#4": "slightly less lip pressure",
    "F#5": "less lip pressure",
}


def pattern_for(note: str) -> str:
    try:
        return FINGERINGS[note]
    except KeyError as exc:
        raise KeyError(f"No verified fingering for {note}") from exc


def hole_states(pattern: str) -> list[str]:
    if len(pattern) != 9:
        raise ValueError(f"Pattern must have 9 holes, got {pattern!r}")
    states = []
    for i, ch in enumerate(pattern, start=1):
        if ch == "-":
            states.append("open")
        elif ch == "|":
            states.append("half")
        elif ch == str(i):
            states.append("closed")
        else:
            raise ValueError(f"Bad hole mark {ch!r} in {pattern!r} at hole {i}")
    return states


def assert_verified() -> None:
    """Sanity-check the chart against the official two-page PDF."""
    assert FINGERINGS["A4"] == "1234-----", "A4 must keep hole 1 closed"
    assert FINGERINGS["B4"] == "12-45----"
    assert FINGERINGS["Bb4"] == "123------"
    assert FINGERINGS["C4"] == "123456789"
    assert FINGERINGS["C#4"] == "12345678|"
    assert FINGERINGS["F#4"] == "12345-78-"
    assert FINGERINGS["G#4"] == "1234-67--"
    assert FINGERINGS["C#5"] == "1-345----"
    assert FINGERINGS["E5"] == "-2-------"
    assert FINGERINGS["F5"] == "---------"
    assert FINGERINGS["F#5"] == "-23456789"
    assert FINGERINGS["C6"] == "12345----"
    for note, pattern in FINGERINGS.items():
        hole_states(pattern)

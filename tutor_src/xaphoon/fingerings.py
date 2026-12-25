"""Verified Standard C Xaphoon fingerings loaded from content data.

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

from pathlib import Path

import yaml

DATA_PATH = Path(__file__).resolve().parents[1] / "content" / "xaphoon" / "data" / "fingerings.yaml"
_DATA = yaml.safe_load(DATA_PATH.read_text(encoding="utf-8"))

FINGERINGS: dict[str, str] = dict(_DATA["patterns"])
UPPER_REGISTER = set(_DATA.get("upper_register") or [])
CHART_LOW = list(_DATA["chart_low"])
CHART_UPPER = list(_DATA["chart_upper"])
NOTE_LABELS = dict(_DATA.get("note_labels") or {})
REGISTER_NOTE = dict(_DATA.get("register_note") or {})
CHECKS = dict(_DATA.get("checks") or {})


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
    for note, pattern in CHECKS.items():
        assert FINGERINGS[note] == pattern, f"{note} must be {pattern}"
    for note, pattern in FINGERINGS.items():
        hole_states(pattern)

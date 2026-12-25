"""Parse a practical ABC subset, validate it, and convert it to LilyPond."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

NOTE_INDEX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
SHARP_ORDER = ["F", "C", "G", "D", "A", "E", "B"]
FLAT_ORDER = ["B", "E", "A", "D", "G", "C", "F"]
KEY_SIGS = {
    "C": {},
    "G": {"F": 1},
    "D": {"F": 1, "C": 1},
    "A": {"F": 1, "C": 1, "G": 1},
    "E": {"F": 1, "C": 1, "G": 1, "D": 1},
    "F": {"B": -1},
    "Bb": {"B": -1, "E": -1},
    "Eb": {"B": -1, "E": -1, "A": -1},
    "Am": {},
    "Em": {"F": 1},
    "Dm": {"B": -1},
    "Gm": {"B": -1, "E": -1},
    "Gdor": {"B": -1, "E": -1},
    "Ddor": {},
    "Cdor": {"B": -1, "E": -1, "A": -1},
    "Gmin": {"B": -1, "E": -1},
    "Cmin": {"B": -1, "E": -1, "A": -1},
}
CHORD_RE = re.compile(r"^[A-G](#|b)?(m|maj7|m7|7|sus4|dim|aug)?$")
HEADER_RE = re.compile(r"^([A-Za-z%]+):\s*(.*)$")
TOKEN_RE = re.compile(
    r"""
    (?P<chord>"[^"]+")
  | (?P<grace>\{[^}]*\})
  | (?P<deco>![^!]+!)
  | (?P<tuplet>\(\d(?::\d)?(?::\d)?)
  | (?P<sluropen>\()
  | (?P<slurclose>\))
  | (?P<bar>\|+\]?|\[\|\]|:\|:\||\|:|:\|)
  | (?P<rest>[zx][\d/]*)
  | (?P<note>[\^=_]*[A-Ga-g][,']*[\d/]*)
  | (?P<tie>-)
  | (?P<broken>[<>])
  | (?P<space>\s+)
    """,
    re.VERBOSE,
)


@dataclass
class AbcNote:
    midi: int | None
    name: str
    duration: Fraction
    chord: str | None = None
    tie_out: bool = False
    slur_start: bool = False
    slur_end: bool = False
    accidental: str | None = None
    lily: str = ""


@dataclass
class AbcTune:
    title: str = ""
    meter: str = "4/4"
    unit: Fraction = Fraction(1, 8)
    key: str = "C"
    tempo: str = ""
    bars: list[list[AbcNote]] = field(default_factory=list)
    chords: list[str] = field(default_factory=list)
    source: str = ""
    voices: list["AbcVoice"] = field(default_factory=list)
    percussion: bool = False
    clef: str = "treble"


@dataclass
class AbcVoice:
    ident: str
    name: str
    bars: list[list[AbcNote]] = field(default_factory=list)


class AbcError(ValueError):
    pass


def parse_abc(source: str) -> AbcTune:
    headers: dict[str, str] = {}
    body_lines: list[str] = []
    voice_chunks: list[tuple[str, str, list[str]]] = []
    current_voice: tuple[str, str, list[str]] | None = None
    for raw in source.splitlines():
        line = raw.strip()
        if not line or line.startswith("%"):
            continue
        if line.startswith("w:") or line.startswith("W:"):
            continue
        match = HEADER_RE.match(line)
        if match and match.group(1) == "V":
            if current_voice:
                voice_chunks.append(current_voice)
            ident, name = _parse_voice_header(match.group(2).strip())
            current_voice = (ident, name, [])
            continue
        if match and match.group(1) in {"X", "T", "M", "L", "K", "Q", "C", "R"} and not body_lines and current_voice is None:
            headers[match.group(1)] = match.group(2).strip()
            continue
        if match and match.group(1) == "K":
            headers["K"] = match.group(2).strip()
            continue
        cleaned = line.replace("!", " ")
        if current_voice is not None:
            current_voice[2].append(cleaned)
        else:
            body_lines.append(cleaned)
    if current_voice:
        voice_chunks.append(current_voice)
    if "K" not in headers:
        raise AbcError("ABC tune is missing K:")
    key_field = headers.get("K", "C")
    percussion = "clef=perc" in key_field.lower() or bool(voice_chunks)
    tune = AbcTune(
        title=headers.get("T", ""),
        meter=headers.get("M", "4/4"),
        unit=_parse_unit(headers.get("L", "1/8")),
        key=key_field.split()[0],
        tempo=headers.get("Q", ""),
        source=source,
        percussion=percussion,
        clef="percussion" if percussion else "treble",
    )
    if voice_chunks:
        voices: list[AbcVoice] = []
        for ident, name, lines in voice_chunks:
            body = " ".join(lines)
            notes = _tokenize_body(body, tune)
            voices.append(AbcVoice(ident=ident, name=name, bars=_split_bars(notes)))
        tune.voices = voices
        tune.bars = voices[0].bars if voices else []
        return tune
    body = " ".join(body_lines)
    notes = _tokenize_body(body, tune)
    tune.bars = _split_bars(notes)
    return tune


def _parse_voice_header(raw: str) -> tuple[str, str]:
    ident = raw.split()[0] if raw else "1"
    name_match = re.search(r'name="([^"]*)"', raw)
    name = name_match.group(1) if name_match else f"Voice {ident}"
    return ident, name


def validate_tune(
    tune: AbcTune,
    *,
    low: str,
    high: str,
    label: str,
) -> list[str]:
    errors: list[str] = []
    low_m = note_to_midi(low)
    high_m = note_to_midi(high)
    beats = _meter_beats(tune.meter)
    for chord in tune.chords:
        if not CHORD_RE.match(chord):
            errors.append(f"{label}: bad chord syntax {chord!r}")
    for index, bar in enumerate(tune.bars, start=1):
        sounding = [n for n in bar if n.midi is not None]
        for note in sounding:
            if note.midi < low_m or note.midi > high_m:
                errors.append(
                    f"{label}: {note.name} is outside {low}–{high} in bar {index}"
                )
        total = sum((n.duration for n in bar), Fraction(0))
        pickup = index == 1 and total < beats
        last = index == len(tune.bars)
        if not pickup and total != beats:
            # A short final bar is allowed only when the tune ends early on purpose.
            if not (last and total <= beats):
                errors.append(
                    f"{label}: bar {index} has {total} beats, expected {beats}"
                )
            elif total != beats:
                errors.append(
                    f"{label}: bar {index} has {total} beats, expected {beats}"
                )
    return errors


def abc_to_lilypond(tune: AbcTune, *, swing: bool = False, rehearsal: list[tuple[int, str]] | None = None) -> str:
    if tune.voices or tune.percussion:
        return _voices_to_lilypond(tune)
    key_ly = _lily_key(tune.key)
    meter = tune.meter
    chord_bits: list[str] = []
    staff_bits: list[str] = [r"\clef treble", key_ly, rf"\time {meter}"]
    if tune.tempo:
        staff_bits.append(_lily_tempo(tune.tempo, swing=swing))
    elif swing:
        staff_bits.append(r'\tempo "Swing" 4 = 108')
    marks = {bar: text for bar, text in (rehearsal or [])}
    current_chord = None
    pending_skip = Fraction(0)

    def flush_skip() -> None:
        nonlocal pending_skip
        if pending_skip:
            chord_bits.append(_lily_skip(pending_skip))
            pending_skip = Fraction(0)

    for bar_index, bar in enumerate(tune.bars, start=1):
        if bar_index in marks:
            staff_bits.append(rf'\mark \markup {{ \box "{marks[bar_index]}" }}')
        for note in bar:
            if note.chord:
                flush_skip()
                current_chord = note.chord
                chord_bits.append(_lily_chord(current_chord, note.duration))
            elif current_chord:
                flush_skip()
                chord_bits.append(_lily_chord(current_chord, note.duration))
            else:
                pending_skip += note.duration
            staff_bits.append(note.lily)
        staff_bits.append("|")
        if current_chord:
            chord_bits.append("|")
    flush_skip()
    staff = " ".join(staff_bits)
    if tune.chords:
        chords = " ".join(chord_bits) if chord_bits else "s1"
        music = (
            "\\score {\n  <<\n"
            f"    \\new ChordNames \\chordmode {{ {chords} }}\n"
            f"    \\new Staff {{ {staff} }}\n"
            "  >>\n  \\layout { }\n}\n"
        )
    else:
        music = f"\\score {{\n  \\new Staff {{ {staff} }}\n  \\layout {{ }}\n}}\n"
    return music


def note_to_midi(name: str) -> int:
    match = re.fullmatch(r"([A-G])([#b]?)(-?\d+)", name)
    if not match:
        raise AbcError(f"Bad note name {name!r}")
    letter, accidental, octave = match.group(1), match.group(2), int(match.group(3))
    midi = (octave + 1) * 12 + [0, 2, 4, 5, 7, 9, 11][NOTE_INDEX[letter]]
    if accidental == "#":
        midi += 1
    elif accidental == "b":
        midi -= 1
    return midi


def midi_to_name(midi: int) -> str:
    names = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
    octave = midi // 12 - 1
    return f"{names[midi % 12]}{octave}"


def _parse_unit(text: str) -> Fraction:
    num, den = text.split("/")
    return Fraction(int(num), int(den))


def _meter_beats(meter: str) -> Fraction:
    num, den = meter.split("/")
    return Fraction(int(num), int(den)) * 4  # duration in quarter-note beats? wait
    # We'll store duration in quarter notes, so 4/4 = 4, 3/4 = 3, 6/8 = 3.


def _tokenize_body(body: str, tune: AbcTune) -> list[AbcNote]:
    key_acc = dict(KEY_SIGS.get(tune.key, {}))
    notes: list[AbcNote] = []
    pending_chord: str | None = None
    slur_depth = 0
    bar_accidentals: dict[tuple[str, int], int] = {}
    pos = 0
    broken_next = 0
    while pos < len(body):
        match = TOKEN_RE.match(body, pos)
        if not match:
            raise AbcError(f"Cannot parse ABC near: {body[pos:pos + 24]!r}")
        pos = match.end()
        if match.group("space") or match.group("grace") or match.group("deco"):
            continue
        if match.group("chord"):
            pending_chord = match.group("chord")[1:-1]
            if pending_chord not in tune.chords:
                tune.chords.append(pending_chord)
            continue
        if match.group("bar"):
            notes.append(AbcNote(midi=None, name="|", duration=Fraction(0), lily="|BAR|"))
            bar_accidentals = {}
            continue
        if match.group("tuplet") or match.group("tie") or match.group("broken"):
            if match.group("broken") == ">":
                broken_next = 1
            elif match.group("broken") == "<":
                broken_next = -1
            continue
        if match.group("sluropen"):
            slur_depth += 1
            if notes and notes[-1].name != "|":
                notes[-1].slur_start = True
            continue
        if match.group("slurclose"):
            slur_depth = max(0, slur_depth - 1)
            if notes and notes[-1].name != "|":
                notes[-1].slur_end = True
            continue
        raw = match.group("rest") or match.group("note")
        duration, consumed = _duration_of(raw, tune.unit)
        if broken_next and notes and notes[-1].name != "|":
            # Apply dotted/halved pair after both notes exist; handle below.
            pass
        if match.group("rest"):
            lily = "r" + _lily_dur(duration)
            note = AbcNote(midi=None, name="rest", duration=duration, chord=pending_chord, lily=lily)
        else:
            midi, name, lily_pitch, acc = _parse_pitch(raw, key_acc, bar_accidentals)
            lily = lily_pitch + _lily_dur(duration)
            note = AbcNote(
                midi=midi,
                name=name,
                duration=duration,
                chord=pending_chord,
                accidental=acc,
                lily=lily,
            )
        pending_chord = None
        if slur_depth and not note.slur_start:
            pass
        notes.append(note)
        if broken_next and len([n for n in notes if n.name != "|"]) >= 2:
            _apply_broken(notes, broken_next)
            broken_next = 0
    # Attach ties: a trailing '-' was skipped; re-scan source simply by looking at original body.
    _apply_ties(body, notes)
    return notes


def _apply_ties(body: str, notes: list[AbcNote]) -> None:
    sounding = [n for n in notes if n.name not in {"|"}]
    # Count ties in source and mark successive equal pitches when '-' appears between them.
    compact = re.sub(r'"[^"]+"', "", body)
    pieces = re.split(r"(\|)", compact)
    note_i = 0
    for piece in pieces:
        if piece == "|":
            continue
        tokens = re.findall(r"[\^=_]*[A-Ga-gzx][,']*[\d/]*-?", piece)
        for token in tokens:
            if note_i >= len(sounding):
                return
            if token.endswith("-"):
                sounding[note_i].tie_out = True
                sounding[note_i].lily += "~"
            note_i += 1


def _apply_broken(notes: list[AbcNote], direction: int) -> None:
    sounding_idx = [i for i, n in enumerate(notes) if n.name != "|"]
    if len(sounding_idx) < 2:
        return
    i1, i2 = sounding_idx[-2], sounding_idx[-1]
    a, b = notes[i1], notes[i2]
    if direction > 0:
        a.duration *= Fraction(3, 2)
        b.duration *= Fraction(1, 2)
    else:
        a.duration *= Fraction(1, 2)
        b.duration *= Fraction(3, 2)
    a.lily = _replace_dur(a.lily, a.duration)
    b.lily = _replace_dur(b.lily, b.duration)


def _replace_dur(lily: str, duration: Fraction) -> str:
    return re.sub(r"[\d.]+$", "", lily.rstrip("~")) + _lily_dur(duration) + ("~" if lily.endswith("~") else "")


def _duration_of(raw: str, unit: Fraction) -> tuple[Fraction, str]:
    match = re.search(r"([\d/]*)$", raw)
    suffix = match.group(1) if match else ""
    if not suffix:
        mult = Fraction(1)
    elif suffix == "/":
        mult = Fraction(1, 2)
    elif suffix.startswith("/"):
        mult = Fraction(1, int(suffix[1:] or 2))
    elif "/" in suffix:
        num, den = suffix.split("/")
        mult = Fraction(int(num or 1), int(den or 2))
    else:
        mult = Fraction(int(suffix))
    quarters = unit * mult * 4  # store as quarter-note lengths
    return quarters, suffix


def _parse_pitch(
    raw: str,
    key_acc: dict[str, int],
    bar_accidentals: dict[tuple[str, int], int],
) -> tuple[int, str, str, str | None]:
    match = re.match(r"([\^=_]*)([A-Ga-g])([,']*)", raw)
    if not match:
        raise AbcError(f"Bad pitch {raw!r}")
    acc_text, letter, marks = match.group(1), match.group(2), match.group(3)
    octave = 5 if letter.islower() else 4
    octave += marks.count("'")
    octave -= marks.count(",")
    letter_u = letter.upper()
    if acc_text:
        if acc_text[0] == "^":
            alter = acc_text.count("^")
            shown = "#" * alter
        elif acc_text[0] == "_":
            alter = -acc_text.count("_")
            shown = "b" * (-alter)
        else:
            alter = 0
            shown = ""
        bar_accidentals[(letter_u, octave)] = alter
    elif (letter_u, octave) in bar_accidentals:
        alter = bar_accidentals[(letter_u, octave)]
        shown = "#" if alter > 0 else "b" if alter < 0 else ""
    else:
        alter = key_acc.get(letter_u, 0)
        shown = "#" if alter > 0 else "b" if alter < 0 else ""
    midi = (octave + 1) * 12 + [0, 2, 4, 5, 7, 9, 11][NOTE_INDEX[letter_u]] + alter
    name = f"{letter_u}{shown}{octave}"
    lily = _lily_pitch(letter_u, alter, octave)
    return midi, name, lily, shown or None


def _lily_pitch(letter: str, alter: int, octave: int) -> str:
    name = letter.lower()
    if alter == 1:
        name += "is"
    elif alter == 2:
        name += "isis"
    elif alter == -1:
        name = {"a": "aes", "e": "ees", "b": "bes"}.get(name, name + "es")
    elif alter == -2:
        name = {"a": "aeses", "e": "eeses", "b": "beses"}.get(name, name + "eses")
    # LilyPond: c' = C4
    if octave >= 4:
        name += "'" * (octave - 3)
    elif octave == 3:
        pass
    else:
        name += "," * (3 - octave)
    return name


def _lily_dur(duration: Fraction) -> str:
    mapping = {
        Fraction(4): "1",
        Fraction(3): "2.",
        Fraction(2): "2",
        Fraction(3, 2): "4.",
        Fraction(1): "4",
        Fraction(3, 4): "8.",
        Fraction(1, 2): "8",
        Fraction(3, 8): "16.",
        Fraction(1, 4): "16",
        Fraction(1, 8): "32",
    }
    if duration in mapping:
        return mapping[duration]
    # Fallback: nearest LilyPond duration from quarter-note length.
    whole = duration / 4
    if whole.denominator & (whole.denominator - 1) == 0:
        return str(whole.denominator // whole.numerator) if whole.numerator == 1 else f"{whole.denominator}*{whole.numerator}"
    return "8"


def _split_bars(notes: list[AbcNote]) -> list[list[AbcNote]]:
    bars: list[list[AbcNote]] = [[]]
    for note in notes:
        if note.name == "|":
            if bars[-1]:
                bars.append([])
            continue
        bars[-1].append(note)
    return [bar for bar in bars if bar]


def _lily_key(key: str) -> str:
    mapping = {
        "C": r"\key c \major",
        "G": r"\key g \major",
        "D": r"\key d \major",
        "A": r"\key a \major",
        "F": r"\key f \major",
        "Bb": r"\key bes \major",
        "Eb": r"\key ees \major",
        "Am": r"\key a \minor",
        "Em": r"\key e \minor",
        "Dm": r"\key d \minor",
        "Gm": r"\key g \minor",
        "Gmin": r"\key g \minor",
        "Gdor": r"\key g \minor",
        "Ddor": r"\key d \minor",
        "Cmin": r"\key c \minor",
        "Cdor": r"\key c \minor",
    }
    return mapping.get(key, r"\key c \major")


def _lily_tempo(tempo: str, *, swing: bool) -> str:
    match = re.search(r"(\d+)\s*/\s*(\d+)\s*=\s*(\d+)", tempo)
    label = "Swing " if swing else ""
    if match:
        return rf'\tempo "{label.strip()}" {match.group(2)} = {match.group(3)}' if label else rf"\tempo {match.group(2)} = {match.group(3)}"
    match = re.search(r"=\s*(\d+)", tempo)
    if match:
        return rf"\tempo 4 = {match.group(1)}"
    return ""


def _lily_chord(chord: str, duration: Fraction) -> str:
    if chord == "s":
        return "s" + _lily_dur(duration)
    match = re.fullmatch(r"([A-G])(#|b)?(m|maj7|m7|7|sus4|dim|aug)?", chord)
    if not match:
        raise AbcError(f"Bad chord {chord!r}")
    root, acc, quality = match.group(1), match.group(2), match.group(3) or ""
    lily_root = root.lower()
    if acc == "#":
        lily_root += "is"
    elif acc == "b":
        lily_root = {"a": "aes", "e": "ees", "b": "bes"}.get(lily_root, lily_root + "es")
    qual = {"": "", "m": ":m", "7": ":7", "m7": ":m7", "maj7": ":maj7", "sus4": ":sus4", "dim": ":dim", "aug": ":aug"}[quality]
    # LilyPond chordmode wants the duration before the quality: c2.:7
    return f"{lily_root}{_lily_dur(duration)}{qual}"


def _lily_skip(duration: Fraction) -> str:
    return "s" + _lily_dur(duration)


def _voices_to_lilypond(tune: AbcTune) -> str:
    voices = tune.voices or [AbcVoice(ident="1", name=tune.title or "Rhythm", bars=tune.bars)]
    staves = []
    for index, voice in enumerate(voices):
        bits = [r"\clef percussion", rf"\time {tune.meter}"]
        if tune.tempo and index == 0:
            bits.append(_lily_percussion_tempo(tune.tempo))
        for bar in voice.bars:
            for note in bar:
                bits.append(note.lily)
            bits.append("|")
        staff = " ".join(bits)
        label = _lily_escape(voice.name)
        staves.append(rf'\new Staff \with {{ instrumentName = "{label}" }} {{ {staff} }}')
    joined = "\n    ".join(staves)
    return f"\\score {{\n  <<\n    {joined}\n  >>\n  \\layout {{ }}\n}}\n"


def _lily_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _lily_percussion_tempo(tempo: str) -> str:
    match = re.search(r"(\d+)\s*/\s*(\d+)\s*=\s*(\d+)", tempo)
    if match:
        count, unit, bpm = match.group(1), match.group(2), match.group(3)
        if count == "1":
            return rf"\tempo {unit} = {bpm}"
        if count == "3" and unit == "8":
            return rf"\tempo 4. = {bpm}"
        return rf"\tempo {unit} = {bpm}"
    return _lily_tempo(tempo, swing=False)

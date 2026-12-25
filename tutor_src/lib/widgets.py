"""HTML renderers for Tutor interactive widgets and print fallbacks."""

from __future__ import annotations

import json
import math
from html import escape

from tutor_src.lib.components import tubs_block
from tutor_src.lib.flow import render_flow
from tutor_src.lib.markup import render_inline

# Equal-tempered concert pitch, A4 = 440 Hz. Print tables only.
_SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def concert_pitch_hz(note: str) -> float:
    """Return concert-pitch frequency in Hz for a scientific pitch name."""
    raw = (note or "").strip()
    if len(raw) < 2:
        raise ValueError(f"bad note {note!r}")
    letter = raw[0].upper()
    rest = raw[1:]
    accidental = 0
    if rest.startswith("#"):
        accidental = 1
        rest = rest[1:]
    elif rest.startswith("b"):
        accidental = -1
        rest = rest[1:]
    octave = int(rest)
    midi = 12 * (octave + 1) + _SEMITONES[letter] + accidental
    return 440.0 * (2 ** ((midi - 69) / 12.0))


def concert_pitch_label(note: str) -> str:
    hz = concert_pitch_hz(note)
    return f"{note} · {hz:.1f} Hz concert"


def render_takeaway(block: dict) -> str:
    title = escape(block.get("title") or "Takeaway")
    body = render_flow(block.get("text") or "")
    return f"""
    <aside class="callout takeaway">
      <div class="callout-label"><span>{title}</span></div>
      {body}
    </aside>
    """


def render_compare(block: dict) -> str:
    title = block.get("title") or ""
    heading = f"<h2>{escape(title)}</h2>" if title else ""
    left = escape(block.get("left") or "A")
    right = escape(block.get("right") or "B")
    rows = []
    for row in block.get("rows") or []:
        rows.append(
            "<tr>"
            f"<td>{render_inline(row.get('left') or '')}</td>"
            f"<td>{render_inline(row.get('right') or '')}</td>"
            "</tr>"
        )
    return f"""
    <section class="compare-block compare">
      {heading}
      <div class="table-wrap">
        <table class="course-table compare-table">
          <thead><tr><th>{left}</th><th>{right}</th></tr></thead>
          <tbody>{''.join(rows)}</tbody>
        </table>
      </div>
    </section>
    """


def render_widget(block: dict, *, for_pdf: bool = False) -> str:
    kind = block.get("type")
    renderer = {
        "finger_explorer": render_finger_explorer,
        "register_visual": render_register_visual,
        "drone": render_drone,
        "tubs_player": render_tubs_player,
        "pulse_clock": render_pulse_clock,
        "cross_rhythm": render_cross_rhythm,
        "breath_compare": render_breath_compare,
        "posture": render_posture,
        "session_builder": render_session_builder,
        "safety_guide": render_safety_guide,
    }.get(kind)
    if renderer is None:
        raise ValueError(f"Unknown widget type: {kind}")
    return renderer(block, for_pdf=for_pdf)


def render_finger_explorer(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Fingering explorer"
    note = block.get("note") or "G4"
    register = block.get("register") or "all"
    audio = "true" if block.get("audio", True) else "false"
    notes = list(block.get("notes") or [])
    upper = list(block.get("upper") or [])
    fingerings = dict(block.get("fingerings") or {})
    labels = dict(block.get("labels") or {})
    caption = block.get("caption") or ""
    print_html = _finger_print(title, notes, fingerings, labels, caption)
    if for_pdf:
        return _print_only("finger-explorer", print_html)
    note_buttons = "".join(
        f'<button type="button" class="widget-choice" data-note="{escape(item, quote=True)}">{escape(labels.get(item, item))}</button>'
        for item in notes
    )
    filters = "".join(
        f'<button type="button" class="widget-choice" data-register-filter="{escape(value, quote=True)}">{escape(label)}</button>'
        for value, label in (("all", "All"), ("low", "Low"), ("upper", "Upper"))
    )
    holes = "".join(
        f'<button type="button" class="widget-toggle" data-hole="{i}" aria-label="Hole {i}">{i}</button>'
        for i in range(1, 10)
    )
    live = f"""
      <div class="widget-controls widget-filters">{filters}</div>
      <div class="widget-controls widget-notes">{note_buttons}</div>
      {_mini_fingering_svg(note, fingerings.get(note, "---------"))}
      <div class="widget-controls widget-holes">{holes}</div>
      <p class="widget-readout"><strong data-finger-note data-note-label>{escape(note)}</strong>
        <span class="fingering" data-finger-code>{escape(fingerings.get(note, ""))}</span></p>
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-reset-chart>Reset to chart</button>
        <button type="button" class="widget-choice" data-pitch-preview>Preview pitch</button>
      </div>
      {f'<p class="note">{render_inline(caption)}</p>' if caption else ""}
    """
    attrs = {
        "data-fingerings": json.dumps(fingerings, separators=(",", ":"), sort_keys=True),
        "data-notes": json.dumps(notes, separators=(",", ":")),
        "data-upper": json.dumps(upper, separators=(",", ":")),
        "data-start": note,
        "data-register": register,
        "data-audio": audio,
    }
    return _widget_shell("finger-explorer", title, live, print_html, attrs)


def render_register_visual(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Register and airflow"
    intro = render_flow(block.get("text") or "")
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      {intro}
      <p>Low register: hole 1 closed, quieter air, first-register fingerings C4–F5.</p>
      <p>Upper register: hole 1 open as the register vent, a little more mouthpiece, slightly firmer lip. F♯5 uses less lip pressure.</p>
    """
    if for_pdf:
        return _print_only("register-visual", print_html)
    live = f"""
      {intro}
      <div class="widget-controls widget-modes">
        <button type="button" class="widget-choice" data-register-mode="low">Low register</button>
        <button type="button" class="widget-choice" data-register-mode="upper">Upper register</button>
        <button type="button" class="widget-choice" data-register-preview>Preview air</button>
      </div>
      <div data-register-panel="low">
        {_register_svg("low")}
        <p>Hole 1 stays closed. Air is quieter. First-register fingerings run from C4 to F5.</p>
      </div>
      <div data-register-panel="upper" hidden>
        {_register_svg("upper")}
        <p>Open hole 1 as the register vent. Take a little more mouthpiece and slightly firmer lip.</p>
      </div>
    """
    return _widget_shell("register-visual", title, live, print_html, {})


def render_drone(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Drone trainer"
    root = block.get("root") or "G4"
    bpm = block.get("bpm")
    intro = render_flow(block.get("text") or "")
    bpm_bit = f" · {int(bpm)} BPM" if bpm else ""
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      {intro}
      <p>Root {escape(concert_pitch_label(root))}{escape(bpm_bit)}. Hold the written note against the drone and listen for beats.</p>
    """
    if for_pdf:
        return _print_only("drone", print_html)
    roots = ["C4", "F4", "G4", "A4", "Bb4", "C5"]
    root_buttons = "".join(
        f'<button type="button" class="widget-choice" data-drone-root="{escape(item, quote=True)}">{escape(item)}</button>'
        for item in roots
    )
    intervals = (("unison", "Unison"), ("P5", "Fifth"), ("P8", "Octave"))
    interval_buttons = "".join(
        f'<button type="button" class="widget-choice" data-interval="{escape(key, quote=True)}">{escape(label)}</button>'
        for key, label in intervals
    )
    live = f"""
      {intro}
      <p>Root <strong>{escape(root)}</strong>{escape(bpm_bit)}</p>
      <div class="widget-controls widget-roots">{root_buttons}</div>
      <div class="widget-controls widget-intervals">{interval_buttons}</div>
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-play data-drone-play>Play drone</button>
      </div>
    """
    attrs = {"data-root": root}
    if bpm:
        attrs["data-bpm"] = str(int(bpm))
    return _widget_shell("drone", title, live, print_html, attrs)


def render_tubs_player(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "TUBS player"
    pulses = int(block.get("pulses") or 0)
    bpm = int(block.get("bpm") or 80)
    static = tubs_block(block)
    print_html = static
    if for_pdf:
        return _print_only("tubs-player", print_html)
    rows_html = []
    voices = []
    for row in block.get("rows") or []:
        if row.get("header"):
            continue
        voice = row.get("label") or "voice"
        voices.append(voice)
        cells = []
        for index, cell in enumerate(row.get("cells") or []):
            hit = "1" if cell not in {".", ""} else "0"
            cells.append(
                f'<button type="button" class="tubs-cell{" is-hit" if hit == "1" else ""}" '
                f'data-voice="{escape(voice, quote=True)}" data-step="{index}" data-hit="{hit}">'
                f"{escape(cell)}</button>"
            )
        rows_html.append(
            f'<div class="tubs-player-row"><span class="tubs-label">{escape(voice)}</span>{"".join(cells)}'
            f'<button type="button" class="widget-choice" data-mute data-voice="{escape(voice, quote=True)}">Mute</button>'
            f'<button type="button" class="widget-choice" data-solo data-voice="{escape(voice, quote=True)}">Solo</button></div>'
        )
    live = f"""
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-play>Play</button>
      </div>
      <p class="widget-tempo">BPM <input type="range" min="30" max="240" value="{bpm}" data-bpm-slider>
        <span data-bpm-readout>{bpm}</span></p>
      <div class="tubs-player-grid widget-grid-scroll">{''.join(rows_html)}</div>
      {f'<p class="note">{render_inline(block["caption"])}</p>' if block.get("caption") else ""}
    """
    attrs = {"data-bpm": str(bpm), "data-pulses": str(pulses)}
    return _widget_shell("tubs-player", title, live, print_html, attrs)


def render_pulse_clock(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Pulse clock"
    pulses = int(block.get("pulses") or 12)
    bpm = int(block.get("bpm") or 80)
    pattern = block.get("pattern") or ""
    hits = list(block.get("hits") or [])
    marks = " ".join("X" if hit else "." for hit in hits) or pattern
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      <p>{pulses} pulses · {bpm} BPM</p>
      <p class="fingering">{escape(marks)}</p>
    """
    if for_pdf:
        return _print_only("pulse-clock", print_html)
    live = f"""
      {_pulse_clock_svg(pulses, hits)}
      <p>{pulses} pulses · {bpm} BPM</p>
      <p class="fingering">{escape(marks)}</p>
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-play data-clock-play>Play</button>
      </div>
      <p class="widget-tempo">BPM <input type="range" min="30" max="240" value="{bpm}" data-bpm-slider>
        <span data-bpm-readout>{bpm}</span></p>
    """
    attrs = {
        "data-pulses": str(pulses),
        "data-bpm": str(bpm),
        "data-pattern": pattern,
    }
    return _widget_shell("pulse-clock", title, live, print_html, attrs)


def render_cross_rhythm(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Cross rhythm"
    ratio = block.get("ratio") or "3:2"
    bpm = int(block.get("bpm") or 72)
    intro = render_flow(block.get("text") or "")
    left, right = ratio.split(":")
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      {intro}
      <p>{escape(ratio)} · {bpm} BPM. The left voice plays {escape(left)} against {escape(right)} on the right.</p>
    """
    if for_pdf:
        return _print_only("cross-rhythm", print_html)
    live = f"""
      {intro}
      {_cross_rhythm_svg(int(left), int(right))}
      <p>{escape(ratio)} · {bpm} BPM</p>
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-play data-cross-play>Play</button>
      </div>
      <p class="widget-tempo">BPM <input type="range" min="30" max="240" value="{bpm}" data-bpm-slider>
        <span data-bpm-readout>{bpm}</span></p>
    """
    attrs = {"data-ratio": ratio, "data-bpm": str(bpm)}
    return _widget_shell("cross-rhythm", title, live, print_html, attrs)


def render_breath_compare(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Breathing-rate explorer"
    practice = block.get("practice") or "box"
    practices = list(block.get("practices") or [])
    rows = "".join(
        f"<li><strong>{escape(item['label'])}</strong> · {escape(item['pattern'])} · {int(item['seconds'])} s</li>"
        for item in practices
    )
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      <p>Starting practice: {escape(practice)}</p>
      <ul>{rows}</ul>
      <p class="breath-stop">Stop if you feel dizzy, faint, or unwell. This is a practice aid, not medical care.</p>
    """
    if for_pdf:
        return _print_only("breath-compare", print_html)
    buttons = "".join(
        f'<button type="button" class="widget-choice" data-practice="{escape(item["id"], quote=True)}" '
        f'data-pattern="{escape(item["pattern"], quote=True)}" '
        f'data-seconds="{int(item["seconds"])}">{escape(item["label"])}</button>'
        for item in practices
    )
    live = f"""
      <div class="widget-controls widget-practices">{buttons}</div>
      <p data-practice-readout>Selected: {escape(practice)}</p>
      <div class="breath-compare-preview" data-cadence-preview aria-hidden="true"></div>
      <p>Pace <span data-compare-bpm></span> breaths/min
        <span class="compare-bar-track"><span class="compare-bar" data-bpm-bar></span></span></p>
      <p>Exhale ratio <span data-compare-exhale></span>
        <span class="compare-bar-track"><span class="compare-bar" data-exhale-bar></span></span></p>
      <p class="breath-stop">Stop if you feel dizzy, faint, or unwell. Sit or lie down, and return to natural breathing.</p>
    """
    return _widget_shell("breath-compare", title, live, print_html, {"data-practice": practice})


def render_posture(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Posture checkpoints"
    intro = render_flow(block.get("text") or "")
    checkpoints = list(block.get("checkpoints") or [])
    items = "".join(
        f"<li><strong>{escape(item['label'])}.</strong> {escape(item['copy'])}</li>"
        for item in checkpoints
    )
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      {intro}
      <ol>{items}</ol>
    """
    if for_pdf:
        return _print_only("posture", print_html)
    buttons = "".join(
        f'<button type="button" class="widget-choice" data-checkpoint="{escape(item["id"], quote=True)}">{escape(item["label"])}</button>'
        for item in checkpoints
    )
    copies = "".join(
        f'<p data-checkpoint-copy="{escape(item["id"], quote=True)}">{escape(item["copy"])}</p>'
        for item in checkpoints
    )
    live = f"""
      {intro}
      <div class="widget-controls widget-checkpoints">{buttons}</div>
      <div class="widget-checkpoint-copy">{copies}</div>
    """
    return _widget_shell("posture", title, live, print_html, {})


def render_session_builder(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Session builder"
    core = int(block.get("core") or 10)
    deeper = int(block.get("deeper") or 25)
    items = list(block.get("items") or [])
    core_items = [item for item in items if item.get("tier") == "core"]
    deeper_items = [item for item in items if item.get("tier") == "deeper"]
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      <p>Core {core} min · deeper {deeper} min</p>
      <p><strong>Core</strong></p>
      <ul>{''.join(f"<li>{escape(item['label'])} · {int(item['minutes'])} min</li>" for item in core_items)}</ul>
      <p><strong>Deeper</strong></p>
      <ul>{''.join(f"<li>{escape(item['label'])} · {int(item['minutes'])} min</li>" for item in deeper_items)}</ul>
    """
    if for_pdf:
        return _print_only("session-builder", print_html)
    live_items = "".join(
        f'<label class="check-row"><input type="checkbox" data-session-item '
        f'data-minutes="{int(item["minutes"])}" data-tier="{escape(item["tier"], quote=True)}"> '
        f'<span>{escape(item["label"])} · {int(item["minutes"])} min</span></label>'
        for item in items
    )
    live = f"""
      <div class="widget-controls widget-modes">
        <button type="button" class="widget-choice" data-session-mode="core">Core · {core} min</button>
        <button type="button" class="widget-choice" data-session-mode="deeper">Deeper · {deeper} min</button>
      </div>
      {live_items}
      <p>Total <span data-session-total>0</span> min</p>
      <ol data-session-plan></ol>
      <div class="widget-controls">
        <button type="button" class="widget-choice" data-session-start>Start plan</button>
        <span data-session-timer>0:00</span>
      </div>
    """
    attrs = {"data-core": str(core), "data-deeper": str(deeper)}
    return _widget_shell("session-builder", title, live, print_html, attrs)


def render_safety_guide(block: dict, *, for_pdf: bool = False) -> str:
    title = block.get("title") or "Safety check"
    intro = render_flow(block.get("text") or "")
    questions = list(block.get("questions") or [])
    outcomes = dict(block.get("outcomes") or {})
    q_html = "".join(f"<li>{escape(item['prompt'])}</li>" for item in questions)
    safety_copy = """
      <p class="safety-copy">This checklist is educational. It is not a diagnosis and not medical care.
      Stop if you feel dizzy, faint, or unwell. Never practice strong breathing in water.
      If you are in crisis in the US, call or text 988 (Suicide &amp; Crisis Lifeline).</p>
    """
    print_html = f"""
      <p><strong>{escape(title)}</strong></p>
      {intro}
      <ol>{q_html}</ol>
      {safety_copy}
    """
    if for_pdf:
        return _print_only("safety-guide", print_html)
    live_qs = []
    for item in questions:
        qid = escape(item["id"], quote=True)
        live_qs.append(
            f'<fieldset class="safety-q" data-safety-question="{qid}" data-safety-q="{qid}" data-yes="{escape(item["yes"], quote=True)}">'
            f"<legend>{escape(item['prompt'])}</legend>"
            f'<button type="button" class="widget-choice" data-answer="yes" data-safety-answer="yes" data-risk="{escape(item["yes"], quote=True)}">Yes</button>'
            f'<button type="button" class="widget-choice" data-answer="no" data-safety-answer="no">No</button>'
            f"</fieldset>"
        )
    outcome_bits = "".join(
        f'<p data-outcome-copy="{escape(key, quote=True)}" data-safety-outcome="{escape(key, quote=True)}" hidden>{escape(text)}</p>'
        for key, text in outcomes.items()
    )
    live = f"""
      {intro}
      {''.join(live_qs)}
      <div data-safety-result>
        <p>Answer the questions to see a practice suggestion.</p>
        {outcome_bits}
      </div>
      {safety_copy}
    """
    return _widget_shell("safety-guide", title, live, print_html, {})


def _widget_shell(kind: str, title: str, live: str, print_html: str, attrs: dict[str, str]) -> str:
    extra = "".join(
        f' {escape(key)}="{escape(str(value), quote=True)}"' for key, value in attrs.items()
    )
    return f"""
    <section class="tutor-widget tutor-widget-{escape(kind)}" data-widget="{escape(kind, quote=True)}"{extra}>
      <h2>{escape(title)}</h2>
      <div class="widget-live">{live}</div>
      <div class="widget-print">{print_html}</div>
    </section>
    """


def _print_only(kind: str, print_html: str) -> str:
    return (
        f'<section class="tutor-widget tutor-widget-{escape(kind)} is-print" '
        f'data-widget="{escape(kind, quote=True)}">'
        f'<div class="widget-print">{print_html}</div>'
        f"</section>"
    )


def _finger_print(title: str, notes: list[str], fingerings: dict[str, str], labels: dict[str, str], caption: str) -> str:
    rows = []
    for note in notes:
        pattern = fingerings.get(note, "")
        label = labels.get(note, note)
        pitch = ""
        try:
            pitch = f"{concert_pitch_hz(note):.1f} Hz"
        except Exception:
            pitch = ""
        rows.append(
            "<tr>"
            f"<td>{escape(note)}</td>"
            f"<td>{escape(label)}</td>"
            f"<td class=\"fingering\">{escape(pattern)}</td>"
            f"<td>{escape(pitch)}</td>"
            "</tr>"
        )
    cap = f'<p class="note">{render_inline(caption)}</p>' if caption else ""
    return f"""
      <p><strong>{escape(title)}</strong></p>
      {cap}
      <p>Verified concert-pitch fingerings. Hole 2 is the left thumb. A4 is 1234-----, never A234-----.</p>
      <table class="course-table finger-print-chart">
        <thead><tr><th>Note</th><th>Concert</th><th>Code</th><th>Pitch</th></tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
    """


def _mini_fingering_svg(note: str, pattern: str) -> str:
    holes = []
    for i, mark in enumerate(pattern.ljust(9, "-")[:9], start=1):
        filled = mark not in {"-", ""}
        cy = 18 + (i - 1) * 16
        fill = "#222" if filled else "#fff"
        holes.append(
            f'<circle cx="36" cy="{cy}" r="6" fill="{fill}" stroke="#222" data-hole-mark="{i}"/>'
        )
    return (
        f'<svg class="finger-svg" viewBox="0 0 72 168" width="72" height="168" role="img" '
        f'aria-label="Fingering for {escape(note)}">'
        f'<rect x="24" y="8" width="24" height="152" rx="12" fill="#e7c992" stroke="#222"/>'
        f"{''.join(holes)}</svg>"
    )


def _register_svg(mode: str) -> str:
    vent = "#fff" if mode == "upper" else "#222"
    return (
        f'<svg class="register-svg" viewBox="0 0 160 80" width="160" height="80" role="img" '
        f'aria-label="{escape(mode)} register airflow">'
        f'<rect x="20" y="28" width="120" height="24" rx="12" fill="#e7c992" stroke="#222"/>'
        f'<circle cx="40" cy="40" r="7" fill="{vent}" stroke="#222"/>'
        f'<path d="M8 40 H20" stroke="#b80000" stroke-width="2"/>'
        f"</svg>"
    )


def _pulse_clock_svg(pulses: int, hits: list[bool]) -> str:
    dots = []
    for i in range(pulses):
        angle = (2 * math.pi * i / pulses) - math.pi / 2
        x = 60 + 42 * math.cos(angle)
        y = 60 + 42 * math.sin(angle)
        hit = hits[i] if i < len(hits) else False
        fill = "#b80000" if hit else "#fff"
        dots.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{fill}" stroke="#222" data-pulse="{i}" data-step="{i}"/>'
        )
    return (
        f'<svg class="pulse-clock-svg" viewBox="0 0 120 120" width="120" height="120" role="img" '
        f'aria-label="{pulses}-pulse clock">{"".join(dots)}</svg>'
    )


def _cross_rhythm_svg(left: int, right: int) -> str:
    def row(count: int, y: int, label: str, lane: str) -> str:
        bits = [f'<g data-lane="{lane}"><text x="8" y="{y + 4}" font-size="10">{escape(label)}</text>']
        for i in range(count):
            x = 36 + i * 22
            bits.append(
                f'<circle cx="{x}" cy="{y}" r="6" fill="#fff" stroke="#222" data-pulse="{i}" data-step="{i}"/>'
            )
        bits.append("</g>")
        return "".join(bits)

    return (
        '<svg class="cross-rhythm-svg" viewBox="0 0 180 70" width="180" height="70" role="img" '
        f'aria-label="{left} against {right}">'
        f"{row(left, 22, str(left), 'a')}{row(right, 50, str(right), 'b')}</svg>"
    )

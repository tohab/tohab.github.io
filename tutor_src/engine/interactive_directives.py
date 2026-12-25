"""Interactive ::: directives for Tutor widgets, plus general takeaway/compare."""

from __future__ import annotations

import re
from typing import Any

from tutor_src.engine.directives import DirectiveContext, DirectiveRegistry
from tutor_src.engine.errors import ContentError
from tutor_src.engine.rhythm import _parse_tubs_grid, _split_fenced_body
from tutor_src.engine.score_meta import BPM_MAX, BPM_MIN

NOTE_RE = re.compile(r"^[A-G](?:#|b)?[0-9]$")
TRUE_VALUES = {"true", "yes", "1"}
FALSE_VALUES = {"false", "no", "0"}
CROSS_RATIOS = ("3:2", "4:3", "2:3", "3:4")
PULSE_CLOCK_PULSES = {12, 16}
FINGER_REGISTERS = {"all", "low", "upper"}

BREATH_COMPARE_DEFAULTS = (
    {
        "id": "cyclic-sighing",
        "label": "Cyclic sighing",
        "pattern": "inhale-top-up-inhale-long-exhale",
        "seconds": 300,
    },
    {"id": "box", "label": "Box breathing", "pattern": "4-4-4-4", "seconds": 240},
    {"id": "coherence", "label": "Coherence", "pattern": "5-5", "seconds": 300},
    {"id": "resonance", "label": "Resonance", "pattern": "5.5-5.5", "seconds": 300},
    {"id": "ujjayi", "label": "Ujjayi", "pattern": "4-6", "seconds": 240},
)

POSTURE_CHECKPOINTS = (
    {
        "id": "seat",
        "label": "Seat",
        "copy": "Sit on a firm chair or cushion so the hips can rest slightly higher than the knees. Both sitting bones meet the seat.",
    },
    {
        "id": "pelvis",
        "label": "Pelvis",
        "copy": "Let the pelvis settle in a neutral tilt. You should feel a small natural curve in the lower back, neither slumped nor braced.",
    },
    {
        "id": "spine",
        "label": "Spine",
        "copy": "Stack the ribs over the pelvis. Lengthen through the crown without stiffening the neck or locking the lumbar curve.",
    },
    {
        "id": "shoulders",
        "label": "Shoulders",
        "copy": "Let the shoulders drop away from the ears. Keep the collarbones wide so the breath can move in the ribs.",
    },
    {
        "id": "chin",
        "label": "Chin",
        "copy": "Tuck the chin a few millimetres so the back of the neck lengthens. The gaze can rest downward or the eyes can close.",
    },
    {
        "id": "jaw",
        "label": "Jaw",
        "copy": "Unclench the jaw. Let the teeth part slightly and the tongue rest on the palate behind the upper teeth.",
    },
    {
        "id": "hands",
        "label": "Hands",
        "copy": "Rest the hands on the thighs or in the lap. Soften the fingers so the arms are not holding the posture up.",
    },
)

SAFETY_QUESTIONS = (
    {
        "id": "dizzy",
        "prompt": "Do you currently feel dizzy, faint, confused, or otherwise unwell?",
        "yes": "stop",
    },
    {
        "id": "crisis",
        "prompt": "Are you in a mental-health crisis, or having thoughts of suicide or self-harm?",
        "yes": "stop",
    },
    {
        "id": "pregnant",
        "prompt": "Are you pregnant, and considering holds, strong activation, or intense breathwork?",
        "yes": "gentle",
    },
    {
        "id": "cardio",
        "prompt": "Do you have cardiovascular disease, uncontrolled high blood pressure, or a history of stroke?",
        "yes": "gentle",
    },
    {
        "id": "water",
        "prompt": "Would this session happen in or near water, or combine water with breath retention?",
        "yes": "stop",
    },
    {
        "id": "hypervent",
        "prompt": "Are you planning unsupervised intense hyperventilation, such as full Wim Hof or holotropic-style breathing?",
        "yes": "gentle",
    },
)

SAFETY_OUTCOMES = {
    "solo-safe": "Solo-safe for a gentle home practice. Stay seated or lying down, and stop if anything feels wrong.",
    "gentle": "Choose a gentle home alternative: natural breathing, a short body scan, or easy in-and-out breaths with no holds.",
    "stop": "Stop. If you are in crisis in the US, call or text 988 (Suicide & Crisis Lifeline). This is education, not a diagnosis.",
}


def register_general_directives(registry: DirectiveRegistry) -> None:
    registry.register("takeaway", _takeaway, block_type="takeaway")
    registry.register("compare", _compare, block_type="compare")


def register_xaphoon_directives(registry: DirectiveRegistry) -> None:
    registry.register("finger_explorer", _finger_explorer, block_type="finger_explorer")
    registry.register("register_visual", _register_visual, block_type="register_visual")
    registry.register("drone", _drone, block_type="drone")


def register_polyrhythm_directives(registry: DirectiveRegistry) -> None:
    """Register playable rhythm widgets. Does not re-register tubs/notation/listen."""
    registry.register("tubs_player", _tubs_player, block_type="tubs_player")
    registry.register("pulse_clock", _pulse_clock, block_type="pulse_clock")
    registry.register("cross_rhythm", _cross_rhythm, block_type="cross_rhythm")


def register_meditation_directives(registry: DirectiveRegistry) -> None:
    registry.register("breath_compare", _breath_compare, block_type="breath_compare")
    registry.register("posture", _posture, block_type="posture")
    registry.register("session_builder", _session_builder, block_type="session_builder")
    registry.register("safety_guide", _safety_guide, block_type="safety_guide")


def _takeaway(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title"})
    body = ctx.body.strip()
    if not body:
        raise ContentError(":::takeaway needs body text", path=ctx.path, line=ctx.line)
    return {
        "type": "takeaway",
        "title": ctx.attrs.get("title") or "Takeaway",
        "text": body,
    }


def _compare(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "left", "right"})
    rows = _parse_compare_rows(ctx)
    return {
        "type": "compare",
        "title": ctx.attrs.get("title") or "",
        "left": ctx.attrs.get("left") or "A",
        "right": ctx.attrs.get("right") or "B",
        "rows": rows,
    }


def _finger_explorer(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "note", "register", "audio"})
    from tutor_src.content.xaphoon.fingerings import (
        CHART_LOW,
        CHART_UPPER,
        FINGERINGS,
        NOTE_LABELS,
        UPPER_REGISTER,
        assert_verified,
        pattern_for,
    )

    assert_verified()
    register = (ctx.attrs.get("register") or "all").strip().lower()
    if register not in FINGER_REGISTERS:
        raise ContentError(
            f":::finger_explorer register= must be all, low, or upper, got {register!r}",
            path=ctx.path,
            line=ctx.line,
        )
    note = (ctx.attrs.get("note") or "G4").strip()
    _require_verified_note(note, ctx, directive="finger_explorer")
    audio = _parse_bool(ctx, "audio", default=True)
    notes = _finger_notes(register, CHART_LOW, CHART_UPPER)
    if note not in notes:
        raise ContentError(
            f":::finger_explorer note {note} is not in register={register}",
            path=ctx.path,
            line=ctx.line,
        )
    fingerings = {item: pattern_for(item) for item in notes}
    # Always keep the verified checks available to the widget payload.
    for required in ("A4", "B4", "Bb4"):
        if required in FINGERINGS:
            fingerings.setdefault(required, FINGERINGS[required])
    return {
        "type": "finger_explorer",
        "title": ctx.attrs.get("title") or "Fingering explorer",
        "note": note,
        "register": register,
        "audio": audio,
        "notes": notes,
        "upper": [item for item in notes if item in UPPER_REGISTER or item in CHART_UPPER],
        "fingerings": fingerings,
        "labels": {item: NOTE_LABELS.get(item, item) for item in fingerings},
        "caption": ctx.body.strip(),
    }


def _register_visual(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title"})
    return {
        "type": "register_visual",
        "title": ctx.attrs.get("title") or "Register and airflow",
        "text": ctx.body.strip(),
    }


def _drone(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "root", "bpm"})
    root = (ctx.attrs.get("root") or "G4").strip()
    _require_verified_note(root, ctx, directive="drone")
    block: dict[str, Any] = {
        "type": "drone",
        "title": ctx.attrs.get("title") or "Drone trainer",
        "root": root,
        "text": ctx.body.strip(),
    }
    if "bpm" in ctx.attrs:
        block["bpm"] = _parse_bpm(ctx, default=None)
    return block


def _tubs_player(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "pulses", "bpm"})
    caption, grid = _split_fenced_body(ctx, expected="text")
    rows = _parse_tubs_grid(grid, ctx)
    grid_pulses = max((len(row["cells"]) for row in rows), default=0)
    pulses = grid_pulses
    if "pulses" in ctx.attrs:
        pulses = _parse_positive_int(ctx, "pulses")
        if pulses != grid_pulses:
            raise ContentError(
                f":::tubs_player pulses={pulses} does not match the grid width {grid_pulses}",
                path=ctx.path,
                line=ctx.line,
            )
    block: dict[str, Any] = {
        "type": "tubs_player",
        "title": ctx.attrs.get("title") or "TUBS player",
        "pulses": pulses,
        "bpm": _parse_bpm(ctx, default=80),
        "rows": rows,
        "grid": grid,
    }
    if caption:
        block["caption"] = caption
    return block


def _pulse_clock(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "pulses", "bpm", "pattern"})
    pulses = 12
    if "pulses" in ctx.attrs:
        pulses = _parse_positive_int(ctx, "pulses")
    if pulses not in PULSE_CLOCK_PULSES:
        raise ContentError(
            f":::pulse_clock pulses= must be 12 or 16, got {pulses}",
            path=ctx.path,
            line=ctx.line,
        )
    raw_pattern = (ctx.attrs.get("pattern") or "").strip() or ctx.body.strip()
    if not raw_pattern:
        raise ContentError(
            ":::pulse_clock needs pattern= or a pattern in the body",
            path=ctx.path,
            line=ctx.line,
        )
    hits = _parse_pulse_pattern(raw_pattern, pulses, ctx)
    return {
        "type": "pulse_clock",
        "title": ctx.attrs.get("title") or "Pulse clock",
        "pulses": pulses,
        "bpm": _parse_bpm(ctx, default=80),
        "pattern": raw_pattern,
        "hits": hits,
    }


def _cross_rhythm(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "ratio", "bpm"})
    ratio = (ctx.attrs.get("ratio") or "3:2").strip()
    if ratio not in CROSS_RATIOS:
        raise ContentError(
            f":::cross_rhythm ratio= must be one of {', '.join(CROSS_RATIOS)}, got {ratio!r}",
            path=ctx.path,
            line=ctx.line,
        )
    return {
        "type": "cross_rhythm",
        "title": ctx.attrs.get("title") or "Cross rhythm",
        "ratio": ratio,
        "bpm": _parse_bpm(ctx, default=72),
        "text": ctx.body.strip(),
    }


def _breath_compare(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "practice"})
    practices = _parse_breath_practices(ctx)
    practice = (ctx.attrs.get("practice") or "box").strip()
    ids = {item["id"] for item in practices}
    if practice not in ids:
        raise ContentError(
            f":::breath_compare practice= {practice!r} is not in the practice list",
            path=ctx.path,
            line=ctx.line,
        )
    return {
        "type": "breath_compare",
        "title": ctx.attrs.get("title") or "Breathing-rate explorer",
        "practice": practice,
        "practices": practices,
        "text": "",
    }


def _posture(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title"})
    return {
        "type": "posture",
        "title": ctx.attrs.get("title") or "Posture checkpoints",
        "text": ctx.body.strip(),
        "checkpoints": [dict(item) for item in POSTURE_CHECKPOINTS],
    }


def _session_builder(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title", "core", "deeper"})
    core = _parse_minutes(ctx, "core", default=10)
    deeper = _parse_minutes(ctx, "deeper", default=25)
    items = _parse_session_items(ctx)
    return {
        "type": "session_builder",
        "title": ctx.attrs.get("title") or "Session builder",
        "core": core,
        "deeper": deeper,
        "items": items,
    }


def _safety_guide(ctx: DirectiveContext) -> dict[str, Any]:
    _reject_unknown(ctx, {"title"})
    return {
        "type": "safety_guide",
        "title": ctx.attrs.get("title") or "Safety check",
        "text": ctx.body.strip(),
        "questions": [dict(item) for item in SAFETY_QUESTIONS],
        "outcomes": dict(SAFETY_OUTCOMES),
    }


def _reject_unknown(ctx: DirectiveContext, allowed: set[str]) -> None:
    unknown = sorted(key for key in ctx.attrs if key not in allowed)
    if unknown:
        raise ContentError(
            f":::{ctx.name} unknown attribute {unknown[0]}=",
            path=ctx.path,
            line=ctx.line,
        )


def _parse_compare_rows(ctx: DirectiveContext) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for raw in ctx.body.splitlines():
        line = raw.strip()
        if not line:
            continue
        if not line.startswith("- "):
            raise ContentError(
                f":::compare rows must look like '- left text | right text', got {line!r}",
                path=ctx.path,
                line=ctx.line,
            )
        payload = line[2:].strip()
        if "|" not in payload:
            raise ContentError(
                ":::compare needs a pipe between left and right text",
                path=ctx.path,
                line=ctx.line,
            )
        left, right = payload.split("|", 1)
        left, right = left.strip(), right.strip()
        if not left or not right:
            raise ContentError(
                ":::compare rows need text on both sides of the pipe",
                path=ctx.path,
                line=ctx.line,
            )
        rows.append({"left": left, "right": right})
    if not rows:
        raise ContentError(":::compare needs at least one row", path=ctx.path, line=ctx.line)
    return rows


def _parse_breath_practices(ctx: DirectiveContext) -> list[dict[str, Any]]:
    lines = [line.strip() for line in ctx.body.splitlines() if line.strip()]
    if not lines:
        return [dict(item) for item in BREATH_COMPARE_DEFAULTS]
    practices: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line in lines:
        if not line.startswith("- "):
            raise ContentError(
                f":::breath_compare rows must look like '- id | Label | pattern | seconds', got {line!r}",
                path=ctx.path,
                line=ctx.line,
            )
        parts = [part.strip() for part in line[2:].split("|")]
        if len(parts) != 4 or not all(parts):
            raise ContentError(
                ":::breath_compare rows need id | Label | pattern | seconds",
                path=ctx.path,
                line=ctx.line,
            )
        ident, label, pattern, seconds_raw = parts
        if ident in seen:
            raise ContentError(
                f":::breath_compare duplicate practice id {ident!r}",
                path=ctx.path,
                line=ctx.line,
            )
        if not seconds_raw.isdigit() or int(seconds_raw) <= 0:
            raise ContentError(
                f":::breath_compare seconds must be a positive integer, got {seconds_raw!r}",
                path=ctx.path,
                line=ctx.line,
            )
        seen.add(ident)
        practices.append(
            {"id": ident, "label": label, "pattern": pattern, "seconds": int(seconds_raw)}
        )
    return practices


def _parse_session_items(ctx: DirectiveContext) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    lines = [line.strip() for line in ctx.body.splitlines() if line.strip()]
    if not lines:
        raise ContentError(
            ":::session_builder needs body lines like '- Label | minutes | core'",
            path=ctx.path,
            line=ctx.line,
        )
    for line in lines:
        if not line.startswith("- "):
            raise ContentError(
                f":::session_builder rows must look like '- Label | minutes | core', got {line!r}",
                path=ctx.path,
                line=ctx.line,
            )
        parts = [part.strip() for part in line[2:].split("|")]
        if len(parts) != 3 or not all(parts):
            raise ContentError(
                ":::session_builder rows need Label | minutes | core-or-deeper",
                path=ctx.path,
                line=ctx.line,
            )
        label, minutes_raw, tier = parts
        tier = tier.lower()
        if tier not in {"core", "deeper"}:
            raise ContentError(
                f":::session_builder tier must be core or deeper, got {tier!r}",
                path=ctx.path,
                line=ctx.line,
            )
        if not minutes_raw.isdigit() or int(minutes_raw) <= 0:
            raise ContentError(
                f":::session_builder minutes must be a positive integer, got {minutes_raw!r}",
                path=ctx.path,
                line=ctx.line,
            )
        items.append({"label": label, "minutes": int(minutes_raw), "tier": tier})
    return items


def _parse_pulse_pattern(raw: str, pulses: int, ctx: DirectiveContext) -> list[bool]:
    text = raw.strip()
    if not text:
        raise ContentError(":::pulse_clock pattern is empty", path=ctx.path, line=ctx.line)
    if " " in text or "\t" in text:
        tokens = text.split()
    else:
        tokens = list(text)
    if len(tokens) != pulses:
        raise ContentError(
            f":::pulse_clock pattern has {len(tokens)} steps, expected {pulses}",
            path=ctx.path,
            line=ctx.line,
        )
    hits: list[bool] = []
    for token in tokens:
        if token == ".":
            hits.append(False)
        elif token:
            hits.append(True)
        else:
            raise ContentError(":::pulse_clock pattern has an empty step", path=ctx.path, line=ctx.line)
    return hits


def _finger_notes(register: str, chart_low: list[str], chart_upper: list[str]) -> list[str]:
    notes: list[str] = []
    if register in {"all", "low"}:
        notes.extend(chart_low)
        if "Bb4" not in notes:
            notes.append("Bb4")
    if register in {"all", "upper"}:
        for note in chart_upper:
            if note not in notes:
                notes.append(note)
        if register == "upper" and "Bb4" not in notes:
            # Upper register work still needs the verified Bb4 reference nearby.
            pass
    if register == "all" and "Bb4" not in notes:
        notes.append("Bb4")
    return notes


def _require_verified_note(note: str, ctx: DirectiveContext, *, directive: str) -> None:
    from tutor_src.content.xaphoon.fingerings import FINGERINGS

    if not NOTE_RE.match(note) or note not in FINGERINGS:
        raise ContentError(
            f":::{directive} unknown note {note!r}",
            path=ctx.path,
            line=ctx.line,
        )


def _parse_bool(ctx: DirectiveContext, key: str, *, default: bool) -> bool:
    if key not in ctx.attrs:
        return default
    value = str(ctx.attrs[key]).strip().lower()
    if value in TRUE_VALUES:
        return True
    if value in FALSE_VALUES:
        return False
    raise ContentError(
        f":::{ctx.name} {key}= must be true or false, got {ctx.attrs[key]!r}",
        path=ctx.path,
        line=ctx.line,
    )


def _parse_bpm(ctx: DirectiveContext, *, default: int | None) -> int:
    if "bpm" not in ctx.attrs:
        if default is None:
            raise ContentError(f":::{ctx.name} needs bpm=", path=ctx.path, line=ctx.line)
        return default
    raw = str(ctx.attrs["bpm"]).strip()
    if not raw.isdigit():
        raise ContentError(
            f":::{ctx.name} bpm= must be an integer, got {raw!r}",
            path=ctx.path,
            line=ctx.line,
        )
    bpm = int(raw)
    if not (BPM_MIN <= bpm <= BPM_MAX):
        raise ContentError(
            f":::{ctx.name} bpm= must be between {BPM_MIN} and {BPM_MAX}, got {bpm}",
            path=ctx.path,
            line=ctx.line,
        )
    return bpm


def _parse_positive_int(ctx: DirectiveContext, key: str) -> int:
    raw = str(ctx.attrs.get(key) or "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        raise ContentError(
            f":::{ctx.name} {key}= must be a positive integer, got {raw!r}",
            path=ctx.path,
            line=ctx.line,
        )
    return int(raw)


def _parse_minutes(ctx: DirectiveContext, key: str, *, default: int) -> int:
    if key not in ctx.attrs:
        return default
    return _parse_positive_int(ctx, key)

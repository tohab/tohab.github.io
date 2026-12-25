"""Extract tempo, meter, and metronome settings from ABC and directive flags."""

from __future__ import annotations

import re
from typing import Any

from tutor_src.engine.errors import ContentError

Q_RE = re.compile(
    r"^Q:\s*(?:(?P<unit>\d+\s*/\s*\d+)\s*=\s*)?(?P<bpm>\d+)\s*$",
    re.IGNORECASE,
)
M_RE = re.compile(r"^M:\s*(?P<meter>\d+\s*/\s*\d+|C\|?|C)\s*$", re.IGNORECASE)
BPM_MIN = 30
BPM_MAX = 240
ALLOWED_SUBDIVISION = {1, 2, 3}


def abc_headers(abc: str) -> dict[str, str]:
    headers: dict[str, str] = {}
    for raw in abc.splitlines():
        line = raw.strip()
        if not line or line.startswith("%"):
            continue
        if len(line) >= 2 and line[1] == ":":
            headers[line[0].upper()] = line[2:].strip()
            continue
        break
    # ABC allows K: after other headers; keep scanning header-like lines until music.
    for raw in abc.splitlines():
        line = raw.strip()
        if len(line) >= 2 and line[1] == ":" and line[0].upper() in {"X", "T", "M", "L", "Q", "K", "C", "R"}:
            headers[line[0].upper()] = line[2:].strip()
    return headers


def parse_meter(meter: str) -> tuple[int, int, str]:
    text = meter.strip()
    if text.upper() in {"C", "C|"}:
        return 4, 4, "4/4"
    match = re.fullmatch(r"(\d+)\s*/\s*(\d+)", text)
    if not match:
        raise ContentError(f"invalid meter {meter!r}")
    beats, unit = int(match.group(1)), int(match.group(2))
    if beats < 1 or unit < 1:
        raise ContentError(f"invalid meter {meter!r}")
    return beats, unit, f"{beats}/{unit}"


def parse_q(value: str) -> tuple[str | None, int]:
    match = Q_RE.match(f"Q:{value}" if not value.upper().startswith("Q:") else value)
    if not match:
        # headers store the value without Q:
        match = re.fullmatch(r"(?:(?P<unit>\d+\s*/\s*\d+)\s*=\s*)?(?P<bpm>\d+)", value.strip())
    if not match:
        raise ContentError(f"invalid ABC tempo Q:{value}")
    unit = match.group("unit")
    bpm = int(match.group("bpm"))
    unit_norm = re.sub(r"\s+", "", unit) if unit else None
    return unit_norm, bpm


def _truthy(value: Any) -> bool | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "yes", "1", "on"}:
        return True
    if text in {"false", "no", "0", "off"}:
        return False
    raise ContentError(f"expected true/false, got {value!r}")


def metronome_from_score(
    abc: str,
    attrs: dict[str, Any],
    *,
    path: str | None = None,
    line: int | None = None,
) -> dict[str, Any]:
    """Build metronome metadata for a score block.

    Auto-enable when ABC has Q: or when metronome/bpm/meter flags are set.
    metronome=false always suppresses the widget.
    feel= and pattern= are stored for later polyrhythm extensions.
    """
    headers = abc_headers(abc)
    flag = _truthy(attrs.get("metronome")) if "metronome" in attrs else None
    explicit_bpm = attrs.get("bpm")
    explicit_meter = attrs.get("meter")
    explicit_sub = attrs.get("subdivision")
    feel = attrs.get("feel")
    pattern = attrs.get("pattern")

    q_unit = None
    q_bpm = None
    if headers.get("Q"):
        try:
            q_unit, q_bpm = parse_q(headers["Q"])
        except ContentError as exc:
            raise ContentError(str(exc), path=path, line=line) from exc

    meter_text = None
    beats = None
    beat_unit = None
    if explicit_meter:
        try:
            beats, beat_unit, meter_text = parse_meter(str(explicit_meter))
        except ContentError as exc:
            raise ContentError(str(exc), path=path, line=line) from exc
    elif headers.get("M"):
        try:
            beats, beat_unit, meter_text = parse_meter(headers["M"])
        except ContentError as exc:
            raise ContentError(str(exc), path=path, line=line) from exc

    bpm = None
    if explicit_bpm is not None:
        try:
            bpm = int(explicit_bpm)
        except (TypeError, ValueError) as exc:
            raise ContentError(f"bpm must be an integer, got {explicit_bpm!r}", path=path, line=line) from exc
    elif q_bpm is not None:
        bpm = q_bpm

    subdivision = 1
    if explicit_sub is not None:
        try:
            subdivision = int(explicit_sub)
        except (TypeError, ValueError) as exc:
            raise ContentError(
                f"subdivision must be 1, 2, or 3, got {explicit_sub!r}", path=path, line=line
            ) from exc
        if subdivision not in ALLOWED_SUBDIVISION:
            raise ContentError(f"subdivision must be 1, 2, or 3, got {subdivision}", path=path, line=line)

    if bpm is not None and not (BPM_MIN <= bpm <= BPM_MAX):
        raise ContentError(f"bpm {bpm} is outside {BPM_MIN}–{BPM_MAX}", path=path, line=line)

    enabled = False
    if flag is False:
        enabled = False
    elif flag is True or explicit_bpm is not None or explicit_meter is not None:
        enabled = True
    elif q_bpm is not None:
        enabled = True

    if enabled and bpm is None:
        raise ContentError("metronome needs a tempo: add Q: in the ABC or bpm=", path=path, line=line)
    if enabled and meter_text is None:
        raise ContentError("metronome needs a meter: add M: in the ABC or meter=", path=path, line=line)

    # Compound meters: Q:3/8 marks the dotted-quarter pulse; dots still follow M:.
    dot_step = 1
    if enabled and q_unit and meter_text:
        q_num, q_den = (int(part) for part in q_unit.split("/"))
        if beat_unit and q_den == beat_unit and q_num > 1:
            dot_step = q_num

    return {
        "enabled": enabled,
        "bpm": bpm,
        "meter": meter_text,
        "beats": beats,
        "beat_unit": beat_unit,
        "q_unit": q_unit,
        "subdivision": subdivision,
        "dot_step": dot_step,
        "feel": str(feel) if feel not in (None, "") else None,
        "pattern": str(pattern) if pattern not in (None, "") else None,
        "swing": bool(attrs.get("swing")),
    }

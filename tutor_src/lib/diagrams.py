"""Vector fingering diagrams for a 9-hole Xaphoon."""

from __future__ import annotations

INK = "#1D2421"
TEAL = "#1B5E54"
AMBER = "#B36A14"
TERRACOTTA = "#A6412B"
PAPER = "#FFFCF7"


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


# Front holes on the tube. Hole 2 is the back thumb hole, drawn to the left.
# Holes 4 and 5 sit slightly to the player's right.
HOLE_LAYOUT = {
    1: (54, 34),
    2: (18, 54),
    3: (54, 74),
    4: (63, 96),
    5: (65, 118),
    6: (54, 142),
    7: (54, 164),
    8: (54, 186),
    9: (54, 208),
}


def _hole_svg(cx: float, cy: float, state: str, r: float = 8.0) -> str:
    if state == "closed":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{INK}" stroke="{INK}" stroke-width="1.2"/>'
        )
    if state == "open":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{INK}" stroke-width="1.8"/>'
        )
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M {cx} {cy - r} A {r} {r} 0 0 0 {cx} {cy + r} Z" fill="{INK}"/>'
    )


def fingering_svg(
    note: str,
    *,
    pattern: str,
    label: str | None = None,
    numbered: bool = False,
    changed_holes: list[int] | None = None,
    caption: str | None = None,
    highlight: str = "amber",
    width: int = 112,
    height: int = 268,
) -> str:
    states = hole_states(pattern)
    changed = set(changed_holes or [])
    halo = TERRACOTTA if highlight == "terracotta" else AMBER
    grad_id = f"bamboo-{_safe(note)}-{_safe(pattern)}"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 108 268" width="{width}" height="{height}" role="img" aria-label="Fingering for {label or note}: {pattern}">',
        "<defs>",
        f'<linearGradient id="{grad_id}" x1="0" y1="0" x2="1" y2="0">',
        '<stop offset="0%" stop-color="#C4A06A"/>',
        '<stop offset="42%" stop-color="#E7C992"/>',
        '<stop offset="100%" stop-color="#B8894E"/>',
        "</linearGradient>",
        "</defs>",
        f'<rect x="40" y="12" width="28" height="228" rx="14" fill="url(#{grad_id})" stroke="{INK}" stroke-width="1.5"/>',
        f'<ellipse cx="54" cy="14" rx="11" ry="5" fill="{INK}"/>',
        f'<rect x="46" y="18" width="16" height="5" rx="2" fill="#8C6234"/>',
    ]
    for i, state in enumerate(states, start=1):
        cx, cy = HOLE_LAYOUT[i]
        if i in changed:
            parts.append(
                f'<circle cx="{cx}" cy="{cy}" r="12.2" fill="none" stroke="{halo}" stroke-width="2.4"/>'
            )
        parts.append(_hole_svg(cx, cy, state))
        if numbered:
            tx = 6 if i == 2 else 86
            parts.append(
                f'<text x="{tx}" y="{cy + 4}" font-size="11" font-weight="700" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{INK}">{i}</text>'
            )
    # Always draw a large back-thumb label so hole 2 stays readable at chart size.
    parts.append(
        f'<text x="18" y="78" text-anchor="middle" font-size="18" font-weight="700" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{TEAL}">2</text>'
    )
    if label:
        parts.append(
            f'<text x="54" y="256" text-anchor="middle" font-size="12" font-weight="700" font-family="Libre Baskerville, serif" fill="{INK}">{_xml(label)}</text>'
        )
    elif caption:
        parts.append(
            f'<text x="54" y="256" text-anchor="middle" font-size="10" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{TEAL}">{_xml(caption)}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def hole_map_svg(width: int = 188, height: int = 292) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 188 292" width="{width}" height="{height}" role="img" aria-label="Xaphoon hole numbering, left hand holes 1 to 5, right hand holes 6 to 9, hole 2 on the back">',
        "<defs>",
        '<linearGradient id="map-bamboo" x1="0" y1="0" x2="1" y2="0">',
        '<stop offset="0%" stop-color="#C4A06A"/>',
        '<stop offset="45%" stop-color="#E7C992"/>',
        '<stop offset="100%" stop-color="#B8894E"/>',
        "</linearGradient>",
        "</defs>",
        f'<text x="94" y="16" text-anchor="middle" font-size="11" fill="#52605B" font-family="Source Sans 3, Liberation Sans, sans-serif">reed / mouthpiece</text>',
        f'<rect x="78" y="24" width="32" height="248" rx="16" fill="url(#map-bamboo)" stroke="{INK}" stroke-width="1.6"/>',
        f'<ellipse cx="94" cy="26" rx="13" ry="5.5" fill="{INK}"/>',
    ]
    layout = {
        1: (94, 50),
        2: (30, 74),
        3: (94, 98),
        4: (106, 124),
        5: (108, 150),
        6: (94, 178),
        7: (94, 204),
        8: (94, 230),
        9: (94, 256),
    }
    for i, (cx, cy) in layout.items():
        fill = "#F3E0BE" if i == 2 else PAPER
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="10" fill="{fill}" stroke="{INK}" stroke-width="1.6"/>'
        )
        parts.append(
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" font-size="12" font-weight="700" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{INK}">{i}</text>'
        )
    parts += [
        f'<text x="30" y="98" text-anchor="middle" font-size="11" font-weight="700" fill="{TEAL}" font-family="Source Sans 3, Liberation Sans, sans-serif">back</text>',
        f'<text x="30" y="112" text-anchor="middle" font-size="11" font-weight="700" fill="{TEAL}" font-family="Source Sans 3, Liberation Sans, sans-serif">thumb</text>',
        f'<text x="138" y="104" font-size="12" fill="#52605B" font-family="Source Sans 3, Liberation Sans, sans-serif">LH 1–5</text>',
        f'<text x="138" y="214" font-size="12" fill="#52605B" font-family="Source Sans 3, Liberation Sans, sans-serif">RH 6–9</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def legend_svg(width: int = 380, height: int = 44) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 44" width="{width}" height="{height}" role="img" aria-label="Legend: closed, open, half-hole, back thumb hole">',
        _hole_svg(16, 20, "closed", 8),
        f'<text x="30" y="25" font-size="13" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{INK}">closed</text>',
        _hole_svg(108, 20, "open", 8),
        f'<text x="122" y="25" font-size="13" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{INK}">open</text>',
        _hole_svg(186, 20, "half", 8),
        f'<text x="200" y="25" font-size="13" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{INK}">half |</text>',
        f'<circle cx="286" cy="20" r="8" fill="#F3E0BE" stroke="{INK}" stroke-width="1.5"/>',
        f'<text x="300" y="25" font-size="13" font-weight="700" font-family="Source Sans 3, Liberation Sans, sans-serif" fill="{TEAL}">2 back</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def changed_holes(previous: str, current: str) -> list[int]:
    before = hole_states(previous)
    after = hole_states(current)
    return [i for i, (a, b) in enumerate(zip(before, after), start=1) if a != b]


def _xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _safe(text: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in text)

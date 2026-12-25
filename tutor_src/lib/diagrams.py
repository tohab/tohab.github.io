"""Vector fingering diagrams for a 9-hole Xaphoon."""

from __future__ import annotations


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
    1: (50, 30),
    2: (18, 48),
    3: (50, 66),
    4: (58, 86),
    5: (60, 106),
    6: (50, 128),
    7: (50, 148),
    8: (50, 168),
    9: (50, 188),
}


def _hole_svg(cx: float, cy: float, state: str, r: float = 7.4) -> str:
    if state == "closed":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#1a120c" stroke="#1a120c" stroke-width="1.1"/>'
        )
    if state == "open":
        return (
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fffdf8" stroke="#1a120c" stroke-width="1.6"/>'
        )
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#fffdf8" stroke="#1a120c" stroke-width="1.6"/>'
        f'<path d="M {cx} {cy - r} A {r} {r} 0 0 0 {cx} {cy + r} Z" fill="#1a120c"/>'
    )


def fingering_svg(
    note: str,
    *,
    pattern: str,
    label: str | None = None,
    numbered: bool = False,
    width: int = 96,
    height: int = 228,
) -> str:
    states = hole_states(pattern)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 228" width="{width}" height="{height}" role="img" aria-label="Fingering for {label or note}: {pattern}">',
        '<rect x="38" y="10" width="24" height="200" rx="12" fill="#f6e2c4" stroke="#1a120c" stroke-width="1.4"/>',
        '<ellipse cx="50" cy="12" rx="10" ry="4.5" fill="#1a120c"/>',
    ]
    for i, state in enumerate(states, start=1):
        cx, cy = HOLE_LAYOUT[i]
        parts.append(_hole_svg(cx, cy, state))
        if numbered:
            tx = 6 if i == 2 else 78
            parts.append(
                f'<text x="{tx}" y="{cy + 3.4}" font-size="9" font-family="Libre Baskerville, serif" fill="#1a120c">{i}</text>'
            )
        elif i == 2:
            parts.append(
                '<text x="18" y="68" text-anchor="middle" font-size="12" font-family="Libre Baskerville, serif" fill="#1a120c">2</text>'
            )
    if label:
        parts.append(
            f'<text x="48" y="222" text-anchor="middle" font-size="11" font-family="Libre Baskerville, serif" fill="#1a120c">{_xml(label)}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts)


def hole_map_svg(width: int = 168, height: int = 268) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 168 268" width="{width}" height="{height}" role="img" aria-label="Xaphoon hole numbering, left hand holes 1 to 5, right hand holes 6 to 9, hole 2 on the back">',
        '<text x="84" y="14" text-anchor="middle" font-size="10" fill="#5a4636" font-family="Libre Baskerville, serif">reed / mouthpiece</text>',
        '<rect x="70" y="22" width="28" height="230" rx="14" fill="#f6e2c4" stroke="#1a120c" stroke-width="1.5"/>',
        '<ellipse cx="84" cy="24" rx="12" ry="5" fill="#1a120c"/>',
    ]
    layout = {
        1: (84, 46),
        2: (28, 68),
        3: (84, 90),
        4: (94, 114),
        5: (96, 138),
        6: (84, 164),
        7: (84, 188),
        8: (84, 212),
        9: (84, 236),
    }
    for i, (cx, cy) in layout.items():
        fill = "#f4d7b0" if i == 2 else "#fffdf8"
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{fill}" stroke="#1a120c" stroke-width="1.5"/>'
        )
        parts.append(
            f'<text x="{cx}" y="{cy + 3.6}" text-anchor="middle" font-size="10" font-family="Libre Baskerville, serif" fill="#1a120c">{i}</text>'
        )
    parts += [
        '<text x="28" y="88" text-anchor="middle" font-size="9" fill="#5a4636" font-family="Libre Baskerville, serif">back</text>',
        '<text x="28" y="100" text-anchor="middle" font-size="9" fill="#5a4636" font-family="Libre Baskerville, serif">thumb</text>',
        '<text x="128" y="96" font-size="10" fill="#5a4636" font-family="Libre Baskerville, serif">LH 1–5</text>',
        '<text x="128" y="196" font-size="10" fill="#5a4636" font-family="Libre Baskerville, serif">RH 6–9</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def legend_svg(width: int = 340, height: int = 40) -> str:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 40" width="{width}" height="{height}" role="img" aria-label="Legend: closed, open, half-hole, back thumb hole">',
        _hole_svg(16, 18, "closed", 8),
        '<text x="30" y="22" font-size="12" font-family="Libre Baskerville, serif">closed</text>',
        _hole_svg(100, 18, "open", 8),
        '<text x="114" y="22" font-size="12" font-family="Libre Baskerville, serif">open</text>',
        _hole_svg(176, 18, "half", 8),
        '<text x="190" y="22" font-size="12" font-family="Libre Baskerville, serif">half |</text>',
        '<circle cx="268" cy="18" r="8" fill="#f4d7b0" stroke="#1a120c" stroke-width="1.5"/>',
        '<text x="282" y="22" font-size="12" font-family="Libre Baskerville, serif">2 back</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def _xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )

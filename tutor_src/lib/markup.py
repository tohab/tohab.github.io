"""Inline markup for tutor chapters: bold, note pills, and fingering codes."""

from __future__ import annotations

import re
from html import escape

FINGERING_RE = re.compile(r"(?<![0-9A-Za-z|])([1-9|\-]{9})(?![0-9A-Za-z|])")
PILL_RE = re.compile(r"\[\[([^\]]+)\]\]")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")


def render_inline(text: str) -> str:
    """Escape text, then restore a small set of author marks."""
    if not text:
        return ""
    placeholders: list[str] = []

    def stash(html: str) -> str:
        placeholders.append(html)
        return f"@@P{len(placeholders) - 1}@@"

    def pill(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        return stash(f'<span class="note-pill">{escape(inner)}</span>')

    marked = PILL_RE.sub(pill, text)
    escaped = escape(marked)
    escaped = BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    escaped = FINGERING_RE.sub(r'<span class="fingering">\1</span>', escaped)
    for index, html in enumerate(placeholders):
        escaped = escaped.replace(f"@@P{index}@@", html)
    return escaped


def slug_note(note: str) -> str:
    return note.replace("#", "s").replace("b", "f")


def plain_text(text: str) -> str:
    """Strip author marks so meta descriptions stay readable."""
    if not text:
        return ""
    cleaned = BOLD_RE.sub(r"\1", text)
    cleaned = PILL_RE.sub(r"\1", cleaned)
    return cleaned

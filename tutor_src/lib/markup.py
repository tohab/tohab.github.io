"""Inline markup for tutor chapters: bold, note pills, and fingering codes."""

from __future__ import annotations

import re
from html import escape

FINGERING_RE = re.compile(r"(?<![0-9A-Za-z|])([1-9|\-]{9})(?![0-9A-Za-z|])")
PILL_RE = re.compile(r"\[\[([^\]]+)\]\]")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BARE_URL_RE = re.compile(r"(?<![\"\'>=])(https?://[^\s<]+)")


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

    def link(match: re.Match[str]) -> str:
        label, href = match.group(1), match.group(2)
        extra = ' target="_blank" rel="noopener"' if "youtube.com/" in href or "youtu.be/" in href else ""
        return stash(f'<a href="{escape(href)}"{extra}>{escape(label)}</a>')

    marked = PILL_RE.sub(pill, text)
    marked = LINK_RE.sub(link, marked)
    escaped = escape(marked)
    escaped = BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    escaped = ITALIC_RE.sub(r"<em>\1</em>", escaped)
    escaped = FINGERING_RE.sub(r'<span class="fingering">\1</span>', escaped)
    escaped = BARE_URL_RE.sub(_bare_url, escaped)
    for index, html in enumerate(placeholders):
        escaped = escaped.replace(f"@@P{index}@@", html)
    return escaped


def _bare_url(match: re.Match[str]) -> str:
    href = match.group(1).rstrip(").,;")
    extra = ' target="_blank" rel="noopener"' if "youtube.com/" in href or "youtu.be/" in href else ""
    trail = match.group(1)[len(href) :]
    return f'<a href="{href}"{extra}>{href}</a>{trail}'


def slug_note(note: str) -> str:
    return note.replace("#", "s").replace("b", "f")


def plain_text(text: str) -> str:
    """Strip author marks so meta descriptions stay readable."""
    if not text:
        return ""
    cleaned = BOLD_RE.sub(r"\1", text)
    cleaned = PILL_RE.sub(r"\1", cleaned)
    return cleaned

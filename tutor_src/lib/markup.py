"""Inline markup for tutor chapters: bold, note pills, and fingering codes."""

from __future__ import annotations

import re
from html import escape

FINGERING_RE = re.compile(r"(?<![0-9A-Za-z|])([1-9|\-]{9})(?![0-9A-Za-z|])")
PILL_RE = re.compile(r"\[\[([^\]]+)\]\]")
BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
ITALIC_RE = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
AUTOLINK_RE = re.compile(r"(?<![\"\'>=])(https?://[^\s<]+)")
CHAPTER_MD_RE = re.compile(r"^(?:\./)?chapter-(\d+)\.md$")


def rewrite_href(href: str) -> str:
    """Map course-relative Markdown targets onto published Tutor paths."""
    raw = (href or "").strip()
    if raw in {"safety.md", "./safety.md"}:
        return "/etc/tutor/meditation/safety/"
    match = CHAPTER_MD_RE.match(raw)
    if match:
        return f"/etc/tutor/meditation/chapter-{int(match.group(1))}/"
    if raw in {"roadmap.md", "./roadmap.md", "README.md", "./README.md"}:
        return "/etc/tutor/meditation/"
    return raw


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
        label = match.group(1)
        raw_href = match.group(2).strip()
        href = rewrite_href(raw_href)
        if raw_href in {"safety.md", "./safety.md"} and label in {"safety.md", "safety"}:
            label = "safety and contraindications"
        extra = ""
        if href.startswith(("http://", "https://")):
            extra = ' target="_blank" rel="noopener noreferrer"' if ("youtube.com/" in href or "youtu.be/" in href) else ' rel="noopener noreferrer"'
        return stash(f'<a href="{escape(href, quote=True)}"{extra}>{render_inline(label)}</a>')

    def autolink(match: re.Match[str]) -> str:
        url = match.group(1).rstrip(".,);")
        trail = match.group(1)[len(url) :]
        extra = ' target="_blank" rel="noopener"' if ("youtube.com/" in url or "youtu.be/" in url) else ' rel="noopener noreferrer"'
        return stash(
            f'<a href="{escape(url, quote=True)}"{extra}>{escape(url)}</a>'
        ) + trail

    marked = PILL_RE.sub(pill, text)
    marked = LINK_RE.sub(link, marked)
    marked = AUTOLINK_RE.sub(autolink, marked)
    escaped = escape(marked)
    escaped = BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    escaped = ITALIC_RE.sub(r"<em>\1</em>", escaped)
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
    cleaned = ITALIC_RE.sub(r"\1", cleaned)
    cleaned = LINK_RE.sub(r"\1", cleaned)
    cleaned = PILL_RE.sub(r"\1", cleaned)
    return cleaned

"""Render structured chapter blocks to HTML for screen and PDF."""

from __future__ import annotations

from html import escape

from tutor_src.lib.components import (
    callout,
    chapter_opener,
    exit_check,
    fingering_cards,
    practice_card,
    pull_quote,
    score_block,
    section_nav,
)
from tutor_src.lib.markup import render_inline


def render_chapter(chapter: dict, *, music: dict[str, str], asset_prefix: str, for_pdf: bool = False) -> str:
    parts = [chapter_opener(chapter)]
    if not for_pdf:
        parts.append(section_nav(chapter.get("sections") or []))
    for block in chapter.get("blocks") or []:
        parts.append(render_block(block, music=music, asset_prefix=asset_prefix))
    return "\n".join(parts)


def render_block(block: dict, *, music: dict[str, str], asset_prefix: str) -> str:
    kind = block.get("type")
    if kind == "h2":
        sid = f' id="{escape(block["id"])}"' if block.get("id") else ""
        return f"<h2{sid}>{escape(block['text'])}</h2>"
    if kind == "h3":
        return f"<h3>{escape(block['text'])}</h3>"
    if kind == "prose":
        return f"<p>{render_inline(block['text'])}</p>"
    if kind in {"tip", "sax_trap", "check", "try_this", "shelf"}:
        return callout(kind, block["text"], title=block.get("title"))
    if kind == "pull_quote":
        return pull_quote(block["text"])
    if kind == "cards":
        return fingering_cards(block.get("cards") or block.get("notes") or [], asset_prefix)
    if kind == "score":
        src = music[block["slug"]]
        return score_block(src, block["title"], block.get("notes", ""))
    if kind == "exit_check":
        return exit_check(block["items"])
    if kind == "practice":
        return practice_card(block)
    if kind == "html":
        return block.get("html", "")
    raise ValueError(f"Unknown chapter block type: {kind}")

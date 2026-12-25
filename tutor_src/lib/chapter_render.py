"""Render structured chapter blocks to HTML for screen and PDF."""

from __future__ import annotations

from html import escape

from tutor_src.lib.components import (
    breath_card,
    callout,
    challenge_card,
    chapter_opener,
    exit_check,
    fingering_cards,
    listen_block,
    listen_card,
    practice_card,
    pull_quote,
    score_block,
    section_nav,
    tubs_block,
    warning_callout,
)
from tutor_src.lib.flow import render_list, render_table
from tutor_src.lib.markup import render_inline
from tutor_src.lib.widgets import render_compare, render_takeaway, render_widget

WIDGET_TYPES = {
    "finger_explorer",
    "register_visual",
    "drone",
    "tubs_player",
    "pulse_clock",
    "cross_rhythm",
    "breath_compare",
    "posture",
    "session_builder",
    "safety_guide",
}


def render_chapter(chapter: dict, *, music: dict[str, str], asset_prefix: str, for_pdf: bool = False) -> str:
    parts = [chapter_opener(chapter)]
    if not for_pdf:
        parts.append(section_nav(chapter.get("sections") or []))
    blocks = list(chapter.get("blocks") or [])
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if _starts_song_group(block):
            group = [render_block(block, music=music, asset_prefix=asset_prefix, for_pdf=for_pdf)]
            index += 1
            if index < len(blocks) and blocks[index].get("type") == "prose":
                group.append(render_block(blocks[index], music=music, asset_prefix=asset_prefix, for_pdf=for_pdf))
                index += 1
            if index < len(blocks) and blocks[index].get("type") == "score":
                group.append(render_block(blocks[index], music=music, asset_prefix=asset_prefix, for_pdf=for_pdf))
                index += 1
            parts.append(f'<div class="keep-with-song">{"".join(group)}</div>')
            continue
        parts.append(render_block(block, music=music, asset_prefix=asset_prefix, for_pdf=for_pdf))
        index += 1
    return "\n".join(parts)


def _starts_song_group(block: dict) -> bool:
    if block.get("type") != "h2":
        return False
    heading = f"{block.get('id') or ''} {block.get('text') or ''}".lower()
    return "song" in heading


def render_block(block: dict, *, music: dict[str, str], asset_prefix: str, for_pdf: bool = False) -> str:
    kind = block.get("type")
    if kind == "h2":
        sid = f' id="{escape(block["id"])}"' if block.get("id") else ""
        return f"<h2{sid}>{render_inline(block['text'])}</h2>"
    if kind == "h3":
        return f"<h3>{render_inline(block['text'])}</h3>"
    if kind == "prose":
        return f"<p>{render_inline(block['text'])}</p>"
    if kind in {"ul", "ol"}:
        return render_list(block)
    if kind == "table":
        return render_table(block)
    if kind == "tubs":
        return tubs_block(block)
    if kind == "warning":
        return warning_callout(block)
    if kind == "challenge":
        return challenge_card(block)
    if kind == "listen":
        if block.get("items"):
            return listen_block(block)
        return listen_card(block)
    if kind == "breath":
        return breath_card(block, for_pdf=for_pdf)
    if kind in {"tip", "sax_trap", "trap", "check", "try_this", "shelf"}:
        return callout(kind, block["text"], title=block.get("title"))
    if kind == "fingering":
        card = {
            "note": block["note"],
            "pattern": block.get("pattern", ""),
            "caption": block.get("caption"),
            "src": block.get("src"),
        }
        return fingering_cards([card], asset_prefix)
    if kind == "pull_quote":
        return pull_quote(block["text"])
    if kind == "cards":
        return fingering_cards(block.get("cards") or block.get("notes") or [], asset_prefix)
    if kind == "score":
        src = music[block["slug"]]
        return score_block(
            src,
            block["title"],
            block.get("notes", ""),
            metronome=block.get("metronome"),
            slug=block.get("slug", ""),
            for_pdf=for_pdf,
            clef=block.get("clef") or "treble",
        )
    if kind == "exit_check":
        return exit_check(block["items"])
    if kind == "practice":
        return practice_card(block)
    if kind == "takeaway":
        return render_takeaway(block)
    if kind == "compare":
        return render_compare(block)
    if kind in WIDGET_TYPES:
        return render_widget(block, for_pdf=for_pdf)
    if kind == "html":
        return block.get("html", "")
    raise ValueError(f"Unknown chapter block type: {kind}")

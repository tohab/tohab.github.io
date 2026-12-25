"""Polyrhythms plugin: rhythm directives, landing page, and PDF front matter."""

from __future__ import annotations

from html import escape

from tutor_src.engine.directives import DirectiveRegistry, default_registry
from tutor_src.engine.interactive_directives import register_polyrhythm_directives
from tutor_src.engine.rhythm import register_rhythm_directives
from tutor_src.lib.markup import render_inline


def register_directives(registry: DirectiveRegistry) -> None:
    register_rhythm_directives(registry)
    register_polyrhythm_directives(registry)


def directive_registry() -> DirectiveRegistry:
    registry = default_registry()
    register_rhythm_directives(registry)
    register_polyrhythm_directives(registry)
    return registry


def prepare_chapter(book: dict, chapter: dict, assets) -> dict:
    for block in chapter.get("blocks") or []:
        if block.get("type") == "trap" and not block.get("title"):
            block["title"] = "Trap"
        if block.get("type") == "tip" and not block.get("title"):
            block["title"] = "Tip"
    return chapter


def book_page_body(book: dict) -> str:
    cards = []
    for ch in book["chapters"]:
        href = escape(ch["id"])
        kicker = "Appendix" if str(ch.get("id")) == "appendix" else f"Chapter {ch['number']}"
        cards.append(
            f"""
            <article class="chapter-card">
              <span class="kicker">{escape(kicker)}</span>
              <h2><a href="{href}/">{escape(ch["title"])}</a></h2>
              <p>{escape(ch.get("summary") or "")}</p>
              <div class="meta-row">
                <span class="chip">{escape(ch.get("range", ""))}</span>
                <span class="chip amber">{escape(ch.get("workout", ""))}</span>
              </div>
            </article>
            """
        )
    landing = book.get("landing") or {}
    chips = "".join(
        f'<span class="chip{" planned" if chip.get("planned") else ""}{" amber" if chip.get("amber") else ""}">{escape(chip["text"])}</span>'
        for chip in landing.get("chips") or []
    )
    first = book["chapters"][0]["id"]
    return f"""
    <p class="lede"><a href="/etc/tutor/">Tutor</a> · rhythm course</p>
    <header class="hero">
      <div class="hero-num" aria-hidden="true">{escape(landing.get("hero_num") or "12")}</div>
      <span class="kicker">{escape(landing.get("kicker") or book.get("instrument") or "")}</span>
      <h1>{escape(book["title"])}</h1>
      <p class="lead">{escape(landing.get("lead") or book.get("subtitle") or "")}</p>
      <div class="meta-row">{chips}</div>
    </header>
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full course PDF</a>
      <a class="btn secondary" href="{escape(first)}/">Open Chapter 1</a>
    </div>
    <section>
      <h2>Contents</h2>
      <div class="grid">{''.join(cards)}</div>
    </section>
    <section>
      <h2>{escape(landing.get("roadmap_title") or "Roadmap")}</h2>
      <p>{render_inline(landing.get("roadmap_lead") or "")}</p>
    </section>
    """


def pdf_cover_html(book: dict, theme: dict) -> str:
    cover = book.get("cover") or {}
    toc = "".join(f"<li>{escape(item)}</li>" for item in cover.get("toc") or [])
    return f"""
  <section class="cover">
    <p class="kicker">{escape(cover.get("kicker") or "Tutor")}</p>
    <h1>{escape(cover.get("title") or book["title"])}</h1>
    <p class="subtitle">{escape(cover.get("subtitle") or book.get("subtitle") or "")}</p>
    <p>{escape(cover.get("deck") or "")}</p>
    <p class="edition">{escape(cover.get("edition") or "")}</p>
    <p>{escape(cover.get("blurb") or "")}</p>
    <p class="cite">{escape(cover.get("cite") or "")}</p>
    <p class="cite">{escape(cover.get("songs") or "")}</p>
    <div class="toc-on-cover">
      <h2>Contents</h2>
      <ol>{toc}</ol>
    </div>
  </section>
"""


def pdf_front_html(book: dict) -> str:
    front = book.get("front") or {}
    items = "".join(f"<li>{render_inline(item)}</li>" for item in front.get("transfer_items") or [])
    defaults = "".join(f"<li>{render_inline(item)}</li>" for item in front.get("defaults") or [])
    legend_rows = "".join(
        f"<tr><td>{escape(row['symbol'])}</td><td>{escape(row['sound'])}</td><td>{escape(row['role'])}</td></tr>"
        for row in front.get("legend") or []
    )
    return f"""
  <section class="front">
    <h1>{escape(front.get("transfer_title") or "How to use this course")}</h1>
    <p>{escape(front.get("transfer_lead") or "")}</p>
    <ul>{items}</ul>
    <h2>Locked defaults</h2>
    <ul>{defaults}</ul>
    <h2>Body percussion symbols</h2>
    <table class="prose-table">
      <thead><tr><th>Symbol</th><th>Body sound</th><th>Typical role</th></tr></thead>
      <tbody>{legend_rows}</tbody>
    </table>
    <p class="cite">{escape(front.get("cite") or "")}</p>
  </section>
"""

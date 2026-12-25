"""Xaphoon subject plugin: fingerings, chart, cards, and book extras."""

from __future__ import annotations

import shutil
from html import escape
from pathlib import Path

import yaml
from weasyprint import HTML

from tutor_src.engine.parser import parse_chapter
from tutor_src.lib.abc import abc_to_lilypond, parse_abc
from tutor_src.lib.chapter_render import render_chapter
from tutor_src.lib.diagrams import changed_holes, fingering_svg, hole_map_svg, legend_svg, set_palette
from tutor_src.lib.generic_book import pdf_css
from tutor_src.lib.html import page, write
from tutor_src.lib.lilypond import render_lilypond, score
from tutor_src.lib.markup import plain_text, render_inline
from tutor_src.lib.theme import diagram_palette, render_cover, theme_from_book, theme_style_tag
from tutor_src.lib.components import chapter_nav
from tutor_src.content.xaphoon.fingerings import (
    CHART_LOW,
    CHART_UPPER,
    NOTE_LABELS,
    REGISTER_NOTE,
    UPPER_REGISTER,
    assert_verified,
    pattern_for,
)
from tutor_src.engine.interactive_directives import register_xaphoon_directives

ROOT = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent


def register_directives(registry) -> None:
    register_xaphoon_directives(registry)


def prepare_theme(theme: dict) -> None:
    assert_verified()
    set_palette(diagram_palette(theme))


def write_static_assets(assets: Path) -> None:
    _write_static_assets(assets)


def prepare_chapter(book: dict, chapter: dict, assets: Path) -> dict:
    return _prepare_chapter_cards(chapter, assets)


def with_asset_prefix(chapter: dict, prefix: str) -> dict:
    return _with_card_prefix(chapter, prefix)


def book_page_body(book: dict) -> str:
    return _book_body(book)


def pdf_front_html(book: dict) -> str:
    planned = "".join(
        f"<li><strong>Chapter {item['number']} · Planned.</strong> {escape(item['title'])} — {escape(item.get('focus', ''))}. "
        + "; ".join(escape(song) for song in item.get("songs") or [])
        + "</li>"
        for item in book.get("planned") or []
    )
    return _front_html(book, planned) + _chart_front_html(book)


def _prepare_chapter_cards(chapter: dict, assets: Path) -> dict:
    card_dir = assets / "cards" / chapter["id"]
    card_dir.mkdir(parents=True, exist_ok=True)
    previous = None
    for block in chapter.get("blocks") or []:
        if block.get("type") != "cards":
            continue
        prepared = []
        for item in block.get("notes") or block.get("cards") or []:
            note = item["note"]
            pattern = pattern_for(note)
            prior = item.get("from") or previous
            changed = changed_holes(pattern_for(prior), pattern) if prior else []
            slug = f"{_slug(note)}-{_slug(prior or 'start')}"
            svg = fingering_svg(
                note,
                pattern=pattern,
                changed_holes=changed,
                caption=item.get("caption"),
                highlight="terracotta" if "cross" in (item.get("caption") or "") else "amber",
            )
            (card_dir / f"{slug}.svg").write_text(svg, encoding="utf-8")
            prepared.append(
                {
                    "note": note,
                    "pattern": pattern,
                    "caption": item.get("caption"),
                    "src": f"assets/cards/{chapter['id']}/{slug}.svg",
                }
            )
            previous = note
        block["cards"] = prepared
    return chapter


def _write_static_assets(assets: Path) -> None:
    (assets / "hole-map.svg").write_text(hole_map_svg(), encoding="utf-8")
    (assets / "legend.svg").write_text(legend_svg(), encoding="utf-8")
    chart_dir = assets / "fingerings"
    chart_dir.mkdir()
    for note in CHART_LOW + CHART_UPPER + ["Bb4"]:
        svg = fingering_svg(note, pattern=pattern_for(note), numbered=False)
        (chart_dir / f"{_slug(note)}.svg").write_text(svg, encoding="utf-8")
    numbered = fingering_svg("C4", pattern=pattern_for("C4"), label="C4", numbered=True)
    (chart_dir / "c4-numbered.svg").write_text(numbered, encoding="utf-8")


def _render_music(assets: Path, work: Path, chapters: list[dict]) -> dict[str, str]:
    music_dir = assets / "music"
    music_dir.mkdir()
    rendered = {}
    for chapter in chapters:
        for block in chapter.get("blocks") or []:
            if block.get("type") != "score":
                continue
            slug = block["slug"]
            tune = parse_abc(block["abc"])
            ly = score(abc_to_lilypond(tune, swing=bool(block.get("swing"))), title=block["title"])
            dest = music_dir / f"{slug}.svg"
            render_lilypond(ly, dest, work / slug)
            rendered[slug] = f"assets/music/{slug}.svg"
    return rendered


def _write_chapter_pages(dest: Path, book: dict, chapters: list[dict], music: dict[str, str]) -> None:
    theme = theme_style_tag(theme_from_book(book))
    for index, chapter in enumerate(chapters):
        chapter_music = {slug: f"../{path}" for slug, path in music.items()}
        body = render_chapter(
            _with_card_prefix(chapter, "../"),
            music=chapter_music,
            asset_prefix="../assets",
        )
        body += chapter_nav(book, index, prefix="../")
        html = page(
            title=f"Chapter {chapter['number']} · {chapter['title']} · {book['title']}",
            description=plain_text(chapter.get("lead") or chapter.get("summary") or chapter["title"]),
            body=body,
            css_href="../../assets/tutor.css",
            canonical=f"https://www.rohanprasad.org/tutor/xaphoon/{chapter['id']}/",
            extra_head=theme,
        )
        write(dest / chapter["id"] / "index.html", html)


def _book_body(book: dict) -> str:
    cards = []
    for ch in book["chapters"]:
        cards.append(
            f"""
            <article class="chapter-card">
              <span class="kicker">Chapter {ch["number"]}</span>
              <h2><a href="{escape(ch["id"])}/">{escape(ch["title"])}</a></h2>
              <p>{escape(ch.get("summary") or "")}</p>
              <div class="meta-row">
                <span class="chip">Range {escape(ch.get("range", ""))}</span>
                <span class="chip amber">{escape(ch.get("workout", ""))}</span>
                <span class="chip slate">{escape(ch.get("focus", ""))}</span>
              </div>
            </article>
            """
        )
    planned = []
    for item in book.get("planned") or []:
        songs = "".join(f"<li>{escape(song)}</li>" for song in item.get("songs") or [])
        planned.append(
            f"""
            <article class="chapter-card">
              <div class="roadmap-item">
                <div class="roadmap-num">{int(item["number"]):02d}</div>
                <div>
                  <span class="chip planned">Planned</span>
                  <h2>{escape(item["title"])}</h2>
                  <p>{escape(item.get("focus", ""))}</p>
                  <ul>{songs}</ul>
                </div>
              </div>
            </article>
            """
        )
    landing = book.get("landing") or {}
    chips = "".join(
        f'<span class="chip{" planned" if chip.get("planned") else ""}{" amber" if chip.get("amber") else ""}">{escape(chip["text"])}</span>'
        for chip in landing.get("chips") or []
    )
    planned_grid = f'<div class="grid">{"".join(planned)}</div>' if planned else ""
    return f"""
    <p class="lede"><a href="/etc/tutor/">Tutor</a> · method book</p>
    <header class="hero">
      <div class="hero-num" aria-hidden="true">{escape(landing.get("hero_num") or "")}</div>
      <span class="kicker">{escape(landing.get("kicker") or book.get("instrument") or "")}</span>
      <h1>{escape(book["title"])}</h1>
      <p class="lead">{escape(landing.get("lead") or book.get("subtitle") or "")}</p>
      <div class="meta-row">{chips}</div>
    </header>
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full method book PDF</a>
      <a class="btn secondary" href="{escape(book["chapters"][0]["id"])}/">Open Chapter 1</a>
    </div>
    <section>
      <h2>Contents</h2>
      <div class="grid">{''.join(cards)}</div>
    </section>
    <section>
      <h2>{escape(landing.get("roadmap_title") or "Roadmap")}</h2>
      <p>{render_inline(landing.get("roadmap_lead") or "")}</p>
      {planned_grid}
    </section>
    <section>
      <h2>Fingering chart</h2>
      <p>{escape(book["title"])}, concert pitch. Fingerings follow the official chart at <a href="{escape(book["source_url"])}">xaphoon.com</a>.</p>
      {_chart_html(asset_prefix="assets")}
    </section>
    """


def _write_pdf(dest: Path, book: dict, chapters: list[dict], music: dict[str, str], workdir: Path) -> None:
    html = _pdf_document(book, chapters, music)
    pdf_html = workdir / "xaphoon-book.html"
    pdf_html.write_text(html, encoding="utf-8")
    HTML(filename=str(pdf_html), base_url=str(dest)).write_pdf(str(dest / book["pdf_name"]))


def _pdf_document(book: dict, chapters: list[dict], music: dict[str, str]) -> str:
    chapter_sections = []
    for chapter in chapters:
        body = render_chapter(chapter, music=music, asset_prefix="assets", for_pdf=True)
        chapter_sections.append(f'<section class="chapter">{body}</section>')
    planned = "".join(
        f"<li><strong>Chapter {item['number']} · Planned.</strong> {escape(item['title'])} — {escape(item.get('focus', ''))}. "
        + "; ".join(escape(song) for song in item.get("songs") or [])
        + "</li>"
        for item in book.get("planned") or []
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(book["title"])} method book</title>
  <style>{pdf_css(book)}</style>
</head>
<body>
  {_cover_html(book)}
  {_front_html(book, planned)}
  {_chart_front_html(book)}
  {''.join(chapter_sections)}
</body>
</html>
"""


def _chart_html(asset_prefix: str, for_pdf: bool = False, include_upper: bool = True) -> str:
    def cells(notes: list[str], columns: int) -> str:
        rows = []
        for i in range(0, len(notes), columns):
            tds = []
            for note in notes[i : i + columns]:
                label = NOTE_LABELS.get(note, note)
                extra = ""
                if note in UPPER_REGISTER:
                    extra = "<div class='code'>upper register</div>"
                if note in REGISTER_NOTE:
                    extra += f"<div class='code'>{escape(REGISTER_NOTE[note])}</div>"
                tds.append(
                    f"""<td>
                      <img src="{asset_prefix}/fingerings/{_slug(note)}.svg" alt="Fingering for {escape(label)}">
                      <div class="name">{escape(label)}</div>
                      <div class="code">{escape(pattern_for(note))}</div>
                      {extra}
                    </td>"""
                )
            while len(tds) < columns:
                tds.append("<td></td>")
            rows.append("<tr>" + "".join(tds) + "</tr>")
        klass = "chart upper" if columns == 7 else "chart"
        return f'<table class="{klass}">{"".join(rows)}</table>'

    legend = ""
    if not for_pdf:
        legend = f"""
        <div class="legend">
          <img src="{asset_prefix}/hole-map.svg" alt="Hole numbering diagram">
          <img src="{asset_prefix}/legend.svg" alt="Closed, open, half-hole, and back thumb hole">
        </div>
        <p class="note">Hole 2 is the left thumb on the back. The large <strong>2</strong> marks that thumb hole. | means half-hole. A4 is <span class="fingering">1234-----</span>, never A234-----.</p>
        """
    upper = _upper_block(asset_prefix, cells) if include_upper else ""
    return f"""
    {legend}
    <h3>First register · C4 to F5</h3>
    {cells(CHART_LOW, 6)}
    {upper}
    """


def _upper_block(asset_prefix: str, cells) -> str:
    return f"""
    <div class="upper-block">
    <h3>Upper register · F♯5 to C6</h3>
    <p class="note">Take a little more mouthpiece and slightly firmer lip. F♯5 uses less lip pressure. Hole 1 is the register vent. C6 uses the G4 fingering, overblown.</p>
    {cells(CHART_UPPER, 7)}
    </div>
    """


def _with_card_prefix(chapter: dict, prefix: str) -> dict:
    clone = dict(chapter)
    blocks = []
    for block in chapter.get("blocks") or []:
        item = dict(block)
        if item.get("type") == "cards":
            cards = []
            for card in item.get("cards") or []:
                card = dict(card)
                card["src"] = prefix + card["src"]
                cards.append(card)
            item["cards"] = cards
        blocks.append(item)
    clone["blocks"] = blocks
    return clone


def _cover_html(book: dict) -> str:
    cover = book.get("cover") or {}
    toc = "".join(f"<li>{escape(item)}</li>" for item in cover.get("toc") or [])
    theme = theme_from_book(book)
    return render_cover(
        theme,
        {
            "kicker": escape(cover.get("kicker") or book["title"]),
            "title": escape(cover.get("title") or book["title"]),
            "subtitle": escape(cover.get("subtitle") or book.get("subtitle") or ""),
            "deck": escape(cover.get("deck") or ""),
            "edition": escape(cover.get("edition") or ""),
            "blurb": escape(cover.get("blurb") or ""),
            "cite": escape(cover.get("cite") or ""),
            "songs": escape(cover.get("songs") or ""),
            "toc": toc,
        },
    )


def _front_html(book: dict, planned: str) -> str:
    front = book.get("front") or {}
    items = "".join(f"<li>{render_inline(item)}</li>" for item in front.get("transfer_items") or [])
    ready = "".join(f"<li>{escape(item)}</li>" for item in front.get("roadmap_ready") or [])
    return f"""
  <section class="front">
    <h1>{escape(front.get("transfer_title") or "Transfer sheet")}</h1>
    <p>{escape(front.get("transfer_lead") or "")}</p>
    <ul>{items}</ul>
    <h2>Roadmap</h2>
    <ol>
      {ready}
      {planned}
    </ol>
    <p class="cite">{escape(front.get("roadmap_cite") or "")}</p>
  </section>
"""


def _chart_front_html(book: dict) -> str:
    front = book.get("front") or {}
    return f"""
  <section class="front">
    <h1>{escape(front.get("chart_title") or "Chart")}</h1>
    <p class="small">{escape(front.get("chart_lead") or "")}</p>
    <div class="legend-row">
      <div class="holemap"><img src="assets/hole-map.svg" alt="Hole numbering"></div>
      <div class="legend-copy">
        <img src="assets/legend.svg" alt="Legend">
        <p class="cite">{escape(front.get("chart_hands") or "")}</p>
        <p class="cite">{render_inline(_plain_front(front.get("chart_a4") or ""))}</p>
      </div>
    </div>
    {_chart_html(asset_prefix="assets", for_pdf=True, include_upper=True)}
  </section>
"""


def _plain_front(text: str) -> str:
    return (
        text.replace("<strong>", "**")
        .replace("</strong>", "**")
        .replace("<em>", "")
        .replace("</em>", "")
    )


def _slug(note: str) -> str:
    return note.replace("#", "s").replace("b", "f")

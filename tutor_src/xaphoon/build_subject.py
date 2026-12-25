"""Build the Standard C Xaphoon method book: HTML, SVG, and one compiled PDF."""

from __future__ import annotations

import shutil
import re
from html import escape
from pathlib import Path

import yaml
from weasyprint import HTML

from tutor_src.lib.diagrams import fingering_svg, hole_map_svg, legend_svg
from tutor_src.lib.generic_book import chapter_nav, generic_chapter_body, load_chapter, pdf_css
from tutor_src.lib.html import page, write
from tutor_src.lib.lilypond import render_lilypond, score
from tutor_src.xaphoon.chapter1_content import CHAPTER
from tutor_src.xaphoon.fingerings import (
    CHART_LOW,
    CHART_UPPER,
    NOTE_LABELS,
    REGISTER_NOTE,
    UPPER_REGISTER,
    assert_verified,
    pattern_for,
)

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent


def build(out_root: Path, workdir: Path) -> dict:
    assert_verified()
    book = yaml.safe_load((SRC / "book.yaml").read_text(encoding="utf-8"))
    dest = out_root / "xaphoon"
    assets = dest / "assets"
    if dest.exists():
        shutil.rmtree(dest)
    assets.mkdir(parents=True)

    _write_static_assets(assets)
    music = _render_music(assets, workdir / "lily")
    chapters = _write_chapter_pages(dest, book, music)
    _write_book_html(dest, book, music)
    _write_pdf(dest, book, chapters, workdir)
    return book


def _write_static_assets(assets: Path) -> None:
    (assets / "hole-map.svg").write_text(hole_map_svg(), encoding="utf-8")
    (assets / "legend.svg").write_text(legend_svg(), encoding="utf-8")
    chart_dir = assets / "fingerings"
    chart_dir.mkdir()
    for note in CHART_LOW + CHART_UPPER + ["Bb4"]:
        svg = fingering_svg(
            note,
            pattern=pattern_for(note),
            label=None,
            numbered=False,
        )
        (chart_dir / f"{_slug(note)}.svg").write_text(svg, encoding="utf-8")
    numbered = fingering_svg("C4", pattern=pattern_for("C4"), label="C4", numbered=True)
    (chart_dir / "c4-numbered.svg").write_text(numbered, encoding="utf-8")


def _render_music(assets: Path, work: Path) -> dict[str, str]:
    music_dir = assets / "music"
    music_dir.mkdir()
    pieces = {
        "drill-gab": ("G–A–B facility", CHAPTER["steps"][0]["drill_ly"]),
        "hot-cross-buns": ("Hot Cross Buns", CHAPTER["steps"][0]["song_ly"]),
        "drill-g-to-d": ("G4 to D5 crossings", CHAPTER["steps"][1]["drill_ly"]),
        "ode-to-joy": ("Ode to Joy", CHAPTER["steps"][1]["song_ly"]),
        "drill-right-hand": ("Right-hand seal", CHAPTER["steps"][2]["drill_ly"]),
        "mary-lamb": ("Mary Had a Little Lamb", CHAPTER["steps"][2]["song_ly"]),
        "drill-down-to-c": ("Descending G to C", CHAPTER["steps"][3]["drill_ly"]),
        "saints": ("When the Saints Go Marching In", CHAPTER["steps"][3]["song_ly"]),
    }
    rendered = {}
    for slug, (title, ly) in pieces.items():
        dest = music_dir / f"{slug}.svg"
        render_lilypond(score(ly), dest, work / slug)
        rendered[slug] = f"assets/music/{slug}.svg"
    return rendered


def _write_chapter_pages(dest: Path, book: dict, music: dict[str, str]) -> list[dict]:
    loaded = []
    chapter_music = {key: f"../{path}" for key, path in music.items()}
    for index, meta in enumerate(book["chapters"]):
        chapter = load_chapter(SRC, meta)
        loaded.append(chapter)
        if chapter["id"] == "chapter-1":
            body = _chapter_body(chapter_music, asset_prefix="../assets")
            description = "Beginner Standard C Xaphoon chapter: G, A, B, then down to low C, with folk tunes."
        else:
            body = generic_chapter_body(chapter)
            description = chapter.get("summary") or chapter["title"]
        body += chapter_nav(book, index, prefix="../")
        html = page(
            title=f"Chapter {chapter['number']} · {chapter['title']} · Standard C Xaphoon",
            description=description,
            body=body,
            css_href="../../assets/tutor.css",
            canonical=f"https://www.rohanprasad.org/tutor/xaphoon/{chapter['id']}/",
        )
        write(dest / chapter["id"] / "index.html", html)
    return loaded


def _write_book_html(dest: Path, book: dict, music: dict[str, str]) -> None:
    chart = _chart_html(asset_prefix="assets")
    chapters = []
    for ch in book["chapters"]:
        chapters.append(
            f'<li><a href="{escape(ch["id"])}/"><strong>Chapter {ch["number"]}.</strong> {escape(ch["title"])}</a></li>'
        )
    body = f"""
    <p class="lede"><a href="/tutor/">Tutor</a> · method book</p>
    <h1>{escape(book["title"])}</h1>
    <p class="lede">{escape(book["subtitle"])}</p>
    <p>{escape(book["instrument"])}. {escape(book["level"])}.</p>
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full method book PDF</a>
      <a class="btn" href="{escape(book["chapters"][0]["id"])}/" style="background:#1a120c">Open Chapter {book["chapters"][0]["number"]}</a>
    </div>
    <section class="card">
      <h2>Contents</h2>
      <ol>
        <li>Cover and fingering chart</li>
        {''.join(chapters)}
      </ol>
      <p class="note">The PDF is compiled from every chapter currently in the book. Adding Chapter 2 rebuilds this same file.</p>
    </section>
    <section>
      <h2>Fingering chart</h2>
      <p>Standard C Xaphoon, concert pitch. Fingerings follow the official Maui Xaphoon chart at <a href="{escape(book["source_url"])}">xaphoon.com</a>.</p>
      {chart}
    </section>
    """
    html = page(
        title=f"{book['title']} · method book",
        description=book["subtitle"],
        body=body,
        css_href="../assets/tutor.css",
        canonical="https://www.rohanprasad.org/tutor/xaphoon/",
    )
    write(dest / "index.html", html)


def _write_pdf(dest: Path, book: dict, chapters: list[dict], workdir: Path) -> None:
    html = _pdf_document(book, chapters)
    pdf_html = workdir / "xaphoon-book.html"
    pdf_html.write_text(html, encoding="utf-8")
    HTML(filename=str(pdf_html), base_url=str(dest)).write_pdf(str(dest / book["pdf_name"]))


def _pdf_document(book: dict, chapters: list[dict]) -> str:
    toc_items = "".join(
        f"<li>Chapter {ch['number']}. {escape(ch['title'])}</li>" for ch in book["chapters"]
    )
    chapter_sections = []
    for chapter in chapters:
        if chapter["id"] == "chapter-1":
            body = _chapter_body(
                {
                    "drill-gab": "assets/music/drill-gab.svg",
                    "hot-cross-buns": "assets/music/hot-cross-buns.svg",
                    "drill-g-to-d": "assets/music/drill-g-to-d.svg",
                    "ode-to-joy": "assets/music/ode-to-joy.svg",
                    "drill-right-hand": "assets/music/drill-right-hand.svg",
                    "mary-lamb": "assets/music/mary-lamb.svg",
                    "drill-down-to-c": "assets/music/drill-down-to-c.svg",
                    "saints": "assets/music/saints.svg",
                },
                asset_prefix="assets",
                for_pdf=True,
            )
        else:
            body = generic_chapter_body(chapter)
        chapter_sections.append(f'<section class="chapter">{body}</section>')
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(book["title"])} method book</title>
  <style>{pdf_css()}</style>
</head>
<body>
  <section class="cover">
    <p class="kicker">A beginner method</p>
    <h1>Standard C Xaphoon</h1>
    <p>First Notes, First Tunes</p>
    <p class="small">Concert pitch · treble clef · Maui / Classic fingering</p>
    <p class="cite">Fingerings checked against the official chart at xaphoon.com</p>
    <div class="toc-on-cover">
      <h2>Contents</h2>
      <ol>
        <li>Fingering chart for the Standard C Xaphoon</li>
        {toc_items}
      </ol>
      <p class="small">This PDF is compiled from every chapter currently in the book.</p>
    </div>
  </section>
  <section class="chart-page">
    <h1>Standard C Xaphoon fingering chart</h1>
    <p class="small">Closed holes are filled. Open holes are empty. A half-hole is marked |. Hole 2 is the left thumb on the back. Holes 4 and 5 sit slightly to the right.</p>
    <div class="legend-row">
      <div class="holemap"><img src="assets/hole-map.svg" alt="Hole numbering"></div>
      <div class="legend-copy">
        <img src="assets/legend.svg" alt="Legend">
        <p class="cite">Left hand: 1 index, 2 thumb (back), 3 middle, 4 ring, 5 pinky. Right hand: 6 index, 7 middle, 8 ring, 9 pinky. Right thumb supports only.</p>
        <p class="cite">Source: <em>xaphoon.com/pages/fingering-charts</em>, two-page chart. A4 is 1234-----, with hole 1 closed.</p>
      </div>
    </div>
    {_chart_html(asset_prefix="assets", for_pdf=True)}
  </section>
  {''.join(chapter_sections)}
</body>
</html>
"""


def _chapter_body(music: dict[str, str], asset_prefix: str, for_pdf: bool = False) -> str:
    tips = "".join(f"<li>{escape(t)}</li>" for t in CHAPTER["tips"])
    steps_html = []
    music_keys = [
        ("drill-gab", "hot-cross-buns"),
        ("drill-g-to-d", "ode-to-joy"),
        ("drill-right-hand", "mary-lamb"),
        ("drill-down-to-c", "saints"),
    ]
    for step, (drill_key, song_key) in zip(CHAPTER["steps"], music_keys):
        cards = _mini_cards(step["new_notes"] + step["also_show"], asset_prefix)
        steps_html.append(
            f"""
            <section class="card" id="{escape(step["id"])}">
              <h2>{escape(step["title"])}</h2>
              {''.join(f'<p>{_rich(p)}</p>' for p in step["body"])}
              <div class="mini-cards">{cards}</div>
              <h3>{escape(step["drill_title"])}</h3>
              <p class="note">{escape(step["drill_notes"])}</p>
              <div class="score"><img src="{escape(music[drill_key])}" alt="{escape(step["drill_title"])} in treble clef"></div>
              <h3>{escape(step["song_title"])}</h3>
              <p class="note">{escape(step["song_key"])}. {escape(step["song_notes"])}</p>
              <div class="score"><img src="{escape(music[song_key])}" alt="{escape(step["song_title"])} in treble clef"></div>
            </section>
            """
        )
    heading = "h1" if for_pdf else "h1"
    chart_block = ""
    if not for_pdf:
        chart_block = f"""
        <section>
          <h2>Fingering chart</h2>
          <p>Keep this chart nearby. New notes also appear as small cards in each step. Fingerings follow <a href="https://xaphoon.com/pages/fingering-charts">xaphoon.com</a>.</p>
          {_chart_html(asset_prefix=asset_prefix)}
        </section>
        """
    return f"""
    <p class="lede">Chapter {CHAPTER["number"]}</p>
    <{heading}>{escape(CHAPTER["title"])}</{heading}>
    <p>{escape(CHAPTER["intro"])}</p>
    <section class="card">
      <h2>Breath, embouchure, seal</h2>
      <ul>{tips}</ul>
    </section>
    {chart_block}
    {''.join(steps_html)}
    <section class="practice">
      <h2>Ten-minute daily practice</h2>
      <ol>{''.join(f'<li>{_rich(item)}</li>' for item in CHAPTER["practice"])}</ol>
      <p class="note">Keep the fingering chart on the stand. Stop on the lowest clean note, then try one step lower the next day.</p>
    </section>
    """


def _chart_html(asset_prefix: str, for_pdf: bool = False) -> str:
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
        <p class="note">Hole 2 is the left thumb on the back. Holes 4 and 5 are offset. | means half-hole. B4 is a cross-fingering: <span class="fingering">12-45----</span>. B♭ is <span class="fingering">123------</span>.</p>
        """
    return f"""
    {legend}
    <h3>First octave and a half · C4 to F5</h3>
    {cells(CHART_LOW, 6)}
    <div class="upper-block">
    <h3>Upper register · F♯5 to C6</h3>
    <p class="note">Take a little more mouthpiece and slightly firmer lip. F♯5 uses less lip pressure. C6 uses the G4 fingering, overblown.</p>
    {cells(CHART_UPPER, 7)}
    <h3>Chapter 1 notes</h3>
    <p class="note">These are the fingerings Chapter 1 asks for, in the order the chapter introduces them.</p>
    {cells(["G4", "A4", "B4", "Bb4", "C5", "D5", "F4", "E4", "D4", "C4"], 5)}
    </div>
    """


def _mini_cards(notes: list[str], asset_prefix: str) -> str:
    bits = []
    for note in notes:
        bits.append(
            f"""<div class="mini-card">
              <img src="{asset_prefix}/fingerings/{_slug(note)}.svg" alt="Fingering for {escape(note)}">
              <div><strong>{escape(note)}</strong></div>
              <div class="code">{escape(pattern_for(note))}</div>
            </div>"""
        )
    return "".join(bits)


def _rich(text: str) -> str:
    escaped = escape(text)
    return re.sub(
        r"[123456789|\-]{9}",
        lambda match: f'<span class="fingering">{match.group(0)}</span>',
        escaped,
    )


def _slug(note: str) -> str:
    return note.replace("#", "s").replace("b", "f")

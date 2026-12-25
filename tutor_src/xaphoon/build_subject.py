"""Build the Standard C Xaphoon method book: HTML, SVG, and one compiled PDF."""

from __future__ import annotations

import shutil
from html import escape
from pathlib import Path

import yaml
from weasyprint import HTML

from tutor_src.lib.abc import abc_to_lilypond, parse_abc
from tutor_src.lib.chapter_render import render_chapter
from tutor_src.lib.diagrams import changed_holes, fingering_svg, hole_map_svg, legend_svg
from tutor_src.lib.generic_book import load_chapter, pdf_css
from tutor_src.lib.html import page, write
from tutor_src.lib.lilypond import render_lilypond, score
from tutor_src.lib.theme import theme_from_book, theme_style_tag
from tutor_src.lib.components import chapter_nav
from tutor_src.xaphoon.chapter1_content import CHAPTER as CHAPTER_1
from tutor_src.xaphoon.chapter2_content import CHAPTER as CHAPTER_2
from tutor_src.xaphoon.chapter3_content import CHAPTER as CHAPTER_3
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
CONTENT = {
    "chapter-1": CHAPTER_1,
    "chapter-2": CHAPTER_2,
    "chapter-3": CHAPTER_3,
}


def build(out_root: Path, workdir: Path) -> dict:
    assert_verified()
    book = yaml.safe_load((SRC / "book.yaml").read_text(encoding="utf-8"))
    dest = out_root / "xaphoon"
    assets = dest / "assets"
    if dest.exists():
        shutil.rmtree(dest)
    assets.mkdir(parents=True)

    _write_static_assets(assets)
    chapters = [_prepare_chapter(book, meta, assets) for meta in book["chapters"]]
    music = _render_music(assets, workdir / "lily", chapters)
    _write_chapter_pages(dest, book, chapters, music)
    _write_book_html(dest, book)
    _write_pdf(dest, book, chapters, music, workdir)
    return book


def _prepare_chapter(book: dict, meta: dict, assets: Path) -> dict:
    chapter = dict(CONTENT.get(meta["id"]) or load_chapter(SRC, meta))
    chapter.setdefault("id", meta["id"])
    chapter.setdefault("number", meta["number"])
    chapter.setdefault("title", meta["title"])
    chapter.setdefault("summary", meta.get("summary", ""))
    chapter.setdefault("range", meta.get("range", ""))
    chapter.setdefault("workout", meta.get("workout", ""))
    chapter.setdefault("focus", meta.get("focus", ""))
    chapter.setdefault("kicker", meta.get("kicker", ""))
    if not chapter.get("blocks"):
        chapter["blocks"] = [
            {"type": "prose", "text": chapter.get("lead") or chapter.get("summary") or chapter.get("body") or "Write this chapter, then rebuild."}
        ]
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
            title=f"Chapter {chapter['number']} · {chapter['title']} · Standard C Xaphoon",
            description=chapter.get("lead") or chapter.get("summary") or chapter["title"],
            body=body,
            css_href="../../assets/tutor.css",
            canonical=f"https://www.rohanprasad.org/tutor/xaphoon/{chapter['id']}/",
            extra_head=theme,
        )
        write(dest / chapter["id"] / "index.html", html)


def _write_book_html(dest: Path, book: dict) -> None:
    theme = theme_style_tag(theme_from_book(book))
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
    body = f"""
    <p class="lede"><a href="/tutor/">Tutor</a> · method book</p>
    <header class="hero">
      <div class="hero-num" aria-hidden="true">C</div>
      <span class="kicker">Standard C · concert pitch</span>
      <h1>{escape(book["title"])}</h1>
      <p class="lead">{escape(book["subtitle"])}. Open holes, cylindrical bore, and the fingerings an experienced saxophonist actually needs.</p>
      <div class="meta-row">
        <span class="chip">Chapters 1–3 ready</span>
        <span class="chip planned">Chapters 4–8 planned</span>
        <span class="chip amber">Upper register later</span>
      </div>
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
      <h2>Roadmap · Chapters 4–8</h2>
      <p>Later chapters spotlight <strong>multi-key sharp and accidental fluency</strong>, <strong>fingering fluency</strong>, and <strong>upper-register overblow control</strong> from F♯5 through B5 and beyond, using hole 1 as the register vent. Planned public-domain songs: <strong>Greensleeves</strong>, <strong>Auld Lang Syne</strong>, and <strong>Shenandoah</strong>. Chapter 3 already opens pentatonic and minor-scale work inside C4–F5.</p>
      <div class="grid">{''.join(planned)}</div>
    </section>
    <section>
      <h2>Fingering chart</h2>
      <p>Standard C Xaphoon, concert pitch. Fingerings follow the official Maui Xaphoon chart at <a href="{escape(book["source_url"])}">xaphoon.com</a>.</p>
      {_chart_html(asset_prefix="assets")}
    </section>
    """
    html = page(
        title=f"{book['title']} · method book",
        description=book["subtitle"],
        body=body,
        css_href="../assets/tutor.css",
        canonical="https://www.rohanprasad.org/tutor/xaphoon/",
        extra_head=theme,
    )
    write(dest / "index.html", html)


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
  <style>{pdf_css()}</style>
</head>
<body>
  <section class="cover">
    {_cover_svg()}
    <p class="kicker">Standard C Xaphoon</p>
    <h1>Standard C Xaphoon</h1>
    <p class="subtitle">For Experienced Saxophonists</p>
    <p>Concert pitch · treble clef · open holes · no octave key</p>
    <p class="edition">Chapters 1–3 · Chapters 4–8 planned</p>
    <p>Left-hand seal, low-register subtone, the thumb-hole break, and multi-key fluency through F5.</p>
    <p class="cite">Fingerings checked against the official chart at xaphoon.com</p>
    <p class="cite">Public-domain songs inside: Amazing Grace, Loch Lomond, and the first strain of Danny Boy.</p>
    <div class="toc-on-cover">
      <h2>Contents</h2>
      <ol>
        <li>Sax-to-Xaphoon transfer sheet and roadmap</li>
        <li>Verified chromatic chart, C4 to F5</li>
        <li>Chapter 1. Left Hand Reset, Sealing &amp; G4–D5</li>
        <li>Chapter 2. Right Hand, Low Register &amp; Subtone</li>
        <li>Chapter 3. The Break, Intervals &amp; Multi-Key Fluency</li>
      </ol>
    </div>
  </section>
  <section class="front">
    <h1>Sax to Xaphoon transfer sheet</h1>
    <p>You already read treble clef and shape a reed. What changes is the machine under the fingers.</p>
    <ul>
      <li><strong>Concert C.</strong> Written pitch is sounding pitch. A C on the page is C4 or C5, not a transposed sax C.</li>
      <li><strong>No octave key.</strong> Hole 2 is the left thumb on the back. It is a tone hole.</li>
      <li><strong>Cylindrical bore.</strong> The first overblow speaks at the 12th, like a clarinet.</li>
      <li><strong>Open-hole seal.</strong> The finger pad is the pad. Extra squeeze breaks the seal, especially on twisted holes 4 and 5 and pinky 9.</li>
      <li><strong>Cross-fingerings.</strong> B4 is 12-45----. F♯4 is 12345-78-. G♯4 is 1234-67--.</li>
    </ul>
    <h2>Roadmap</h2>
    <ol>
      <li>Chapter 1. Left hand, seal, G4–D5.</li>
      <li>Chapter 2. Right hand, low register, F-major songs.</li>
      <li>Chapter 3. The break, C4–F5, sharps, pentatonics, and the three minor scales.</li>
      {planned}
    </ol>
    <p class="cite">Upper-register overblow control, F♯5–B5 and beyond, is planned for Chapters 5 and 8. Hole 1 becomes the register vent.</p>
  </section>
  <section class="front">
    <h1>Verified chromatic chart · C4 to F5</h1>
    <p class="small">Closed holes are filled. Open holes are empty. A half-hole is marked |. Hole 2 is the left thumb on the back. Holes 4 and 5 sit slightly to the right.</p>
    <div class="legend-row">
      <div class="holemap"><img src="assets/hole-map.svg" alt="Hole numbering"></div>
      <div class="legend-copy">
        <img src="assets/legend.svg" alt="Legend">
        <p class="cite">Left hand: 1 index, 2 thumb (back), 3 middle, 4 ring, 5 pinky. Right hand: 6 index, 7 middle, 8 ring, 9 pinky. Right thumb supports only.</p>
        <p class="cite"><strong>A4 typo:</strong> A4 is 1234-----, with hole 1 closed. Do not use A234-----, which drops hole 1.</p>
      </div>
    </div>
    {_chart_html(asset_prefix="assets", for_pdf=True, include_upper=False)}
  </section>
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
    <h3>Upper register · F♯5 to C6 · planned in Chapters 5 and 8</h3>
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


def _cover_svg() -> str:
    return """
    <svg class="cover-motif" viewBox="0 0 640 180" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="0" y="0" width="640" height="180" fill="#E6F2EF"/>
      <circle cx="80" cy="90" r="54" fill="#1B5E54" opacity="0.18"/>
      <circle cx="560" cy="40" r="36" fill="#B36A14" opacity="0.22"/>
      <rect x="292" y="18" width="36" height="144" rx="18" fill="#D7B27A" stroke="#1D2421" stroke-width="2"/>
      <circle cx="310" cy="42" r="7" fill="#1D2421"/>
      <circle cx="310" cy="64" r="7" fill="#FFFCF7" stroke="#1D2421"/>
      <circle cx="310" cy="86" r="7" fill="#1D2421"/>
      <circle cx="322" cy="108" r="7" fill="#1D2421"/>
      <circle cx="310" cy="130" r="7" fill="#FFFCF7" stroke="#1D2421"/>
      <text x="248" y="96" font-size="22" font-weight="700" fill="#1B5E54" font-family="Source Sans 3, sans-serif">2</text>
    </svg>
    """


def _slug(note: str) -> str:
    return note.replace("#", "s").replace("b", "f")

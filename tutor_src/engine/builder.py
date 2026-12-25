"""Generic tutor book builder driven by content/<subject>/book.yaml."""

from __future__ import annotations

import importlib
import shutil
from html import escape
from pathlib import Path

import yaml
from weasyprint import HTML

from tutor_src.engine.directives import default_registry
from tutor_src.engine.parser import parse_chapter
from tutor_src.engine.rhythm import register_rhythm_directives
from tutor_src.lib.abc import abc_to_lilypond, parse_abc
from tutor_src.lib.chapter_render import render_chapter
from tutor_src.lib.components import chapter_nav
from tutor_src.lib.html import page, write
from tutor_src.lib.lilypond import render_lilypond, score
from tutor_src.lib.markup import plain_text
from tutor_src.lib.pdf_css import pdf_css_for
from tutor_src.lib.theme import render_cover, theme_from_book

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tutor_src"


def load_plugin(subject: str):
    module_name = f"tutor_src.content.{subject}.plugin"
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError:
        return None


def build_book(subject: str, out_root: Path, workdir: Path) -> dict:
    src = SRC / "content" / subject
    book = yaml.safe_load((src / "book.yaml").read_text(encoding="utf-8"))
    plugin = load_plugin(subject)
    theme = theme_from_book(book)
    dest = out_root / book["id"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    assets = dest / "assets"
    assets.mkdir()

    if plugin and hasattr(plugin, "prepare_theme"):
        plugin.prepare_theme(theme)
    if plugin and hasattr(plugin, "write_static_assets"):
        plugin.write_static_assets(assets)

    registry = default_registry()
    if plugin and hasattr(plugin, "register_directives"):
        plugin.register_directives(registry)
    elif plugin and hasattr(plugin, "directive_registry"):
        registry = plugin.directive_registry()

    chapters = []
    for meta in book.get("chapters") or []:
        chapter = parse_chapter(src / meta["file"], registry=registry)
        for key in ("id", "number", "title", "summary", "range", "workout", "focus", "kicker"):
            chapter.setdefault(key, meta.get(key, chapter.get(key, "")))
        if plugin and hasattr(plugin, "prepare_chapter"):
            chapter = plugin.prepare_chapter(book, chapter, assets)
        chapters.append(chapter)

    music = _render_music(assets, workdir / "lily", chapters)
    _write_chapter_pages(dest, book, chapters, music, plugin)
    _write_book_page(dest, book, plugin)
    if plugin and hasattr(plugin, "write_extra_pages"):
        plugin.write_extra_pages(dest, book, chapters)
    _write_pdf(dest, book, chapters, music, workdir, theme, plugin)
    return book


def _render_music(assets: Path, work: Path, chapters: list[dict]) -> dict[str, str]:
    music_dir = assets / "music"
    rendered: dict[str, str] = {}
    needed = False
    for chapter in chapters:
        for block in chapter.get("blocks") or []:
            if block.get("type") != "score":
                continue
            needed = True
            music_dir.mkdir(exist_ok=True)
            slug = block["slug"]
            tune = parse_abc(block["abc"])
            lily_title = None if (tune.percussion or block.get("clef") == "percussion") else block["title"]
            ly = score(abc_to_lilypond(tune, swing=bool(block.get("swing"))), title=lily_title)
            dest = music_dir / f"{slug}.svg"
            render_lilypond(ly, dest, work / slug)
            rendered[slug] = f"assets/music/{slug}.svg"
    if not needed and music_dir.exists():
        shutil.rmtree(music_dir)
    return rendered


def _write_chapter_pages(dest: Path, book: dict, chapters: list[dict], music: dict[str, str], plugin) -> None:
    for index, chapter in enumerate(chapters):
        chapter_music = {slug: f"../{path}" for slug, path in music.items()}
        prepared = chapter
        if plugin and hasattr(plugin, "with_asset_prefix"):
            prepared = plugin.with_asset_prefix(chapter, "../")
        body = render_chapter(prepared, music=chapter_music, asset_prefix="../assets")
        body += chapter_nav(book, index, prefix="../")
        html = page(
            title=f"Chapter {chapter['number']} · {chapter['title']} · {book['title']}",
            description=plain_text(chapter.get("lead") or chapter.get("summary") or chapter["title"]),
            body=body,
            css_href="../../assets/tutor.css",
            canonical=f"https://www.rohanprasad.org/etc/tutor/{book['id']}/{chapter['id']}/",
            extra_body=_chapter_scripts(plugin),
        )
        write(dest / chapter["id"] / "index.html", html)


def _chapter_scripts(plugin) -> str:
    scripts = [
        '<script src="../../assets/metronome.js" defer></script>',
        '<script src="../../assets/widgets.js" defer></script>',
    ]
    if plugin and hasattr(plugin, "chapter_scripts"):
        scripts.extend(plugin.chapter_scripts())
    return "\n  ".join(scripts)


def _write_book_page(dest: Path, book: dict, plugin) -> None:
    if plugin and hasattr(plugin, "book_page_body"):
        body = plugin.book_page_body(book)
    else:
        body = _generic_book_body(book)
    html = page(
        title=f"{book['title']} · tutor",
        description=book.get("subtitle", book["title"]),
        body=body,
        css_href="../assets/tutor.css",
        canonical=f"https://www.rohanprasad.org/etc/tutor/{book['id']}/",
    )
    write(dest / "index.html", html)


def _generic_book_body(book: dict) -> str:
    items = []
    for chapter in book.get("chapters") or []:
        items.append(
            f'<article class="chapter-card"><span class="kicker">Chapter {chapter["number"]}</span>'
            f'<h2><a href="{escape(chapter["id"])}/">{escape(chapter["title"])}</a></h2>'
            f'<p>{escape(chapter.get("summary") or "")}</p></article>'
        )
    first = book["chapters"][0]["id"] if book.get("chapters") else ""
    open_btn = (
        f'<a class="btn secondary" href="{escape(first)}/">Open Chapter {book["chapters"][0]["number"]}</a>'
        if first
        else ""
    )
    return f"""
    <p class="lede"><a href="/etc/tutor/">Tutor</a> · learning book</p>
    <header class="hero">
      <span class="kicker">{escape(book.get("audience") or "Tutor book")}</span>
      <h1>{escape(book["title"])}</h1>
      <p class="lead">{escape(book.get("subtitle", ""))}</p>
    </header>
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full book PDF</a>
      {open_btn}
    </div>
    <section>
      <h2>Contents</h2>
      <div class="grid">{''.join(items)}</div>
    </section>
    """


def _write_pdf(dest: Path, book: dict, chapters: list[dict], music: dict[str, str], workdir: Path, theme: dict, plugin) -> None:
    chapter_sections = []
    for chapter in chapters:
        body = render_chapter(chapter, music=music, asset_prefix="assets", for_pdf=True)
        chapter_sections.append(f'<section class="chapter">{body}</section>')
    if plugin and hasattr(plugin, "pdf_cover_html"):
        cover = plugin.pdf_cover_html(book, theme)
    else:
        cover = _cover_html(book, theme)
    front = plugin.pdf_front_html(book) if plugin and hasattr(plugin, "pdf_front_html") else ""
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(book["title"])}</title>
  <style>{pdf_css_for(theme, book_title=book["title"])}</style>
</head>
<body>
  {cover}
  {front}
  {''.join(chapter_sections)}
</body>
</html>
"""
    pdf_html = workdir / f"{book['id']}-book.html"
    pdf_html.write_text(html, encoding="utf-8")
    HTML(filename=str(pdf_html), base_url=str(dest)).write_pdf(str(dest / book["pdf_name"]))


def _cover_html(book: dict, theme: dict) -> str:
    cover = book.get("cover") or {}
    toc_items = cover.get("toc") or [
        f"Chapter {ch['number']}. {ch['title']}" for ch in book.get("chapters") or []
    ]
    toc = "".join(f"<li>{escape(item)}</li>" for item in toc_items)
    return render_cover(
        theme,
        {
            "kicker": escape(cover.get("kicker") or book.get("instrument") or "Tutor"),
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

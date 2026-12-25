"""Generic HTML + PDF builder for a tutor book driven by book.yaml and chapter files."""

from __future__ import annotations

import shutil
from html import escape
from pathlib import Path

import yaml
from weasyprint import HTML

from tutor_src.lib.chapter_render import render_chapter
from tutor_src.lib.html import page, write
from tutor_src.lib.pdf_css import PDF_CSS
from tutor_src.lib.theme import theme_from_book, theme_style_tag

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "tutor_src" / "fonts"


def load_book(src: Path) -> dict:
    return yaml.safe_load((src / "book.yaml").read_text(encoding="utf-8"))


def load_chapter(src: Path, chapter: dict) -> dict:
    path = src / chapter["file"]
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    data.setdefault("id", chapter["id"])
    data.setdefault("number", chapter["number"])
    data.setdefault("title", chapter["title"])
    data.setdefault("summary", chapter.get("summary", ""))
    return data


def chapter_nav(book: dict, index: int, *, prefix: str) -> str:
    chapters = book["chapters"]
    prev_link = (
        f'<a href="{prefix}{escape(chapters[index - 1]["id"])}/">← Chapter {chapters[index - 1]["number"]}</a>'
        if index > 0
        else f'<a href="{prefix}">← Book contents</a>'
    )
    if index + 1 < len(chapters):
        nxt = chapters[index + 1]
        next_link = f'<a href="{prefix}{escape(nxt["id"])}/">Chapter {nxt["number"]} →</a>'
    else:
        next_link = '<span class="note">Next chapter comes later</span>'
    return f'<nav class="chapter-nav" aria-label="Chapter">{prev_link}{next_link}</nav>'


def render_markup(text: str) -> str:
    """Turn a small subset of Markdown into HTML: headings, lists, and paragraphs."""
    if not text:
        return ""
    blocks: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []

    def flush_paragraph() -> None:
        if paragraph:
            blocks.append("<p>" + escape(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    def flush_list() -> None:
        if list_items:
            items = "".join(f"<li>{escape(item)}</li>" for item in list_items)
            blocks.append(f"<ul>{items}</ul>")
            list_items.clear()

    for raw in text.splitlines():
        line = raw.rstrip()
        if not line:
            flush_paragraph()
            flush_list()
            continue
        if line.startswith("### "):
            flush_paragraph()
            flush_list()
            blocks.append(f"<h3>{escape(line[4:])}</h3>")
        elif line.startswith("## "):
            flush_paragraph()
            flush_list()
            blocks.append(f"<h2>{escape(line[3:])}</h2>")
        elif line.startswith("- "):
            flush_paragraph()
            list_items.append(line[2:])
        else:
            flush_list()
            paragraph.append(line)
    flush_paragraph()
    flush_list()
    return "\n".join(blocks)


def generic_chapter_body(chapter: dict) -> str:
    if chapter.get("blocks"):
        return render_chapter(chapter, music={}, asset_prefix="../assets")
    summary = f'<p class="lede">{escape(chapter.get("summary", ""))}</p>' if chapter.get("summary") else ""
    body = chapter.get("html") or render_markup(chapter.get("body", ""))
    lead = chapter.get("lead") or chapter.get("summary") or ""
    chapter = dict(chapter)
    chapter.setdefault("lead", lead)
    return f"""
    <p class="lede">Chapter {escape(str(chapter["number"]))}</p>
    <h1>{escape(chapter["title"])}</h1>
    {summary}
    {body}
    """


def write_generic_chapter_pages(dest: Path, book: dict, src: Path) -> list[dict]:
    loaded = []
    chapters = book.get("chapters") or []
    for index, meta in enumerate(chapters):
        chapter = load_chapter(src, meta)
        loaded.append(chapter)
        body = generic_chapter_body(chapter) + chapter_nav(book, index, prefix="../")
        html = page(
            title=f"Chapter {chapter['number']} · {chapter['title']} · {book['title']}",
            description=chapter.get("summary") or chapter["title"],
            body=body,
            css_href="../../assets/tutor.css",
            canonical=f"https://www.rohanprasad.org/tutor/{book['id']}/{chapter['id']}/",
            extra_head=theme_style_tag(theme_from_book(book)),
        )
        write(dest / chapter["id"] / "index.html", html)
    return loaded


def write_generic_book_page(dest: Path, book: dict) -> None:
    items = []
    for chapter in book.get("chapters") or []:
        items.append(
            f'<li><a href="{escape(chapter["id"])}/"><strong>Chapter {chapter["number"]}.</strong> {escape(chapter["title"])}</a></li>'
        )
    first = book["chapters"][0]["id"] if book.get("chapters") else ""
    open_btn = (
        f'<a class="btn" href="{escape(first)}/" style="background:#1a120c">Open Chapter {book["chapters"][0]["number"]}</a>'
        if first
        else ""
    )
    body = f"""
    <p class="lede"><a href="/tutor/">Tutor</a> · learning book</p>
    <h1>{escape(book["title"])}</h1>
    <p class="lede">{escape(book.get("subtitle", ""))}</p>
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full book PDF</a>
      {open_btn}
    </div>
    <section class="card">
      <h2>Contents</h2>
      <ol>{''.join(items)}</ol>
      <p class="note">The PDF is compiled from every chapter currently in the book.</p>
    </section>
    """
    html = page(
        title=f"{book['title']} · tutor",
        description=book.get("subtitle", book["title"]),
        body=body,
        css_href="../assets/tutor.css",
        canonical=f"https://www.rohanprasad.org/tutor/{book['id']}/",
    )
    write(dest / "index.html", html)


def pdf_css() -> str:
    return (
        PDF_CSS.replace("FONT_REG", (FONTS / "LibreBaskerville-Regular.ttf").as_uri())
        .replace("FONT_BOLD", (FONTS / "LibreBaskerville-Bold.ttf").as_uri())
        .replace("FONT_ITALIC", (FONTS / "LibreBaskerville-Italic.ttf").as_uri())
        .replace("FONT_SANS_BOLD", (FONTS / "SourceSans3-Bold.ttf").as_uri())
        .replace("FONT_SANS", (FONTS / "SourceSans3-Regular.ttf").as_uri())
    )


def write_generic_pdf(dest: Path, book: dict, chapters: list[dict], workdir: Path) -> None:
    toc = "".join(
        f"<li>Chapter {escape(str(ch['number']))}. {escape(ch['title'])}</li>" for ch in chapters
    )
    chapter_html = []
    for chapter in chapters:
        chapter_html.append(f'<section class="chapter">{generic_chapter_body(chapter)}</section>')
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{escape(book["title"])}</title>
  <style>{pdf_css()}</style>
</head>
<body>
  <section class="cover">
    <p class="kicker">Tutor</p>
    <h1>{escape(book["title"])}</h1>
    <p>{escape(book.get("subtitle", ""))}</p>
    <div class="toc-on-cover">
      <h2>Contents</h2>
      <ol>{toc}</ol>
      <p class="small">This PDF is compiled from every chapter currently in the book.</p>
    </div>
  </section>
  {''.join(chapter_html)}
</body>
</html>
"""
    pdf_html = workdir / f"{book['id']}-book.html"
    pdf_html.write_text(html, encoding="utf-8")
    HTML(filename=str(pdf_html), base_url=str(dest)).write_pdf(str(dest / book["pdf_name"]))


def build_generic(src: Path, out_root: Path, workdir: Path) -> dict:
    book = load_book(src)
    dest = out_root / book["id"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    chapters = write_generic_chapter_pages(dest, book, src)
    write_generic_book_page(dest, book)
    write_generic_pdf(dest, book, chapters, workdir)
    return book

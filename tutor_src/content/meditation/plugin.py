"""Meditation & Breathwork plugin: course directives, safety page, and landing."""

from __future__ import annotations

from html import escape
from pathlib import Path

from tutor_src.engine.course_directives import register_course_directives
from tutor_src.engine.directives import default_registry
from tutor_src.engine.interactive_directives import register_meditation_directives
from tutor_src.engine.parser import parse_chapter_text
from tutor_src.lib.chapter_render import render_block
from tutor_src.lib.flow import render_flow
from tutor_src.lib.html import page, write

SRC = Path(__file__).resolve().parent

FRAGMENT_FRONTMATTER = """---
id: fragment
number: 1
title: Fragment
kicker: FRAGMENT
range: n/a
range_low: n/a
range_high: n/a
workout: n/a
focus: n/a
lead: Fragment
sections: []
---
"""

LANDING_WIDGETS = """
:::safety_guide title="Safety check"
Answer honestly before Chapter 1. This is education, not a diagnosis.
:::
"""


def register_directives(registry) -> None:
    register_course_directives(registry)
    register_meditation_directives(registry)


def prepare_chapter(book: dict, chapter: dict, assets) -> dict:
    for block in chapter.get("blocks") or []:
        if block.get("type") == "trap" and not block.get("title"):
            block["title"] = "Trap"
    return chapter


def chapter_scripts() -> list[str]:
    return ['<script src="../../assets/breath.js" defer></script>']


def book_page_body(book: dict) -> str:
    landing = book.get("landing") or {}
    cards = []
    for chapter in book.get("chapters") or []:
        cards.append(
            f"""
            <article class="chapter-card">
              <span class="kicker">Chapter {chapter["number"]}</span>
              <h2><a href="{escape(chapter["id"])}/">{escape(chapter["title"])}</a></h2>
              <p>{escape(chapter.get("summary") or "")}</p>
              <div class="meta-row">
                <span class="chip">{escape(chapter.get("range", ""))}</span>
                <span class="chip amber">{escape(chapter.get("workout", ""))}</span>
              </div>
            </article>
            """
        )
    chips = "".join(
        f'<span class="chip{" planned" if chip.get("planned") else ""}{" amber" if chip.get("amber") else ""}">{escape(chip["text"])}</span>'
        for chip in landing.get("chips") or []
    )
    safety_href = escape(landing.get("safety_href") or "safety/")
    widgets = _render_markdown(LANDING_WIDGETS, path="landing-widgets.md")
    return f"""
    <p class="lede"><a href="/etc/tutor/">Tutor</a> · short course</p>
    <header class="hero">
      <div class="hero-num" aria-hidden="true">{escape(landing.get("hero_num") or "8")}</div>
      <span class="kicker">{escape(landing.get("kicker") or book.get("kicker") or "")}</span>
      <h1>{escape(book["title"])}</h1>
      <p class="lead">{escape(landing.get("lead") or book.get("subtitle") or "")}</p>
      <div class="meta-row">{chips}</div>
    </header>
    <aside class="callout warning" role="alert">
      <div class="callout-label"><span>Start with safety</span></div>
      <p>Read the <a href="{safety_href}">safety and contraindications</a> page once before Chapter 1, and again before Chapters 5, 6, 7 and 8. This course is not medical care.</p>
    </aside>
    {widgets}
    <div class="btn-row">
      <a class="btn" href="{escape(book["pdf_name"])}">Download the full course PDF</a>
      <a class="btn secondary" href="{escape(book["chapters"][0]["id"])}/">Open Chapter 1</a>
      <a class="btn secondary" href="{safety_href}">Safety and contraindications</a>
    </div>
    <section>
      <h2>Contents</h2>
      <div class="grid">{''.join(cards)}</div>
    </section>
    <section>
      <h2>{escape(landing.get("roadmap_title") or "Roadmap")}</h2>
      {render_flow(landing.get("roadmap_lead") or "")}
    </section>
    <script src="../assets/widgets.js" defer></script>
    """


def write_extra_pages(dest: Path, book: dict, chapters: list[dict]) -> None:
    safety_path = SRC / "safety.md"
    raw = safety_path.read_text(encoding="utf-8")
    body_md = _strip_frontmatter(raw)
    article = _render_markdown(body_md, path=str(safety_path))
    body = f"""
    <p class="lede"><a href="/etc/tutor/">Tutor</a> · <a href="../">{escape(book["title"])}</a></p>
    <header class="hero">
      <span class="kicker">Read once before Chapter 1, and again before Chapters 5, 6, 7 and 8</span>
      <h1>Safety and Contraindications</h1>
      <p class="lead">This page stays visible. It is not collapsed, and it is not optional reading.</p>
    </header>
    <aside class="callout warning" role="alert">
      <div class="callout-label"><span>Safety gate</span></div>
      <p>This course is for general education and practice. It is <strong>not medical or mental health care</strong>. If you are in crisis in the US, call or text 988 (Suicide &amp; Crisis Lifeline).</p>
    </aside>
    <article class="safety-page">
      {article}
    </article>
    <div class="btn-row">
      <a class="btn" href="../chapter-1/">Open Chapter 1</a>
      <a class="btn secondary" href="../">Course contents</a>
    </div>
    """
    html = page(
        title=f"Safety and Contraindications · {book['title']}",
        description="Safety rules, contraindications, and crisis resources for the Meditation and Breathwork course.",
        body=body,
        css_href="../../assets/tutor.css",
        canonical="https://www.rohanprasad.org/etc/tutor/meditation/safety/",
        extra_body='<script src="../../assets/widgets.js" defer></script>',
    )
    write(dest / "safety" / "index.html", html)


def pdf_front_html(book: dict) -> str:
    front = book.get("front") or {}
    safety = _render_markdown(
        _strip_frontmatter((SRC / "safety.md").read_text(encoding="utf-8")),
        path="safety.md",
        for_pdf=True,
    )
    roadmap = _render_markdown(
        _strip_frontmatter((SRC / "roadmap.md").read_text(encoding="utf-8")),
        path="roadmap.md",
        for_pdf=True,
    )
    return f"""
  <section class="front">
    <h1>{escape(front.get("safety_title") or "Safety and Contraindications")}</h1>
    {safety}
  </section>
  <section class="front">
    <h1>{escape(front.get("roadmap_title") or "Course Roadmap")}</h1>
    {roadmap}
  </section>
"""


def _course_registry():
    registry = default_registry()
    register_directives(registry)
    return registry


def _render_markdown(text: str, *, path: str, for_pdf: bool = False) -> str:
    body = (text or "").strip()
    if not body:
        return ""
    chapter = parse_chapter_text(
        FRAGMENT_FRONTMATTER + body + "\n",
        path=path,
        registry=_course_registry(),
    )
    prefix = "assets" if for_pdf else "../assets"
    return "".join(
        render_block(block, music={}, asset_prefix=prefix, for_pdf=for_pdf)
        for block in chapter.get("blocks") or []
    )


def _strip_frontmatter(text: str) -> str:
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                return "\n".join(lines[index + 1 :]).strip() + "\n"
    return text

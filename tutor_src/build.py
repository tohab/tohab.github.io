#!/usr/bin/env python3
"""Build tutor books and the /etc/tutor/ hub.

Examples:
  python3 tutor_src/build.py
  python3 tutor_src/build.py --subject xaphoon
  python3 tutor_src/build.py --new-subject chess
  python3 tutor_src/build.py --new-chapter xaphoon
"""

from __future__ import annotations

import argparse
import importlib
import shutil
import sys
from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
OUT = ROOT / "etc" / "tutor"
LEGACY = ROOT / "tutor"
WORK = SRC / ".build"
SKIP_DIRS = {"lib", "templates", "assets", "fonts", ".build", "engine", "tests", "content", "themes", "validators"}

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tutor_src.engine.builder import build_book  # noqa: E402
from tutor_src.lib.html import TUTOR_BASE, page, redirect_page, write  # noqa: E402
from tutor_src.lib.theme import load_theme, screen_css  # noqa: E402
from tutor_src.lib.theme import theme_from_book, theme_style_tag  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Build tutor method books")
    parser.add_argument("--subject", help="Build one subject id, e.g. xaphoon")
    parser.add_argument("--new-subject", metavar="ID", help="Scaffold a new subject folder")
    parser.add_argument("--new-chapter", metavar="SUBJECT", help="Scaffold the next chapter for a subject")
    args = parser.parse_args()

    if args.new_subject:
        scaffold_subject(args.new_subject)
        return 0
    if args.new_chapter:
        scaffold_chapter(args.new_chapter)
        return 0

    subjects = [args.subject] if args.subject else discover_subjects()
    OUT.mkdir(parents=True, exist_ok=True)
    assets = OUT / "assets"
    assets.mkdir(exist_ok=True)
    compiled = screen_css(load_theme())
    (SRC / "assets").mkdir(exist_ok=True)
    (SRC / "assets" / "tutor.css").write_text(compiled, encoding="utf-8")
    (assets / "tutor.css").write_text(compiled, encoding="utf-8")
    shutil.copyfile(SRC / "engine" / "metronome.js", assets / "metronome.js")
    shutil.copyfile(SRC / "engine" / "breath.js", assets / "breath.js")

    built = []
    for subject in subjects:
        built.append(build_subject(subject))
    write_hub(discover_books())
    write_legacy_redirects()
    print("Built:", ", ".join(built) if built else "(no subjects)")
    print("Hub: /etc/tutor/")
    return 0


def subject_src(subject: str) -> Path:
    content = SRC / "content" / subject
    if (content / "book.yaml").exists():
        return content
    return SRC / subject


def discover_subjects() -> list[str]:
    ids: list[str] = []
    content = SRC / "content"
    if content.exists():
        for path in sorted(content.iterdir()):
            if path.is_dir() and (path / "book.yaml").exists():
                ids.append(path.name)
    for path in sorted(SRC.iterdir()):
        if path.is_dir() and path.name not in SKIP_DIRS and (path / "book.yaml").exists():
            if path.name not in ids:
                ids.append(path.name)
    return ids


def discover_books() -> list[dict]:
    books = []
    for subject in discover_subjects():
        books.append(yaml.safe_load((subject_src(subject) / "book.yaml").read_text(encoding="utf-8")))
    return books


def build_subject(subject: str) -> str:
    src = subject_src(subject)
    if not (src / "book.yaml").exists():
        raise SystemExit(
            f"No book.yaml for {subject}. Scaffold the subject with --new-subject {subject}."
        )
    work = WORK / subject
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    build_book(subject, OUT, work)
    return subject


def write_hub(books: list[dict]) -> None:
    cards = []
    theme_bits = []
    for book in books:
        theme = theme_from_book(book)
        theme_bits.append(theme_style_tag(theme))
        chapter_count = len(book.get("chapters") or [])
        planned_count = len(book.get("planned") or [])
        planned = f'<span class="chip planned">{planned_count} planned</span>' if planned_count else ""
        cards.append(
            f"""
            <article class="subject-card">
              <span class="kicker">{escape(book.get("audience") or book.get("level") or "Tutor book")}</span>
              <h2><a href="{TUTOR_BASE}/{escape(book["id"])}/">{escape(book["title"])}</a></h2>
              <p>{escape(book.get("subtitle", ""))}</p>
              <div class="meta-row">
                <span class="chip">{chapter_count} chapters</span>
                {planned}
                <span class="chip slate">{escape(book.get("instrument", ""))}</span>
              </div>
              <div class="btn-row">
                <a class="btn" href="{TUTOR_BASE}/{escape(book["id"])}/">Open the book</a>
                <a class="btn secondary" href="{TUTOR_BASE}/{escape(book["id"])}/{escape(book["pdf_name"])}">PDF</a>
              </div>
            </article>
            """
        )
    body = f"""
    <header class="hero">
      <span class="kicker">Learning books</span>
      <h1>Tutor</h1>
      <p class="lead">Short method books with a contents page, phone-readable chapters, and one compiled PDF. Each subject can carry its own palette.</p>
    </header>
    <div class="grid">
      {''.join(cards) if cards else '<p>No books yet.</p>'}
      <article class="subject-card">
        <span class="kicker">practice</span>
        <h2><a href="{TUTOR_BASE}/flashcards/">Flashcards</a></h2>
        <p>Anki-style spaced repetition saved in this browser.</p>
        <div class="btn-row">
          <a class="btn" href="{TUTOR_BASE}/flashcards/">Open flashcards</a>
        </div>
      </article>
    </div>
    """
    html = page(
        title="Tutor · Rohan Prasad",
        description="Learning books and short courses.",
        body=body,
        css_href=f"{TUTOR_BASE}/assets/tutor.css",
        canonical="https://www.rohanprasad.org/etc/tutor/",
        extra_head=theme_bits[0] if theme_bits else "",
    )
    write(OUT / "index.html", html)


def write_legacy_redirects() -> None:
    """Keep previously shared /tutor/ URLs working after the move to /etc/tutor/."""
    LEGACY.mkdir(parents=True, exist_ok=True)
    # Drop old published book files; redirects replace them. Keep nothing stale.
    for path in list(LEGACY.rglob("*")):
        if path.is_file() and path.name != ".gitkeep":
            path.unlink()
    for path in sorted(LEGACY.rglob("*"), reverse=True):
        if path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass
    targets = [OUT / "index.html"]
    if OUT.exists():
        targets.extend(p for p in OUT.rglob("*") if p.is_file())
    for src in targets:
        rel = src.relative_to(OUT).as_posix()
        if rel == "index.html":
            dest = f"{TUTOR_BASE}/"
            legacy_path = LEGACY / "index.html"
        elif rel.endswith("/index.html"):
            dest = f"{TUTOR_BASE}/{rel[: -len('index.html')]}"
            legacy_path = LEGACY / rel
        else:
            dest = f"{TUTOR_BASE}/{rel}"
            legacy_path = LEGACY / rel
        canonical = f"https://www.rohanprasad.org{dest}"
        if src.suffix.lower() == ".html":
            write(legacy_path, redirect_page(dest=dest, canonical=canonical))
        else:
            legacy_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, legacy_path)


def scaffold_subject(subject_id: str) -> None:
    dest = SRC / "content" / subject_id
    if dest.exists():
        raise SystemExit(f"{dest} already exists")
    (dest / "chapters").mkdir(parents=True)
    replacements = {"SUBJECT_ID": subject_id, "CHAPTER_NUMBER": "1", "CHAPTER_ID": "chapter-1"}
    (dest / "book.yaml").write_text(_fill(SRC / "templates" / "book.yaml", replacements), encoding="utf-8")
    (dest / "chapters" / "01-chapter-1.md").write_text(
        _fill(SRC / "templates" / "chapter.md", replacements),
        encoding="utf-8",
    )
    print(f"Created tutor_src/content/{subject_id}/")
    print("Edit the chapter file, then run:")
    print(f"  python3 tutor_src/build.py --subject {subject_id}")


def scaffold_chapter(subject_id: str) -> None:
    book_path = subject_src(subject_id) / "book.yaml"
    if not book_path.exists():
        raise SystemExit(f"No book.yaml for {subject_id}")
    book = yaml.safe_load(book_path.read_text(encoding="utf-8"))
    numbers = [int(ch["number"]) for ch in book.get("chapters", [])]
    nxt = (max(numbers) if numbers else 0) + 1
    chapter_id = f"chapter-{nxt}"
    filename = f"{nxt:02d}-chapter-{nxt}.md"
    chapter_path = book_path.parent / "chapters" / filename
    chapter_path.parent.mkdir(parents=True, exist_ok=True)
    chapter_path.write_text(
        _fill(
            SRC / "templates" / "chapter.md",
            {
                "SUBJECT_ID": subject_id,
                "CHAPTER_NUMBER": str(nxt),
                "CHAPTER_ID": chapter_id,
            },
        ),
        encoding="utf-8",
    )
    book.setdefault("chapters", []).append(
        {
            "id": chapter_id,
            "number": nxt,
            "title": f"Chapter {nxt}",
            "file": f"chapters/{filename}",
        }
    )
    book_path.write_text(
        yaml.safe_dump(book, sort_keys=False, allow_unicode=True, default_flow_style=False),
        encoding="utf-8",
    )
    print(f"Added {chapter_path.relative_to(ROOT)}")
    print("Edit that chapter file, then rebuild the book and PDF:")
    print(f"  python3 tutor_src/build.py --subject {subject_id}")


def _fill(path: Path, replacements: dict[str, str]) -> str:
    text = path.read_text(encoding="utf-8")
    for key, value in replacements.items():
        text = text.replace(key, value)
    return text


if __name__ == "__main__":
    raise SystemExit(main())

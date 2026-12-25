#!/usr/bin/env python3
"""Build tutor books and the /tutor/ hub.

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
OUT = ROOT / "tutor"
WORK = SRC / ".build"
SKIP_DIRS = {"lib", "templates", "assets", "fonts", ".build"}

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tutor_src.lib.html import page, write  # noqa: E402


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
    shutil.copyfile(SRC / "assets" / "tutor.css", assets / "tutor.css")

    built = []
    for subject in subjects:
        built.append(build_subject(subject))
    write_hub(discover_books())
    print("Built:", ", ".join(built) if built else "(no subjects)")
    print("Hub: /tutor/")
    return 0


def discover_subjects() -> list[str]:
    ids = []
    for path in sorted(SRC.iterdir()):
        if path.is_dir() and path.name not in SKIP_DIRS and (path / "book.yaml").exists():
            ids.append(path.name)
    return ids


def discover_books() -> list[dict]:
    books = []
    for subject in discover_subjects():
        books.append(yaml.safe_load((SRC / subject / "book.yaml").read_text(encoding="utf-8")))
    return books


def build_subject(subject: str) -> str:
    module_name = f"tutor_src.{subject}.build_subject"
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as exc:
        raise SystemExit(
            f"No builder at tutor_src/{subject}/build_subject.py. "
            f"Scaffold the subject with --new-subject {subject}."
        ) from exc
    work = WORK / subject
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    module.build(OUT, work)
    return subject


def write_hub(books: list[dict]) -> None:
    cards = []
    for book in books:
        cards.append(
            f"""
            <article class="card">
              <h2><a href="/tutor/{escape(book["id"])}/">{escape(book["title"])}</a></h2>
              <p>{escape(book.get("subtitle", ""))}</p>
              <p class="note">{escape(book.get("instrument", book.get("level", "")))}</p>
              <div class="btn-row">
                <a class="btn" href="/tutor/{escape(book["id"])}/">Open the book</a>
                <a class="btn" href="/tutor/{escape(book["id"])}/{escape(book["pdf_name"])}" style="background:#1a120c">PDF</a>
              </div>
            </article>
            """
        )
    body = f"""
    <h1>Tutor</h1>
    <p class="lede">Learning books and short courses. Each book has a contents page, chapter pages you can read on a phone, and one compiled PDF.</p>
    <div class="grid">
      {''.join(cards) if cards else '<p>No books yet.</p>'}
    </div>
    """
    html = page(
        title="Tutor · Rohan Prasad",
        description="Learning books and short courses, starting with Standard C Xaphoon.",
        body=body,
        css_href="/tutor/assets/tutor.css",
        canonical="https://www.rohanprasad.org/tutor/",
    )
    write(OUT / "index.html", html)


def scaffold_subject(subject_id: str) -> None:
    dest = SRC / subject_id
    if dest.exists():
        raise SystemExit(f"{dest} already exists")
    (dest / "chapters").mkdir(parents=True)
    (dest / "__init__.py").write_text("", encoding="utf-8")
    replacements = {"SUBJECT_ID": subject_id, "CHAPTER_NUMBER": "1", "CHAPTER_ID": "chapter-1"}
    (dest / "book.yaml").write_text(_fill(SRC / "templates" / "book.yaml", replacements), encoding="utf-8")
    (dest / "chapters" / "chapter-1.yaml").write_text(
        _fill(SRC / "templates" / "chapter.yaml", replacements),
        encoding="utf-8",
    )
    (dest / "build_subject.py").write_text(
        _fill(SRC / "templates" / "build_subject.py", replacements),
        encoding="utf-8",
    )
    print(f"Created tutor_src/{subject_id}/")
    print("Edit the chapter file, then run:")
    print(f"  python3 tutor_src/build.py --subject {subject_id}")


def scaffold_chapter(subject_id: str) -> None:
    book_path = SRC / subject_id / "book.yaml"
    if not book_path.exists():
        raise SystemExit(f"No book.yaml for {subject_id}")
    book = yaml.safe_load(book_path.read_text(encoding="utf-8"))
    numbers = [int(ch["number"]) for ch in book.get("chapters", [])]
    nxt = (max(numbers) if numbers else 0) + 1
    chapter_id = f"chapter-{nxt}"
    chapter_path = SRC / subject_id / "chapters" / f"{chapter_id}.yaml"
    chapter_path.parent.mkdir(parents=True, exist_ok=True)
    chapter_path.write_text(
        _fill(
            SRC / "templates" / "chapter.yaml",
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
            "file": f"chapters/{chapter_id}.yaml",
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

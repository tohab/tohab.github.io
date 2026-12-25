#!/usr/bin/env python3
"""Validate tutor fingerings, ABC ranges, beats, chords, and published links."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tutor_src.lib.abc import CHORD_RE, parse_abc, validate_tune  # noqa: E402
from tutor_src.xaphoon.chapter1_content import CHAPTER as CHAPTER_1  # noqa: E402
from tutor_src.xaphoon.chapter2_content import CHAPTER as CHAPTER_2  # noqa: E402
from tutor_src.xaphoon.chapter3_content import CHAPTER as CHAPTER_3  # noqa: E402
from tutor_src.xaphoon.fingerings import FINGERINGS, assert_verified, pattern_for  # noqa: E402

FINGERING_RE = re.compile(r"(?<![0-9A-Za-z|])([1-9|\-]{9})(?![0-9A-Za-z|])")
VERIFIED = set(FINGERINGS.values())


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if tag == "a" and data.get("href"):
            self.links.append(data["href"])
        if tag in {"img", "link", "script"}:
            href = data.get("src") or data.get("href")
            if href:
                self.links.append(href)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate tutor books")
    parser.add_argument("--subject", default="xaphoon")
    args = parser.parse_args()
    errors: list[str] = []
    if args.subject == "xaphoon":
        errors.extend(validate_xaphoon())
    errors.extend(validate_links(ROOT / "tutor"))
    if errors:
        print(f"FAIL {len(errors)} problem(s)")
        for error in errors:
            print(" -", error)
        return 1
    print("OK fingerings, ABC ranges, beats, chords, and internal links")
    return 0


def validate_xaphoon() -> list[str]:
    errors: list[str] = []
    try:
        assert_verified()
    except AssertionError as exc:
        errors.append(f"fingering chart assertion failed: {exc}")
    for chapter in (CHAPTER_1, CHAPTER_2, CHAPTER_3):
        errors.extend(_validate_chapter(chapter))
    published = ROOT / "tutor" / "xaphoon"
    if published.exists():
        for path in published.rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            for code in FINGERING_RE.findall(text):
                if code not in VERIFIED:
                    errors.append(f"{path.relative_to(ROOT)}: unverified fingering {code}")
    return errors


def _validate_chapter(chapter: dict) -> list[str]:
    errors: list[str] = []
    label = chapter["id"]
    blob = str(chapter)
    for code in FINGERING_RE.findall(blob):
        if code not in VERIFIED:
            errors.append(f"{label}: unverified fingering {code}")
    for block in chapter.get("blocks") or []:
        if block.get("type") == "cards":
            for item in block.get("notes") or []:
                note = item["note"]
                try:
                    pattern_for(note)
                except KeyError:
                    errors.append(f"{label}: no fingering for card {note}")
        if block.get("type") != "score":
            continue
        try:
            tune = parse_abc(block["abc"])
        except Exception as exc:
            errors.append(f"{label}/{block.get('slug')}: ABC parse failed: {exc}")
            continue
        for chord in tune.chords:
            if not CHORD_RE.match(chord):
                errors.append(f"{label}/{block.get('slug')}: bad chord {chord}")
        errors.extend(
            validate_tune(
                tune,
                low=chapter["range_low"],
                high=chapter["range_high"],
                label=f"{label}/{block['slug']}",
            )
        )
    return errors


def validate_links(tutor_root: Path) -> list[str]:
    errors: list[str] = []
    if not tutor_root.exists():
        return ["tutor/ has not been built yet"]
    for path in tutor_root.rglob("*.html"):
        parser = LinkParser()
        parser.feed(path.read_text(encoding="utf-8"))
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target = _resolve(path, href, tutor_root)
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: missing {href}")
    return errors


def _resolve(page: Path, href: str, tutor_root: Path) -> Path | None:
    parsed = urlparse(href)
    raw = unquote(parsed.path)
    if not raw:
        return None
    if raw.startswith("/tutor/"):
        target = tutor_root / raw[len("/tutor/") :]
    elif raw.startswith("/"):
        return None
    else:
        target = (page.parent / raw).resolve()
    if target.is_dir() or raw.endswith("/"):
        target = target / "index.html"
    return target


if __name__ == "__main__":
    raise SystemExit(main())

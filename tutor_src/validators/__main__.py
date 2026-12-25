#!/usr/bin/env python3
"""Validate tutor content, themes, metronome metadata, and published links."""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tutor_src"
PUBLISHED = ROOT / "etc" / "tutor"
LEGACY = ROOT / "tutor"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tutor_src.engine.errors import ContentError  # noqa: E402
from tutor_src.engine.builder import load_plugin  # noqa: E402
from tutor_src.engine.directives import default_registry  # noqa: E402
from tutor_src.engine.parser import parse_chapter  # noqa: E402
from tutor_src.engine.rhythm import register_rhythm_directives  # noqa: E402
from tutor_src.engine.score_meta import ALLOWED_SUBDIVISION, BPM_MAX, BPM_MIN  # noqa: E402
from tutor_src.lib.abc import CHORD_RE, parse_abc, validate_tune  # noqa: E402

CONTENT_ID_RE = re.compile(r"#(?:chapter-\d+|transfer|seal|tone|practice|songs)\b")
HTML_RE = re.compile(r"</?[A-Za-z][^>]*>")
STYLE_RE = re.compile(r"style\s*=", re.IGNORECASE)
FINGERING_RE = re.compile(r"(?<![0-9A-Za-z|])([1-9|\-]{9})(?![0-9A-Za-z|])")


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
    parser.add_argument("--subject", help="Validate one subject id")
    args = parser.parse_args()
    errors: list[str] = []
    subjects = [args.subject] if args.subject else discover_subjects()
    for subject in subjects:
        errors.extend(validate_subject(subject))
    errors.extend(validate_theme())
    errors.extend(validate_links(PUBLISHED, prefix="/etc/tutor/"))
    errors.extend(validate_links(LEGACY, prefix="/tutor/", allow_redirects=True))
    if errors:
        print(f"FAIL {len(errors)} problem(s)")
        for error in errors:
            print(" -", error)
        return 1
    print("OK schema, directives, ABC, fingerings, metronome, theme CSS, and internal links")
    return 0


def discover_subjects() -> list[str]:
    content = SRC / "content"
    return sorted(path.name for path in content.iterdir() if path.is_dir() and (path / "book.yaml").exists())


def validate_subject(subject: str) -> list[str]:
    errors: list[str] = []
    src = SRC / "content" / subject
    book_path = src / "book.yaml"
    if not book_path.exists():
        return [f"{subject}: missing book.yaml"]
    import yaml

    book = yaml.safe_load(book_path.read_text(encoding="utf-8"))
    fingerings = load_fingerings(src)
    for meta in book.get("chapters") or []:
        path = src / meta["file"]
        if not path.exists():
            errors.append(f"{subject}: missing chapter file {meta['file']}")
            continue
        raw = path.read_text(encoding="utf-8")
        if HTML_RE.search(_without_fences(raw)):
            errors.append(f"{path.relative_to(ROOT)}: raw HTML is not allowed")
        if STYLE_RE.search(raw):
            errors.append(f"{path.relative_to(ROOT)}: style= is not allowed")
        registry = default_registry()
        plugin = load_plugin(subject)
        if plugin and hasattr(plugin, "register_directives"):
            plugin.register_directives(registry)
        try:
            chapter = parse_chapter(path, registry=registry)
        except ContentError as exc:
            errors.append(str(exc))
            continue
        errors.extend(validate_chapter(chapter, fingerings))
    if subject == "xaphoon":
        try:
            from tutor_src.content.xaphoon.fingerings import assert_verified

            assert_verified()
        except Exception as exc:
            errors.append(f"xaphoon fingerings: {exc}")
    return errors


def load_fingerings(src: Path) -> set[str]:
    data = src / "data" / "fingerings.yaml"
    if not data.exists():
        return set()
    import yaml

    payload = yaml.safe_load(data.read_text(encoding="utf-8")) or {}
    return set((payload.get("patterns") or {}).values())


def validate_chapter(chapter: dict, verified: set[str]) -> list[str]:
    errors: list[str] = []
    label = chapter.get("id", "chapter")
    blob = str(chapter)
    if verified:
        for code in FINGERING_RE.findall(blob):
            if code not in verified:
                errors.append(f"{label}: unverified fingering {code}")
    for block in chapter.get("blocks") or []:
        if block.get("type") == "cards" and verified:
            from tutor_src.content.xaphoon.fingerings import pattern_for

            for item in block.get("notes") or []:
                try:
                    pattern_for(item["note"])
                except Exception:
                    errors.append(f"{label}: no fingering for card {item.get('note')}")
        if block.get("type") == "tubs":
            rows = block.get("rows") or []
            widths = {len(row.get("cells") or []) for row in rows}
            if len(widths) > 1:
                errors.append(f"{label}: TUBS rows have unequal cell counts")
            continue
        if block.get("type") == "listen" and block.get("items"):
            for item in block.get("items") or []:
                url = item.get("url") or ""
                if "youtube.com/watch" not in url:
                    errors.append(f"{label}: listen URL is not YouTube: {url}")
            continue
        if block.get("type") != "score":
            continue
        errors.extend(validate_metronome(block, label))
        try:
            tune = parse_abc(block["abc"])
        except Exception as exc:
            errors.append(f"{label}/{block.get('slug')}: ABC parse failed: {exc}")
            continue
        tunes = []
        if tune.voices:
            for voice in tune.voices:
                clone = parse_abc(block["abc"])
                clone.bars = voice.bars
                clone.voices = []
                tunes.append((voice.name, clone))
        else:
            tunes.append((block.get("slug"), tune))
        for voice_label, voice_tune in tunes:
            for chord in voice_tune.chords:
                if not CHORD_RE.match(chord):
                    errors.append(f"{label}/{block.get('slug')}: bad chord {chord}")
            if _looks_like_note(chapter.get("range_low")) and _looks_like_note(chapter.get("range_high")):
                errors.extend(
                    validate_tune(
                        voice_tune,
                        low=chapter["range_low"],
                        high=chapter["range_high"],
                        label=f"{label}/{block['slug']}/{voice_label}",
                    )
                )
            elif voice_tune.percussion or tune.voices:
                errors.extend(_validate_bar_totals(voice_tune, f"{label}/{block['slug']}/{voice_label}"))
    return errors


def _registry_for(subject: str):
    registry = default_registry()
    plugin = load_plugin(subject)
    if plugin and hasattr(plugin, "register_directives"):
        plugin.register_directives(registry)
    elif plugin and hasattr(plugin, "directive_registry"):
        return plugin.directive_registry()
    return registry


def _without_fences(text: str) -> str:
    kept = []
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            kept.append(line)
    return "\n".join(kept)


def _looks_like_note(value: Any) -> bool:
    return bool(value) and bool(re.fullmatch(r"[A-G][#b]?-?\d+", str(value).strip()))


def _validate_bar_totals(tune, label: str) -> list[str]:
    from fractions import Fraction

    errors: list[str] = []
    try:
        num, den = tune.meter.split("/")
        expected = Fraction(int(num), int(den)) * 4
    except Exception:
        return [f"{label}: invalid meter {tune.meter!r}"]
    for index, bar in enumerate(tune.bars, start=1):
        total = sum((n.duration for n in bar), Fraction(0))
        if total != expected:
            errors.append(f"{label}: bar {index} has {total} beats, expected {expected}")
    return errors


def validate_metronome(block: dict, label: str) -> list[str]:
    errors: list[str] = []
    meta = block.get("metronome") or {}
    slug = block.get("slug")
    if not meta:
        errors.append(f"{label}/{slug}: score is missing metronome metadata")
        return errors
    if meta.get("enabled"):
        bpm = meta.get("bpm")
        if not isinstance(bpm, int) or not (BPM_MIN <= bpm <= BPM_MAX):
            errors.append(f"{label}/{slug}: metronome bpm {bpm!r} is invalid")
        meter = meta.get("meter") or ""
        if not re.fullmatch(r"\d+/\d+", str(meter)):
            errors.append(f"{label}/{slug}: metronome meter {meter!r} is invalid")
        sub = meta.get("subdivision")
        if sub not in ALLOWED_SUBDIVISION:
            errors.append(f"{label}/{slug}: metronome subdivision {sub!r} is invalid")
    return errors


def validate_theme() -> list[str]:
    errors: list[str] = []
    themes = SRC / "themes"
    for css in themes.rglob("*.css"):
        text = css.read_text(encoding="utf-8")
        if CONTENT_ID_RE.search(text):
            errors.append(f"{css.relative_to(ROOT)}: theme CSS must not target content IDs")
    return errors


def validate_links(root: Path, *, prefix: str, allow_redirects: bool = False) -> list[str]:
    errors: list[str] = []
    if not root.exists():
        return [f"{root.relative_to(ROOT)} has not been built yet"]
    for path in root.rglob("*.html"):
        parser = LinkParser()
        parser.feed(path.read_text(encoding="utf-8"))
        if allow_redirects and "http-equiv=\"refresh\"" not in path.read_text(encoding="utf-8") and path.name == "index.html":
            # Legacy pages should redirect.
            if "Redirecting to Tutor" not in path.read_text(encoding="utf-8"):
                errors.append(f"{path.relative_to(ROOT)}: expected a redirect page")
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "#", "data:")):
                continue
            target = resolve(path, href, root, prefix)
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: missing {href}")
    return errors


def resolve(page: Path, href: str, root: Path, prefix: str) -> Path | None:
    parsed = urlparse(href)
    raw = unquote(parsed.path)
    if not raw:
        return None
    if raw.startswith(prefix):
        target = root / raw[len(prefix) :]
    elif raw.startswith("/etc/tutor/"):
        target = PUBLISHED / raw[len("/etc/tutor/") :]
    elif raw.startswith("/tutor/"):
        target = LEGACY / raw[len("/tutor/") :]
    elif raw.startswith("/"):
        # Site chrome links such as /blog/ are outside the tutor publish tree.
        return None
    else:
        target = (page.parent / raw).resolve()
    if target.is_dir() or raw.endswith("/"):
        target = target / "index.html"
    return target


if __name__ == "__main__":
    raise SystemExit(main())

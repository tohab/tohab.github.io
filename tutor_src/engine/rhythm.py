"""Reusable :::tubs, :::notation, and :::listen directives for rhythm books."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from tutor_src.engine.directives import DirectiveContext, DirectiveRegistry
from tutor_src.engine.errors import ContentError
from tutor_src.engine.score_meta import metronome_from_score

YOUTUBE_RE = re.compile(r"https?://(?:www\.)?youtube\.com/watch\?v=[\w-]+")
LISTEN_ITEM_RE = re.compile(
    r'^-\s+\*\*"(?P<title>.+?)"\*\*\s+·\s+channel:\s+\*\*(?P<channel>.+?)\*\*\s+·\s+(?P<url>https?://\S+)\s*$'
)
LISTEN_NOTE_RE = re.compile(r"^-\s+(Why|Do):\s+(.*)$")
FENCE_OPEN_RE = re.compile(r"^```(\w+)?\s*$")


def register_rhythm_directives(registry: DirectiveRegistry) -> DirectiveRegistry:
    registry.register("tubs", _tubs, block_type="tubs")
    registry.register("notation", _notation, block_type="score")
    registry.register("listen", _listen, block_type="listen")
    return registry


def _tubs(ctx: DirectiveContext) -> dict[str, Any]:
    caption, grid = _split_fenced_body(ctx, expected="text")
    rows = _parse_tubs_grid(grid, ctx)
    pulses = ctx.attrs.get("pulses")
    pulse_count = int(pulses) if pulses and str(pulses).isdigit() else max((len(row["cells"]) for row in rows), default=0)
    block: dict[str, Any] = {
        "type": "tubs",
        "title": ctx.attrs.get("title") or "TUBS grid",
        "pulses": pulse_count,
        "rows": rows,
        "grid": grid,
    }
    if caption:
        block["caption"] = caption
    return block


def _notation(ctx: DirectiveContext) -> dict[str, Any]:
    title = ctx.attrs.get("title")
    if not title:
        raise ContentError(":::notation needs title=", path=ctx.path, line=ctx.line)
    notes, abc = _split_fenced_body(ctx, expected="abc")
    if not abc.strip():
        raise ContentError(":::notation needs a fenced ```abc block", path=ctx.path, line=ctx.line)
    digest = hashlib.sha1(f"{title}\n{abc}".encode("utf-8")).hexdigest()[:10]
    slug = ctx.attrs.get("slug") or f"notation-{digest}"
    attrs = dict(ctx.attrs)
    metronome = metronome_from_score(abc, attrs, path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {
        "type": "score",
        "slug": slug,
        "title": title,
        "abc": abc if abc.endswith("\n") else abc + "\n",
        "swing": False,
        "metronome": metronome,
        "clef": "percussion",
    }
    if notes:
        block["notes"] = notes
    if ctx.attrs.get("meter"):
        block["meter"] = ctx.attrs["meter"]
    return block


def _listen(ctx: DirectiveContext) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    notes: list[str] = []
    current: dict[str, Any] | None = None
    for raw in ctx.body.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped:
            continue
        item_match = LISTEN_ITEM_RE.match(stripped)
        if item_match:
            if current:
                items.append(current)
            current = {
                "title": item_match.group("title"),
                "channel": item_match.group("channel"),
                "url": item_match.group("url").rstrip(".,;"),
                "why": "",
                "do": "",
            }
            continue
        note_match = LISTEN_NOTE_RE.match(stripped)
        if note_match and current is not None:
            key = "why" if note_match.group(1) == "Why" else "do"
            current[key] = note_match.group(2).strip()
            continue
        if current is not None and (stripped.startswith("No timestamps") or not stripped.startswith("- ")):
            notes.append(stripped)
            continue
        if stripped.startswith("- "):
            raise ContentError(f"could not parse listen line {stripped!r}", path=ctx.path, line=ctx.line)
        notes.append(stripped)
    if current:
        items.append(current)
    if not items:
        raise ContentError(":::listen needs at least one YouTube item", path=ctx.path, line=ctx.line)
    for item in items:
        if not YOUTUBE_RE.search(item["url"]):
            raise ContentError(f":::listen URL is not a YouTube watch link: {item['url']}", path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {
        "type": "listen",
        "title": ctx.attrs.get("title") or "Listening",
        "items": items,
    }
    if notes:
        block["notes"] = notes
    return block


def _split_fenced_body(ctx: DirectiveContext, *, expected: str) -> tuple[str, str]:
    lines = ctx.body.splitlines()
    fence_lines: list[str] = []
    caption_lines: list[str] = []
    in_fence = False
    saw_fence = False
    fence_lang = ""
    for raw in lines:
        stripped = raw.strip()
        open_match = FENCE_OPEN_RE.match(stripped)
        if open_match and not in_fence:
            in_fence = True
            fence_lang = (open_match.group(1) or "").lower()
            if fence_lang and fence_lang != expected:
                raise ContentError(
                    f":::{ctx.name} fences must be ```{expected}, got ```{fence_lang}",
                    path=ctx.path,
                    line=ctx.line,
                )
            continue
        if stripped.startswith("```") and in_fence:
            in_fence = False
            saw_fence = True
            continue
        if in_fence:
            fence_lines.append(raw)
        else:
            caption_lines.append(raw)
    if in_fence:
        raise ContentError(f":::{ctx.name} fence is not closed", path=ctx.path, line=ctx.line)
    if not saw_fence:
        raise ContentError(f":::{ctx.name} needs a fenced ```{expected} block", path=ctx.path, line=ctx.line)
    body = "\n".join(fence_lines).rstrip() + ("\n" if fence_lines else "")
    caption = "\n".join(caption_lines).strip()
    return caption, body


def _parse_tubs_grid(grid: str, ctx: DirectiveContext) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    expected = None
    for raw in grid.splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        if ":" not in line:
            raise ContentError(f"TUBS row needs a label: {line!r}", path=ctx.path, line=ctx.line)
        label, rest = line.rsplit(":", 1)
        cells = rest.split()
        if expected is None:
            expected = len(cells)
        elif len(cells) != expected:
            raise ContentError(
                f"TUBS row {label.strip()!r} has {len(cells)} cells, expected {expected}",
                path=ctx.path,
                line=ctx.line,
            )
        rows.append({"label": label.strip(), "cells": cells, "header": label.strip().lower() == "pulse"})
    if not rows:
        raise ContentError(":::tubs grid is empty", path=ctx.path, line=ctx.line)
    return rows

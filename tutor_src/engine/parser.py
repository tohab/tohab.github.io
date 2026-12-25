"""Parse Markdown chapters with YAML frontmatter and ::: directives into the block AST."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from tutor_src.engine.directives import DirectiveContext, DirectiveRegistry, default_registry
from tutor_src.engine.errors import ContentError

FRONTMATTER_KEYS = (
    "id",
    "number",
    "title",
    "kicker",
    "range",
    "range_low",
    "range_high",
    "workout",
    "focus",
    "lead",
    "sections",
)
HEADING_ID_RE = re.compile(r"^(#{2,3})\s+(.*?)(?:\s+\{#([A-Za-z0-9_-]+)\})?\s*$")
DIRECTIVE_OPEN_RE = re.compile(r"^:::([A-Za-z][A-Za-z0-9_]*)\s*(.*)$")
ATTR_RE = re.compile(
    r"""([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|(\S+))"""
)
HTML_RE = re.compile(r"</?[A-Za-z][^>]*>")
STYLE_RE = re.compile(r"style\s*=", re.IGNORECASE)
FENCE_RE = re.compile(r"^```")


def parse_chapter(path: Path, *, registry: DirectiveRegistry | None = None) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    return parse_chapter_text(text, path=str(path), registry=registry)


def parse_chapter_text(
    text: str,
    *,
    path: str | None = None,
    registry: DirectiveRegistry | None = None,
) -> dict[str, Any]:
    registry = registry or default_registry()
    meta, body, body_start = _split_frontmatter(text, path=path)
    chapter = _normalize_frontmatter(meta, path=path)
    blocks = _parse_body(body, path=path, registry=registry, line_offset=body_start)
    chapter["blocks"] = blocks
    if not chapter.get("sections"):
        chapter["sections"] = [
            (block["id"], block["text"])
            for block in blocks
            if block.get("type") == "h2" and block.get("id")
        ]
    return chapter


def _split_frontmatter(text: str, *, path: str | None) -> tuple[dict[str, Any], str, int]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ContentError("chapter must start with YAML frontmatter", path=path, line=1)
    end = None
    for index, line in enumerate(lines[1:], start=2):
        if line.strip() == "---":
            end = index
            break
    if end is None:
        raise ContentError("frontmatter is not closed with ---", path=path, line=1)
    raw = "\n".join(lines[1 : end - 1])
    try:
        meta = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        raise ContentError(f"invalid YAML frontmatter: {exc}", path=path, line=1) from exc
    if not isinstance(meta, dict):
        raise ContentError("frontmatter must be a mapping", path=path, line=1)
    body = "\n".join(lines[end:])
    return meta, body, end + 1


def _normalize_frontmatter(meta: dict[str, Any], *, path: str | None) -> dict[str, Any]:
    missing = [key for key in FRONTMATTER_KEYS if key not in meta]
    if missing:
        raise ContentError(f"frontmatter missing {', '.join(missing)}", path=path, line=1)
    chapter = {key: meta[key] for key in FRONTMATTER_KEYS}
    chapter["number"] = int(chapter["number"])
    chapter["sections"] = _normalize_sections(chapter["sections"], path=path)
    for key, value in meta.items():
        if key not in chapter:
            chapter[key] = value
    return chapter


def _normalize_sections(raw: Any, *, path: str | None) -> list[tuple[str, str]]:
    if raw in (None, ""):
        return []
    if not isinstance(raw, list):
        raise ContentError("sections must be a list", path=path, line=1)
    sections: list[tuple[str, str]] = []
    for item in raw:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            sections.append((str(item[0]), str(item[1])))
        elif isinstance(item, dict) and "id" in item:
            sections.append((str(item["id"]), str(item.get("label") or item.get("title") or item["id"])))
        else:
            raise ContentError(f"invalid section entry {item!r}", path=path, line=1)
    return sections


def _parse_body(
    body: str,
    *,
    path: str | None,
    registry: DirectiveRegistry,
    line_offset: int,
) -> list[dict[str, Any]]:
    lines = body.splitlines()
    blocks: list[dict[str, Any]] = []
    paragraph: list[str] = []
    index = 0

    def flush_paragraph() -> None:
        if paragraph:
            text = " ".join(part.strip() for part in paragraph).strip()
            if text:
                blocks.append({"type": "prose", "text": text})
            paragraph.clear()

    while index < len(lines):
        raw = lines[index]
        line_no = line_offset + index
        stripped = raw.strip()
        _reject_unsafe(stripped, path=path, line_no=line_no, in_fence=False)

        if not stripped:
            flush_paragraph()
            index += 1
            continue

        if stripped == ":::":
            raise ContentError("unexpected ::: closer", path=path, line=line_no)

        open_match = DIRECTIVE_OPEN_RE.match(stripped)
        if open_match:
            flush_paragraph()
            name = open_match.group(1).lower()
            attrs = _parse_attrs(open_match.group(2), path=path, line=line_no)
            body_lines, next_index = _read_directive(lines, index + 1, path=path, line_offset=line_offset)
            ctx = DirectiveContext(
                name=name,
                attrs=attrs,
                body="\n".join(body_lines),
                path=path,
                line=line_no,
            )
            blocks.append(registry.handle(ctx))
            index = next_index
            continue

        heading = HEADING_ID_RE.match(stripped)
        if heading:
            flush_paragraph()
            marks, title, sid = heading.group(1), heading.group(2).strip(), heading.group(3)
            if marks == "##":
                block: dict[str, Any] = {"type": "h2", "text": title}
                if sid:
                    block["id"] = sid
                blocks.append(block)
            else:
                blocks.append({"type": "h3", "text": title})
            index += 1
            continue

        if FENCE_RE.match(stripped):
            raise ContentError("fenced code is only allowed inside :::score as ```abc", path=path, line=line_no)

        paragraph.append(stripped)
        index += 1

    flush_paragraph()
    _assign_section_ids(blocks)
    return blocks


def _read_directive(
    lines: list[str],
    start: int,
    *,
    path: str | None,
    line_offset: int,
) -> tuple[list[str], int]:
    body: list[str] = []
    index = start
    in_fence = False
    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        line_no = line_offset + index
        if FENCE_RE.match(stripped):
            in_fence = not in_fence
            body.append(raw)
            index += 1
            continue
        if not in_fence:
            _reject_unsafe(stripped, path=path, line_no=line_no, in_fence=False)
            if stripped == ":::":
                return body, index + 1
            if DIRECTIVE_OPEN_RE.match(stripped):
                raise ContentError("nested directives are not supported", path=path, line=line_no)
        body.append(raw)
        index += 1
    raise ContentError("directive is not closed with :::", path=path, line=line_offset + start - 1)


def _parse_attrs(raw: str, *, path: str | None, line: int) -> dict[str, str]:
    text = raw.strip()
    if not text:
        return {}
    attrs: dict[str, str] = {}
    pos = 0
    while pos < len(text):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            break
        match = ATTR_RE.match(text, pos)
        if not match:
            raise ContentError(f"could not parse directive attributes in {raw!r}", path=path, line=line)
        key = match.group(1)
        value = match.group(2) if match.group(2) is not None else match.group(3)
        if value is None:
            value = match.group(4)
        attrs[key] = value
        pos = match.end()
    return attrs


def _reject_unsafe(line: str, *, path: str | None, line_no: int, in_fence: bool) -> None:
    if in_fence or not line:
        return
    if STYLE_RE.search(line):
        raise ContentError("style= is not allowed in chapter content", path=path, line=line_no)
    if HTML_RE.search(line):
        raise ContentError("raw HTML is not allowed in chapter content", path=path, line=line_no)


def _assign_section_ids(blocks: list[dict[str, Any]]) -> None:
    used = {block.get("id") for block in blocks if block.get("id")}
    for block in blocks:
        if block.get("type") != "h2" or block.get("id"):
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", block["text"].lower()).strip("-") or "section"
        candidate = slug
        n = 2
        while candidate in used:
            candidate = f"{slug}-{n}"
            n += 1
        block["id"] = candidate
        used.add(candidate)

"""Directive registry. Subjects may register new ::: names without changing themes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

import re

from tutor_src.engine.errors import ContentError
from tutor_src.engine.score_meta import metronome_from_score

Handler = Callable[["DirectiveContext"], dict[str, Any]]


@dataclass
class DirectiveContext:
    name: str
    attrs: dict[str, str]
    body: str
    path: str | None = None
    line: int | None = None
    extras: dict[str, Any] = field(default_factory=dict)


class DirectiveRegistry:
    """Maps ::: names to handlers that emit block-AST dicts."""

    def __init__(self) -> None:
        self._handlers: dict[str, Handler] = {}
        self._block_types: dict[str, str] = {}

    def register(self, name: str, handler: Handler, *, block_type: str | None = None) -> None:
        key = name.strip().lower()
        if not key:
            raise ValueError("directive name is required")
        self._handlers[key] = handler
        self._block_types[key] = block_type or key

    def known(self) -> set[str]:
        return set(self._handlers)

    def block_type(self, name: str) -> str:
        return self._block_types[name]

    def handle(self, ctx: DirectiveContext) -> dict[str, Any]:
        handler = self._handlers.get(ctx.name)
        if handler is None:
            raise ContentError(f"unknown directive :::{ctx.name}", path=ctx.path, line=ctx.line)
        block = handler(ctx)
        if "type" not in block:
            block["type"] = self._block_types.get(ctx.name, ctx.name)
        return block

    def copy(self) -> "DirectiveRegistry":
        clone = DirectiveRegistry()
        clone._handlers = dict(self._handlers)
        clone._block_types = dict(self._block_types)
        return clone


def _require_body(ctx: DirectiveContext) -> str:
    text = ctx.body.strip()
    if not text:
        raise ContentError(f":::{ctx.name} needs body text", path=ctx.path, line=ctx.line)
    return text


def _callout(kind: str) -> Handler:
    def handle(ctx: DirectiveContext) -> dict[str, Any]:
        body = _require_body(ctx)
        block: dict[str, Any] = {"type": kind, "text": body}
        if ctx.attrs.get("title"):
            block["title"] = ctx.attrs["title"]
        items = _list_items(body)
        if items is not None:
            block["text"] = items
        return block

    return handle


def _list_items(body: str) -> list[str] | None:
    lines = [line.rstrip() for line in body.splitlines() if line.strip()]
    if lines and all(line.lstrip().startswith("- ") for line in lines):
        return [line.lstrip()[2:].strip() for line in lines]
    return None


def _pull_quote(ctx: DirectiveContext) -> dict[str, Any]:
    return {"type": "pull_quote", "text": _require_body(ctx)}


def _cards(ctx: DirectiveContext) -> dict[str, Any]:
    notes = _parse_card_notes(ctx)
    if not notes:
        raise ContentError(":::cards needs one or more notes", path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {"type": "cards", "notes": notes}
    if str(ctx.attrs.get("from_previous", "")).lower() in {"true", "yes", "1"}:
        block["from_previous"] = True
    return block


def _parse_card_notes(ctx: DirectiveContext) -> list[dict[str, Any]]:
    notes: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for raw in ctx.body.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("- "):
            if current:
                notes.append(current)
            current = _card_item(line[2:].strip(), ctx)
            continue
        if current is None:
            current = _card_item(line, ctx)
            continue
        if ":" in line:
            key, value = line.split(":", 1)
            current[key.strip()] = _unquote(value.strip())
            continue
        raise ContentError(f"could not parse card line {line!r}", path=ctx.path, line=ctx.line)
    if current:
        notes.append(current)
    for item in notes:
        if "note" not in item:
            raise ContentError("each card needs a note", path=ctx.path, line=ctx.line)
    return notes


def _card_item(text: str, ctx: DirectiveContext) -> dict[str, Any]:
    if text.startswith("note:"):
        return {"note": _unquote(text.split(":", 1)[1].strip())}
    if "|" in text:
        parts = [part.strip() for part in text.split("|")]
        item: dict[str, Any] = {"note": parts[0]}
        if len(parts) > 1 and parts[1]:
            item["caption"] = parts[1]
        for extra in parts[2:]:
            if extra.startswith("from="):
                item["from"] = extra.split("=", 1)[1].strip()
            elif extra:
                raise ContentError(f"unknown card field {extra!r}", path=ctx.path, line=ctx.line)
        return item
    bits = text.split()
    if not bits:
        raise ContentError("empty card entry", path=ctx.path, line=ctx.line)
    item = {"note": bits[0]}
    if len(bits) > 1:
        item["caption"] = " ".join(bits[1:])
    return item


def _fingering(ctx: DirectiveContext) -> dict[str, Any]:
    note = ctx.attrs.get("note")
    body = ctx.body.strip()
    if not note and body:
        note = body.splitlines()[0].strip()
    if not note:
        raise ContentError(":::fingering needs note=", path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {"type": "fingering", "note": note}
    if ctx.attrs.get("caption"):
        block["caption"] = ctx.attrs["caption"]
    if str(ctx.attrs.get("numbered", "")).lower() in {"true", "yes", "1"}:
        block["numbered"] = True
    return block


def _score(ctx: DirectiveContext) -> dict[str, Any]:
    slug = ctx.attrs.get("slug")
    title = ctx.attrs.get("title")
    if not slug or not title:
        raise ContentError(":::score needs slug= and title=", path=ctx.path, line=ctx.line)
    notes, abc = _split_score_body(ctx)
    swing = str(ctx.attrs.get("swing", "")).lower() in {"true", "yes", "1"}
    attrs = dict(ctx.attrs)
    attrs["swing"] = swing
    metronome = metronome_from_score(abc, attrs, path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {
        "type": "score",
        "slug": slug,
        "title": title,
        "abc": abc,
        "swing": swing,
        "metronome": metronome,
    }
    if notes:
        block["notes"] = notes
    return block


def _split_score_body(ctx: DirectiveContext) -> tuple[str, str]:
    lines = ctx.body.splitlines()
    abc_lines: list[str] = []
    note_lines: list[str] = []
    in_fence = False
    fence_lang = ""
    saw_abc = False
    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("```"):
            if not in_fence:
                in_fence = True
                fence_lang = stripped[3:].strip().lower()
                if fence_lang and fence_lang != "abc":
                    raise ContentError(
                        f":::score fences must be ```abc, got ```{fence_lang}",
                        path=ctx.path,
                        line=ctx.line,
                    )
                continue
            in_fence = False
            saw_abc = True
            continue
        if in_fence:
            abc_lines.append(raw)
        else:
            note_lines.append(raw)
    if in_fence:
        raise ContentError(":::score ABC fence is not closed", path=ctx.path, line=ctx.line)
    abc = "\n".join(abc_lines).strip() + ("\n" if abc_lines else "")
    if not saw_abc or not abc.strip():
        raise ContentError(":::score needs a fenced ```abc block", path=ctx.path, line=ctx.line)
    notes = "\n".join(note_lines).strip()
    return notes, abc


def _practice(ctx: DirectiveContext) -> dict[str, Any]:
    title = ctx.attrs.get("title") or "Practice workout"
    tempos: list[str] = []
    items: list[str] = []
    extras: list[str] = []
    note = ""
    for raw in ctx.body.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.lower().startswith("tempos:"):
            tempos = [part.strip() for part in line.split(":", 1)[1].split("|") if part.strip()]
            continue
        if line.lower().startswith("note:"):
            note = line.split(":", 1)[1].strip()
            continue
        if line.startswith("- "):
            items.append(line[2:].strip())
            continue
        numbered = re.match(r"^\d+[.)]\s+(.*)$", line)
        if numbered:
            items.append(numbered.group(1).strip())
            continue
        extras.append(line)
    if not items:
        raise ContentError(":::practice needs checklist items", path=ctx.path, line=ctx.line)
    block: dict[str, Any] = {"type": "practice", "title": title, "items": items}
    if ctx.attrs.get("minutes"):
        block["minutes"] = ctx.attrs["minutes"]
    if extras:
        extra_text = " ".join(extras)
        note = f"{note} {extra_text}".strip() if note else extra_text
    if tempos:
        block["tempos"] = tempos
    if note:
        block["note"] = note
    return block


def _exit_check(ctx: DirectiveContext) -> dict[str, Any]:
    items = _list_items(ctx.body)
    if not items:
        # Allow plain lines as items.
        items = [line.strip() for line in ctx.body.splitlines() if line.strip()]
    if not items:
        raise ContentError(":::exit_check needs items", path=ctx.path, line=ctx.line)
    return {"type": "exit_check", "items": items}


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def default_registry() -> DirectiveRegistry:
    registry = DirectiveRegistry()
    registry.register("tip", _callout("tip"))
    registry.register("trap", _callout("trap"), block_type="trap")
    registry.register("check", _callout("check"))
    registry.register("try_this", _callout("try_this"))
    registry.register("shelf", _callout("shelf"))
    registry.register("pull_quote", _pull_quote)
    registry.register("cards", _cards)
    registry.register("fingering", _fingering)
    registry.register("score", _score)
    registry.register("practice", _practice)
    registry.register("exit_check", _exit_check)
    from tutor_src.engine.interactive_directives import register_general_directives

    register_general_directives(registry)
    return registry

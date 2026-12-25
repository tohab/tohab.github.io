"""Reusable warning, challenge, breath, and listen directives."""

from __future__ import annotations

from typing import Any

from tutor_src.engine.directives import DirectiveContext, DirectiveRegistry, _require_body


BREATH_ATTRS = (
    "title",
    "pattern",
    "phases",
    "duration_min",
    "cycles",
    "rounds",
    "breaths",
    "breaths_per_min",
    "rate",
    "rest_s",
    "mode",
    "depth",
    "recovery_hold_s",
)


def register_course_directives(registry: DirectiveRegistry) -> None:
    registry.register("warning", _warning, block_type="warning")
    registry.register("challenge", _challenge, block_type="challenge")
    registry.register("breath", _breath, block_type="breath")
    registry.register("listen", _listen, block_type="listen")


def _warning(ctx: DirectiveContext) -> dict[str, Any]:
    block: dict[str, Any] = {"type": "warning", "text": _require_body(ctx)}
    if ctx.attrs.get("title"):
        block["title"] = ctx.attrs["title"]
    return block


def _challenge(ctx: DirectiveContext) -> dict[str, Any]:
    block: dict[str, Any] = {"type": "challenge", "text": _require_body(ctx)}
    if ctx.attrs.get("title"):
        block["title"] = ctx.attrs["title"]
    if ctx.attrs.get("minutes"):
        block["minutes"] = ctx.attrs["minutes"]
    return block


def _listen(ctx: DirectiveContext) -> dict[str, Any]:
    block: dict[str, Any] = {"type": "listen", "text": _require_body(ctx)}
    if ctx.attrs.get("title"):
        block["title"] = ctx.attrs["title"]
    return block


def _breath(ctx: DirectiveContext) -> dict[str, Any]:
    body = ctx.body.strip()
    block: dict[str, Any] = {
        "type": "breath",
        "title": ctx.attrs.get("title") or "Breath pacer",
        "text": body,
        "attrs": {key: ctx.attrs[key] for key in BREATH_ATTRS if ctx.attrs.get(key)},
    }
    for key in BREATH_ATTRS:
        if ctx.attrs.get(key):
            block[key] = ctx.attrs[key]
    if not block.get("pattern") and not body:
        block["pattern"] = "natural"
    return block

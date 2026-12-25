"""Theme tokens for tutor books. Each subject can override these in book.yaml."""

from __future__ import annotations

from html import escape

DEFAULT_THEME = {
    "ink": "#1D2421",
    "muted": "#52605B",
    "paper": "#FAF6EE",
    "paper_deep": "#F3ECE0",
    "card": "#FFFCF7",
    "line": "#E2D6C4",
    "primary": "#1B5E54",
    "primary_tint": "#E6F2EF",
    "primary_dark": "#134840",
    "amber": "#B36A14",
    "amber_tint": "#FDF3E3",
    "terracotta": "#A6412B",
    "terracotta_tint": "#FBEEEA",
    "slate": "#345075",
    "slate_tint": "#ECF1F7",
    "white": "#FFFFFF",
}


def theme_from_book(book: dict | None) -> dict[str, str]:
    theme = dict(DEFAULT_THEME)
    raw = (book or {}).get("theme") or {}
    for key, value in raw.items():
        if key in theme and isinstance(value, str) and value.startswith("#"):
            theme[key] = value
    return theme


def theme_style_tag(theme: dict[str, str]) -> str:
    rules = "; ".join(f"--{key.replace('_', '-')}: {escape(value)}" for key, value in theme.items())
    return f"<style>:root {{ {rules}; }}</style>"


def css_variables(theme: dict[str, str]) -> str:
    return "\n".join(f"  --{key.replace('_', '-')}: {value};" for key, value in theme.items())

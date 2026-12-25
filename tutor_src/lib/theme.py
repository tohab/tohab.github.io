"""Load a tutor theme pack: tokens, screen CSS, print CSS, and cover templates."""

from __future__ import annotations

from html import escape
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
THEMES = ROOT / "tutor_src" / "themes"
FONTS = ROOT / "tutor_src" / "fonts"
DEFAULT_THEME_NAME = "site-apricot"


def theme_name_from_book(book: dict | None) -> str:
    raw = (book or {}).get("theme")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    if isinstance(raw, dict) and raw.get("name"):
        return str(raw["name"])
    return DEFAULT_THEME_NAME


def load_theme(name: str | None = None) -> dict:
    theme_id = name or DEFAULT_THEME_NAME
    folder = THEMES / theme_id
    if not folder.exists():
        raise FileNotFoundError(f"Unknown theme {theme_id}")
    tokens = yaml.safe_load((folder / "tokens.yaml").read_text(encoding="utf-8"))
    tokens["_dir"] = folder
    tokens["_id"] = theme_id
    return tokens


def theme_from_book(book: dict | None) -> dict:
    return load_theme(theme_name_from_book(book))


def _vars(mapping: dict[str, str], prefix: str = "") -> str:
    lines = []
    for key, value in mapping.items():
        if key.startswith("_") or isinstance(value, (dict, list)):
            continue
        lines.append(f"  --{prefix}{key.replace('_', '-')}: {value};")
    return "\n".join(lines)


def screen_css(theme: dict) -> str:
    folder: Path = theme["_dir"]
    light = dict(theme["light"])
    dark = dict(theme["dark"])
    fonts = theme.get("fonts") or {}
    light["font_serif"] = fonts.get("serif", "serif")
    light["font_sans"] = fonts.get("sans", "sans-serif")
    dark["font_serif"] = light["font_serif"]
    dark["font_sans"] = light["font_sans"]
    body = (folder / "screen.css").read_text(encoding="utf-8")
    return (
        ":root {\n"
        + _vars(light)
        + "\n}\n"
        + "@media (prefers-color-scheme: dark) {\n  :root:not([data-theme=\"light\"]) {\n"
        + _vars(dark)
        + "\n  }\n}\n"
        + "html[data-theme=\"dark\"] {\n"
        + _vars(dark)
        + "\n}\n"
        + body
    )


def print_css(theme: dict, *, book_title: str) -> str:
    folder: Path = theme["_dir"]
    pdf = dict(theme["pdf"])
    files = (theme.get("fonts") or {}).get("files") or {}
    css = (folder / "print.css").read_text(encoding="utf-8")
    replacements = {
        "FONT_REG": (FONTS / files.get("serif_regular", "LibreBaskerville-Regular.ttf")).as_uri(),
        "FONT_BOLD": (FONTS / files.get("serif_bold", "LibreBaskerville-Bold.ttf")).as_uri(),
        "FONT_ITALIC": (FONTS / files.get("serif_italic", "LibreBaskerville-Italic.ttf")).as_uri(),
        "FONT_SANS": (FONTS / files.get("sans_regular", "SourceSans3-Regular.ttf")).as_uri(),
        "FONT_SANS_BOLD": (FONTS / files.get("sans_bold", "SourceSans3-Bold.ttf")).as_uri(),
        "BOOK_TITLE": '"' + book_title.replace('"', '\\"') + '"',
    }
    for key, value in replacements.items():
        css = css.replace(key, value)
    return ":root {\n" + _vars(pdf) + "\n}\n" + css


def cover_motif(theme: dict) -> str:
    folder: Path = theme["_dir"]
    svg = (folder / "cover.svg").read_text(encoding="utf-8")
    pdf = theme["pdf"]
    diagram = theme.get("diagram") or {}
    mapping = {
        "ACCENT_SOFT": pdf.get("accent_soft", pdf.get("accent")),
        "THEME": pdf.get("theme"),
        "HIGHLIGHT": pdf.get("highlight"),
        "BAMBOO": diagram.get("bamboo_mid", pdf.get("accent")),
        "INK": pdf.get("text"),
        "PAPER": pdf.get("paper"),
    }
    for key, value in mapping.items():
        svg = svg.replace(key, str(value))
    return svg


def render_cover(theme: dict, values: dict[str, str]) -> str:
    folder: Path = theme["_dir"]
    html = (folder / "cover.html").read_text(encoding="utf-8")
    payload = dict(values)
    payload["motif"] = cover_motif(theme)
    for key, value in payload.items():
        html = html.replace("{{" + key + "}}", value)
    return html


def diagram_palette(theme: dict) -> dict[str, str]:
    return dict(theme.get("diagram") or {})


def theme_style_tag(theme: dict | None = None) -> str:
    # Tokens now live in the compiled stylesheet.
    return ""


def css_variables(theme: dict[str, str]) -> str:
    return _vars(theme)

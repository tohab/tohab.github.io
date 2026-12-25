"""Print CSS for the compiled method-book PDF, loaded from the active theme."""

from __future__ import annotations

from tutor_src.lib.theme import load_theme, print_css


def pdf_css_for(theme: dict | None = None, *, book_title: str = "Tutor") -> str:
    return print_css(theme or load_theme(), book_title=book_title)


# Back-compat for older imports; builder now calls pdf_css_for.
PDF_CSS = ""

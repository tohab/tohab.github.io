"""Builder for SUBJECT_ID. Chapter pages and the compiled PDF come from book.yaml."""

from __future__ import annotations

from pathlib import Path

from tutor_src.lib.generic_book import build_generic

SRC = Path(__file__).resolve().parent


def build(out_root: Path, workdir: Path) -> dict:
    return build_generic(SRC, out_root, workdir)

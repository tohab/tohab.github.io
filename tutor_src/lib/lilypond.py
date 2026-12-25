"""Render publication-quality music notation with LilyPond."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


LILYPOND_HEADER = r"""
\version "2.24.3"
\paper {
  indent = 0
  ragged-right = ##f
  paper-width = 170\mm
  top-margin = 2\mm
  bottom-margin = 2\mm
  left-margin = 2\mm
  right-margin = 2\mm
  print-page-number = ##f
  oddHeaderMarkup = ##f
  evenHeaderMarkup = ##f
  oddFooterMarkup = ##f
  evenFooterMarkup = ##f
}
\layout {
  \context {
    \Score
    \omit BarNumber
  }
}
"""


def render_lilypond(source: str, dest_svg: Path, workdir: Path) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    stem = dest_svg.stem
    ly_path = workdir / f"{stem}.ly"
    ly_path.write_text(LILYPOND_HEADER + "\n" + source, encoding="utf-8")
    subprocess.run(
        ["lilypond", "-dcrop", "-dbackend=eps", "-dno-point-and-click", "-o", str(workdir / stem), str(ly_path)],
        check=True,
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    cropped_pdf = workdir / f"{stem}.cropped.pdf"
    if not cropped_pdf.exists():
        # Some LilyPond builds emit .pdf after crop when eps is requested.
        cropped_pdf = workdir / f"{stem}.pdf"
    svg_tmp = workdir / f"{stem}.svg"
    subprocess.run(
        ["pdftocairo", "-svg", str(cropped_pdf), str(svg_tmp)],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    dest_svg.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(svg_tmp, dest_svg)
    return dest_svg


def score(music: str, *, title: str | None = None, composer: str | None = None) -> str:
    header = "\\header {\n  tagline = ##f\n"
    if title:
        header += f'  title = "{title}"\n'
    if composer:
        header += f'  composer = "{composer}"\n'
    header += "}\n"
    return header + "\\score {\n" + music + "\n  \\layout { }\n}\n"

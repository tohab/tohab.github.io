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
  ragged-last = ##t
  paper-width = 168\mm
  top-margin = 3\mm
  bottom-margin = 3\mm
  left-margin = 3\mm
  right-margin = 3\mm
  print-page-number = ##f
  oddHeaderMarkup = ##f
  evenHeaderMarkup = ##f
  oddFooterMarkup = ##f
  evenFooterMarkup = ##f
  system-system-spacing.basic-distance = #14
  markup-system-spacing.basic-distance = #8
}
\layout {
  \context {
    \Score
    \omit BarNumber
    \override SpacingSpanner.base-shortest-duration = #(ly:make-moment 1/16)
    \override SpacingSpanner.uniform-stretching = ##t
    \override RehearsalMark.font-size = #1
    \override ChordName.font-size = #0
  }
  \context {
    \ChordNames
    \override ChordName.font-size = #0
    chordChanges = ##t
  }
}
"""


def render_lilypond(source: str, dest_svg: Path, workdir: Path) -> Path:
    workdir.mkdir(parents=True, exist_ok=True)
    stem = dest_svg.stem
    ly_path = workdir / f"{stem}.ly"
    ly_path.write_text(LILYPOND_HEADER + "\n" + source, encoding="utf-8")
    result = subprocess.run(
        ["lilypond", "-dcrop", "-dbackend=eps", "-dno-point-and-click", "-o", str(workdir / stem), str(ly_path)],
        cwd=workdir,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"LilyPond failed for {stem}:\n{result.stderr[-2000:]}")
    cropped_pdf = workdir / f"{stem}.cropped.pdf"
    if not cropped_pdf.exists():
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
    return header + music

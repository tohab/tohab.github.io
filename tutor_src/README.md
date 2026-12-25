# Tutor books

Source for the learning books published at [rohanprasad.org/tutor/](https://www.rohanprasad.org/tutor/).

Generated HTML, SVG, and PDF are written to `tutor/` and committed so GitHub Pages can publish them without LilyPond.

## Build

Needs Python 3, PyYAML, WeasyPrint, LilyPond, and Poppler (`pdftocairo`).

```bash
python3 tutor_src/build.py
python3 tutor_src/build.py --subject xaphoon
python3 tutor_src/validate.py --subject xaphoon
```

Then commit the updated `tutor/` tree.

## Theme tokens

Each `book.yaml` may define a `theme` map. Tokens become CSS variables, so a later subject such as chess or Tamil can keep the same components and change only the palette.

| Token | Xaphoon value | Role |
| --- | --- | --- |
| `ink` / `muted` | `#1D2421` / `#52605B` | Headings, body, secondary text |
| `paper` / `paper_deep` | `#FAF6EE` / `#F3ECE0` | Page ground |
| `primary` / `primary_tint` | `#1B5E54` / `#E6F2EF` | Chapter accents, tips, nav |
| `amber` / `amber_tint` | `#B36A14` / `#FDF3E3` | Saxophonist-trap boxes |
| `terracotta` / `terracotta_tint` | `#A6412B` / `#FBEEEA` | Seal and intonation checks |
| `slate` / `slate_tint` | `#345075` / `#ECF1F7` | Try-this, practice, exit check |

## Chapter blocks

YAML chapters, and the Xaphoon Python chapter files, can use these block types:

- `tip`, `sax_trap`, `check`, `try_this`, `shelf` — color-coded callouts
- `pull_quote` — bold rhythmic takeaway
- `practice` — workout card with tempo ladder and checkboxes
- `exit_check` — three-item pass/fail list
- `cards` — fingering diagrams
- `score` — ABC source, rendered with LilyPond, including `"G"` chord symbols

Inline markup: `**bold**`, `[[B4 · 12-45----]]` note pills, and raw nine-hole fingering codes.

## Fingering diagrams

`fingering_svg()` draws a bamboo tube, a large back-thumb **2**, and optional `changed_holes` highlight rings. Teaching cards pass the previous note so the ring shows which holes moved.

## Add a chapter

```bash
python3 tutor_src/build.py --new-chapter xaphoon
```

That creates `tutor_src/xaphoon/chapters/chapter-N.yaml` and lists it in `book.yaml`. Chapters 1–3 currently render from `chapter1_content.py`, `chapter2_content.py`, and `chapter3_content.py`. A later YAML-only chapter still publishes at `/tutor/xaphoon/chapter-N/`.

## Add a new subject (chess, Tamil, …)

```bash
python3 tutor_src/build.py --new-subject chess
python3 tutor_src/build.py --new-subject tamil
```

Then edit `tutor_src/<subject>/book.yaml`, including `theme`, write chapters, and rebuild.

## Published URLs

| Page | Path |
| --- | --- |
| Hub | `/tutor/` |
| Xaphoon contents | `/tutor/xaphoon/` |
| Chapter 1 | `/tutor/xaphoon/chapter-1/` |
| Chapter 2 | `/tutor/xaphoon/chapter-2/` |
| Chapter 3 | `/tutor/xaphoon/chapter-3/` |
| Full PDF | `/tutor/xaphoon/xaphoon-method-book.pdf` |

`tutor_src/` is excluded from the Jekyll build. Do not prefix published files with `_`; Jekyll skips those names.

Source Sans 3 fonts in `tutor_src/fonts/` are under the SIL Open Font License.

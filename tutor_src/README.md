# Tutor books

Source for the learning books published at [rohanprasad.org/tutor/](https://www.rohanprasad.org/tutor/).

Generated HTML, SVG, and PDF are written to `tutor/` and committed so GitHub Pages can publish them without LilyPond.

## Build

Needs Python 3, PyYAML, WeasyPrint, and LilyPond.

```bash
python3 tutor_src/build.py
python3 tutor_src/build.py --subject xaphoon
```

Then commit the updated `tutor/` tree.

## Add Chapter 2 to Xaphoon

```bash
python3 tutor_src/build.py --new-chapter xaphoon
```

That creates `tutor_src/xaphoon/chapters/chapter-2.yaml` and lists it in `tutor_src/xaphoon/book.yaml`. Write the lesson in that YAML file (`title`, `summary`, and `body`), then rebuild:

```bash
python3 tutor_src/build.py --subject xaphoon
```

The rebuild writes `/tutor/xaphoon/chapter-2/`, adds prev/next links, and recompiles the same full-book PDF at `/tutor/xaphoon/xaphoon-method-book.pdf`.

Chapter 1 stays in `tutor_src/xaphoon/chapter1_content.py` because it includes fingering cards and LilyPond scores. Later chapters can start from the YAML template; a richer builder can replace that later without changing the published URLs.

## Add a new subject (chess, Tamil, …)

```bash
python3 tutor_src/build.py --new-subject chess
python3 tutor_src/build.py --new-subject tamil
```

Then:

1. Edit `tutor_src/<subject>/book.yaml`.
2. Write chapters in `tutor_src/<subject>/chapters/`.
3. Run `python3 tutor_src/build.py --subject <subject>`.

The hub at `/tutor/` lists every folder that contains a `book.yaml`. New subjects use the shared builder in `tutor_src/templates/build_subject.py`, which emits the contents page, chapter pages, and one compiled PDF.

## Published URLs

| Page | Path |
| --- | --- |
| Hub | `/tutor/` |
| Xaphoon contents | `/tutor/xaphoon/` |
| Chapter 1 | `/tutor/xaphoon/chapter-1/` |
| Full PDF | `/tutor/xaphoon/xaphoon-method-book.pdf` |

`tutor_src/` is excluded from the Jekyll build. Do not prefix published files with `_`; Jekyll skips those names.

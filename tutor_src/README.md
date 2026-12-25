# Tutor books

Source for the learning books published at [rohanprasad.org/etc/tutor/](https://www.rohanprasad.org/etc/tutor/).

Generated HTML, SVG, and PDF are written to `etc/tutor/` and committed so GitHub Pages can publish them without LilyPond. Old `/tutor/` URLs redirect there.

## Build

Needs Python 3, PyYAML, WeasyPrint, and LilyPond.

```bash
python3 tutor_src/build.py
python3 -m tutor_src.validators
```

Authors write Markdown under `tutor_src/content/`. See `tutor_src/content/README.md`.

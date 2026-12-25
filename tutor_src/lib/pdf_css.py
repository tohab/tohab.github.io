"""Print CSS for the compiled method-book PDF."""

PDF_CSS = r"""
@font-face { font-family: "Libre Baskerville"; src: url("FONT_REG") format("truetype"); font-weight: 400; }
@font-face { font-family: "Libre Baskerville"; src: url("FONT_BOLD") format("truetype"); font-weight: 700; }
@font-face { font-family: "Libre Baskerville"; src: url("FONT_ITALIC") format("truetype"); font-style: italic; }
@font-face { font-family: "Source Sans 3"; src: url("FONT_SANS") format("truetype"); font-weight: 400; }
@font-face { font-family: "Source Sans 3"; src: url("FONT_SANS_BOLD") format("truetype"); font-weight: 700; }
@page {
  size: letter;
  margin: 0.62in 0.58in 0.62in 0.58in;
  @top-left {
    content: string(book-title);
    font-family: "Source Sans 3", sans-serif;
    font-size: 8.5pt;
    color: #1B5E54;
    letter-spacing: 0.04em;
  }
  @top-right {
    content: string(chapter-title);
    font-family: "Source Sans 3", sans-serif;
    font-size: 8.5pt;
    color: #52605B;
  }
  @bottom-center {
    content: counter(page);
    font-family: "Source Sans 3", sans-serif;
    font-size: 9pt;
    color: #1B5E54;
  }
}
@page :first {
  margin: 0.45in;
  @top-left { content: none; }
  @top-right { content: none; }
  @bottom-center { content: none; }
}
@page front {
  @top-left { content: string(book-title); }
  @top-right { content: "Front matter"; }
}
html, body {
  font-family: "Libre Baskerville", "Times New Roman", serif;
  color: #1D2421;
  font-size: 10.2pt;
  line-height: 1.38;
  string-set: book-title "Standard C Xaphoon";
}
h1 { font-size: 20pt; margin: 0 0 7pt; line-height: 1.15; }
h2 { font-size: 12.5pt; margin: 9pt 0 4pt; }
h3 { font-size: 11pt; margin: 7pt 0 3pt; }
p, li { margin: 0 0 5pt; }
.cover {
  page: first;
  page-break-after: always;
  min-height: 9.4in;
  background: #F3ECE0;
  padding: 0.35in 0.3in 0.3in;
  position: relative;
}
.cover-motif { width: 100%; height: 2.3in; }
.cover .kicker {
  font-family: "Source Sans 3", sans-serif;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #1B5E54;
  background: transparent;
  font-size: 9.5pt;
  font-weight: 700;
  padding: 0;
}
.cover h1 { font-size: 32pt; margin: 8pt 0 4pt; }
.cover .subtitle { font-size: 13pt; color: #52605B; }
.cover .edition { margin-top: 10pt; color: #B36A14; font-family: "Source Sans 3", sans-serif; font-weight: 700; }
.cover .toc-on-cover { margin-top: 16pt; text-align: left; }
.cover .toc-on-cover h2 { color: #1B5E54; }
.front { page: front; page-break-after: always; }
.chapter { page-break-before: always; }
.chapter h1.chapter-title { string-set: chapter-title content(); }
.hero {
  background: #E6F2EF;
  border-left: 5pt solid #1B5E54;
  padding: 8pt 10pt 8pt 12pt;
  margin: 0 0 8pt;
  position: relative;
}
.hero-num {
  position: absolute;
  right: 6pt;
  top: -2pt;
  font-family: "Source Sans 3", sans-serif;
  font-size: 36pt;
  font-weight: 700;
  color: #1B5E54;
  opacity: 0.16;
}
.kicker, .chip, .callout-label, .caption-badge, .tempo-ladder span {
  font-family: "Source Sans 3", sans-serif;
}
.kicker {
  display: inline-block;
  background: #1B5E54;
  color: white;
  border-radius: 10pt;
  padding: 1pt 7pt;
  font-size: 8pt;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}
.chip {
  display: inline-block;
  background: #E6F2EF;
  color: #134840;
  border-radius: 8pt;
  padding: 1pt 6pt;
  font-size: 8pt;
  font-weight: 700;
  margin-right: 3pt;
}
.callout, .practice, .exit-check, .mini-cards, .score, .pull-quote, .hero, table.chart, .mini-card {
  break-inside: avoid;
  page-break-inside: avoid;
}
.callout {
  border-radius: 6pt;
  padding: 6pt 8pt;
  margin: 6pt 0;
  border-left: 4pt solid #1B5E54;
}
.callout-label { font-size: 7.6pt; font-weight: 700; letter-spacing: 0.07em; text-transform: uppercase; margin-bottom: 2pt; }
.callout-label svg {
  display: inline-block;
  width: 9pt;
  height: 9pt;
  margin-right: 5pt;
  vertical-align: -1.5pt;
}
.callout-label span { vertical-align: middle; }
.callout.tip { background: #E6F2EF; border-left-color: #1B5E54; }
.callout.tip .callout-label { color: #134840; }
.callout.sax_trap { background: #FDF3E3; border-left-color: #B36A14; }
.callout.sax_trap .callout-label { color: #7a470c; }
.callout.check { background: #FBEEEA; border-left-color: #A6412B; }
.callout.check .callout-label { color: #A6412B; }
.callout.try_this, .callout.shelf { background: #ECF1F7; border-left-color: #345075; }
.callout.try_this .callout-label, .callout.shelf .callout-label { color: #345075; }
.pull-quote {
  border-left: 4pt solid #B36A14;
  background: #FDF3E3;
  padding: 6pt 8pt;
  margin: 7pt 0;
  font-style: italic;
  font-weight: 700;
  font-size: 11pt;
}
.note-pill, .fingering {
  font-family: "Source Sans 3", sans-serif;
  font-size: 8.4pt;
  font-weight: 700;
  background: #E6F2EF;
  color: #134840;
  padding: 0 3pt;
}
.fingering { background: #F3ECE0; color: #1D2421; }
table.chart { width: 100%; border-collapse: collapse; margin: 3pt 0 6pt; }
table.chart td { width: 16.66%; text-align: center; vertical-align: top; padding: 2pt 1pt 4pt; }
table.chart img { width: 46px; height: auto; }
table.chart .name { font-size: 8.5pt; font-weight: 700; }
table.chart .code { font-size: 6.6pt; color: #52605B; white-space: nowrap; }
table.upper td { width: 14.28%; }
table.upper img { width: 64px; }
.mini-cards { margin: 4pt 0 7pt; }
.mini-card { display: inline-block; width: 96px; text-align: center; vertical-align: top; margin: 0 2pt 4pt 0; }
.mini-card img { width: 62px; }
.mini-card .code { font-size: 6pt; white-space: nowrap; letter-spacing: -0.02em; }
.score-hint { display: none; }
.score-wrap { break-inside: avoid; page-break-inside: avoid; }
.exit-check { break-after: avoid; page-break-after: avoid; }
.practice { break-before: avoid; page-break-before: avoid; }
.fingering, .note-pill {
  white-space: nowrap;
  display: inline-block;
  padding: 0 3.5pt;
  margin: 0 1pt;
}
.caption-badge { font-size: 7pt; color: #7a470c; white-space: nowrap; }
.score { margin: 3pt 0 6pt; }
.score img { width: 100%; height: auto; }
h2, h3, h3 + p { page-break-after: avoid; }
.keep-with-song {
  break-inside: avoid;
  page-break-inside: avoid;
}
.keep-with-song h2,
.keep-with-song p,
.keep-with-song h3 {
  break-after: avoid;
  page-break-after: avoid;
}
.practice, .exit-check {
  background: #ECF1F7;
  border: 1.2pt solid #345075;
  padding: 7pt 9pt;
  margin-top: 8pt;
}
.practice h2, .exit-check h2 { color: #345075; margin-top: 0; }
.tempo-ladder span {
  display: inline-block;
  border: 0.6pt solid #345075;
  border-radius: 8pt;
  padding: 0 5pt;
  margin: 0 3pt 3pt 0;
  font-size: 8pt;
  font-weight: 700;
  color: #345075;
}
.check-row { margin: 2pt 0; }
.legend-row { margin: 4pt 0 6pt; }
.holemap { display: inline-block; vertical-align: top; width: 150px; }
.holemap img { width: 128px; }
.legend-copy { display: inline-block; vertical-align: top; width: 70%; padding-left: 8pt; }
.cite, .note, .small { font-size: 8.4pt; color: #52605B; }
.roadmap-item { margin: 0 0 7pt; }
.badge-planned {
  font-family: "Source Sans 3", sans-serif;
  font-size: 8pt;
  font-weight: 700;
  color: #52605B;
  border: 0.7pt dashed #52605B;
  padding: 0 4pt;
}
"""

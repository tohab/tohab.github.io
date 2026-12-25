"""Print CSS for the compiled method-book PDF."""

PDF_CSS = r"""
@font-face {
  font-family: "Libre Baskerville";
  src: url("FONT_REG") format("truetype");
  font-weight: 400;
}
@font-face {
  font-family: "Libre Baskerville";
  src: url("FONT_BOLD") format("truetype");
  font-weight: 700;
}
@font-face {
  font-family: "Libre Baskerville";
  src: url("FONT_ITALIC") format("truetype");
  font-style: italic;
}
@page {
  size: letter;
  margin: 0.55in 0.58in 0.62in 0.58in;
  @bottom-center {
    content: counter(page);
    font-family: "Libre Baskerville", serif;
    font-size: 9pt;
    color: #5a4636;
  }
}
@page :first { @bottom-center { content: none; } }
html, body {
  font-family: "Libre Baskerville", "Times New Roman", serif;
  color: #1a120c;
  font-size: 10.5pt;
  line-height: 1.35;
}
h1 { font-size: 22pt; margin: 0 0 8pt; }
h2 { font-size: 13pt; margin: 8pt 0 4pt; }
h3 { font-size: 11.5pt; margin: 7pt 0 3pt; }
p, li { margin: 0 0 5pt; }
.cover {
  page-break-after: always;
  padding-top: 2.1in;
  text-align: center;
}
.chapter .card { border: 0; padding: 0; }
.cover .kicker { letter-spacing: 0.16em; text-transform: uppercase; color: #b80000; font-size: 10pt; }
.cover h1 { font-size: 28pt; margin-top: 12pt; }
.toc-on-cover { margin-top: 28pt; text-align: left; display: inline-block; }
.chart-page h1 { font-size: 18pt; }
.chart-page p { font-size: 9pt; }
.chart-page { page-break-after: always; }
.chapter { page-break-before: always; }
table.chart {
  width: 100%;
  border-collapse: collapse;
  margin: 4pt 0 8pt;
}
table.chart td {
  width: 16.66%;
  text-align: center;
  vertical-align: top;
  padding: 2pt 1pt 4pt;
}
table.chart img { width: 50px; height: auto; }
.practice, .upper-block { page-break-inside: avoid; }
.upper-block { page-break-before: always; padding-top: 8pt; }
.chart-page .legend-row { margin: 4pt 0 6pt; }
table.chart .name { font-size: 9pt; font-weight: 700; }
table.chart .code { font-size: 7.6pt; color: #5a4636; }
table.upper td { width: 14.28%; }
table.upper img { width: 72px; }
.mini-cards { margin: 4pt 0 8pt; }
.mini-card { display: inline-block; width: 78px; text-align: center; vertical-align: top; margin: 0 4pt 4pt 0; }
.mini-card img { width: 60px; }
.mini-card .code { font-size: 7.5pt; }
.score { margin: 3pt 0 7pt; page-break-inside: avoid; }
.score img { width: 100%; height: auto; }
h3, h3 + p { page-break-after: avoid; }
.legend-row { margin: 4pt 0 6pt; }
.holemap { display: inline-block; vertical-align: top; width: 150px; }
.holemap img { width: 128px; }
.legend-copy { display: inline-block; vertical-align: top; width: 72%; padding-left: 8pt; }
.practice {
  border: 1.5pt solid #b80000;
  padding: 7pt 9pt;
  margin-top: 8pt;
}
.cite { font-size: 8.5pt; color: #5a4636; }
.small { font-size: 9pt; }
"""

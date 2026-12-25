"""HTML shell matching rohanprasad.org, with tutor theme tokens."""

from __future__ import annotations

from html import escape
from pathlib import Path

SITE = "https://www.rohanprasad.org"

THEME_BOOT = """
  <script>
    (function () {
      try {
        var stored = localStorage.getItem("theme");
        if (stored === "dark" || stored === "light") {
          document.documentElement.setAttribute("data-theme", stored);
        }
      } catch (err) {}
    })();
  </script>
"""

THEME_TOGGLE = """
      <button class="theme-toggle" type="button" aria-label="Toggle dark mode">Theme</button>
      <script>
        (function () {
          var btn = document.querySelector(".theme-toggle");
          if (!btn) return;
          btn.addEventListener("click", function () {
            var next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
            document.documentElement.setAttribute("data-theme", next);
            try { localStorage.setItem("theme", next); } catch (err) {}
          });
        })();
      </script>
"""


def page(
    *,
    title: str,
    description: str,
    body: str,
    css_href: str,
    canonical: str,
    extra_head: str = "",
    extra_body: str = "",
) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{escape(canonical)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css?family=Libre+Baskerville:400,400i,700|Source+Sans+3:400,600,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{escape(css_href)}">
  {THEME_BOOT}
  {extra_head}
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site-bar">
    <a class="brand" href="/">Rohan Prasad</a>
    <nav aria-label="Tutor">
      <a href="/tutor/">Tutor</a>
      {THEME_TOGGLE}
    </nav>
  </header>
  <main id="main" class="wrap">
    {body}
  </main>
  <footer class="site-foot">
    <p><a href="/">rohanprasad.org</a> · learning books</p>
  </footer>
  {extra_body}
</body>
</html>
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

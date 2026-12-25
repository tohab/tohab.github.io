"""HTML shell that reuses the rohanprasad.org navbar on standalone Tutor pages."""

from __future__ import annotations

from html import escape
from pathlib import Path

SITE = "https://www.rohanprasad.org"
TUTOR_BASE = "/etc/tutor"

SITE_NAV = """
  <header>
    <nav id="navbar" class="navbar navbar-light navbar-expand-md fixed-top" role="navigation">
      <div class="container">
        <a class="navbar-brand title font-weight-bold" href="/">Rohan Prasad</a>
        <button
          class="navbar-toggler collapsed ml-auto"
          type="button"
          data-toggle="collapse"
          data-target="#navbarNav"
          aria-controls="navbarNav"
          aria-expanded="false"
          aria-label="Toggle navigation"
        >
          <span class="sr-only">Toggle navigation</span>
          <span class="icon-bar top-bar"></span>
          <span class="icon-bar middle-bar"></span>
          <span class="icon-bar bottom-bar"></span>
        </button>
        <div class="collapse navbar-collapse text-right" id="navbarNav">
          <ul class="navbar-nav ml-auto flex-nowrap">
            <li class="nav-item"><a class="nav-link" href="/blog/">blog</a></li>
            <li class="nav-item"><a class="nav-link" href="/music/">music</a></li>
            <li class="nav-item"><a class="nav-link" href="/work/">work</a></li>
            <li class="nav-item dropdown active">
              <a
                class="nav-link dropdown-toggle"
                href="/etc/"
                id="navbarDropdown-etc"
                role="button"
                data-toggle="dropdown"
                aria-haspopup="true"
                aria-expanded="false"
              >etc.<span class="sr-only">(current)</span></a>
              <div class="dropdown-menu dropdown-menu-right" aria-labelledby="navbarDropdown-etc">
                <a class="dropdown-item" href="/etc/films/">films</a>
                <a class="dropdown-item" href="/etc/games/">games</a>
                <a class="dropdown-item active" href="/etc/tutor/">tutor</a>
              </div>
            </li>
            <li class="nav-item">
              <button id="search-toggle" type="button" title="Search">
                <span class="nav-link"><i class="ti ti-search"></i></span>
              </button>
            </li>
            <li class="nav-item toggle-container">
              <button id="light-toggle" type="button" title="Change theme">
                <span class="nav-link">
                  <i class="ti ti-moon-filled" id="light-toggle-dark"></i>
                  <i class="ti ti-sun-filled" id="light-toggle-light"></i>
                </span>
              </button>
            </li>
          </ul>
        </div>
      </div>
    </nav>
  </header>
"""

SITE_HEAD = """
  <link rel="stylesheet" href="/assets/css/bootstrap.min.css">
  <link rel="stylesheet" href="/assets/css/main.css">
  <link rel="stylesheet" href="/assets/css/jekyll-pygments-themes-github.css" media="" id="highlight_theme_light">
  <link rel="stylesheet" href="/assets/css/jekyll-pygments-themes-native.css" media="none" id="highlight_theme_dark">
  <script src="/assets/js/theme.js"></script>
  <script>initTheme();</script>
"""

SITE_SCRIPTS = """
  <script src="https://cdn.jsdelivr.net/npm/jquery@3.6.0/dist/jquery.min.js" integrity="sha256-/xUj+3OJU5yExlq6GSYGSHk7tPXikynS7ogEvDej/m4=" crossorigin="anonymous"></script>
  <script src="/assets/js/bootstrap.bundle.min.js"></script>
"""

# Public Cloudflare Web Analytics beacon (same token as the Jekyll site).
CLOUDFLARE_ANALYTICS = """  <!-- Cloudflare Web Analytics -->
  <script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{"token": "a286f0e0e98a463aacf4e251da02c72b"}'></script>
  <!-- End Cloudflare Web Analytics -->"""


def page(
    *,
    title: str,
    description: str,
    body: str,
    css_href: str,
    canonical: str,
    extra_head: str = "",
    extra_body: str = "",
    subnav: str = "",
) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{escape(canonical)}">
  {SITE_HEAD}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css?family=Libre+Baskerville:400,400i,700|Source+Sans+3:400,600,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{escape(css_href)}">
  {extra_head}
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  {SITE_NAV}
  {subnav}
  <main id="main" class="wrap">
    {body}
  </main>
  <footer class="site-foot">
    <p><a href="/">rohanprasad.org</a> · <a href="{TUTOR_BASE}/">tutor</a></p>
  </footer>
  {SITE_SCRIPTS}
  {extra_body}
{CLOUDFLARE_ANALYTICS}
</body>
</html>
"""


def redirect_page(*, dest: str, canonical: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Redirecting to Tutor</title>
  <link rel="canonical" href="{escape(canonical)}">
  <meta http-equiv="refresh" content="0; url={escape(dest)}">
  <script>location.replace({dest!r});</script>
</head>
<body>
  <p>This page moved to <a href="{escape(dest)}">{escape(dest)}</a>.</p>
</body>
</html>
"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

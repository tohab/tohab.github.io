"""Unit tests for the standalone Tutor HTML shell."""

from __future__ import annotations

import unittest

from tutor_src.lib.html import CLOUDFLARE_ANALYTICS, page, redirect_page

BEACON_TOKEN = "a286f0e0e98a463aacf4e251da02c72b"
BEACON_SCRIPT = (
    '<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
    'data-cf-beacon=\'{"token": "a286f0e0e98a463aacf4e251da02c72b"}\'></script>'
)


class HtmlShellTests(unittest.TestCase):
    def test_web_page_includes_cloudflare_beacon_once_before_body_close(self):
        html = page(
            title="Fixture",
            description="Beacon coverage",
            body="<p>Hello</p>",
            css_href="/etc/tutor/assets/tutor.css",
            canonical="https://www.rohanprasad.org/etc/tutor/",
        )
        self.assertEqual(html.count(CLOUDFLARE_ANALYTICS), 1)
        self.assertEqual(html.count(BEACON_SCRIPT), 1)
        self.assertEqual(html.count(BEACON_TOKEN), 1)
        self.assertLess(html.index(CLOUDFLARE_ANALYTICS), html.index("</body>"))

    def test_redirect_stub_omits_cloudflare_beacon(self):
        html = redirect_page(
            dest="/etc/tutor/",
            canonical="https://www.rohanprasad.org/etc/tutor/",
        )
        self.assertNotIn(BEACON_TOKEN, html)
        self.assertNotIn("cloudflareinsights.com", html)

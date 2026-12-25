"""Tests for interactive Tutor directives, widget HTML, and breath PDF stability."""

from __future__ import annotations

import unittest

from tutor_src.content.meditation.plugin import register_directives as register_meditation
from tutor_src.content.polyrhythms.plugin import register_directives as register_polyrhythms
from tutor_src.content.xaphoon.plugin import register_directives as register_xaphoon
from tutor_src.engine.course_directives import register_course_directives
from tutor_src.engine.directives import default_registry
from tutor_src.engine.errors import ContentError
from tutor_src.engine.parser import parse_chapter_text
from tutor_src.lib.chapter_render import render_block
from tutor_src.lib.components import breath_card

FRONTMATTER = """---
id: chapter-1
number: 1
title: Widget fixture
kicker: FIXTURE
range: G4–D5
range_low: G4
range_high: D5
workout: 10 min
focus: widgets
lead: Fixture lead.
sections:
  - id: start
    label: Start
---
"""

BREATH_PDF_SNAPSHOT = (
    '<section class="breath-card is-print">\n'
    '      <div class="breath-static">\n'
    "        <p><strong>Box breathing</strong></p>\n"
    "        <p>Pattern 4-4-4-4 · 4 min · 15 cycles</p>\n"
    "        <p>Inhale 4 · hold 4 · exhale 4 · hold 4.</p>\n"
    '        <p class="breath-stop">Stop if you feel dizzy, faint, or unwell. Sit or lie down. '
    "This is a practice aid, not medical care.</p>\n"
    "      </div>\n"
    "    </section>"
)

TUBS_BODY = """```text
Pulse:     1  2  3  4  5  6  7  8  9 10 11 12
Bell:      X  .  X  .  X  X  .  X  .  X  .  X
```
"""


def parse(body: str, registry=None):
    return parse_chapter_text(FRONTMATTER + body, path="fixture.md", registry=registry)


def full_registry():
    registry = default_registry()
    register_course_directives(registry)
    register_xaphoon(registry)
    register_polyrhythms(registry)
    register_meditation(registry)
    return registry


def render(block, *, for_pdf=False):
    return render_block(block, music={}, asset_prefix="assets", for_pdf=for_pdf)


def widget_print_chunk(html: str) -> str:
    start = html.find('class="widget-print"')
    if start < 0:
        return ""
    open_div = html.rfind("<div", 0, start)
    # Take from widget-print to the matching close of that div by scanning.
    i = html.find(">", start) + 1
    depth = 1
    while i < len(html) and depth:
        next_open = html.find("<div", i)
        next_close = html.find("</div>", i)
        if next_close < 0:
            break
        if next_open != -1 and next_open < next_close:
            depth += 1
            i = next_open + 4
        else:
            depth -= 1
            i = next_close + 6
            if depth == 0:
                return html[open_div:i]
    return html[start:]


class InteractiveDirectiveTests(unittest.TestCase):
    def test_takeaway_and_compare_defaults(self):
        chapter = parse(
            """
:::takeaway
Keep hole 1 down for A4.
:::

:::compare
- closed | open
:::
"""
        )
        takeaway = chapter["blocks"][0]
        compare = chapter["blocks"][1]
        self.assertEqual(takeaway["type"], "takeaway")
        self.assertEqual(takeaway["title"], "Takeaway")
        self.assertEqual(compare["type"], "compare")
        self.assertEqual(compare["left"], "A")
        self.assertEqual(compare["right"], "B")
        self.assertEqual(compare["rows"], [{"left": "closed", "right": "open"}])

    def test_xaphoon_defaults_and_verified_fingerings(self):
        chapter = parse(
            """
:::finger_explorer
:::

:::register_visual
:::

:::drone
:::
""",
            registry=full_registry(),
        )
        explorer = chapter["blocks"][0]
        visual = chapter["blocks"][1]
        drone = chapter["blocks"][2]
        self.assertEqual(explorer["title"], "Fingering explorer")
        self.assertEqual(explorer["note"], "G4")
        self.assertEqual(explorer["register"], "all")
        self.assertTrue(explorer["audio"])
        self.assertEqual(explorer["fingerings"]["A4"], "1234-----")
        self.assertEqual(explorer["fingerings"]["B4"], "12-45----")
        self.assertEqual(visual["title"], "Register and airflow")
        self.assertEqual(drone["title"], "Drone trainer")
        self.assertEqual(drone["root"], "G4")

    def test_polyrhythm_defaults(self):
        chapter = parse(
            f"""
:::tubs_player
{TUBS_BODY}:::

:::pulse_clock pattern="X . X . X X . X . X . X"
:::

:::cross_rhythm
:::
""",
            registry=full_registry(),
        )
        player = chapter["blocks"][0]
        clock = chapter["blocks"][1]
        cross = chapter["blocks"][2]
        self.assertEqual(player["type"], "tubs_player")
        self.assertEqual(player["title"], "TUBS player")
        self.assertEqual(player["bpm"], 80)
        self.assertEqual(player["pulses"], 12)
        self.assertEqual(clock["pulses"], 12)
        self.assertEqual(clock["bpm"], 80)
        self.assertEqual(len(clock["hits"]), 12)
        self.assertEqual(cross["ratio"], "3:2")
        self.assertEqual(cross["bpm"], 72)

    def test_meditation_defaults(self):
        chapter = parse(
            """
:::breath_compare
:::

:::posture
:::

:::session_builder
- Natural breath | 4 | core
- Longer sit | 15 | deeper
:::

:::safety_guide
:::
""",
            registry=full_registry(),
        )
        compare = chapter["blocks"][0]
        posture = chapter["blocks"][1]
        session = chapter["blocks"][2]
        safety = chapter["blocks"][3]
        self.assertEqual(compare["title"], "Breathing-rate explorer")
        self.assertEqual(compare["practice"], "box")
        ids = [item["id"] for item in compare["practices"]]
        self.assertEqual(ids, ["cyclic-sighing", "box", "coherence", "resonance", "ujjayi"])
        self.assertEqual(posture["title"], "Posture checkpoints")
        self.assertEqual(
            [item["id"] for item in posture["checkpoints"]],
            ["seat", "pelvis", "spine", "shoulders", "chin", "jaw", "hands"],
        )
        self.assertEqual(session["core"], 10)
        self.assertEqual(session["deeper"], 25)
        self.assertEqual(safety["title"], "Safety check")
        self.assertGreaterEqual(len(safety["questions"]), 6)

    def test_strict_validation_failures(self):
        registry = full_registry()
        with self.assertRaises(ContentError) as ratio:
            parse(":::cross_rhythm ratio=5:4\n:::\n", registry=registry)
        self.assertIn("ratio", str(ratio.exception))
        with self.assertRaises(ContentError) as pulses:
            parse(':::pulse_clock pulses=8 pattern="X . X . X . X ."\n:::\n', registry=registry)
        self.assertIn("pulses", str(pulses.exception))
        with self.assertRaises(ContentError) as unknown_attr:
            parse(":::takeaway foo=bar\nKeep going.\n:::\n")
        self.assertIn("unknown attribute", str(unknown_attr.exception))
        with self.assertRaises(ContentError) as empty:
            parse(":::takeaway\n:::\n")
        self.assertIn("body", str(empty.exception))
        with self.assertRaises(ContentError) as pipe:
            parse(":::compare\n- left only\n:::\n")
        self.assertIn("pipe", str(pipe.exception))
        with self.assertRaises(ContentError) as note:
            parse(":::finger_explorer note=H4\n:::\n", registry=registry)
        self.assertIn("unknown note", str(note.exception))
        with self.assertRaises(ContentError) as bpm:
            parse(":::drone bpm=12\n:::\n", registry=registry)
        self.assertIn("bpm", str(bpm.exception))
        with self.assertRaises(ContentError) as register:
            parse(":::finger_explorer register=middle\n:::\n", registry=registry)
        self.assertIn("register", str(register.exception))

    def test_default_registry_rejects_unknown_and_tubs(self):
        with self.assertRaises(ContentError) as unknown:
            parse(":::not_a_real_directive\nNope.\n:::\n")
        self.assertIn("unknown directive", str(unknown.exception))
        with self.assertRaises(ContentError) as tubs:
            parse(":::tubs\nbell pattern\n:::\n")
        self.assertIn("unknown directive", str(tubs.exception))
        with self.assertRaises(ContentError):
            parse(":::finger_explorer\n:::\n")
        with self.assertRaises(ContentError):
            parse(":::tubs_player\n" + TUBS_BODY + ":::\n")

    def test_existing_tubs_still_needs_plugin(self):
        registry = default_registry()
        register_polyrhythms(registry)
        chapter = parse(
            f"""
:::tubs title="Standard bell" pulses=12
{TUBS_BODY}:::
""",
            registry=registry,
        )
        self.assertEqual(chapter["blocks"][0]["type"], "tubs")
        self.assertEqual(chapter["blocks"][0]["title"], "Standard bell")

    def test_breath_pdf_snapshot_unchanged(self):
        block = {
            "type": "breath",
            "title": "Box breathing",
            "text": "Inhale 4 · hold 4 · exhale 4 · hold 4.",
            "pattern": "4-4-4-4",
            "phases": "inhale,hold_in,exhale,hold_out",
            "duration_min": "4",
            "cycles": "15",
            "attrs": {
                "title": "Box breathing",
                "pattern": "4-4-4-4",
                "phases": "inhale,hold_in,exhale,hold_out",
                "duration_min": "4",
                "cycles": "15",
            },
        }
        self.assertEqual(breath_card(block, for_pdf=True), BREATH_PDF_SNAPSHOT)
        screen = breath_card(block, for_pdf=False)
        self.assertIn("data-breath-pacer", screen)
        self.assertIn("data-breath-orb", screen)
        self.assertIn("data-breath-wave", screen)
        self.assertIn("data-breath-cycles", screen)
        self.assertIn("data-breath-chime", screen)
        self.assertIn("data-breath-pause", screen)
        self.assertIn("data-breath-reset", screen)
        self.assertIn("Stop if you feel dizzy", screen)

    def test_widget_html_print_fallback_has_no_buttons(self):
        registry = full_registry()
        samples = [
            ":::finger_explorer\n:::\n",
            ":::register_visual\n:::\n",
            ":::drone\n:::\n",
            f":::tubs_player\n{TUBS_BODY}:::\n",
            ':::pulse_clock pattern="X.X.XX.X.X.X"\n:::\n',
            ":::cross_rhythm\n:::\n",
            ":::breath_compare\n:::\n",
            ":::posture\n:::\n",
            ":::session_builder\n- Natural breath | 4 | core\n:::\n",
            ":::safety_guide\n:::\n",
        ]
        for source in samples:
            block = parse(source, registry=registry)["blocks"][0]
            html = render(block, for_pdf=False)
            self.assertIn("widget-print", html, source)
            self.assertIn("widget-live", html, source)
            printed = widget_print_chunk(html)
            self.assertTrue(printed, source)
            self.assertNotIn("<button", printed, source)
            self.assertNotIn("<input", printed, source)
            pdf = render(block, for_pdf=True)
            self.assertIn("widget-print", pdf, source)
            self.assertNotIn("<button", pdf, source)
            self.assertNotIn("widget-live", pdf, source)
            self.assertNotIn("<input", pdf, source)

    def test_finger_explorer_html_embeds_verified_codes(self):
        block = parse(":::finger_explorer\n:::\n", registry=full_registry())["blocks"][0]
        html = render(block)
        self.assertIn("1234-----", html)
        self.assertIn("12-45----", html)
        self.assertIn("data-fingerings=", html)
        self.assertIn("data-note=", html)
        self.assertIn("data-hole=", html)

    def test_safety_print_lists_questions_and_988(self):
        block = parse(":::safety_guide\n:::\n", registry=full_registry())["blocks"][0]
        pdf = render(block, for_pdf=True)
        self.assertIn("988", pdf)
        self.assertIn("dizzy", pdf.lower())
        self.assertNotIn("<button", pdf)


if __name__ == "__main__":
    unittest.main()

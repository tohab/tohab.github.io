"""Unit tests for the Markdown + directive chapter parser."""

from __future__ import annotations

import unittest

from tutor_src.engine.directives import DirectiveContext, default_registry
from tutor_src.engine.errors import ContentError
from tutor_src.engine.parser import parse_chapter_text

FRONTMATTER = """---
id: chapter-1
number: 1
title: Parser fixture
kicker: FIXTURE
range: G4–D5
range_low: G4
range_high: D5
workout: 10 min
focus: parser coverage
lead: A **short** lead.
sections:
  - id: start
    label: Start
---
"""


def parse(body: str, registry=None):
    return parse_chapter_text(FRONTMATTER + body, path="fixture.md", registry=registry)


ABC = """X:1
T:Fixture
M:4/4
L:1/4
Q:1/4=72
K:C
C D E F|
"""


class ParserTests(unittest.TestCase):
    def test_frontmatter_and_prose_headings(self):
        chapter = parse(
            """
## Start here {#start}

A paragraph with **bold** and [[G4 · 12345----]].

### A smaller heading

More prose.
"""
        )
        self.assertEqual(chapter["id"], "chapter-1")
        self.assertEqual(chapter["number"], 1)
        self.assertEqual(chapter["sections"], [("start", "Start")])
        types = [block["type"] for block in chapter["blocks"]]
        self.assertEqual(types, ["h2", "prose", "h3", "prose"])
        self.assertEqual(chapter["blocks"][0]["id"], "start")
        self.assertIn("**bold**", chapter["blocks"][1]["text"])

    def test_tip_trap_check_try_this_shelf(self):
        chapter = parse(
            """
:::tip
A practical shortcut.
:::

:::trap
A habit that backfires here.
:::

:::check
- Seal hole 1
- Check the drone
:::

:::try_this
Hold G4 against a drone.
:::

:::shelf title="Play-by-ear shelf"
These heads stay off the page.
:::
"""
        )
        types = [block["type"] for block in chapter["blocks"]]
        self.assertEqual(types, ["tip", "trap", "check", "try_this", "shelf"])
        self.assertEqual(chapter["blocks"][2]["text"], ["Seal hole 1", "Check the drone"])
        self.assertEqual(chapter["blocks"][4]["title"], "Play-by-ear shelf")

    def test_pull_quote_cards_fingering(self):
        chapter = parse(
            """
:::pull_quote
Pads used to forgive you. Skin does not.
:::

:::cards from_previous=true
- G4 | LH home
- A4 | keep 1 down
- B4 | cross | from=Bb4
:::

:::fingering note=D5 caption="thumb off"
:::
"""
        )
        self.assertEqual(chapter["blocks"][0]["type"], "pull_quote")
        cards = chapter["blocks"][1]
        self.assertEqual(cards["type"], "cards")
        self.assertTrue(cards["from_previous"])
        self.assertEqual(cards["notes"][2], {"note": "B4", "caption": "cross", "from": "Bb4"})
        fingering = chapter["blocks"][2]
        self.assertEqual(fingering, {"type": "fingering", "note": "D5", "caption": "thumb off"})

    def test_score_practice_exit_check_and_metronome(self):
        chapter = parse(
            f"""
:::score slug=fixture-tune title="Fixture tune" swing=true feel=swing
Tongue lightly.

```abc
{ABC}```
:::

:::score slug=reading title="Reading excerpt" metronome=false
No click track.

```abc
{ABC}```
:::

:::practice title="10 minute workout"
tempos: ♩=66 | ♩=80
- 4 min — long tones
- 6 min — the fixture tune
note: Stop while the seal is honest.
:::

:::exit_check
- G4 speaks without a leak
- The fixture tune stays in time
:::
"""
        )
        score = chapter["blocks"][0]
        self.assertEqual(score["type"], "score")
        self.assertEqual(score["slug"], "fixture-tune")
        self.assertTrue(score["swing"])
        self.assertIn("Q:1/4=72", score["abc"])
        self.assertTrue(score["metronome"]["enabled"])
        self.assertEqual(score["metronome"]["bpm"], 72)
        self.assertEqual(score["metronome"]["meter"], "4/4")
        self.assertEqual(score["metronome"]["feel"], "swing")
        self.assertFalse(chapter["blocks"][1]["metronome"]["enabled"])
        practice = chapter["blocks"][2]
        self.assertEqual(practice["type"], "practice")
        self.assertEqual(practice["tempos"], ["♩=66", "♩=80"])
        self.assertEqual(practice["note"], "Stop while the seal is honest.")
        self.assertEqual(chapter["blocks"][3]["type"], "exit_check")
        self.assertEqual(len(chapter["blocks"][3]["items"]), 2)

    def test_explicit_metronome_overrides(self):
        chapter = parse(
            """
:::score slug=override title="Override" metronome=true bpm=69 meter=3/4 subdivision=2 pattern=bell
```abc
X:1
T:No Q
M:4/4
L:1/4
K:C
C D E F|
```
:::
"""
        )
        meta = chapter["blocks"][0]["metronome"]
        self.assertTrue(meta["enabled"])
        self.assertEqual(meta["bpm"], 69)
        self.assertEqual(meta["meter"], "3/4")
        self.assertEqual(meta["subdivision"], 2)
        self.assertEqual(meta["pattern"], "bell")

    def test_rejects_raw_html_style_and_unknown_directive(self):
        with self.assertRaises(ContentError) as html:
            parse("<p>nope</p>\n")
        self.assertIn("raw HTML", str(html.exception))
        with self.assertRaises(ContentError) as style:
            parse('A line with style="color:red"\n')
        self.assertIn("style=", str(style.exception))
        with self.assertRaises(ContentError) as unknown:
            parse(":::tubs\nbell pattern\n:::\n")
        self.assertIn("unknown directive", str(unknown.exception))

    def test_subject_can_register_new_directive(self):
        registry = default_registry()

        def tubs(ctx: DirectiveContext):
            return {"type": "tubs", "pattern": ctx.body.strip(), "feel": ctx.attrs.get("feel")}

        registry.register("tubs", tubs)
        chapter = parse(":::tubs feel=12/8\nx.x.xx.x.x.x\n:::\n", registry=registry)
        self.assertEqual(chapter["blocks"][0]["type"], "tubs")
        self.assertEqual(chapter["blocks"][0]["feel"], "12/8")
        # Existing books keep working: default registry still rejects tubs.
        with self.assertRaises(ContentError):
            parse(":::tubs\nx.x.\n:::\n")

    def test_compound_meter_score(self):
        chapter = parse(
            """
:::score slug=six title="Six eight"
```abc
X:1
T:Six
M:6/8
L:1/8
Q:3/8=112
K:G
GAB cBA|
```
:::
"""
        )
        meta = chapter["blocks"][0]["metronome"]
        self.assertTrue(meta["enabled"])
        self.assertEqual(meta["bpm"], 112)
        self.assertEqual(meta["meter"], "6/8")
        self.assertEqual(meta["beats"], 6)
        self.assertEqual(meta["dot_step"], 3)


if __name__ == "__main__":
    unittest.main()

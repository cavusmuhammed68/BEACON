"""Animated walkthrough: every step points at real parts of the figure, and both pages render."""
import re
import unittest
from pathlib import Path

from beacon import create_app
from beacon.content import STORY

SVG = (Path(__file__).resolve().parents[1] / "beacon" / "static" / "img" / "beacon-architecture.svg").read_text(encoding="utf-8")
PARTS = set(re.findall(r'<g id="([a-z0-9-]+)" class="part"', SVG))


class StoryContentTests(unittest.TestCase):
    def test_focus_and_links_name_real_parts(self):
        self.assertGreaterEqual(len(PARTS), 30)
        for step in STORY:
            for pid in step["focus"]:
                self.assertTrue(pid == "all" or pid in PARTS, (step["title"], pid))
            for link in step["links"]:
                a, b = link.split(">")
                self.assertIn(a, PARTS, step["title"])
                self.assertIn(b, PARTS, step["title"])

    def test_every_work_package_is_explained(self):
        focused = {pid for step in STORY for pid in step["focus"]}
        for pid in ("risk-1", "risk-2", "risk-3", "risk-4", "p1-panel", "wp2-panel", "wp3-panel", "p3-panel", "impact-panel"):
            self.assertIn(pid, focused)

    def test_plain_text_without_long_dashes(self):
        text = "".join(s["title"] + s["text"] for s in STORY)
        self.assertFalse(set("\u2014\u2013\u00b7") & set(text))


class StoryPageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("test").test_client()

    def test_home_inlines_the_figure_with_the_walkthrough(self):
        html = self.client.get("/").get_data(as_text=True)
        self.assertIn('id="architecture-story"', html)
        self.assertIn('<g id="risk-1" class="part">', html)
        self.assertEqual(len(re.findall(r'class="story-step(?: is-current)?"', html)), len(STORY))
        self.assertIn("figure-story.js", html)

    def test_full_screen_page_and_translation(self):
        tr = self.client.get("/walkthrough/?lang=tr").get_data(as_text=True)
        self.assertIn("1. Fırtına elektriği keser", tr)
        self.assertIn("BEACON Project Architecture", tr)          # the figure itself stays as published
        self.assertIn('id="arch-zoom"', tr)


if __name__ == "__main__":
    unittest.main()

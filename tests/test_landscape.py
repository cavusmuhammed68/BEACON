"""Funding landscape: verified awards, valid citations, the positioning chart and translations."""
import re
import unittest

from beacon import create_app
from beacon.content import LANDSCAPE, REFERENCES, STATS, STRATEGIC_FIT
from beacon.models.landscape import landscape_svg


class LandscapeContentTests(unittest.TestCase):
    def test_every_citation_exists(self):
        ids = {r["id"] for r in REFERENCES}
        for item in LANDSCAPE:
            self.assertIn(item["ref"], ids, item["name"])
        for item in STRATEGIC_FIT + STATS:
            for ref in item["refs"]:
                self.assertIn(ref, ids, item)

    def test_positions_are_on_the_chart(self):
        for item in LANDSCAPE:
            self.assertTrue(0 <= item["x"] <= 1 and 0 <= item["y"] <= 1, item["name"])

    def test_chart_shows_every_award_and_beacon(self):
        svg = landscape_svg(LANDSCAPE, {"name": "BEACON", "x": 0.68, "y": 0.9})
        for item in LANDSCAPE:
            self.assertIn(f">{item['name']}<", svg)
        self.assertIn(">BEACON<", svg)

    def test_no_long_dashes_in_new_content(self):
        text = repr(LANDSCAPE) + repr(STRATEGIC_FIT) + repr(STATS)
        self.assertFalse(set("\u2014\u2013\u00b7") & set(text))


class LandscapePageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("test").test_client()

    def test_page_lists_awards_with_sources(self):
        html = self.client.get("/landscape/").get_data(as_text=True)
        self.assertIn("Where BEACON fits in UK research", html)
        self.assertEqual(html.count('class="award-card'), len(LANDSCAPE))
        self.assertGreaterEqual(len(re.findall(r'href="/references/#ref-\d+"', html)), len(LANDSCAPE))

    def test_home_shows_team_awards_and_stats(self):
        html = self.client.get("/").get_data(as_text=True)
        for name in ("CHEDDAR4", "SAT-Guard", "VPP-WARD"):
            self.assertIn(name, html)
        self.assertIn('class="stat-band"', html)
        self.assertIn('href="/landscape/"', html)

    def test_translated_landscape(self):
        tr = self.client.get("/landscape/?lang=tr").get_data(as_text=True)
        self.assertIn("BEACON, Birleşik Krallık araştırmasında nerede duruyor", tr)
        ar = self.client.get("/landscape/?lang=ar").get_data(as_text=True)
        self.assertIn('dir="rtl"', ar)
        self.assertIn("موقع BEACON في البحث العلمي بالمملكة المتحدة", ar)


if __name__ == "__main__":
    unittest.main()

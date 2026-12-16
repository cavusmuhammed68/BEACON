"""Changes made after an EPSRC-style review: testable hypotheses, real preliminary evidence,
rated risks, a staged data plan, resources matched to the work plan, and corrected facts."""
import re
import unittest

from beacon import create_app
from beacon.content import (DATA_TIERS, HYPOTHESES, IMPACT_PLAN, LANDSCAPE, OBJECTIVES, RESOURCES, RISKS,
                            TRACK_RECORD)


class ReviewContentTests(unittest.TestCase):
    def test_hypotheses_have_success_criteria(self):
        self.assertGreaterEqual(len(HYPOTHESES), 4)
        for h in HYPOTHESES:
            self.assertTrue(h["test"].startswith("Success:"), h["code"])

    def test_objectives_are_time_bound(self):
        for code, text in OBJECTIVES:
            self.assertTrue(text.startswith("By month"), code)

    def test_risks_are_rated(self):
        for risk, likelihood, impact, mitigation in RISKS:
            self.assertIn(likelihood, ("Low", "Medium", "High"), risk)
            self.assertIn(impact, ("Low", "Medium", "High"), risk)
        names = [r[0] for r in RISKS]
        self.assertIn("Security of vulnerability maps", names)
        self.assertIn("Overlap with existing awards", names)

    def test_resources_match_three_researchers(self):
        self.assertEqual(sum(1 for name, _, _ in RESOURCES if name.startswith("PDRA")), 3)

    def test_award_dates_follow_the_published_record(self):
        sat = next(p for p in LANDSCAPE if p["key"] == "satguard")
        self.assertEqual(sat["dates"], "2025 to 2027")
        self.assertIn("2025 to 2027", next(t["id"] for t in TRACK_RECORD if t["name"] == "SAT-Guard"))

    def test_staged_data_plan_and_impact_plan(self):
        self.assertEqual(len(DATA_TIERS), 3)
        self.assertGreaterEqual(len(IMPACT_PLAN), 5)

    def test_no_long_dashes(self):
        text = repr(HYPOTHESES) + repr(DATA_TIERS) + repr(RESOURCES) + repr(IMPACT_PLAN) + repr(RISKS) + repr(OBJECTIVES)
        self.assertFalse(set("\u2014\u2013\u00b7") & set(text))


class ReviewPageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("test").test_client()

    def test_research_page_shows_hypotheses_evidence_and_relationship(self):
        html = self.client.get("/research/").get_data(as_text=True)
        self.assertIn("What BEACON will test, and how we will know", html)
        self.assertIn("How BEACON relates to the team", html)
        if "Preliminary evidence" in html:                     # present whenever the archive summary is in data/
            self.assertRegex(html, r"\d{2},\d{3},\d{3}")
        self.assertNotIn("None of them combines", html)

    def test_work_programme_shows_ratings_tiers_resources_impact(self):
        html = self.client.get("/work-programme/").get_data(as_text=True)
        self.assertGreaterEqual(len(re.findall(r'class="rate-chip rate-(low|medium|high)"', html)), 2 * len(RISKS))
        for title in ("How data comes in", "People and resources", "Engagement and impact plan"):
            self.assertIn(title, html)

    def test_team_lists_sustainaira6g(self):
        self.assertIn("SustainAIRA6G", self.client.get("/team/").get_data(as_text=True))

    def test_translated_review_sections(self):
        tr = self.client.get("/research/?lang=tr").get_data(as_text=True)
        self.assertIn("BEACON neyi sınayacak ve bunu nasıl anlayacağız", tr)
        zh = self.client.get("/work-programme/?lang=zh").get_data(as_text=True)
        self.assertIn("数据如何获取", zh)


if __name__ == "__main__":
    unittest.main()

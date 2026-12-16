"""Every page renders, the API answers, and forms are protected."""
import re
import unittest

from beacon import create_app


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app("test")
        self.client = self.app.test_client()

    def test_pages_render(self):
        for url in ("/", "/research/", "/work-programme/", "/ear-lab/", "/visualisations/", "/real-data/", "/team/", "/work-with-us/", "/landscape/", "/references/"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertIn(b"BEACON", response.data)

    def test_no_long_dashes_in_pages(self):
        for url in ("/", "/research/", "/work-programme/", "/visualisations/", "/real-data/", "/team/", "/work-with-us/", "/landscape/", "/references/"):
            html = self.client.get(url).get_data(as_text=True)
            self.assertNotIn("\u2014", html, url)
            self.assertNotIn("\u2013", html, url)

    def test_every_citation_has_a_reference(self):
        html = "".join(self.client.get(u).get_data(as_text=True) for u in ("/", "/research/", "/ear-lab/"))
        cited = {int(n) for n in re.findall(r"#ref-(\d+)", html)}
        refs = self.client.get("/references/").get_data(as_text=True)
        for number in cited:
            self.assertIn(f'id="ref-{number}"', refs)


    def test_api_ear(self):
        response = self.client.post("/api/ear", json={"severity": 0.7, "samples": 200})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual([s["key"] for s in data["strategies"]], ["baseline", "uniform", "coordinated", "beacon"])

    def test_visuals_page_loads_its_scripts(self):
        html = self.client.get("/visualisations/").get_data(as_text=True)
        for script in ("region.js", "panzoom.js", "viz-common.js", "viz-twin.js", "viz-control.js", "viz-coplan.js", "viz-replay.js"):
            self.assertIn(script, html)
        for canvas in ("twin-map", "control-sites", "coplan-net", "replay-map"):
            self.assertIn(f'id="{canvas}"', html)

    def test_home_map_has_zoom_controls(self):
        html = self.client.get("/").get_data(as_text=True)
        for control in ("zoom-in", "zoom-out", "zoom-reset", "map-fullscreen"):
            self.assertIn(f'id="{control}"', html)

    def test_missing_page_is_404(self):
        self.assertEqual(self.client.get("/no-such-page/").status_code, 404)

    def test_forms_need_csrf(self):
        self.assertEqual(self.client.post("/partners/letter", data={"organisation": "X"}).status_code, 400)
        self.assertEqual(self.client.post("/partners/interest", data={"name": "X"}).status_code, 400)

    def test_security_headers(self):
        response = self.client.get("/")
        self.assertIn("default-src 'self'", response.headers["Content-Security-Policy"])
        self.assertEqual(response.headers["X-Frame-Options"], "DENY")


if __name__ == "__main__":
    unittest.main()

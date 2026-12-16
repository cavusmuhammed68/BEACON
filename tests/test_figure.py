"""Architecture figure: vector source, 600 dpi export, PDF, and the zoom viewer on the home page."""
import unittest
from pathlib import Path

from PIL import Image

from beacon import create_app

IMG = Path(__file__).resolve().parents[1] / "beacon" / "static" / "img"


class FigureFileTests(unittest.TestCase):
    def test_vector_and_print_files_exist(self):
        svg = (IMG / "beacon-architecture.svg").read_text(encoding="utf-8")
        self.assertTrue(svg.startswith("<svg"))
        self.assertIn("BEACON Project Architecture", svg)
        self.assertTrue((IMG / "beacon-architecture.pdf").read_bytes().startswith(b"%PDF"))

    def test_png_is_600_dpi_for_an_18_cm_figure(self):
        png = Image.open(IMG / "beacon-architecture-600dpi.png")
        self.assertGreaterEqual(png.size[0], 4200)
        self.assertAlmostEqual(png.info["dpi"][0], 600, delta=1)


class ViewerTests(unittest.TestCase):
    def test_home_page_has_zoomable_figure_and_downloads(self):
        html = create_app("test").test_client().get("/").get_data(as_text=True)
        self.assertIn('data-zoom-target="arch-zoom"', html)
        self.assertIn('id="arch-zoom"', html)
        self.assertIn("figure-zoom.js", html)
        for name in ("beacon-architecture.svg", "beacon-architecture-600dpi.png", "beacon-architecture.pdf"):
            self.assertIn(name, html)


if __name__ == "__main__":
    unittest.main()

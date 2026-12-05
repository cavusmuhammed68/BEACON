"""Languages: catalogue translation, right-to-left Arabic, the language cookie and static trees."""
import unittest

from beacon import create_app
from beacon.i18n import CATALOGUES, LANGUAGES, translate_html
from build_static import relativise


class TranslateTests(unittest.TestCase):
    PAGE = ('<html lang="en"><head><title>Team | BEACON: keeping 999 alive in power cuts</title></head>'
            '<body><a aria-label="Zoom in">+</a><h2> Who leads what </h2>'
            '<script>var s = ">Who leads what<";</script>'
            '<!--notranslate--><p>Who leads what</p><!--/notranslate-->'
            '<p>Exceptional event, 2021-11-26</p></body></html>')

    def test_every_language_has_a_catalogue(self):
        self.assertEqual(set(LANGUAGES), {"en", "tr", "zh", "ar"})
        for lang in ("tr", "zh", "ar"):
            self.assertGreater(len(CATALOGUES[lang]), 500)

    def test_text_attributes_patterns_and_protected_blocks(self):
        out = translate_html(self.PAGE, "tr")
        self.assertIn('<html lang="tr" dir="ltr">', out)
        self.assertIn('aria-label="Yakınlaştır"', out)
        self.assertIn("<h2> Kim neyi yönetiyor </h2>", out)          # spacing kept
        self.assertIn('var s = ">Who leads what<"', out)              # scripts untouched
        self.assertIn("<!--notranslate--><p>Who leads what</p>", out)  # marked blocks untouched
        self.assertIn("İstisnai olay, 2021-11-26", out)               # placeholder pattern

    def test_arabic_is_right_to_left_and_english_unchanged(self):
        self.assertIn('<html lang="ar" dir="rtl">', translate_html(self.PAGE, "ar"))
        self.assertEqual(translate_html(self.PAGE, "en"), self.PAGE)
        self.assertEqual(translate_html(self.PAGE, "xx"), self.PAGE)

    def test_no_long_dashes_or_middle_dots(self):
        for lang, messages in CATALOGUES.items():
            for value in messages.values():
                self.assertFalse({"\u2014", "\u2013", "\u00b7"} & set(value), (lang, value))


class SiteLanguageTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app("test").test_client()

    def test_query_sets_cookie_and_cookie_keeps_language(self):
        first = self.client.get("/team/?lang=zh")
        self.assertIn('lang="zh"', first.get_data(as_text=True))
        self.assertIn("beacon_lang=zh", first.headers.get("Set-Cookie", ""))
        self.assertIn('<html lang="zh"', self.client.get("/research/").get_data(as_text=True))

    def test_switcher_links_and_unknown_language(self):
        html = self.client.get("/research/?lang=ar").get_data(as_text=True)
        for code in ("en", "tr", "zh", "ar"):
            self.assertIn(f'href="/research/?lang={code}"', html)
        self.assertIn('<html lang="en-GB"', self.client.get("/?lang=xx").get_data(as_text=True))


class StaticTreeTests(unittest.TestCase):
    def test_language_folders_and_switch_links(self):
        html = '<a href="/team/">t</a><a href="/__lang__/en/team/">en</a><link href="/static/css/beacon.css">'
        out = relativise(html, 2, "ar")
        self.assertIn('href="../../ar/team/index.html"', out)
        self.assertIn('href="../../team/index.html"', out)
        self.assertIn('href="../../static/css/beacon.css"', out)


if __name__ == "__main__":
    unittest.main()

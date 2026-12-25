import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DashboardLocalizationTests(unittest.TestCase):
    def read(self, path: str) -> str:
        return (ROOT / path).read_text(encoding="utf-8")

    def test_published_pages_default_to_dari_rtl(self):
        dashboard = self.read("docs/index.html")
        self.assertRegex(dashboard, r'<html[^>]+lang="fa-AF"[^>]+dir="rtl"')
        for page in (
            "docs/research.html",
            "docs/dataset.html",
            "docs/dari-lexicon.html",
        ):
            with self.subTest(page=page):
                html = self.read(page)
                self.assertRegex(html, r'<html[^>]+lang="(?:fa|fa-AF)"[^>]+dir="rtl"')

    def test_main_dashboard_loads_runtime_localizer(self):
        html = self.read("docs/index.html")
        self.assertIn('assets/dari-localization.js', html)
        self.assertIn('id="lang-toggle"', html)
        self.assertIn('id="lang-toggle-mob"', html)

    def test_research_hub_has_dari_filter_options(self):
        html = self.read("docs/research.html")
        self.assertIn('data-fa="صحت و آموزش"', html)
        self.assertIn('data-fa="همهٔ درجه‌ها"', html)
        self.assertIn('data-fa="شمار رکوردها"', html)

    def test_streamlit_dashboard_uses_dari_labels(self):
        app = self.read("app/streamlit_app.py")
        self.assertIn('page_title="پلتفرم پژوهش و داده‌های افغانستان"', app)
        self.assertIn('محیط اجرای SQL', app)
        self.assertNotIn('Interactive Open Data Explorer', app)

    def test_lexicon_explanatory_note_is_not_english(self):
        html = self.read("docs/dari-lexicon.html")
        self.assertNotIn("English: A searchable seed lexicon.", html)
        self.assertIn("دامنهٔ گویشی", html)


    def test_culture_figure_gallery_has_poets_first_and_source_metadata(self):
        figures = json.loads(
            (ROOT / "data/processed/culture/curated_cultural_figures.json").read_text(encoding="utf-8")
        )["figures"]
        self.assertEqual(figures[0]["category"], "poets")
        self.assertTrue(any(x["id"] == "daqiqi" for x in figures))
        self.assertTrue(any(x["id"] == "biruni" for x in figures))
        self.assertTrue(any(x["id"] == "ibnsina" for x in figures))
        self.assertTrue(any(x["category"] == "athletes" and x.get("sport_en") == "Taekwondo" for x in figures))
        self.assertTrue(all(x.get("source_url", "").startswith("https://") for x in figures))
        self.assertEqual(len({x["id"] for x in figures}), len(figures))
        self.assertEqual({x["category"] for x in figures}, {"poets", "scholars", "athletes", "artists", "historians"})
        image_records = [x for x in figures if x.get("image_url")]
        self.assertGreaterEqual(len(image_records), 4)
        self.assertTrue(all(
            x.get("image_source_url", "").startswith("https://")
            and x.get("image_credit")
            and x.get("image_license")
            and x.get("image_license_url", "").startswith("https://")
            for x in image_records
        ))
        html = (ROOT / "templates/dashboard-shell.html").read_text(encoding="utf-8")
        self.assertLess(html.index('data-sub="notables"'), html.index('data-sub="heritage"'))
        script = (ROOT / "docs/assets/homepage.js").read_text(encoding="utf-8")
        self.assertIn("function renderNotablesGallery", script)
        self.assertIn("activeFigureCategory = 'poets'", script)


    def test_dashboard_has_static_dari_and_english_search_routes(self):
        routes = {
            "overview": ("docs/index.html", "docs/en/index.html", ""),
            "geo": ("docs/geography/index.html", "docs/en/geography/index.html", "geography/"),
            "macro": ("docs/economy/index.html", "docs/en/economy/index.html", "economy/"),
            "climate": ("docs/climate/index.html", "docs/en/climate/index.html", "climate/"),
            "culture": ("docs/culture/index.html", "docs/en/culture/index.html", "culture/"),
            "catalogue": ("docs/catalogue/index.html", "docs/en/catalogue/index.html", "catalogue/"),
            "sql": ("docs/sql/index.html", "docs/en/sql/index.html", "sql/"),
            "dev": ("docs/developers/index.html", "docs/en/developers/index.html", "developers/"),
        }
        base = "https://sadat113.github.io/awesome-afghanistan-datasets/"
        for key, (fa_path, en_path, suffix) in routes.items():
            fa = self.read(fa_path)
            en = self.read(en_path)
            fa_url = base + suffix
            en_url = base + "en/" + suffix
            with self.subTest(route=key):
                self.assertRegex(fa, r'<html[^>]+lang="fa-AF"[^>]+dir="rtl"')
                self.assertRegex(en, r'<html[^>]+lang="en"[^>]+dir="ltr"')
                self.assertIn(f'<link rel="canonical" href="{fa_url}"', fa)
                self.assertIn(f'<link rel="canonical" href="{en_url}"', en)
                for source in (fa, en):
                    self.assertIn(f'hreflang="fa-AF" href="{fa_url}"', source)
                    self.assertIn(f'hreflang="fa" href="{fa_url}"', source)
                    self.assertIn(f'hreflang="en" href="{en_url}"', source)
                    self.assertIn(f'hreflang="x-default" href="{fa_url}"', source)
                self.assertIn('name="description"', fa)
                self.assertIn('property="og:locale" content="fa_AF"', fa)
                self.assertIn('property="og:locale" content="en_US"', en)
        sitemap = self.read("docs/sitemap.xml")
        self.assertIn('xmlns:xhtml="http://www.w3.org/1999/xhtml"', sitemap)
        self.assertIn('hreflang="fa-AF"', sitemap)
        self.assertIn('hreflang="en"', sitemap)



if __name__ == "__main__":
    unittest.main()

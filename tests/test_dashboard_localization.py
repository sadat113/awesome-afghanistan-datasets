from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DashboardLocalizationTests(unittest.TestCase):
    def read(self, path: str) -> str:
        return (ROOT / path).read_text(encoding="utf-8")

    def test_published_pages_default_to_dari_rtl(self):
        for page in (
            "docs/index.html",
            "docs/research.html",
            "docs/dataset.html",
            "docs/dari-lexicon.html",
        ):
            with self.subTest(page=page):
                html = self.read(page)
                self.assertRegex(html, r'<html[^>]+lang="fa"[^>]+dir="rtl"')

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


if __name__ == "__main__":
    unittest.main()

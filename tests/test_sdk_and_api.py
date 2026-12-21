"""Automated test suite for afgdata Python SDK & Static REST JSON API v1."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

from afgdata import AFGDatabase, haversine_km

ROOT = Path(__file__).resolve().parents[1]
API_DIR = ROOT / "docs" / "api" / "v1"


class TestAFGDatabaseSDK(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db = AFGDatabase()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.db.close()

    def test_stats_counts(self) -> None:
        st = self.db.stats()
        self.assertEqual(st["provinces"], 34)
        self.assertGreaterEqual(st["observations"], 60000)
        self.assertGreaterEqual(st["earthquakes"], 10000)
        self.assertEqual(st["health_facilities"], 641)
        self.assertEqual(st["education_facilities"], 3456)
        self.assertEqual(st["airports"], 81)
        self.assertGreaterEqual(st["gazetteer_places"], 45000)

    def test_provinces_multilingual(self) -> None:
        kabul = self.db.provinces(search="کابل")
        self.assertEqual(len(kabul), 1)
        self.assertEqual(kabul[0]["province_en"].lower(), "kabul")

    def test_haversine_and_nearest_facilities(self) -> None:
        # Kabul to Herat ~ 640 km
        d = haversine_km(34.5553, 69.2075, 34.3529, 62.2040)
        self.assertTrue(600 < d < 700, f"Unexpected distance {d}")
        nearest = self.db.nearest_facilities(34.5553, 69.2075, kind="health", limit=5)
        self.assertEqual(len(nearest), 5)
        self.assertLessEqual(nearest[0]["distance_km"], nearest[1]["distance_km"])

    def test_search_places_and_earthquakes(self) -> None:
        places = self.db.search_places("Herat", limit=5)
        self.assertGreater(len(places), 0)
        eqs = self.db.earthquakes(min_mag=6.0, limit=10)
        self.assertGreater(len(eqs), 0)
        self.assertTrue(all(e["magnitude"] >= 6.0 for e in eqs))

    def test_climate_and_macro(self) -> None:
        clim = self.db.climate("Kabul", param="T2M", year_from=2000, year_to=2025)
        self.assertGreaterEqual(len(clim), 20)
        macro = self.db.macro(indicator_query="GDP", limit=20)
        self.assertGreater(len(macro), 0)

    def test_readonly_sql_guard(self) -> None:
        with self.assertRaises(PermissionError):
            self.db.query("DELETE FROM datasets")
        rows = self.db.query("SELECT COUNT(*) AS cnt FROM v_province_profile")
        self.assertEqual(rows[0]["cnt"], 34)


class TestStaticRestAPI(unittest.TestCase):
    def test_all_api_endpoints_valid_json(self) -> None:
        idx = json.loads((API_DIR / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["api_version"], "1.0.0")
        self.assertEqual(len(idx["endpoints"]), 10)
        for ep in idx["endpoints"]:
            fname = Path(ep["path"]).name
            payload = json.loads((API_DIR / fname).read_text(encoding="utf-8"))
            self.assertEqual(payload["count"], ep["record_count"])
            self.assertEqual(len(payload["data"]), ep["record_count"])
        openapi = json.loads((API_DIR / "openapi.json").read_text(encoding="utf-8"))
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertTrue((API_DIR / "afgdata.d.ts").exists())


if __name__ == "__main__":
    unittest.main()

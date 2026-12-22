"""v5.0.0 Audit Remediation, Compliance & Crosswalk Invariant Tests."""
from __future__ import annotations

import json
import sqlite3
import unittest
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQLITE_PATH = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCKDB_PATH = ROOT / "database" / "afghanistan_datasets.duckdb"
API_DIR = ROOT / "docs" / "api" / "v1"


class TestV5Invariants(unittest.TestCase):
    def test_version_sync(self) -> None:
        import afgdata

        self.assertEqual(afgdata.__version__, "5.0.0")
        idx = json.loads((API_DIR / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["database_version"], "5.0.0")

    def test_sqlite_schema_and_compliance(self) -> None:
        conn = sqlite3.connect(SQLITE_PATH)
        cur = conn.cursor()
        tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
        views = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='view'").fetchall()}
        self.assertEqual(len(tables), 36)
        self.assertEqual(len(views), 6)
        self.assertIn("v_experimental_infrastructure_coverage", views)
        self.assertNotIn("v_provincial_commercial_index", views)

        total_ds = cur.execute("SELECT COUNT(*) FROM datasets").fetchone()[0]
        self.assertEqual(total_ds, 191)
        self.assertEqual(cur.execute("SELECT COUNT(DISTINCT dataset_id) FROM provenance").fetchone()[0], 191)
        self.assertEqual(cur.execute("SELECT COUNT(DISTINCT dataset_id) FROM data_quality_checks").fetchone()[0], 191)
        self.assertEqual(cur.execute("SELECT COUNT(*) FROM observations").fetchone()[0], 64839)

        # AFG-05-AFGHAN-BIOS-INDEX Reference-Only
        bios = cur.execute(
            "SELECT license_id, redistribution_allowed, raw_file_available, processed_file_available FROM datasets WHERE dataset_id='AFG-05-AFGHAN-BIOS-INDEX'"
        ).fetchone()
        self.assertEqual(bios, ("REVIEW-REQUIRED", 0, 0, 0))
        self.assertEqual(cur.execute("SELECT COUNT(*) FROM afghan_bios_directory_index").fetchone()[0], 0)
        self.assertFalse((ROOT / "data" / "raw" / "culture" / "afghan_bios_directory_index.csv").exists())

        # Ghazni typo fixed
        self.assertEqual(cur.execute("SELECT COUNT(*) FROM administrative_units WHERE name_en='Ghanzi'").fetchone()[0], 0)
        self.assertEqual(cur.execute("SELECT COUNT(*) FROM administrative_units WHERE name_en='Ghazni' AND name_fa='غزنی'").fetchone()[0], 1)

        # Zero primary duplicate key groups
        dup_groups = cur.execute(
            """SELECT COUNT(*) FROM (
                   SELECT dataset_id, indicator_id, geography_id, time_id,
                          COALESCE(disaggregation_dimension, ''), COALESCE(disaggregation_value, ''),
                          observation_status, COUNT(*) AS cnt
                   FROM observations WHERE is_derived = 0
                   GROUP BY 1,2,3,4,5,6,7 HAVING cnt > 1
               )"""
        ).fetchone()[0]
        self.assertEqual(dup_groups, 0)
        conn.close()

    def test_duckdb_no_sqlite_sequence_leak(self) -> None:
        dconn = duckdb.connect(str(DUCKDB_PATH), read_only=True)
        tables = [r[0] for r in dconn.execute("SELECT table_name FROM duckdb_tables()").fetchall()]
        views = {r[0] for r in dconn.execute("SELECT view_name FROM duckdb_views() WHERE internal = false").fetchall()}
        self.assertNotIn("sqlite_sequence", tables)
        self.assertEqual(len(tables), 36)
        self.assertEqual(len(views), 6)
        self.assertIn("v_experimental_infrastructure_coverage", views)
        self.assertNotIn("v_provincial_commercial_index", views)
        self.assertEqual(dconn.execute("SELECT COUNT(*) FROM v_experimental_infrastructure_coverage").fetchone()[0], 34)
        dconn.close()

    def test_ocha_crosswalk_artifacts_and_bios_stub(self) -> None:
        for fn in [
            "ocha_codab_afg_admin0.csv",
            "ocha_codab_afg_admin1.csv",
            "ocha_codab_afg_admin2.csv",
            "ocha_codab_afg_capitals.csv",
            "ocha_geoboundaries_crosswalk_adm1.csv",
            "ocha_geoboundaries_crosswalk_adm2.csv",
        ]:
            self.assertTrue((ROOT / "data" / "processed" / "geography" / fn).exists(), f"Missing {fn}")
        bios_api = json.loads((API_DIR / "afghan_bios_index.json").read_text(encoding="utf-8"))
        self.assertEqual(bios_api["mode"], "reference_only")
        self.assertEqual(bios_api["count"], 0)
        self.assertEqual(bios_api["data"], [])


if __name__ == "__main__":
    unittest.main()

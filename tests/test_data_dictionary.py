"""Consistency checks for the generated full database data dictionary."""
from __future__ import annotations

import json
import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
CATALOG = ROOT / "metadata" / "database_catalog.json"
DICTIONARY = ROOT / "metadata" / "data_dictionary.json"
CATALOG_SCHEMA = ROOT / "metadata" / "database_catalog.schema.json"


class TestGeneratedDataDictionary(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.dictionary = json.loads(DICTIONARY.read_text(encoding="utf-8"))
        cls.schema = json.loads(CATALOG_SCHEMA.read_text(encoding="utf-8"))
        cls.connection = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.connection.close()

    def test_complete_table_and_view_inventory(self) -> None:
        actual_tables = {
            row[0] for row in self.connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        actual_views = {
            row[0] for row in self.connection.execute(
                "SELECT name FROM sqlite_master WHERE type='view'"
            )
        }
        self.assertEqual(len(actual_tables), 36)
        self.assertEqual(len(actual_views), 6)
        self.assertEqual({row["name"] for row in self.catalog["tables"]}, actual_tables)
        self.assertEqual({row["name"] for row in self.catalog["views"]}, actual_views)
        self.assertEqual(set(self.dictionary), actual_tables)

    def test_row_counts_and_primary_keys_match_sqlite(self) -> None:
        for table in self.catalog["tables"]:
            quoted = '"' + table["name"].replace('"', '""') + '"'
            actual_count = self.connection.execute(
                f"SELECT COUNT(*) FROM {quoted}"
            ).fetchone()[0]
            self.assertEqual(table["row_count"], actual_count, table["name"])
            self.assertIsInstance(table["primary_key"], list)
            columns = self.dictionary[table["name"]]
            self.assertTrue(columns, table["name"])
            actual_pk = [
                row[1] for row in sorted(
                    self.connection.execute(f"PRAGMA table_info({quoted})").fetchall(),
                    key=lambda item: item[5]
                ) if row[5]
            ]
            self.assertEqual(table["primary_key"], actual_pk, table["name"])

    def test_catalogue_schema_and_snapshot_summary(self) -> None:
        self.assertEqual(self.schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(self.catalog["summary"]["user_table_count"], 36)
        self.assertEqual(self.catalog["summary"]["view_count"], 6)
        self.assertEqual(
            self.catalog["summary"]["total_rows_across_tables"],
            sum(table["row_count"] for table in self.catalog["tables"]),
        )
        self.assertTrue(self.catalog["schema_fingerprint_sha256"])


if __name__ == "__main__":
    unittest.main()

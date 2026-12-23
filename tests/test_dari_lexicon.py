"""Regression tests for the Dari–Iranian Persian lexicon tools."""
from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DariLexiconTests(unittest.TestCase):
    def test_seed_lexicon_validator(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_dari_iranian_lexicon.py")],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Validation PASSED", result.stdout)

    def test_all_entries_have_valid_topic_categories(self) -> None:
        path = ROOT / "data" / "processed" / "languages" / "dari_iranian_persian_lexicon.csv"
        allowed = {"food_drink", "daily_conversation", "family_relations", "home_life",
                   "clothing_personal", "transport_travel", "education_study", "health_medicine",
                   "government_law", "work_money", "media_technology", "places_geography",
                   "culture_leisure", "social_customs", "time_calendar", "descriptions",
                   "actions_verbs", "general_words"}
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertTrue(rows)
        self.assertTrue(all(row["category_id"] in allowed for row in rows))
        self.assertTrue(all(row["category_fa"] and row["category_en"] for row in rows))
        self.assertGreaterEqual(len({row["category_id"] for row in rows}), 10)

    def test_social_aggregator_separates_token_and_document_frequency(self) -> None:
        script = ROOT / "scripts" / "aggregate_social_lexicon_candidates.py"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "approved_export.csv"
            target = Path(tmp) / "candidates.csv"
            with source.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["platform", "created_at", "text"])
                writer.writerow(["facebook", "2026-02-01T10:00:00Z", "موتر موتر کچالو"])
                writer.writerow(["tiktok", "2026-03-05T11:00:00Z", "موتر در کابل"])
            result = subprocess.run(
                [sys.executable, str(script), "--input", str(source),
                 "--output", str(target), "--minimum-frequency", "1"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with target.open("r", encoding="utf-8-sig", newline="") as handle:
                records = {row["candidate_term"]: row for row in csv.DictReader(handle)}
            self.assertEqual(records["موتر"]["token_frequency"], "3")
            self.assertEqual(records["موتر"]["document_frequency"], "2")
            self.assertEqual(records["موتر"]["first_month"], "2026-02")
            self.assertEqual(records["موتر"]["last_month"], "2026-03")


if __name__ == "__main__":
    unittest.main()

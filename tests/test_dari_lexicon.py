"""Regression tests for the Dari–Iranian Persian lexicon tools."""
from __future__ import annotations

import csv
import json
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

    def test_json_and_csv_lexicon_snapshots_are_synchronized(self) -> None:
        csv_path = ROOT / "data" / "processed" / "languages" / "dari_iranian_persian_lexicon.csv"
        json_path = ROOT / "docs" / "data" / "dari_iranian_persian_lexicon.json"
        with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
            csv_rows = list(csv.DictReader(handle))
        with json_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        self.assertEqual(payload["version"], "0.6.0")
        self.assertEqual(payload["entry_count"], len(csv_rows))
        self.assertEqual({row["entry_id"] for row in csv_rows},
                         {row["entry_id"] for row in payload["entries"]})
        self.assertEqual(len(csv_rows), 441)

    def test_corpus_candidate_extractor_counts_tokens_and_documents(self) -> None:
        script = ROOT / "scripts" / "extract_dari_corpus_candidates.py"
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "corpus.txt"
            target = Path(tmp) / "candidates.csv"
            source.write_text(
                "موتر موتر کچالو\nموتر کچالو\n\nموتر در کابل\nموتر کچالو\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(script), "--input", str(source),
                 "--output", str(target), "--minimum-frequency", "2",
                 "--minimum-document-frequency", "2", "--max-ngram", "2"],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            with target.open("r", encoding="utf-8-sig", newline="") as handle:
                records = {row["candidate_term"]: row for row in csv.DictReader(handle)}
            self.assertEqual(records["موتر"]["token_frequency"], "5")
            self.assertEqual(records["موتر"]["document_frequency"], "2")
            self.assertEqual(records["موتر کچالو"]["token_frequency"], "3")
            self.assertEqual(records["موتر کچالو"]["document_frequency"], "2")

    def test_daribert_candidates_are_attributed_and_unverified(self) -> None:
        json_path = ROOT / "docs" / "data" / "dari_iranian_persian_lexicon.json"
        with json_path.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        rows = [row for row in payload["entries"]
                if row["source_ids"] == "SRC-DARIBERT-V1-TRAINING-LEXICON"]
        self.assertEqual(len(rows), 146)
        self.assertTrue(all(row["review_status"] == "editorial_seed_pending_native_review"
                            for row in rows))


if __name__ == "__main__":
    unittest.main()

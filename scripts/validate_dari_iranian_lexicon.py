#!/usr/bin/env python3
"""Validate the Dari–Iranian Persian seed lexicon without changing source data."""
from __future__ import annotations

import csv
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "processed" / "languages" / "dari_iranian_persian_lexicon.csv"
REQUIRED = {
    "entry_id", "dari_term", "iranian_persian_equivalent", "meaning_fa",
    "meaning_en", "domain", "dialect_scope", "source_ids", "confidence",
    "review_status", "last_reviewed",
}
ALLOWED_CONFIDENCE = {"high", "medium"}
ALLOWED_STATUS = {"source_documented", "editorial_seed_pending_native_review"}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFC", value or "")
    return value.replace("ي", "ی").replace("ك", "ک").strip()


def main() -> int:
    if not CSV_PATH.exists():
        print(f"ERROR: missing file: {CSV_PATH}", file=sys.stderr)
        return 2
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            print("ERROR: missing columns: " + ", ".join(sorted(missing)), file=sys.stderr)
            return 2
        rows = list(reader)

    errors: list[str] = []
    ids = Counter(row["entry_id"].strip() for row in rows)
    terms = Counter(normalize(row["dari_term"]) for row in rows)
    for entry_id, count in ids.items():
        if not entry_id or count > 1:
            errors.append(f"duplicate/blank entry_id: {entry_id!r}")
    for term, count in terms.items():
        if not term or count > 1:
            errors.append(f"duplicate/blank normalized Dari term: {term!r}")

    for row in rows:
        key = row["entry_id"]
        for field in REQUIRED:
            if not row.get(field, "").strip():
                errors.append(f"{key}: empty required field {field}")
        if row.get("confidence") not in ALLOWED_CONFIDENCE:
            errors.append(f"{key}: invalid confidence {row.get('confidence')!r}")
        if row.get("review_status") not in ALLOWED_STATUS:
            errors.append(f"{key}: invalid review_status {row.get('review_status')!r}")
        if row.get("review_status") == "source_documented" and not row.get("source_ids", "").strip():
            errors.append(f"{key}: source_documented entry has no source_ids")

    print(f"Rows: {len(rows)}")
    print(f"Unique IDs: {len(ids)}")
    print(f"Unique normalized Dari terms: {len(terms)}")
    print(f"Source-documented: {sum(r['review_status'] == 'source_documented' for r in rows)}")
    print(f"Awaiting native-speaker review: {sum(r['review_status'] == 'editorial_seed_pending_native_review' for r in rows)}")
    if errors:
        print("Validation FAILED:")
        for error in errors:
            print(" - " + error)
        return 1
    print("Validation PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""
Reference-Only Catalogue Registry for Afghan Biographies (https://www.afghan-bios.info/index.php/database)

COMPLIANCE POLICY (v5.0.0):
  - `redistribution_allowed = 0` and `license_id = 'REVIEW-REQUIRED'`.
  - This script NEVER scrapes, stores, or redistributes biographical directory rows.
  - It maintains only the Reference-Only metadata pointer in SQLite and Static API v1.
"""
from __future__ import annotations

import datetime
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
API_DIR = ROOT / "docs" / "api" / "v1"

BASE_URL = "https://www.afghan-bios.info"
INDEX_URL = f"{BASE_URL}/index.php/database"
CITATION = "Afghan Biographies — Who is who in Afghanistan? (Reference-Only Pointer — No Data Redistributed) — https://www.afghan-bios.info/index.php/database"
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def main() -> None:
    print("=== Registering Afghan Biographies in Reference-Only Mode (Zero Redistribution) ===")
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS afghan_bios_directory_index (
            entry_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            role_function TEXT,
            short_note TEXT,
            last_modified TEXT,
            profile_url TEXT NOT NULL,
            reference_source TEXT NOT NULL,
            retrieved_at_utc TEXT NOT NULL
        )
    """)
    cur.execute("DELETE FROM afghan_bios_directory_index")
    cur.execute("DELETE FROM dataset_files WHERE dataset_id = 'AFG-05-AFGHAN-BIOS-INDEX'")
    cur.execute("DELETE FROM files WHERE file_id = 'FILE-V5-AFGBIOS'")

    cur.execute(
        "INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?,?,?,?,?,?)",
        ("SRC-V5-AFGHAN-BIOS", "Afghan Biographies — Who is who in Afghanistan?", "Afghan Biographies (afghan-bios.info)", "biographical_directory_index", TODAY, "2001-2026", INDEX_URL, 0, "Reference-Only (No Redistribution — External Portal Link Only)", CITATION),
    )
    cur.execute(
        """INSERT OR REPLACE INTO datasets (
            dataset_id, section_id, section_name, title, description, category, subcategory,
            publisher, source_url, download_url, access_method, file_format, file_size_bytes,
            record_count, column_count, language, country_iso3, geographic_coverage,
            temporal_coverage_start, temporal_coverage_end, publication_date, last_updated,
            access_date, license_id, license, redistribution_allowed, raw_file_available,
            processed_file_available, source_verified, download_verified, technical_validation,
            provenance, extraction_method, sha256, limitations, quality_score,
            verification_status, is_derived, parent_dataset_id, raw_file_paths, processed_file_paths
        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            "AFG-05-AFGHAN-BIOS-INDEX", "AFG-05", "Culture, History, News, Media & Sports",
            "Afghan Biographies (afghan-bios.info) — Public Directory Metadata Index",
            "Reference-only catalogue entry pointing to the official Afghan Biographies directory portal. No rows or scraped files are redistributed.",
            "history_culture_reference", "Biographical & Institutional Directory Index",
            "Afghan Biographies (afghan-bios.info)", INDEX_URL, None,
            "Official Portal (Reference-Only — No Redistribution)", "Web Portal", None,
            0, None, "en", "AFG",
            "Afghanistan (national public figures & institutions)", "2001", "2026", TODAY, TODAY, TODAY,
            "REVIEW-REQUIRED", "Reference-Only Metadata Pointer (External Site — No Redistribution Permitted)", 0, 0, 0, 1, 0,
            "REFERENCE_ONLY_METADATA", CITATION, "reference_only_catalogue_pointer", None,
            "Converted to Reference-Only in v5.0.0 because redistribution_allowed=0 and license_id=REVIEW-REQUIRED.",
            3.0, "C", 0, None, None, None,
        ),
    )
    cur.execute("INSERT OR IGNORE INTO dataset_sources VALUES (?,?,?)", ("AFG-05-AFGHAN-BIOS-INDEX", "SRC-V5-AFGHAN-BIOS", "primary_source"))
    cur.execute(
        "INSERT OR REPLACE INTO ai_dataset_readiness VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("AFG-05-AFGHAN-BIOS-INDEX", "metadata_only", 0, 0, 0, 0, 1, "en", "Biographical directory index", "UTF-8", "not_applicable", "unknown", "reference_only_no_payload", "reference_link_only_no_redistribution", CITATION),
    )
    conn.commit()
    conn.close()

    API_DIR.mkdir(parents=True, exist_ok=True)
    stub = {
        "api_version": "1.0.0",
        "database_version": "5.0.0",
        "mode": "reference_only",
        "redistribution_allowed": False,
        "license_id": "REVIEW-REQUIRED",
        "official_url": INDEX_URL,
        "reference_citation": CITATION,
        "notice": "Converted to Reference-Only in v5.0.0. Visit the official publisher portal directly to consult biographical directory records.",
        "count": 0,
        "data": [],
    }
    (API_DIR / "afghan_bios_index.json").write_text(json.dumps(stub, indent=2, ensure_ascii=False), encoding="utf-8")
    print("[OK] AFG-05-AFGHAN-BIOS-INDEX set to Reference-Only (0 redistributed rows).")


if __name__ == "__main__":
    main()

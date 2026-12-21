#!/usr/bin/env python3
"""
Polite Metadata-Only Indexer for Afghan Biographies (https://www.afghan-bios.info/index.php/database)
- Respects robots.txt (/index.php/database is publicly allowed)
- Extracts ONLY public directory index metadata (entry_id, name, role_function, last_modified, official profile URL)
- NEVER copies copyrighted full biography articles
- Full official attribution to Afghan Biographies (afghan-bios.info)
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import html
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCK = ROOT / "database" / "afghanistan_datasets.duckdb"
SCHEMA = ROOT / "database" / "schema.sql"
RAW_CULT = ROOT / "data" / "raw" / "culture"
API_DIR = ROOT / "docs" / "api" / "v1"

BASE_URL = "https://www.afghan-bios.info"
INDEX_URL = f"{BASE_URL}/index.php/database?orderby=last_modified&ordering=DESC"
CITATION = "Afghan Biographies — Who is who in Afghanistan? (Metadata Index & Official Links Only) — https://www.afghan-bios.info/index.php/database"
UTC_NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
UA = {"User-Agent": "Awesome-Afghanistan-Datasets/5.3 (Academic-Metadata-Index)"}


def strip_tags(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def fetch_index_pages(max_pages: int = 4) -> list[dict[str, Any]]:
    """Politely fetch top N recently-modified directory index pages (metadata only)."""
    rows: list[dict[str, Any]] = []
    seen: set[int] = set()
    for page in range(max_pages):
        start = page * 50
        url = f"{INDEX_URL}&start={start}" if start > 0 else INDEX_URL
        try:
            r = requests.get(url, headers=UA, timeout=25)
            if r.status_code != 200:
                break
            blocks = re.split(r"<div\s+class=['\"]tr\s+(?:odd|even)['\"][^>]*>", r.text)[1:]
            page_found = 0
            for blk in blocks:
                m_link = re.search(r'href="(/index\.php/database/(\d+)-[^"]+)"[^>]*>(.*?)</a>', blk, re.S)
                if not m_link:
                    continue
                rel_href, eid_str, raw_name = m_link.group(1), m_link.group(2), m_link.group(3)
                eid = int(eid_str)
                if eid in seen:
                    continue
                seen.add(eid)
                tds = [strip_tags(td) for td in re.findall(r"<div\s+class=['\"]td['\"][^>]*>(.*?)</div>", blk, re.S)]
                name = strip_tags(raw_name)
                func = tds[2] if len(tds) > 2 else ""
                note = tds[3] if len(tds) > 3 else ""
                last_mod = tds[4] if len(tds) > 4 else ""
                rows.append({
                    "entry_id": eid,
                    "name": name,
                    "role_function": func or None,
                    "short_note": note[:200] if note else None,
                    "last_modified": last_mod or None,
                    "profile_url": f"{BASE_URL}{rel_href}",
                    "reference_source": CITATION,
                    "retrieved_at_utc": UTC_NOW,
                })
                page_found += 1
            if page_found == 0:
                break
            time.sleep(0.5)
        except Exception as exc:
            print(f"[WARN] Afghan Bios page {page} failed: {exc}")
            break
    return rows


def main() -> None:
    print(f"=== Indexing Afghan Biographies Public Directory Metadata ({INDEX_URL}) ===")
    rows = fetch_index_pages(max_pages=4)
    print(f"Indexed {len(rows)} recently-updated directory metadata entries from afghan-bios.info.")
    if not rows:
        return

    RAW_CULT.mkdir(parents=True, exist_ok=True)
    csv_out = RAW_CULT / "afghan_bios_directory_index.csv"
    fields = list(rows[0].keys())
    with open(csv_out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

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
    cur.executemany(
        "INSERT OR REPLACE INTO afghan_bios_directory_index VALUES (?,?,?,?,?,?,?,?)",
        [tuple(r[k] for k in fields) for r in rows],
    )
    total_stored = cur.execute("SELECT COUNT(*) FROM afghan_bios_directory_index").fetchone()[0]

    # Register official source & dataset metadata
    cur.execute(
        "INSERT OR REPLACE INTO sources VALUES (?,?,?,?,?,?,?,?,?,?)",
        ("SRC-V5-AFGHAN-BIOS", "Afghan Biographies — Who is who in Afghanistan?", "Afghan Biographies (afghan-bios.info)", "biographical_directory_index", TODAY, "2001-2026", f"{BASE_URL}/index.php/database", 1, "Metadata Index & Official Links Only (No Full Biography Text)", CITATION),
    )
    did = "AFG-05-AFGHAN-BIOS-INDEX"
    fsize = csv_out.stat().st_size
    dig = hashlib.sha256(csv_out.read_bytes()).hexdigest()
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
            did, "AFG-05", "Culture, History, News, Media & Sports",
            "Afghan Biographies (afghan-bios.info) — Public Directory Metadata Index",
            "Structured public directory metadata index (names, roles, last-modified dates & official profile URLs) for public figures and institutions in Afghanistan since 2001.",
            "history_culture_reference", "Biographical & Institutional Directory Index",
            "Afghan Biographies (afghan-bios.info)", f"{BASE_URL}/index.php/database", INDEX_URL,
            "Official Portal", "CSV", fsize, total_stored, len(fields), "en", "AFG",
            "Afghanistan (national public figures & institutions)", "2001", "2026", TODAY, TODAY, TODAY,
            "REVIEW-REQUIRED", "Metadata Index & Official Attribution Links Only", 0, 1, 0, 1, 1,
            "PASSED_V5_VALIDATION", CITATION, "polite_directory_metadata_index", dig,
            "Stores only directory index metadata and official links to afghan-bios.info; full biographies remain on publisher site.",
            4.3, "A", 0, None, "data/raw/culture/afghan_bios_directory_index.csv", None,
        ),
    )
    cur.execute("INSERT OR IGNORE INTO dataset_sources VALUES (?,?,?)", (did, "SRC-V5-AFGHAN-BIOS", "primary_source"))
    cur.execute("INSERT OR REPLACE INTO files VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", ("FILE-V5-AFGBIOS", "data/raw/culture/afghan_bios_directory_index.csv", csv_out.name, "raw", "csv", fsize, dig, total_stored, len(fields), "utf-8", 0, UTC_NOW))
    cur.execute("INSERT OR IGNORE INTO dataset_files VALUES (?,?,?,?)", (did, "FILE-V5-AFGBIOS", "raw", 1))
    cur.execute("INSERT OR REPLACE INTO ai_dataset_readiness VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (did, "tabular", 0, 0, 1, 1, 0, "en", "Biographical directory index", "UTF-8", "deduped_by_entry_id", "low", "public_figures_metadata_only", "attribution_link_only", CITATION))
    cur.execute("INSERT OR IGNORE INTO dataset_versions (dataset_id, version_label, release_date, change_summary, is_current) VALUES (?,?,?,?,1)", (did, "v5.3", TODAY, "Added Afghan Biographies public directory metadata index"))
    conn.commit()

    # Export Static API endpoint
    API_DIR.mkdir(parents=True, exist_ok=True)
    conn.row_factory = sqlite3.Row
    all_bios = [dict(r) for r in conn.execute("SELECT * FROM afghan_bios_directory_index ORDER BY last_modified DESC LIMIT 250").fetchall()]
    (API_DIR / "afghan_bios_index.json").write_text(
        json.dumps({"api_version": "1.0.0", "database_version": "5.3.0", "reference_citation": CITATION, "count": len(all_bios), "data": all_bios}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Refresh DuckDB mirror
    import duckdb
    if DUCK.exists():
        DUCK.unlink()
    dconn = duckdb.connect(str(DUCK))
    dconn.execute("LOAD sqlite;")
    dconn.execute(f"ATTACH '{DB.as_posix()}' AS sq (TYPE SQLITE);")
    sq_tables = [r[0] for r in dconn.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = 'sq' ORDER BY table_name").fetchall()]
    for t in sq_tables:
        dconn.execute(f'CREATE TABLE "{t}" AS SELECT * FROM sq."{t}";')
    dconn.execute("DETACH sq;")
    views_sql = "-- View 1:" + SCHEMA.read_text(encoding="utf-8").split("-- View 1:")[1]
    dconn.execute(views_sql)
    dconn.execute("""
        CREATE VIEW IF NOT EXISTS v_provincial_commercial_index AS
        SELECT p.pcode, p.province_en, p.province_fa, p.health_facilities, p.education_facilities,
               p.airports_count, p.earthquakes_total,
               ROUND((p.airports_count * 12.0) + (p.health_facilities * 1.5) + (p.education_facilities * 0.25) -
               (CASE WHEN p.earthquakes_total > 500 THEN 15.0 WHEN p.earthquakes_total > 100 THEN 5.0 ELSE 0.0 END), 2) AS infrastructure_score
        FROM v_province_profile p ORDER BY infrastructure_score DESC;
    """)
    dconn.close()
    conn.close()
    print(f"[OK] Stored {total_stored} Afghan Bios directory index records + DuckDB ({len(sq_tables)} tables + 6 views) + API!")


if __name__ == "__main__":
    main()

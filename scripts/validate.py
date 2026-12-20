#!/usr/bin/env python3
"""Comprehensive v3.0 Acceptance & Integrity Validation Suite."""
from __future__ import annotations
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQLITE_PATH = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCKDB_PATH = ROOT / "database" / "afghanistan_datasets.duckdb"


def main() -> int:
    errors: list[str] = []
    summary: dict[str, object] = {}

    if not SQLITE_PATH.exists():
        print("FAIL: SQLite database missing")
        return 1

    conn = sqlite3.connect(SQLITE_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()

    # 1. Integrity check
    ic = cur.execute("PRAGMA integrity_check").fetchall()
    summary["sqlite_integrity_check"] = [r[0] for r in ic]
    if ic != [("ok",)]:
        errors.append(f"SQLite integrity_check failed: {ic}")

    # 2. Foreign key check
    fk = cur.execute("PRAGMA foreign_key_check").fetchall()
    summary["sqlite_foreign_key_errors"] = len(fk)
    if fk:
        errors.append(f"SQLite foreign_key_check returned {len(fk)} errors: {fk[:5]}")

    # 3. Required tables check
    required_tables = [
        "datasets", "sources", "licenses", "files", "dataset_sources", "dataset_files",
        "indicators", "observations", "geographies", "administrative_units",
        "time_dimensions", "survey_metadata", "data_quality_checks", "provenance",
        "dataset_versions", "processing_runs", "spatial_layer_metadata",
        "ai_dataset_readiness", "orphan_audit_log",
    ]
    existing = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
    missing_tables = [t for t in required_tables if t not in existing]
    summary["missing_required_tables"] = missing_tables
    if missing_tables:
        errors.append(f"Missing required tables: {missing_tables}")

    # 4. Row counts
    counts = {}
    for t in required_tables:
        if t in existing:
            counts[t] = cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
    summary["table_counts"] = counts

    # 5. Verify P0 WPP & IMF fixes
    wpp_files = cur.execute("""
        SELECT f.relative_path FROM dataset_files df
        JOIN files f ON df.file_id = f.file_id
        WHERE df.dataset_id = 'AFG-06-WPP24-001'
    """).fetchall()
    for (p,) in wpp_files:
        if "world_bank" in p.lower():
            errors.append(f"P0 VIOLATION: AFG-06-WPP24-001 still linked to World Bank file: {p}")

    imf_files = cur.execute("""
        SELECT f.relative_path FROM dataset_files df
        JOIN files f ON df.file_id = f.file_id
        WHERE df.dataset_id = 'AFG-06-IMF-WEO-OCT2026'
    """).fetchall()
    for (p,) in imf_files:
        if "world_bank" in p.lower():
            errors.append(f"P0 VIOLATION: AFG-06-IMF-WEO-OCT2026 still linked to World Bank file: {p}")

    # 6. Verify all paths in files table exist on disk
    missing_files = []
    for (rel,) in cur.execute("SELECT relative_path FROM files").fetchall():
        if not (ROOT / Path(rel)).exists():
            missing_files.append(rel)
    summary["missing_disk_files"] = len(missing_files)
    if missing_files:
        errors.append(f"{len(missing_files)} files in DB missing on disk: {missing_files[:5]}")

    # 7. Coverage by domain
    domain_cov = cur.execute("""
        SELECT section_id,
               COUNT(*) AS total_datasets,
               SUM(raw_file_available) AS with_raw,
               SUM(processed_file_available) AS with_processed
        FROM datasets
        GROUP BY section_id
        ORDER BY section_id
    """).fetchall()
    summary["domain_coverage"] = [
        {"section_id": r[0], "total": r[1], "raw_available": r[2], "processed_available": r[3]}
        for r in domain_cov
    ]

    # 8. Analytical query sanity check
    obs_by_status = cur.execute("""
        SELECT observation_status, is_derived, COUNT(*)
        FROM observations
        GROUP BY observation_status, is_derived
        ORDER BY COUNT(*) DESC
    """).fetchall()
    summary["observations_by_status"] = [
        {"status": r[0], "is_derived": r[1], "count": r[2]} for r in obs_by_status
    ]

    conn.close()

    # 9. DuckDB check if present
    if DUCKDB_PATH.exists():
        try:
            import duckdb
            dconn = duckdb.connect(str(DUCKDB_PATH), read_only=True)
            dtables = [r[0] for r in dconn.execute("SHOW TABLES").fetchall()]
            dobs = dconn.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
            summary["duckdb_verified"] = True
            summary["duckdb_tables"] = len(dtables)
            summary["duckdb_observations"] = dobs
            dconn.close()
        except Exception as e:
            errors.append(f"DuckDB verification failed: {e}")
    else:
        summary["duckdb_verified"] = False

    summary["errors"] = errors
    summary["passed"] = len(errors) == 0

    out = ROOT / "reports" / "validation_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())

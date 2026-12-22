#!/usr/bin/env python3
"""Comprehensive v5.0.0 Acceptance, Compliance & Integrity Validation Suite."""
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
    summary: dict[str, object] = {"schema_version": "5.0.0"}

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

    # 3. Tables & views counts
    user_tables = sorted(
        r[0]
        for r in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
    )
    views = sorted(r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name").fetchall())
    summary["sqlite_user_tables"] = len(user_tables)
    summary["sqlite_views"] = len(views)
    summary["sqlite_view_names"] = views

    if len(user_tables) != 36:
        errors.append(f"Expected 36 SQLite user tables, got {len(user_tables)}")
    if len(views) != 6:
        errors.append(f"Expected 6 SQLite views, got {len(views)}")
    if "v_provincial_commercial_index" in views:
        errors.append("Deprecated view v_provincial_commercial_index still exists in SQLite")
    if "v_experimental_infrastructure_coverage" not in views:
        errors.append("Required view v_experimental_infrastructure_coverage missing in SQLite")

    required_tables = [
        "datasets", "sources", "licenses", "files", "dataset_sources", "dataset_files",
        "indicators", "observations", "geographies", "administrative_units",
        "time_dimensions", "survey_metadata", "data_quality_checks", "provenance",
        "dataset_versions", "processing_runs", "spatial_layer_metadata",
        "ai_dataset_readiness", "orphan_audit_log",
    ]
    missing_tables = [t for t in required_tables if t not in user_tables]
    summary["missing_required_tables"] = missing_tables
    if missing_tables:
        errors.append(f"Missing required tables: {missing_tables}")

    # 4. Row counts
    counts = {t: cur.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0] for t in required_tables if t in user_tables}
    summary["table_counts"] = counts

    # 5. Verify P0 WPP & IMF fixes
    for did in ("AFG-06-WPP24-001", "AFG-06-IMF-WEO-OCT2026"):
        linked = cur.execute(
            """SELECT f.relative_path FROM dataset_files df
               JOIN files f ON df.file_id = f.file_id
               WHERE df.dataset_id = ?""",
            (did,),
        ).fetchall()
        for (p,) in linked:
            if "world_bank" in p.lower():
                errors.append(f"P0 VIOLATION: {did} still linked to World Bank file: {p}")

    # 6. Verify AFG-05-AFGHAN-BIOS-INDEX Reference-Only compliance
    bios = cur.execute(
        """SELECT license_id, redistribution_allowed, raw_file_available, processed_file_available, verification_status
           FROM datasets WHERE dataset_id = 'AFG-05-AFGHAN-BIOS-INDEX'"""
    ).fetchone()
    bios_rows = cur.execute("SELECT COUNT(*) FROM afghan_bios_directory_index").fetchone()[0]
    bios_files = cur.execute("SELECT COUNT(*) FROM dataset_files WHERE dataset_id = 'AFG-05-AFGHAN-BIOS-INDEX'").fetchone()[0]
    summary["afghan_bios_reference_only"] = {
        "metadata": list(bios) if bios else None,
        "table_rows": bios_rows,
        "linked_files": bios_files,
    }
    if not bios or bios[0] != "REVIEW-REQUIRED" or bios[1] != 0 or bios[2] != 0 or bios[3] != 0 or bios_rows != 0 or bios_files != 0:
        errors.append(f"COMPLIANCE VIOLATION: AFG-05-AFGHAN-BIOS-INDEX not strictly Reference-Only: {bios}, rows={bios_rows}, files={bios_files}")

    # 7. Provenance & DQC 100% coverage
    total_ds = cur.execute("SELECT COUNT(*) FROM datasets").fetchone()[0]
    prov_ds = cur.execute("SELECT COUNT(DISTINCT dataset_id) FROM provenance WHERE dataset_id IS NOT NULL").fetchone()[0]
    dqc_ds = cur.execute("SELECT COUNT(DISTINCT dataset_id) FROM data_quality_checks WHERE dataset_id IS NOT NULL").fetchone()[0]
    summary["provenance_coverage"] = f"{prov_ds}/{total_ds}"
    summary["dqc_coverage"] = f"{dqc_ds}/{total_ds}"
    if prov_ds != total_ds:
        errors.append(f"Incomplete provenance coverage: {prov_ds}/{total_ds}")
    if dqc_ds != total_ds:
        errors.append(f"Incomplete data_quality_checks coverage: {dqc_ds}/{total_ds}")

    # 8. Primary duplicate key groups invariant (is_derived = 0)
    dup_groups = cur.execute(
        """SELECT COUNT(*) FROM (
               SELECT dataset_id, indicator_id, geography_id, time_id,
                      COALESCE(disaggregation_dimension, ''), COALESCE(disaggregation_value, ''),
                      observation_status, COUNT(*) AS cnt
               FROM observations
               WHERE is_derived = 0
               GROUP BY 1, 2, 3, 4, 5, 6, 7
               HAVING cnt > 1
           )"""
    ).fetchone()[0]
    summary["primary_duplicate_key_groups"] = dup_groups
    if dup_groups != 0:
        errors.append(f"Found {dup_groups} duplicate key groups in primary observations (is_derived = 0)")

    # 9. Verify Ghazni typo fix
    ghanzi_cnt = sum(
        cur.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "{c}" = \'Ghanzi\'').fetchone()[0]
        for t, c in [
            ("administrative_units", "name_en"),
            ("geographies", "name_en"),
            ("earthquakes", "province_en"),
            ("facilities_health", "province_en"),
            ("facilities_education", "province_en"),
            ("airports", "province_en"),
        ]
    )
    summary["remaining_ghanzi_typos"] = ghanzi_cnt
    if ghanzi_cnt != 0:
        errors.append(f"Found {ghanzi_cnt} remaining 'Ghanzi' typo rows")

    # 10. Verify all paths in files table exist on disk
    missing_files = [rel for (rel,) in cur.execute("SELECT relative_path FROM files").fetchall() if not (ROOT / Path(rel)).exists()]
    summary["missing_disk_files"] = len(missing_files)
    if missing_files:
        errors.append(f"{len(missing_files)} files in DB missing on disk: {missing_files[:5]}")

    # 11. Coverage by domain
    domain_cov = cur.execute(
        """SELECT section_id,
                  COUNT(*) AS total_datasets,
                  SUM(raw_file_available) AS with_raw,
                  SUM(processed_file_available) AS with_processed
           FROM datasets
           GROUP BY section_id
           ORDER BY section_id"""
    ).fetchall()
    summary["domain_coverage"] = [
        {"section_id": r[0], "total": r[1], "raw_available": r[2], "processed_available": r[3]}
        for r in domain_cov
    ]

    # 12. Observations breakdown
    obs_by_status = cur.execute(
        """SELECT observation_status, is_derived, COUNT(*)
           FROM observations
           GROUP BY observation_status, is_derived
           ORDER BY COUNT(*) DESC"""
    ).fetchall()
    summary["observations_by_status"] = [
        {"status": r[0], "is_derived": r[1], "count": r[2]} for r in obs_by_status
    ]
    conn.close()

    # 13. DuckDB check
    if DUCKDB_PATH.exists():
        try:
            import duckdb

            dconn = duckdb.connect(str(DUCKDB_PATH), read_only=True)
            dtables = sorted(r[0] for r in dconn.execute("SELECT table_name FROM duckdb_tables() ORDER BY table_name").fetchall())
            dviews = sorted(r[0] for r in dconn.execute("SELECT view_name FROM duckdb_views() WHERE internal = false ORDER BY view_name").fetchall())
            dobs = dconn.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
            summary["duckdb_verified"] = True
            summary["duckdb_tables"] = len(dtables)
            summary["duckdb_views"] = len(dviews)
            summary["duckdb_observations"] = dobs
            summary["duckdb_has_sqlite_sequence"] = "sqlite_sequence" in dtables
            if "sqlite_sequence" in dtables:
                errors.append("DuckDB contains leaked system table sqlite_sequence")
            if len(dtables) != 36:
                errors.append(f"Expected 36 DuckDB tables, got {len(dtables)}")
            if len(dviews) != 6:
                errors.append(f"Expected 6 DuckDB views, got {len(dviews)}")
            if "v_provincial_commercial_index" in dviews:
                errors.append("Deprecated view v_provincial_commercial_index exists in DuckDB")
            if "v_experimental_infrastructure_coverage" not in dviews:
                errors.append("View v_experimental_infrastructure_coverage missing in DuckDB")
            dconn.close()
        except Exception as e:
            errors.append(f"DuckDB verification failed: {e}")
    else:
        summary["duckdb_verified"] = False
        errors.append("DuckDB mirror missing")

    summary["errors"] = errors
    summary["passed"] = len(errors) == 0

    out = ROOT / "reports" / "validation_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())

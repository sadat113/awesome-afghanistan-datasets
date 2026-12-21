#!/usr/bin/env python3
"""Export compact JSON & GeoJSON assets for the GitHub Pages interactive dashboard (docs/)."""
from __future__ import annotations

import csv
import json
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
DOCS_DATA = ROOT / "docs" / "data"
DOCS_DATA.mkdir(parents=True, exist_ok=True)


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    kpis = {
        "total_datasets": cur.execute("SELECT COUNT(*) FROM datasets").fetchone()[0],
        "raw_datasets": cur.execute("SELECT COUNT(*) FROM datasets WHERE raw_file_available=1").fetchone()[0],
        "processed_datasets": cur.execute("SELECT COUNT(*) FROM datasets WHERE processed_file_available=1").fetchone()[0],
        "total_observations": cur.execute("SELECT COUNT(*) FROM observations").fetchone()[0],
        "admin_units": cur.execute("SELECT COUNT(*) FROM administrative_units").fetchone()[0],
        "orphans_resolved": cur.execute("SELECT COUNT(*) FROM orphan_audit_log").fetchone()[0],
        "tables_count": 19,
    }

    domains = [
        dict(r)
        for r in cur.execute("""
            SELECT section_id, section_name, COUNT(*) AS total,
                   SUM(raw_file_available) AS raw_files,
                   SUM(processed_file_available) AS processed_files
            FROM datasets
            GROUP BY section_id, section_name
            ORDER BY section_id
        """).fetchall()
    ]

    obs_status = [
        dict(r)
        for r in cur.execute("""
            SELECT observation_status AS status, COUNT(*) AS count
            FROM observations
            GROUP BY observation_status
            ORDER BY count DESC
        """).fetchall()
    ]

    # UN WPP 2024 population (1950-2100)
    wpp = [
        dict(r)
        for r in cur.execute("""
            SELECT t.year, o.observation_status AS status, ROUND(o.value_numeric / 1000.0, 3) AS pop_millions
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE o.dataset_id = 'AFG-06-WPP24-001' AND i.indicator_code = 'TPopulation1July'
            ORDER BY t.year
        """).fetchall()
    ]

    # IMF WEO all 8 indicators
    imf_rows = cur.execute("""
        SELECT i.indicator_code AS code, i.indicator_name AS name, o.unit,
               t.year, o.observation_status AS status, ROUND(o.value_numeric, 3) AS val
        FROM observations o
        JOIN indicators i ON o.indicator_id = i.indicator_id
        JOIN time_dimensions t ON o.time_id = t.time_id
        WHERE o.dataset_id = 'AFG-06-IMF-WEO-OCT2026'
        ORDER BY i.indicator_code, t.year
    """).fetchall()
    imf: dict[str, dict] = {}
    for r in imf_rows:
        c = r["code"]
        if c not in imf:
            imf[c] = {"name": r["name"], "unit": r["unit"], "series": []}
        imf[c]["series"].append({"year": r["year"], "status": r["status"], "value": r["val"]})

    # NASA POWER annual mean T2M & PRECTOTCORR by city
    clim_rows = cur.execute("""
        SELECT g.name_en AS city, i.indicator_code AS param, t.year, ROUND(AVG(o.value_numeric), 2) AS val
        FROM observations o
        JOIN indicators i ON o.indicator_id = i.indicator_id
        JOIN geographies g ON o.geography_id = g.geography_id
        JOIN time_dimensions t ON o.time_id = t.time_id
        WHERE o.dataset_id = 'AFG03-AIR-001' AND i.indicator_code IN ('T2M', 'PRECTOTCORR')
        GROUP BY g.name_en, i.indicator_code, t.year
        ORDER BY g.name_en, i.indicator_code, t.year
    """).fetchall()
    climate: dict[str, dict[str, list]] = {}
    for r in clim_rows:
        climate.setdefault(r["city"], {}).setdefault(r["param"], []).append({"year": r["year"], "value": r["val"]})

    # WFP top 8 commodities annual average price (AFN)
    top_comms = [
        r[0]
        for r in cur.execute("""
            SELECT i.indicator_name
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES'
            GROUP BY i.indicator_name
            ORDER BY COUNT(*) DESC
            LIMIT 8
        """).fetchall()
    ]
    wfp: dict[str, list] = {}
    for comm in top_comms:
        rows = cur.execute("""
            SELECT t.year, ROUND(AVG(o.value_numeric), 2) AS avg_afn, MAX(o.unit) AS unit
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES' AND i.indicator_name = ?
            GROUP BY t.year
            ORDER BY t.year
        """, (comm,)).fetchall()
        wfp[comm] = [dict(r) for r in rows]

    # Spatial layers
    spatial = [dict(r) for r in cur.execute("SELECT * FROM spatial_layer_metadata ORDER BY layer_id").fetchall()]

    # Airports
    airports = []
    ap_csv = ROOT / "data" / "processed" / "geography" / "ourairports_afghanistan.csv"
    if ap_csv.exists():
        with open(ap_csv, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                try:
                    lat = float(r["latitude_deg"])
                    lon = float(r["longitude_deg"])
                except (ValueError, TypeError, KeyError):
                    continue
                airports.append({
                    "name": r.get("name"),
                    "type": r.get("type"),
                    "municipality": r.get("municipality") or "",
                    "lat": round(lat, 5),
                    "lon": round(lon, 5),
                })

    # Catalogue (186 datasets)
    catalogue = [
        dict(r)
        for r in cur.execute("""
            SELECT dataset_id, section_id, title, publisher, category,
                   COALESCE(license, license_id) AS license,
                   record_count, raw_file_available, processed_file_available,
                   verification_status, source_url
            FROM datasets
            ORDER BY raw_file_available DESC, section_id, dataset_id
        """).fetchall()
    ]

    payload = {
        "kpis": kpis,
        "domains": domains,
        "obs_status": obs_status,
        "wpp": wpp,
        "imf": imf,
        "climate": climate,
        "wfp": wfp,
        "spatial": spatial,
        "airports": airports,
        "catalogue": catalogue,
    }
    out_json = DOCS_DATA / "dashboard_data.json"
    out_json.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

    # Copy ADM1 34 provinces GeoJSON for Leaflet map
    adm1_src = ROOT / "data" / "raw" / "geography" / "geoboundaries_AFG_ADM1_simplified.geojson"
    if adm1_src.exists():
        shutil.copy2(adm1_src, DOCS_DATA / "afg_adm1.geojson")

    conn.close()
    print(f"Exported {out_json.name} ({out_json.stat().st_size / 1024:.1f} KB) + afg_adm1.geojson")


if __name__ == "__main__":
    main()

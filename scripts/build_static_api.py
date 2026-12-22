#!/usr/bin/env python3
"""
Build Production Static REST JSON API under docs/api/v1/
Generates versioned JSON endpoints, OpenAPI 3.1 spec, and TypeScript definitions
directly from database/afghanistan_datasets.sqlite for zero-friction developer adoption.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
API_DIR = ROOT / "docs" / "api" / "v1"
API_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://sadat113.github.io/awesome-afghanistan-datasets/api/v1"
UTC_NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_endpoint(filename: str, data: Any, description: str) -> dict[str, Any]:
    path = API_DIR / filename
    envelope = {
        "api_version": "1.0.0",
        "database_version": "5.0.0",
        "generated_at_utc": UTC_NOW,
        "count": len(data) if isinstance(data, list) else 1,
        "data": data,
    }
    raw = json.dumps(envelope, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    path.write_bytes(raw)
    return {
        "endpoint": f"{BASE_URL}/{filename}",
        "path": f"/api/v1/{filename}",
        "description": description,
        "record_count": envelope["count"],
        "size_kb": round(len(raw) / 1024.0, 2),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    manifest: list[dict[str, Any]] = []

    # 1. Provinces (34 provinces with EN/FA/PS names, centroids, facilities, seismic & climate warming)
    warming = {r["city"].lower(): dict(r) for r in cur.execute("SELECT * FROM v_climate_warming_by_province").fetchall()}
    provs = []
    for r in cur.execute("SELECT * FROM v_province_profile").fetchall():
        d = dict(r)
        w = warming.get((d["province_en"] or "").lower())
        if not w:
            for k, v in warming.items():
                if k[:5] == (d["province_en"] or "").lower()[:5]:
                    w = v
                    break
        d["mean_temp_1981_1995_c"] = w["mean_temp_1981_1995"] if w else None
        d["mean_temp_2011_2025_c"] = w["mean_temp_2011_2025"] if w else None
        d["warming_delta_45y_c"] = w["warming_delta_c"] if w else None
        provs.append(d)
    manifest.append(write_endpoint("provinces.json", provs, "All 34 Afghanistan provinces with EN/Dari/Pashto names, P-codes, facilities, earthquakes & climate warming"))

    # 2. Districts (398 ADM2 units)
    districts = [
        dict(r)
        for r in cur.execute("""
            SELECT pcode, name_en AS district_en, cod_version
            FROM administrative_units
            WHERE admin_level = 2
            ORDER BY name_en
        """).fetchall()
    ]
    manifest.append(write_endpoint("districts.json", districts, "All 398 Afghanistan districts (ADM2) with geoBoundaries P-codes"))

    # 3. Airports (81)
    airports = [
        dict(r)
        for r in cur.execute("""
            SELECT airport_id, ident, iata_code, type, name, municipality,
                   province_en, province_pcode, latitude, longitude, elevation_ft
            FROM airports ORDER BY name
        """).fetchall()
    ]
    manifest.append(write_endpoint("airports.json", airports, "All 81 Afghanistan airports & airfields with coordinates, elevation & province join"))

    # 4. Health Facilities (641)
    health = [
        dict(r)
        for r in cur.execute("""
            SELECT facility_id, name, amenity, healthcare, operator,
                   province_en, province_pcode, latitude, longitude
            FROM facilities_health ORDER BY province_en, name
        """).fetchall()
    ]
    manifest.append(write_endpoint("health_facilities.json", health, "All 641 HOTOSM/OSM Afghanistan health facilities with coordinates & province join"))

    # 5. Education Facilities (3,456)
    edu = [
        dict(r)
        for r in cur.execute("""
            SELECT facility_id, name, amenity, operator,
                   province_en, province_pcode, latitude, longitude
            FROM facilities_education ORDER BY province_en, name
        """).fetchall()
    ]
    manifest.append(write_endpoint("education_facilities.json", edu, "All 3,456 HOTOSM/OSM Afghanistan schools & universities with coordinates & province join"))

    # 6. Major Historical Earthquakes (M >= 5.0)
    eq = [
        dict(r)
        for r in cur.execute("""
            SELECT event_id, time_utc, year, magnitude, mag_type, depth_km,
                   place, province_en, province_pcode, latitude, longitude, usgs_url
            FROM earthquakes WHERE magnitude >= 5.0 ORDER BY time_utc DESC
        """).fetchall()
    ]
    manifest.append(write_endpoint("earthquakes_major.json", eq, "All USGS historical Afghanistan earthquakes with magnitude >= 5.0 (1900-2026)"))

    # 7. Latest Macroeconomic Snapshot
    macro = [dict(r) for r in cur.execute("SELECT * FROM v_macro_latest").fetchall()]
    manifest.append(write_endpoint("macro_latest.json", macro, "Latest actual/estimate macroeconomic & demographic indicators (IMF WEO, World Bank WDI, UN WPP 2024)"))

    # 8. Climate Warming by Province
    clim = [dict(r) for r in cur.execute("SELECT * FROM v_climate_warming_by_province").fetchall()]
    manifest.append(write_endpoint("climate_warming.json", clim, "45-year NASA POWER temperature warming delta (1981-1995 vs 2011-2025) across all 34 provinces"))

    # 9. WFP Food Price Trends
    wfp = [dict(r) for r in cur.execute("SELECT * FROM v_wfp_food_price_trends").fetchall()]
    manifest.append(write_endpoint("food_prices_trends.json", wfp, "WFP annual Afghanistan market food price trends (AFN)"))

    # 10. Full Dataset Catalogue (dynamic count: 191)
    ds = [
        dict(r)
        for r in cur.execute("""
            SELECT dataset_id, section_id, section_name, title, publisher, category,
                   license, redistribution_allowed, record_count,
                   raw_file_available, processed_file_available, verification_status, source_url
            FROM datasets ORDER BY section_id, dataset_id
        """).fetchall()
    ]
    manifest.append(write_endpoint("datasets.json", ds, f"Complete {len(ds)}-dataset metadata catalogue with licensing & verification statuses"))

    # Discovery Index (index.json)
    index_obj = {
        "name": "Awesome Afghanistan Datasets Static REST API",
        "api_version": "1.0.0",
        "database_version": "5.0.0",
        "generated_at_utc": UTC_NOW,
        "base_url": BASE_URL,
        "license": "MIT (API/Schema) + Upstream Open Data Licenses",
        "openapi_spec": f"{BASE_URL}/openapi.json",
        "typescript_types": f"{BASE_URL}/afgdata.d.ts",
        "endpoints": manifest,
    }
    (API_DIR / "index.json").write_text(json.dumps(index_obj, indent=2, ensure_ascii=False), encoding="utf-8")

    # OpenAPI 3.1.0 Specification
    paths_obj = {}
    for ep in manifest:
        paths_obj[f"/{Path(ep['path']).name}"] = {
            "get": {
                "summary": ep["description"],
                "responses": {
                    "200": {
                        "description": "Successful JSON response envelope",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    }
                },
            }
        }
    openapi = {
        "openapi": "3.1.0",
        "info": {
            "title": "Awesome Afghanistan Datasets — Public Open Data API",
            "version": "1.0.0",
            "description": "Zero-auth, CORS-enabled Static REST JSON API for Afghanistan open data (34 provinces, 398 districts, health/education facilities, airports, USGS earthquakes, IMF/WDI/WPP macroeconomics, NASA climate & WFP food prices).",
            "license": {"name": "MIT"},
        },
        "servers": [{"url": BASE_URL, "description": "GitHub Pages Global CDN"}],
        "paths": paths_obj,
    }
    (API_DIR / "openapi.json").write_text(json.dumps(openapi, indent=2, ensure_ascii=False), encoding="utf-8")

    # TypeScript Definitions (afgdata.d.ts)
    dts = """// TypeScript definitions for Awesome Afghanistan Datasets API v1.0 (DB v5.0.0)
// Usage: fetch('https://sadat113.github.io/awesome-afghanistan-datasets/api/v1/provinces.json')

export interface ApiEnvelope<T> {
  api_version: string;
  database_version: string;
  generated_at_utc: string;
  count: number;
  data: T[];
}

export interface ProvinceProfile {
  pcode: string;
  province_en: string;
  province_fa: string | null;
  province_ps: string | null;
  centroid_lat: number | null;
  centroid_lon: number | null;
  health_facilities: number;
  education_facilities: number;
  airports_count: number;
  earthquakes_total: number;
  max_earthquake_mag: number | null;
  mean_temp_1981_1995_c: number | null;
  mean_temp_2011_2025_c: number | null;
  warming_delta_45y_c: number | null;
}

export interface District {
  pcode: string;
  district_en: string;
  cod_version: string;
}

export interface Airport {
  airport_id: string;
  ident: string | null;
  iata_code: string | null;
  type: string | null;
  name: string;
  municipality: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
  elevation_ft: number | null;
}

export interface Facility {
  facility_id: string;
  name: string | null;
  amenity: string | null;
  healthcare?: string | null;
  operator: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
}

export interface EarthquakeEvent {
  event_id: string;
  time_utc: string;
  year: number;
  magnitude: number;
  mag_type: string | null;
  depth_km: number | null;
  place: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
  usgs_url: string | null;
}
"""
    (API_DIR / "afgdata.d.ts").write_text(dts, encoding="utf-8")

    conn.close()
    print(f"Built Static REST API v1: {len(manifest)} JSON endpoints + index.json + openapi.json + afgdata.d.ts")
    for m in manifest:
        print(f"  {m['path']:38s} | {m['record_count']:5d} rows | {m['size_kb']:7.2f} KB")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Extract and inspect downloaded raw archives (ZIP/GeoJSON/TXT) into data/processed/."""
from __future__ import annotations
import csv
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"


def extract_geonames_places() -> int:
    src = RAW / "geography" / "geonames_AF.txt"
    if not src.exists():
        return 0
    out = PROC / "geography" / "geonames_afghanistan_populated_and_admin.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "geonameid", "name", "asciiname", "latitude", "longitude",
        "feature_class", "feature_code", "admin1_code", "admin2_code",
        "population", "elevation", "dem", "timezone", "modification_date",
    ]
    rows = []
    with open(src, encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 19:
                continue
            fclass = parts[6]
            fcode = parts[7]
            if fclass in ("A", "P", "H", "T") and (fclass == "A" or fcode in ("PPLC", "PPLA", "PPLA2", "PPLA3", "PPL", "STM", "LK", "MT", "PK")):
                rows.append({
                    "geonameid": parts[0],
                    "name": parts[1],
                    "asciiname": parts[2],
                    "latitude": parts[4],
                    "longitude": parts[5],
                    "feature_class": fclass,
                    "feature_code": fcode,
                    "admin1_code": parts[10],
                    "admin2_code": parts[11],
                    "population": parts[14] or "0",
                    "elevation": parts[15],
                    "dem": parts[16],
                    "timezone": parts[17],
                    "modification_date": parts[18],
                })
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def extract_geojson_attribute_tables() -> dict[str, int]:
    counts: dict[str, int] = {}
    for gj_path in (RAW / "geography").glob("*.geojson"):
        try:
            data = json.loads(gj_path.read_text(encoding="utf-8"))
            feats = data.get("features") or []
            if not feats:
                continue
            props_keys = sorted({k for ft in feats for k in (ft.get("properties") or {}).keys()})
            out = PROC / "geography" / f"{gj_path.stem}_attributes.csv"
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=props_keys + ["geometry_type"])
                w.writeheader()
                for ft in feats:
                    row = dict(ft.get("properties") or {})
                    row["geometry_type"] = (ft.get("geometry") or {}).get("type") or "NULL"
                    w.writerow(row)
            counts[gj_path.name] = len(feats)
        except Exception:
            continue
    return counts


def main() -> None:
    gn_count = extract_geonames_places()
    gj_counts = extract_geojson_attribute_tables()
    print(f"Extracted GeoNames features: {gn_count}; GeoJSON tables: {gj_counts}")


if __name__ == "__main__":
    main()

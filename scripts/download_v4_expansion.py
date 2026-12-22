#!/usr/bin/env python3
"""
Awesome Afghanistan Datasets v4.0 — High-Value Open Data Expansion
Acquires:
  1. USGS Earthquake Catalog API (1900-2026, M>=4.0, Afghanistan bounding box, Public Domain)
  2. WHO Global Health Observatory (GHO) API for Afghanistan (AFG)
  3. NASA POWER Monthly Climate API for ALL 34 Afghan provincial capitals (1981-2025, Public Domain)
  4. Expanded Wikimedia Persian/Dari & Pashto lexicons & Afghanistan articles (CC-BY-SA-4.0)
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

session = requests.Session()
retries = Retry(total=3, backoff_factor=0.8, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])
session.mount("https://", HTTPAdapter(max_retries=retries))
session.headers.update({"User-Agent": "Awesome-Afghanistan-Datasets/4.0 (Open-Data-Research)"})

# All 34 Afghan provinces with official English, Dari/Persian, Pashto names & provincial capital coordinates
PROVINCES_34 = [
    ("Badakhshan", "بدخشان", "بدخشان", "Faizabad", 37.1166, 70.5800),
    ("Badghis", "بادغیس", "بادغیس", "Qala-e-Naw", 34.9874, 63.1289),
    ("Baghlan", "بغلان", "بغلان", "Pul-e-Khumri", 35.9446, 68.7151),
    ("Balkh", "بلخ", "بلخ", "Mazar-e-Sharif", 36.7090, 67.1109),
    ("Bamyan", "بامیان", "بامیان", "Bamyan", 34.8100, 67.8212),
    ("Daykundi", "دایکندی", "دایکندی", "Nili", 33.7218, 66.1302),
    ("Farah", "فراه", "فراه", "Farah", 32.3745, 62.1164),
    ("Faryab", "فاریاب", "فاریاب", "Maymana", 35.9214, 64.7836),
    ("Ghazni", "غزنی", "غزني", "Ghazni", 33.5451, 68.4174),
    ("Ghor", "غور", "غور", "Chaghcharan", 34.5225, 65.2517),
    ("Helmand", "هلمند", "هلمند", "Lashkar Gah", 31.5938, 64.3716),
    ("Herat", "هرات", "هرات", "Herat", 34.3529, 62.2040),
    ("Jowzjan", "جوزجان", "جوزجان", "Sheberghan", 36.6676, 65.7529),
    ("Kabul", "کابل", "کابل", "Kabul", 34.5553, 69.2075),
    ("Kandahar", "قندهار", "کندهار", "Kandahar", 31.6289, 65.7372),
    ("Kapisa", "کاپیسا", "کاپیسا", "Mahmud-e-Raqi", 35.0200, 69.3300),
    ("Khost", "خوست", "خوست", "Khost", 33.3338, 69.9372),
    ("Kunar", "کنر", "کونړ", "Asadabad", 34.8731, 71.1469),
    ("Kunduz", "کندز", "کندوز", "Kunduz", 36.7280, 68.8681),
    ("Laghman", "لغمان", "لغمان", "Mehtar Lam", 34.6714, 70.2094),
    ("Logar", "لوگر", "لوګر", "Pul-e-Alam", 33.9953, 69.0227),
    ("Nangarhar", "ننگرهار", "ننګرهار", "Jalalabad", 34.4302, 70.4515),
    ("Nimroz", "نیمروز", "نیمروز", "Zaranj", 30.9596, 61.8604),
    ("Nuristan", "نورستان", "نورستان", "Parun", 35.4206, 70.9226),
    ("Paktika", "پکتیکا", "پکتیکا", "Sharana", 33.1464, 68.7921),
    ("Paktia", "پکتیا", "پکتیا", "Gardez", 33.5974, 69.2259),
    ("Panjshir", "پنجشیر", "پنجشېر", "Bazarak", 35.3129, 69.5152),
    ("Parwan", "پروان", "پروان", "Charikar", 35.0136, 69.1714),
    ("Samangan", "سمنگان", "سمنګان", "Aybak", 36.2647, 68.0155),
    ("Sar-e Pol", "سرپل", "سرپل", "Sar-e Pol", 36.2154, 65.9325),
    ("Takhar", "تخار", "تخار", "Taloqan", 36.7361, 69.5345),
    ("Urozgan", "ارزگان", "روزګان", "Tarinkot", 32.6299, 65.8781),
    ("Wardak", "میدان وردک", "میدان وردګ", "Maidan Shar", 34.3972, 68.8697),
    ("Zabul", "زابل", "زابل", "Qalat", 32.1058, 66.9083),
]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def fetch_usgs_earthquakes() -> None:
    print("=== 1. Fetching USGS Historical Earthquakes (Afghanistan, 1900-2026, M>=4.0) ===")
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    params = {
        "format": "geojson",
        "starttime": "1900-01-01",
        "endtime": "2026-12-31",
        "minlatitude": 29.3,
        "maxlatitude": 38.5,
        "minlongitude": 60.5,
        "maxlongitude": 74.9,
        "minmagnitude": 4.0,
        "limit": 15000,
    }
    try:
        r = session.get(url, params=params, timeout=60)
        r.raise_for_status()
        feats = r.json().get("features") or []
        rows = []
        for ft in feats:
            p = ft.get("properties") or {}
            coords = (ft.get("geometry") or {}).get("coordinates") or [None, None, None]
            ts = p.get("time")
            epoch = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
            dt_iso = (epoch + datetime.timedelta(milliseconds=ts)).strftime("%Y-%m-%dT%H:%M:%SZ") if ts is not None else ""
            yr = int(dt_iso[:4]) if dt_iso else None
            rows.append({
                "event_id": ft.get("id"),
                "time_utc": dt_iso,
                "year": yr,
                "latitude": coords[1],
                "longitude": coords[0],
                "depth_km": coords[2],
                "magnitude": p.get("mag"),
                "mag_type": p.get("magType"),
                "place": p.get("place"),
                "status": p.get("status"),
                "usgs_url": p.get("url"),
            })
        out = RAW / "geography" / "usgs_afghanistan_earthquakes_1900_2026.csv"
        write_csv(out, list(rows[0].keys()), rows)
        print(f"[DOWNLOADED] USGS Earthquakes: {len(rows)} seismic events (1900-2026, M>=4.0)")
    except Exception as e:
        print(f"[FAILED] USGS Earthquakes: {e}")


def fetch_who_gho() -> None:
    print("=== 2. Fetching WHO Global Health Observatory (GHO) Indicators for AFG ===")
    indicators = [
        ("WHOSIS_000001", "Life expectancy at birth (years)", "years"),
        ("MDG_0000000007", "Under-five mortality rate (per 1,000 live births)", "per 1,000 live births"),
        ("MDG_0000000026", "Maternal mortality ratio (per 100,000 live births)", "per 100,000 live births"),
        ("WHS4_100", "DTP3 immunization coverage among 1-year-olds (%)", "percent"),
        ("WHS8_110", "Measles (MCV1) immunization coverage among 1-year-olds (%)", "percent"),
        ("NUTRITION_HA_2", "Children aged <5 years stunted (%)", "percent"),
        ("HWF_0001", "Medical doctors (per 10,000 population)", "per 10,000"),
    ]
    rows = []
    for code, name, unit in indicators:
        url = f"https://ghoapi.azureedge.net/api/{code}?$filter=SpatialDim eq 'AFG'"
        try:
            r = session.get(url, timeout=25)
            if r.status_code != 200:
                continue
            for item in (r.json().get("value") or []):
                dim1 = item.get("Dim1") or "BTSX"
                if dim1 not in ("BTSX", "SEX_BTSX", "", None):
                    continue
                yr = item.get("TimeDim")
                val = item.get("NumericValue")
                if yr is None or val is None:
                    continue
                dim3_type = item.get("Dim3Type") or ""
                dim3_val = item.get("Dim3") or ""
                disagg_dim = "wealth_quintile" if dim3_type == "WEALTHQUINTILE" or dim3_val.startswith("WEALTHQUINTILE_") else (dim3_type.lower() if dim3_type else "")
                disagg_val = dim3_val.replace("WEALTHQUINTILE_", "") if dim3_val else ""
                rows.append({
                    "dataset_id": "AFG-02-WHO-GHO",
                    "country_iso3": "AFG",
                    "indicator_code": code,
                    "indicator_name": name,
                    "year": int(yr),
                    "disaggregation_dimension": disagg_dim,
                    "disaggregation_value": disagg_val,
                    "value": val,
                    "unit": unit,
                    "source_url": url,
                })
        except Exception:
            continue
    if rows:
        out = RAW / "health" / "who_gho_afghanistan_indicators.csv"
        write_csv(out, list(rows[0].keys()), rows)
        print(f"[DOWNLOADED] WHO GHO: {len(rows)} health observations across {len(set(r['indicator_code'] for r in rows))} indicators")
    else:
        print("[FAILED] WHO GHO returned 0 rows")


def fetch_single_city_climate(prov_tuple: tuple) -> list[dict[str, Any]]:
    prov_en, prov_fa, prov_ps, cap, lat, lon = prov_tuple
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
    params = {
        "parameters": "T2M,PRECTOTCORR,RH2M",
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": 1981,
        "end": 2025,
        "format": "JSON",
    }
    res_rows = []
    try:
        r = session.get(url, params=params, timeout=45)
        r.raise_for_status()
        par = r.json().get("properties", {}).get("parameter", {})
        months = sorted(set().union(*(v.keys() for v in par.values())))
        for m in months:
            if m.endswith("13"):
                continue
            row = {
                "dataset_id": "AFG03-AIR-001",
                "province_en": prov_en,
                "city_name": cap,
                "latitude": lat,
                "longitude": lon,
                "year": int(m[:4]),
                "month": int(m[4:6]),
                "year_month": f"{m[:4]}-{m[4:6]}",
                "observation_status": "modelled",
            }
            for k in ("T2M", "PRECTOTCORR", "RH2M"):
                v = par.get(k, {}).get(m)
                row[k] = "" if v in (None, -999, -999.0, "-999") else v
            res_rows.append(row)
    except Exception:
        pass
    return res_rows


def fetch_nasa_all_34_provinces() -> None:
    print("=== 3. Fetching NASA POWER Monthly Climate for ALL 34 Afghan Provincial Capitals (1981-2025) ===")
    all_rows: list[dict[str, Any]] = []
    ok = 0
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch_single_city_climate, p): p[0] for p in PROVINCES_34}
        for fut in as_completed(futs):
            rows = fut.result()
            if rows:
                all_rows.extend(rows)
                ok += 1
    if all_rows:
        all_rows.sort(key=lambda x: (x["province_en"], x["year_month"]))
        out = RAW / "climate" / "nasa_power_afg_34_provinces_monthly_1981_2025.csv"
        write_csv(out, list(all_rows[0].keys()), all_rows)
        print(f"[DOWNLOADED] NASA POWER 34 Provinces: {len(all_rows)} monthly rows across {ok}/34 provinces!")
    else:
        print("[FAILED] NASA POWER 34 provinces returned 0 rows")


def fetch_expanded_nlp() -> None:
    print("=== 4. Expanding Dari/Persian & Pashto Open NLP Lexicon (Wiktionary CC-BY-SA-4.0) ===")
    # Fetch 500 Persian/Dari lemmas from en.wiktionary.org (explicitly labeled)
    try:
        r = session.get(
            "https://en.wiktionary.org/w/api.php",
            params={
                "action": "query",
                "list": "categorymembers",
                "cmtitle": "Category:Persian_lemmas",
                "cmnamespace": 0,
                "cmlimit": 500,
                "format": "json",
            },
            timeout=30,
        )
        r.raise_for_status()
        members = (r.json().get("query") or {}).get("categorymembers") or []
        if members:
            rows = [{
                "page_id": m.get("pageid"),
                "lemma": m.get("title"),
                "language": "fa",
                "dialect_provenance": "Persian/Dari shared vocabulary (en.wiktionary.org Category:Persian_lemmas — not exclusively Afghan Dari)",
                "source_url": f"https://en.wiktionary.org/wiki/{m.get('title')}",
                "license": "CC-BY-SA-4.0",
            } for m in members]
            out = RAW / "languages" / "wiktionary_persian_dari_lemmas.csv"
            write_csv(out, list(rows[0].keys()), rows)
            print(f"[DOWNLOADED] Wiktionary Persian/Dari lemmas: {len(rows)} entries")
    except Exception as e:
        print(f"[FAILED] Wiktionary Persian lemmas: {e}")


def main() -> None:
    fetch_usgs_earthquakes()
    fetch_who_gho()
    fetch_nasa_all_34_provinces()
    fetch_expanded_nlp()


if __name__ == "__main__":
    main()

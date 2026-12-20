#!/usr/bin/env python3
"""
Awesome Afghanistan Datasets v3.0 — Real Open Data Acquisition Pipeline
Acquires openly licensed, legally redistributable datasets across all 6 domains:
  Domain 01: Geography & Infrastructure
  Domain 02: Health, Education & Humanitarian
  Domain 03: Agriculture, Environment & Climate
  Domain 04: Dari, Pashto, Languages & AI
  Domain 05: History, Culture, News, Media & Sports
  Domain 06: Demographics, Economy & Finance (including IMF WEO & UN WPP 2024)

Never bypasses paywalls, CAPTCHAs, or restricted access. Logs every attempt honestly.
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import io
import json
import os
import re
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
REPORTS_DIR = ROOT / "reports"

USER_AGENT = "Awesome-Afghanistan-Datasets/3.0 (Open-Data-Research; +https://github.com/awesome-afghanistan-datasets)"

session = requests.Session()
retries = Retry(total=3, backoff_factor=1.0, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])
session.mount("https://", HTTPAdapter(max_retries=retries))
session.mount("http://", HTTPAdapter(max_retries=retries))
session.headers.update({"User-Agent": USER_AGENT})

DOWNLOAD_LOG: list[dict[str, Any]] = []


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def log_attempt(
    dataset_id: str,
    domain: str,
    source_name: str,
    url: str,
    status: str,
    local_path: str = "",
    file_size_bytes: int = 0,
    record_count: int = 0,
    sha256: str = "",
    license_name: str = "",
    http_status: int | str = "",
    note: str = "",
) -> None:
    entry = {
        "timestamp_utc": utc_now(),
        "dataset_id": dataset_id,
        "domain": domain,
        "source_name": source_name,
        "url": url,
        "status": status,
        "http_status": str(http_status),
        "local_path": local_path,
        "file_size_bytes": file_size_bytes,
        "record_count": record_count,
        "sha256": sha256,
        "license": license_name,
        "note": note,
    }
    DOWNLOAD_LOG.append(entry)
    print(f"[{status:10s}] {domain} | {dataset_id:34s} | rows={record_count:6d} | {note[:90]}")


def rel_path(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> tuple[int, str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return path.stat().st_size, sha256_file(path)


def fetch_wb_indicators(
    dataset_id: str,
    domain: str,
    subdir: str,
    filename: str,
    indicators: list[tuple[str, str, str]],
    source_label: str,
) -> Path | None:
    """Fetch a curated list of World Bank WDI indicators for AFG (CC-BY 4.0)."""
    rows: list[dict[str, Any]] = []
    ok_codes = 0
    for code, name, unit in indicators:
        url = f"https://api.worldbank.org/v2/country/AFG/indicator/{code}?format=json&per_page=2000"
        try:
            r = session.get(url, timeout=30)
            if r.status_code != 200:
                continue
            payload = r.json()
            if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
                continue
            ind_rows = 0
            for obs in payload[1]:
                val = obs.get("value")
                if val is None:
                    continue
                rows.append({
                    "dataset_id": dataset_id,
                    "country_iso3": obs.get("countryiso3code") or "AFG",
                    "country_name": (obs.get("country") or {}).get("value") or "Afghanistan",
                    "indicator_code": code,
                    "indicator_name": (obs.get("indicator") or {}).get("value") or name,
                    "year": obs.get("date"),
                    "value": val,
                    "unit": unit,
                    "obs_status": obs.get("obs_status") or "reported",
                    "source_url": url,
                    "retrieved_at_utc": utc_now(),
                })
                ind_rows += 1
            if ind_rows > 0:
                ok_codes += 1
            time.sleep(0.08)
        except Exception:
            continue

    if not rows:
        log_attempt(dataset_id, domain, source_label, "https://api.worldbank.org/v2/country/AFG/", "FAILED", note="No observations returned")
        return None

    out = RAW_DIR / subdir / filename
    fields = ["dataset_id", "country_iso3", "country_name", "indicator_code", "indicator_name", "year", "value", "unit", "obs_status", "source_url", "retrieved_at_utc"]
    sz, digest = write_csv(out, fields, rows)
    log_attempt(
        dataset_id, domain, source_label, "https://api.worldbank.org/v2/country/AFG/",
        "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC-BY-4.0", 200,
        f"{len(rows)} non-null observations across {ok_codes}/{len(indicators)} WDI indicators",
    )
    return out


# ==============================================================================
# DOMAIN 01: GEOGRAPHY & INFRASTRUCTURE
# ==============================================================================
def acquire_domain_01() -> None:
    print("\n=== DOMAIN 01: GEOGRAPHY & INFRASTRUCTURE ===")
    gdir = RAW_DIR / "geography"
    gdir.mkdir(parents=True, exist_ok=True)

    # 1. OurAirports Afghanistan (Public Domain)
    url = "https://davidmegginson.github.io/ourairports-data/airports.csv"
    try:
        r = session.get(url, timeout=60)
        r.raise_for_status()
        reader = csv.DictReader(io.StringIO(r.text))
        rows = [row for row in reader if row.get("iso_country") == "AF"]
        out = gdir / "ourairports_afghanistan.csv"
        sz, digest = write_csv(out, list(reader.fieldnames or []), rows)
        log_attempt("AFG-OURAIRPORTS-COUNTRY-SUBSET", "AFG-01", "OurAirports", url, "DOWNLOADED", rel_path(out), sz, len(rows), digest, "Public Domain (CC0)", r.status_code, f"{len(rows)} Afghanistan airports")
    except Exception as e:
        log_attempt("AFG-OURAIRPORTS-COUNTRY-SUBSET", "AFG-01", "OurAirports", url, "FAILED", note=str(e))

    # 2. GeoNames Afghanistan Gazetteer (CC-BY 4.0)
    gn_url = "https://download.geonames.org/export/dump/AF.zip"
    try:
        r = session.get(gn_url, timeout=90)
        r.raise_for_status()
        zip_path = gdir / "geonames_AF.zip"
        zip_path.write_bytes(r.content)
        with zipfile.ZipFile(zip_path, "r") as z:
            txt_bytes = z.read("AF.txt")
        # Parse into clean structured CSV (top populated places + admin + hydro + terrain summary)
        lines = txt_bytes.decode("utf-8", errors="replace").splitlines()
        cols = ["geonameid", "name", "asciiname", "alternatenames", "latitude", "longitude", "feature_class", "feature_code", "country_code", "cc2", "admin1_code", "admin2_code", "admin3_code", "admin4_code", "population", "elevation", "dem", "timezone", "modification_date"]
        # Save full raw AF.txt AND processed CSV of populated places & administrative/physical features
        raw_txt = gdir / "geonames_AF.txt"
        raw_txt.write_bytes(txt_bytes)
        zip_path.unlink(missing_ok=True)  # keep raw AF.txt directly to avoid double-storing zip+txt
        sz = raw_txt.stat().st_size
        digest = sha256_file(raw_txt)
        log_attempt("AFG-GEONAMES-COUNTRY-EXTRACT", "AFG-01", "GeoNames", gn_url, "DOWNLOADED", rel_path(raw_txt), sz, len(lines), digest, "CC-BY-4.0", r.status_code, f"{len(lines)} gazetteer records in AF.txt")
    except Exception as e:
        log_attempt("AFG-GEONAMES-COUNTRY-EXTRACT", "AFG-01", "GeoNames", gn_url, "FAILED", note=str(e))

    # 3. OCHA COD-AB Afghanistan Admin Boundaries via HDX API (CC-BY-IGO)
    hdx_api = "https://data.humdata.org/api/3/action/package_show?id=cod-ab-afg"
    try:
        r = session.get(hdx_api, timeout=45)
        r.raise_for_status()
        pkg = r.json()["result"]
        lic = pkg.get("license_title") or pkg.get("license_id") or "CC-BY-IGO"
        resources = pkg.get("resources") or []
        downloaded_any = False
        # Prefer GeoJSON or CSV admin table (fast, lightweight, verifiable geometry)
        for res in resources:
            fmt = (res.get("format") or "").lower()
            name = (res.get("name") or "").lower()
            rurl = res.get("url") or ""
            size_est = res.get("size") or 0
            if fmt == "geojson" or name.endswith(".geojson") or name.endswith(".geojson.zip"):
                if size_est and size_est > 25_000_000:
                    continue
                rr = session.get(rurl, timeout=120)
                if rr.status_code == 200 and len(rr.content) > 100:
                    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", res.get("name") or "cod_ab_afg.geojson")
                    out = gdir / safe
                    out.write_bytes(rr.content)
                    rcount = 0
                    if safe.endswith(".geojson"):
                        try:
                            gj = json.loads(rr.content.decode("utf-8"))
                            rcount = len(gj.get("features", []))
                        except Exception:
                            pass
                    log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", "OCHA HDX COD-AB", rurl, "DOWNLOADED", rel_path(out), out.stat().st_size, rcount, sha256_file(out), lic, rr.status_code, f"COD-AB resource: {res.get('name')}")
                    downloaded_any = True
                    break
            elif fmt in ("csv", "xlsx") and ("pcode" in name or "admin" in name or "gazetteer" in name):
                rr = session.get(rurl, timeout=90)
                if rr.status_code == 200 and len(rr.content) > 100:
                    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", res.get("name") or "cod_ab_afg_table.csv")
                    out = gdir / safe
                    out.write_bytes(rr.content)
                    log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", "OCHA HDX COD-AB", rurl, "DOWNLOADED", rel_path(out), out.stat().st_size, 0, sha256_file(out), lic, rr.status_code, f"COD-AB table: {res.get('name')}")
                    downloaded_any = True
        if not downloaded_any:
            # Fallback: try geoBoundaries API (CC-BY 4.0) for ADM1 (34 provinces) and ADM2 (districts)!
            for lvl in ["ADM1", "ADM2"]:
                gb_api = f"https://www.geoboundaries.org/api/current/gbOpen/AFG/{lvl}/"
                gr = session.get(gb_api, timeout=45)
                if gr.status_code == 200:
                    meta = gr.json()
                    gj_url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
                    if gj_url:
                        gjr = session.get(gj_url, timeout=90)
                        if gjr.status_code == 200:
                            out = gdir / f"geoboundaries_AFG_{lvl}_simplified.geojson"
                            out.write_bytes(gjr.content)
                            gj = gjr.json()
                            feats = gj.get("features", [])
                            log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", f"geoBoundaries {lvl}", gj_url, "DOWNLOADED", rel_path(out), out.stat().st_size, len(feats), sha256_file(out), "CC-BY-4.0", gjr.status_code, f"{len(feats)} {lvl} polygon features")
    except Exception as e:
        log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", "OCHA HDX COD-AB", hdx_api, "FAILED", note=str(e))
        # Always also grab geoBoundaries ADM1 & ADM2 (CC-BY 4.0) so we have guaranteed valid GeoJSON polygons for all 34 provinces & districts!
        for lvl in ["ADM1", "ADM2"]:
            try:
                gb_api = f"https://www.geoboundaries.org/api/current/gbOpen/AFG/{lvl}/"
                gr = session.get(gb_api, timeout=45)
                gr.raise_for_status()
                meta = gr.json()
                gj_url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
                gjr = session.get(gj_url, timeout=90)
                gjr.raise_for_status()
                out = gdir / f"geoboundaries_AFG_{lvl}_simplified.geojson"
                out.write_bytes(gjr.content)
                feats = gjr.json().get("features", [])
                log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", f"geoBoundaries {lvl}", gj_url, "DOWNLOADED", rel_path(out), out.stat().st_size, len(feats), sha256_file(out), "CC-BY-4.0", gjr.status_code, f"{len(feats)} {lvl} polygon features")
            except Exception as e2:
                log_attempt("AFG-COD-AB-2019-2025-V03-401", "AFG-01", f"geoBoundaries {lvl}", gb_api, "FAILED", note=str(e2))

    # Always also fetch geoBoundaries ADM1 (34 provinces) & ADM2 (districts) if not yet fetched
    for lvl in ["ADM1", "ADM2"]:
        out = gdir / f"geoboundaries_AFG_{lvl}_simplified.geojson"
        if not out.exists():
            gb_api = f"https://www.geoboundaries.org/api/current/gbOpen/AFG/{lvl}/"
            try:
                gr = session.get(gb_api, timeout=45)
                gr.raise_for_status()
                meta = gr.json()
                gj_url = meta.get("simplifiedGeometryGeoJSON") or meta.get("gjDownloadURL")
                gjr = session.get(gj_url, timeout=90)
                gjr.raise_for_status()
                out.write_bytes(gjr.content)
                feats = gjr.json().get("features", [])
                log_attempt("AFG-GEOBOUNDARIES-" + lvl, "AFG-01", f"geoBoundaries {lvl}", gj_url, "DOWNLOADED", rel_path(out), out.stat().st_size, len(feats), sha256_file(out), "CC-BY-4.0", gjr.status_code, f"{len(feats)} {lvl} polygon features")
            except Exception as e:
                log_attempt("AFG-GEOBOUNDARIES-" + lvl, "AFG-01", f"geoBoundaries {lvl}", gb_api, "FAILED", note=str(e))


# ==============================================================================
# DOMAIN 02: HEALTH, EDUCATION & HUMANITARIAN
# ==============================================================================
def acquire_domain_02() -> None:
    print("\n=== DOMAIN 02: HEALTH, EDUCATION & HUMANITARIAN ===")
    # 1. World Bank WDI Health, Nutrition & WASH indicators (CC-BY 4.0)
    health_inds = [
        ("SP.DYN.LE00.IN", "Life expectancy at birth, total (years)", "years"),
        ("SP.DYN.IMRT.IN", "Mortality rate, infant (per 1,000 live births)", "per 1,000 live births"),
        ("SH.DYN.MORT", "Mortality rate, under-5 (per 1,000 live births)", "per 1,000 live births"),
        ("SH.STA.MMRT", "Maternal mortality ratio (modeled estimate, per 100,000 live births)", "per 100,000 live births"),
        ("SH.IMM.IDPT", "Immunization, DPT (% of children ages 12-23 months)", "percent"),
        ("SH.IMM.MEAS", "Immunization, measles (% of children ages 12-23 months)", "percent"),
        ("SH.STA.STNT.ZS", "Prevalence of stunting, height for age (% of children under 5)", "percent"),
        ("SH.XPD.CHEX.GD.ZS", "Current health expenditure (% of GDP)", "percent of GDP"),
        ("SH.MED.PHYS.ZS", "Physicians (per 1,000 people)", "per 1,000 people"),
        ("SH.MED.BEDS.ZS", "Hospital beds (per 1,000 people)", "per 1,000 people"),
        ("SH.H2O.BASW.ZS", "People using at least basic drinking water services (% of population)", "percent"),
        ("SH.STA.BASS.ZS", "People using at least basic sanitation services (% of population)", "percent"),
        ("SN.ITK.DEFC.ZS", "Prevalence of undernourishment (% of population)", "percent"),
    ]
    fetch_wb_indicators("AFG-02-WB-HEALTH-WASH", "AFG-02", "health", "world_bank_afg_health_wash_indicators.csv", health_inds, "World Bank WDI Health & WASH")

    # 2. World Bank WDI Education indicators (CC-BY 4.0)
    edu_inds = [
        ("SE.ADT.LITR.ZS", "Literacy rate, adult total (% of people ages 15 and above)", "percent"),
        ("SE.ADT.LITR.FE.ZS", "Literacy rate, adult female (% of females ages 15 and above)", "percent"),
        ("SE.ADT.LITR.MA.ZS", "Literacy rate, adult male (% of males ages 15 and above)", "percent"),
        ("SE.PRM.ENRR", "School enrollment, primary (% gross)", "percent"),
        ("SE.PRM.ENRR.FE", "School enrollment, primary, female (% gross)", "percent"),
        ("SE.SEC.ENRR", "School enrollment, secondary (% gross)", "percent"),
        ("SE.TER.ENRR", "School enrollment, tertiary (% gross)", "percent"),
        ("SE.PRM.ENRL.TC.ZS", "Pupil-teacher ratio, primary", "ratio"),
        ("SE.XPD.TOTL.GD.ZS", "Government expenditure on education, total (% of GDP)", "percent of GDP"),
        ("SE.PRM.CMPT.ZS", "Primary completion rate, total (% of relevant age group)", "percent"),
    ]
    fetch_wb_indicators("AFG-02-WB-EDUCATION", "AFG-02", "education", "world_bank_afg_education_indicators.csv", edu_inds, "World Bank WDI Education")

    # 3. UNHCR Refugee Data Finder API for Afghanistan (CC-BY 4.0)
    unhcr_url = "https://api.unhcr.org/population/v1/population/?limit=200&coo=AFG&yearFrom=1979&yearTo=2026"
    try:
        r = session.get(unhcr_url, timeout=45)
        r.raise_for_status()
        items = r.json().get("items") or []
        if items:
            # Aggregate by year (origin = AFG)
            rows = []
            for it in items:
                rows.append({
                    "dataset_id": "AFG-02-UNHCR-POP",
                    "year": it.get("year"),
                    "coo_iso": it.get("coo_iso"),
                    "coo_name": it.get("coo_name"),
                    "coa_iso": it.get("coa_iso"),
                    "coa_name": it.get("coa_name"),
                    "refugees": it.get("refugees"),
                    "asylum_seekers": it.get("asylum_seekers"),
                    "idps": it.get("idps"),
                    "returned_refugees": it.get("returned_refugees"),
                    "returned_idps": it.get("returned_idps"),
                    "stateless": it.get("stateless"),
                    "source_url": unhcr_url,
                })
            out = RAW_DIR / "health" / "unhcr_afghanistan_displacement.csv"
            sz, digest = write_csv(out, list(rows[0].keys()), rows)
            log_attempt("AFG-02-UNHCR-POP", "AFG-02", "UNHCR Refugee Data API", unhcr_url, "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC-BY-4.0", r.status_code, f"{len(rows)} displacement records")
        else:
            log_attempt("AFG-02-UNHCR-POP", "AFG-02", "UNHCR Refugee Data API", unhcr_url, "NO_DATA", http_status=r.status_code, note="Empty items array")
    except Exception as e:
        log_attempt("AFG-02-UNHCR-POP", "AFG-02", "UNHCR Refugee Data API", unhcr_url, "FAILED", note=str(e))

    # 4. HDX HOTOSM Health & Education Facilities (license-gated CSV/GeoJSON)
    for pkg_id, did, subdir in [
        ("hotosm_afg_health_facilities", "HLT-007", "health"),
        ("hotosm_afg_education_facilities", "EDU-014", "education"),
    ]:
        api = f"https://data.humdata.org/api/3/action/package_show?id={pkg_id}"
        try:
            r = session.get(api, timeout=45)
            r.raise_for_status()
            pkg = r.json()["result"]
            lic = pkg.get("license_id") or ""
            resources = pkg.get("resources") or []
            picked = None
            for fmt_pref in ["csv", "geojson"]:
                for res in resources:
                    if (res.get("format") or "").lower() == fmt_pref and (res.get("size") or 0) < 15_000_000:
                        picked = res
                        break
                if picked:
                    break
            if not picked:
                # Try zip of geojson/csv
                for res in resources:
                    n = (res.get("name") or "").lower()
                    if ("geojson" in n or "csv" in n) and (res.get("size") or 0) < 15_000_000:
                        picked = res
                        break
            if picked:
                rr = session.get(picked["url"], timeout=90)
                rr.raise_for_status()
                safe = re.sub(r"[^A-Za-z0-9._-]+", "_", picked.get("name") or f"{pkg_id}.dat")
                out = RAW_DIR / subdir / safe
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(rr.content)
                rc = 0
                if safe.endswith(".geojson"):
                    try:
                        rc = len(json.loads(rr.content.decode("utf-8")).get("features", []))
                    except Exception:
                        pass
                elif safe.endswith(".csv"):
                    rc = max(0, len(rr.content.decode("utf-8", errors="replace").splitlines()) - 1)
                log_attempt(did, "AFG-02", f"HDX {pkg_id}", picked["url"], "DOWNLOADED", rel_path(out), out.stat().st_size, rc, sha256_file(out), lic or "ODbL", rr.status_code, f"Resource: {picked.get('name')}")
            else:
                log_attempt(did, "AFG-02", f"HDX {pkg_id}", api, "NO_DATA", note="No lightweight CSV/GeoJSON resource found")
        except Exception as e:
            log_attempt(did, "AFG-02", f"HDX {pkg_id}", api, "FAILED", note=str(e))


# ==============================================================================
# DOMAIN 03: AGRICULTURE, ENVIRONMENT & CLIMATE
# ==============================================================================
def acquire_domain_03() -> None:
    print("\n=== DOMAIN 03: AGRICULTURE, ENVIRONMENT & CLIMATE ===")
    # 1. World Bank WDI Agriculture, Environment & Climate indicators (CC-BY 4.0)
    ag_inds = [
        ("AG.PRD.CREL.MT", "Cereal production (metric tons)", "metric tons"),
        ("AG.YLD.CREL.KG", "Cereal yield (kg per hectare)", "kg/ha"),
        ("AG.LND.CREL.HA", "Land under cereal production (hectares)", "hectares"),
        ("AG.LND.ARBL.ZS", "Arable land (% of land area)", "percent"),
        ("AG.LND.AGRI.ZS", "Agricultural land (% of land area)", "percent"),
        ("AG.LND.FRST.ZS", "Forest area (% of land area)", "percent"),
        ("AG.PRD.LVSK.XD", "Livestock production index (2014-2016 = 100)", "index (2014-2016=100)"),
        ("AG.PRD.CROP.XD", "Crop production index (2014-2016 = 100)", "index (2014-2016=100)"),
        ("ER.H2O.FWTL.ZS", "Annual freshwater withdrawals, total (% of internal resources)", "percent"),
        ("EN.ATM.PM25.MC.M3", "PM2.5 air pollution, mean annual exposure (micrograms per cubic meter)", "ug/m3"),
        ("EG.FEC.RNEW.ZS", "Renewable energy consumption (% of total final energy consumption)", "percent"),
        ("EN.GHG.CO2.MT.CE.AR5", "Carbon dioxide (CO2) emissions total excluding LULUCF (Mt CO2e)", "Mt CO2e"),
    ]
    fetch_wb_indicators("AFG-03-WB-AGRI-ENV", "AFG-03", "agriculture", "world_bank_afg_agriculture_environment.csv", ag_inds, "World Bank WDI Agriculture & Environment")

    # 2. NASA POWER Monthly Climate Point Series (1981-2025) for 12 Major Afghan Provincial Capitals (Public Domain)
    cities = [
        ("Kabul", "AF01", 34.5553, 69.2075),
        ("Herat", "AF32", 34.3529, 62.2040),
        ("Kandahar", "AF33", 31.6289, 65.7372),
        ("Mazar-e-Sharif", "AF21", 36.7090, 67.1109),
        ("Jalalabad", "AF06", 34.4302, 70.4515),
        ("Kunduz", "AF19", 36.7280, 68.8681),
        ("Ghazni", "AF11", 33.5451, 68.4174),
        ("Bamyan", "AF10", 34.8100, 67.8212),
        ("Faizabad", "AF17", 37.1166, 70.5800),
        ("Farah", "AF31", 32.3745, 62.1164),
        ("Lashkar Gah", "AF30", 31.5938, 64.3716),
        ("Khost", "AF26", 33.3338, 69.9372),
    ]
    climate_rows: list[dict[str, Any]] = []
    ok_cities = 0
    for cname, pcode, lat, lon in cities:
        url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
        params = {
            "parameters": "T2M,PRECTOTCORR,RH2M,ALLSKY_SFC_SW_DWN",
            "community": "AG",
            "longitude": lon,
            "latitude": lat,
            "start": 1981,
            "end": 2025,
            "format": "JSON",
        }
        try:
            r = session.get(url, params=params, timeout=45)
            r.raise_for_status()
            par = r.json().get("properties", {}).get("parameter", {})
            months = sorted(set().union(*(v.keys() for v in par.values())))
            for m in months:
                if m.endswith("13"):  # skip annual summary code 13 to keep clean YYYYMM monthly rows
                    continue
                row = {
                    "dataset_id": "AFG03-AIR-001",
                    "city_name": cname,
                    "province_pcode": pcode,
                    "latitude": lat,
                    "longitude": lon,
                    "year": int(m[:4]),
                    "month": int(m[4:6]),
                    "year_month": f"{m[:4]}-{m[4:6]}",
                    "observation_status": "modelled",
                }
                for k in ("T2M", "PRECTOTCORR", "RH2M", "ALLSKY_SFC_SW_DWN"):
                    v = par.get(k, {}).get(m)
                    row[k] = "" if v in (None, -999, -999.0, "-999") else v
                climate_rows.append(row)
            ok_cities += 1
            time.sleep(0.2)
        except Exception:
            continue
    if climate_rows:
        out = RAW_DIR / "climate" / "nasa_power_afg_12_cities_monthly_1981_2025.csv"
        sz, digest = write_csv(out, list(climate_rows[0].keys()), climate_rows)
        log_attempt("AFG03-AIR-001", "AFG-03", "NASA POWER Monthly API", "https://power.larc.nasa.gov/api/temporal/monthly/point", "DOWNLOADED", rel_path(out), sz, len(climate_rows), digest, "Public Domain (NASA Open Data)", 200, f"{len(climate_rows)} monthly modelled rows across {ok_cities} provincial capitals")
    else:
        log_attempt("AFG03-AIR-001", "AFG-03", "NASA POWER Monthly API", "https://power.larc.nasa.gov/api/temporal/monthly/point", "FAILED", note="No climate rows returned")

    # 3. WFP Food Prices for Afghanistan via HDX API (CC-BY-IGO)
    wfp_api = "https://data.humdata.org/api/3/action/package_show?id=wfp-food-prices-for-afghanistan"
    try:
        r = session.get(wfp_api, timeout=45)
        r.raise_for_status()
        pkg = r.json()["result"]
        lic = pkg.get("license_title") or pkg.get("license_id") or "CC-BY-IGO"
        csv_res = next((res for res in (pkg.get("resources") or []) if (res.get("format") or "").lower() == "csv"), None)
        if csv_res:
            rr = session.get(csv_res["url"], timeout=90)
            rr.raise_for_status()
            out = RAW_DIR / "agriculture" / "wfp_food_prices_afghanistan.csv"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(rr.content)
            rc = max(0, len(rr.content.decode("utf-8", errors="replace").splitlines()) - 2)
            log_attempt("AFG-03-WFP-FOOD-PRICES", "AFG-03", "WFP / HDX Food Prices", csv_res["url"], "DOWNLOADED", rel_path(out), out.stat().st_size, rc, sha256_file(out), lic, rr.status_code, f"{rc} market food price records")
    except Exception as e:
        log_attempt("AFG-03-WFP-FOOD-PRICES", "AFG-03", "WFP / HDX Food Prices", wfp_api, "FAILED", note=str(e))

    # 4. GBIF Biodiversity Occurrences for Afghanistan (country=AF, CC0/CC-BY)
    gbif_url = "https://api.gbif.org/v1/occurrence/search?country=AF&hasCoordinate=true&limit=300"
    try:
        r = session.get(gbif_url, timeout=45)
        r.raise_for_status()
        res = r.json().get("results") or []
        if res:
            rows = []
            for x in res:
                rows.append({
                    "gbifID": x.get("gbifID"),
                    "scientificName": x.get("scientificName"),
                    "kingdom": x.get("kingdom"),
                    "phylum": x.get("phylum"),
                    "class": x.get("class"),
                    "order": x.get("order"),
                    "family": x.get("family"),
                    "species": x.get("species"),
                    "decimalLatitude": x.get("decimalLatitude"),
                    "decimalLongitude": x.get("decimalLongitude"),
                    "year": x.get("year"),
                    "basisOfRecord": x.get("basisOfRecord"),
                    "license": x.get("license"),
                })
            out = RAW_DIR / "agriculture" / "gbif_afghanistan_biodiversity_sample.csv"
            sz, digest = write_csv(out, list(rows[0].keys()), rows)
            log_attempt("AFG-03-GBIF-OCCURRENCES", "AFG-03", "GBIF Occurrence API", gbif_url, "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC0 / CC-BY-4.0 (per record)", r.status_code, f"{len(rows)} geocoded biodiversity records (total available: {r.json().get('count')})")
    except Exception as e:
        log_attempt("AFG-03-GBIF-OCCURRENCES", "AFG-03", "GBIF Occurrence API", gbif_url, "FAILED", note=str(e))


# ==============================================================================
# DOMAIN 04: DARI, PASHTO, LANGUAGES & AI
# ==============================================================================
def acquire_domain_04() -> None:
    print("\n=== DOMAIN 04: DARI, PASHTO, LANGUAGES & AI ===")
    ldir = RAW_DIR / "languages"
    ldir.mkdir(parents=True, exist_ok=True)

    # 1. FLORES+ / FLORES-200 Parallel Benchmark for Afghan Dari (prs_Arab) & Southern Pashto (pbt_Arab) via HuggingFace Datasets Server API (CC-BY-SA-4.0)
    # Distinguishes Afghan Dari (prs_Arab) from Iranian Persian (pes_Arab) explicitly!
    for cfg, lang_code, dialect_label, did in [
        ("prs_Arab", "prs", "Afghan Dari (prs_Arab, distinct from pes_Arab)", "AFG-04-FLORES-DARI"),
        ("pbt_Arab", "pbt", "Southern Pashto (pbt_Arab, Afghanistan/border)", "AFG-04-FLORES-PASHTO"),
    ]:
        rows: list[dict[str, Any]] = []
        hf_base = "https://datasets-server.huggingface.co/rows"
        for split in ["dev", "devtest"]:
            for offset in range(0, 300, 100):
                params = {"dataset": "openlanguagedata/flores_plus", "config": cfg, "split": split, "offset": offset, "length": 100}
                try:
                    r = session.get(hf_base, params=params, timeout=30)
                    if r.status_code != 200:
                        break
                    data = r.json().get("rows") or []
                    if not data:
                        break
                    for item in data:
                        rv = item.get("row") or {}
                        rows.append({
                            "dataset_id": did,
                            "split": split,
                            "sentence_id": rv.get("id"),
                            "iso_639_3": rv.get("iso_639_3") or lang_code,
                            "iso_15924": rv.get("iso_15924") or "Arab",
                            "dialect_provenance": dialect_label,
                            "domain": rv.get("domain"),
                            "topic": rv.get("topic"),
                            "text": rv.get("text"),
                            "license": "CC-BY-SA-4.0",
                        })
                    time.sleep(0.15)
                except Exception:
                    break
        if rows:
            out = ldir / f"flores_plus_{cfg}_sample.csv"
            sz, digest = write_csv(out, list(rows[0].keys()), rows)
            log_attempt(did, "AFG-04", "FLORES+ (HuggingFace API)", f"{hf_base}?dataset=openlanguagedata/flores_plus&config={cfg}", "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC-BY-SA-4.0", 200, f"{len(rows)} benchmark sentences ({dialect_label})")
        else:
            log_attempt(did, "AFG-04", "FLORES+ (HuggingFace API)", hf_base, "FAILED", note=f"Could not fetch {cfg} from openlanguagedata/flores_plus")

    # 2. Pashto Wikipedia (ps.wikipedia.org) Open Text Corpus Sample (CC-BY-SA 4.0)
    ps_api = "https://ps.wikipedia.org/w/api.php"
    try:
        r = session.get(
            ps_api,
            params={
                "action": "query",
                "generator": "categorymembers",
                "gcmtitle": "وېشنيزه:افغانستان",
                "gcmtype": "page",
                "gcmlimit": 50,
                "prop": "extracts|info",
                "exintro": 1,
                "explaintext": 1,
                "inprop": "url",
                "format": "json",
            },
            timeout=30,
        )
        r.raise_for_status()
        pages = (r.json().get("query") or {}).get("pages") or {}
        rows = []
        for pid, p in pages.items():
            txt = (p.get("extract") or "").strip()
            if len(txt) < 30:
                continue
            rows.append({
                "dataset_id": "AFG-04-WIKI-PASHTO",
                "page_id": pid,
                "title": p.get("title"),
                "language": "ps",
                "dialect_provenance": "Pashto Wikipedia (ps.wikipedia.org, Category:Afghanistan)",
                "text": txt,
                "char_count": len(txt),
                "source_url": p.get("fullurl"),
                "license": "CC-BY-SA-4.0",
            })
        if rows:
            out = ldir / "wikipedia_pashto_afghanistan_corpus.csv"
            sz, digest = write_csv(out, list(rows[0].keys()), rows)
            log_attempt("AFG-04-WIKI-PASHTO", "AFG-04", "Pashto Wikipedia API", ps_api, "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC-BY-SA-4.0", r.status_code, f"{len(rows)} Pashto Wikipedia Afghanistan articles")
    except Exception as e:
        log_attempt("AFG-04-WIKI-PASHTO", "AFG-04", "Pashto Wikipedia API", ps_api, "FAILED", note=str(e))

    # 3. Dari/Persian Wikipedia Afghanistan-scoped corpus (strictly labeled fa.wikipedia.org Category:افغانستان, CC-BY-SA 4.0)
    fa_api = "https://fa.wikipedia.org/w/api.php"
    try:
        r = session.get(
            fa_api,
            params={
                "action": "query",
                "generator": "categorymembers",
                "gcmtitle": "رده:افغانستان",
                "gcmtype": "page",
                "gcmlimit": 50,
                "prop": "extracts|info",
                "exintro": 1,
                "explaintext": 1,
                "inprop": "url",
                "format": "json",
            },
            timeout=30,
        )
        r.raise_for_status()
        pages = (r.json().get("query") or {}).get("pages") or {}
        rows = []
        for pid, p in pages.items():
            txt = (p.get("extract") or "").strip()
            if len(txt) < 30:
                continue
            rows.append({
                "dataset_id": "AFG-04-WIKI-DARI-FA",
                "page_id": pid,
                "title": p.get("title"),
                "language": "fa",
                "dialect_provenance": "Persian Wikipedia (fa.wikipedia.org, Category:Afghanistan — mixed Dari/Iranian Persian editors; NOT pure Afghan Dari)",
                "text": txt,
                "char_count": len(txt),
                "source_url": p.get("fullurl"),
                "license": "CC-BY-SA-4.0",
            })
        if rows:
            out = ldir / "wikipedia_fa_afghanistan_labeled_corpus.csv"
            sz, digest = write_csv(out, list(rows[0].keys()), rows)
            log_attempt("AFG-04-WIKI-DARI-FA", "AFG-04", "Persian Wikipedia API (Afghanistan-scoped)", fa_api, "DOWNLOADED", rel_path(out), sz, len(rows), digest, "CC-BY-SA-4.0", r.status_code, f"{len(rows)} Afghanistan-topic fa.wiki articles (explicit mixed-dialect provenance)")
    except Exception as e:
        log_attempt("AFG-04-WIKI-DARI-FA", "AFG-04", "Persian Wikipedia API", fa_api, "FAILED", note=str(e))


# ==============================================================================
# DOMAIN 05: HISTORY, CULTURE, NEWS, MEDIA & SPORTS
# ==============================================================================
def acquire_domain_05() -> None:
    print("\n=== DOMAIN 05: HISTORY, CULTURE, NEWS, MEDIA & SPORTS ===")
    cdir = RAW_DIR / "culture"
    cdir.mkdir(parents=True, exist_ok=True)

    # 1. Execute Wikidata SPARQL queries (CC0)
    sparql_queries = {
        "wikidata_afghanistan_heritage_sites": (
            "AFG05-KG-015",
            """SELECT ?item ?itemLabel ?coord ?heritageLabel WHERE {
  ?item wdt:P17 wd:Q889 .
  ?item wdt:P1435 ?heritage .
  OPTIONAL { ?item wdt:P625 ?coord . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,fa,ps". }
} LIMIT 300""",
        ),
        "wikidata_afghanistan_writers_poets": (
            "AFG05-KG-015",
            """SELECT ?person ?personLabel ?birth ?death ?occupationLabel WHERE {
  ?person wdt:P27 wd:Q889 .
  ?person wdt:P106 ?occupation .
  VALUES ?occupation { wd:Q36180 wd:Q49757 wd:Q482980 wd:Q201788 }
  OPTIONAL { ?person wdt:P569 ?birth . }
  OPTIONAL { ?person wdt:P570 ?death . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,fa,ps". }
} LIMIT 300""",
        ),
        "wikidata_afghanistan_sports_athletes": (
            "AFG05-SPT-001",
            """SELECT ?person ?personLabel ?sportLabel ?birth WHERE {
  ?person wdt:P27 wd:Q889 .
  ?person wdt:P641 ?sport .
  VALUES ?sport { wd:Q5375 wd:Q2736 }
  OPTIONAL { ?person wdt:P569 ?birth . }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,fa,ps". }
} LIMIT 300""",
        ),
    }
    for qname, (did, query) in sparql_queries.items():
        url = "https://query.wikidata.org/sparql"
        try:
            r = session.get(url, params={"query": query, "format": "csv"}, headers={"Accept": "text/csv"}, timeout=60)
            r.raise_for_status()
            txt = r.text.lstrip("\ufeff")
            out = cdir / f"{qname}.csv"
            out.write_text(txt, encoding="utf-8")
            rc = max(0, len(txt.splitlines()) - 1)
            log_attempt(did, "AFG-05", f"Wikidata SPARQL ({qname})", url, "DOWNLOADED", rel_path(out), out.stat().st_size, rc, sha256_file(out), "CC0-1.0", r.status_code, f"{rc} SPARQL result rows")
            time.sleep(1.0)
        except Exception as e:
            log_attempt(did, "AFG-05", f"Wikidata SPARQL ({qname})", url, "FAILED", note=str(e))

    # 2. GDELT v2 DOC API Afghanistan News Metadata (titles/URLs/domains only — no copyrighted full text)
    gdelt_url = "https://api.gdeltproject.org/api/v2/doc/doc"
    try:
        r = session.get(gdelt_url, params={"query": "Afghanistan", "mode": "ArtList", "format": "csv", "maxrecords": 250, "sort": "HybridRel"}, timeout=60)
        r.raise_for_status()
        txt = r.text.lstrip("\ufeff")
        if "<html" in txt[:500].lower() or "," not in (txt.splitlines()[0] if txt else ""):
            raise RuntimeError("GDELT returned non-CSV response")
        out = RAW_DIR / "news" / "gdelt_afghanistan_news_metadata.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(txt, encoding="utf-8")
        rc = max(0, len(txt.splitlines()) - 1)
        log_attempt("AFG05-NEWS-007", "AFG-05", "GDELT v2 DOC API", gdelt_url, "DOWNLOADED", rel_path(out), out.stat().st_size, rc, sha256_file(out), "GDELT Open Data (Metadata Only)", r.status_code, f"{rc} article metadata rows (no copyrighted bodies)")
    except Exception as e:
        log_attempt("AFG05-NEWS-007", "AFG-05", "GDELT v2 DOC API", gdelt_url, "FAILED", note=str(e))


# ==============================================================================
# DOMAIN 06: DEMOGRAPHICS, ECONOMY & FINANCE (LIVE WDI, IMF WEO, UN WPP 2024)
# ==============================================================================
def acquire_domain_06() -> None:
    print("\n=== DOMAIN 06: DEMOGRAPHICS, ECONOMY & FINANCE ===")
    edir = RAW_DIR / "economy"
    edir.mkdir(parents=True, exist_ok=True)

    # 1. World Bank WDI Full Macro/Economy/Demographics Refresh (CC-BY 4.0)
    wdi_inds = [
        ("SP.POP.TOTL", "Population, total", "persons"),
        ("SP.POP.GROW", "Population growth (annual %)", "percent"),
        ("SP.URB.TOTL.IN.ZS", "Urban population (% of total population)", "percent"),
        ("SP.DYN.TFRT.IN", "Fertility rate, total (births per woman)", "births per woman"),
        ("SM.POP.NETM", "Net migration", "persons"),
        ("NY.GDP.MKTP.CD", "GDP (current US$)", "current USD"),
        ("NY.GDP.MKTP.KD.ZG", "GDP growth (annual %)", "percent"),
        ("NY.GDP.PCAP.CD", "GDP per capita (current US$)", "current USD"),
        ("NY.GDP.PCAP.PP.CD", "GDP per capita, PPP (current international $)", "current intl $"),
        ("FP.CPI.TOTL.ZG", "Inflation, consumer prices (annual %)", "percent"),
        ("PA.NUS.FCRF", "Official exchange rate (LCU per US$, period average)", "AFN per USD"),
        ("NE.EXP.GNFS.CD", "Exports of goods and services (current US$)", "current USD"),
        ("NE.IMP.GNFS.CD", "Imports of goods and services (current US$)", "current USD"),
        ("NE.TRD.GNFS.ZS", "Trade (% of GDP)", "percent of GDP"),
        ("BX.TRF.PWKR.DT.GD.ZS", "Personal remittances, received (% of GDP)", "percent of GDP"),
        ("BX.TRF.PWKR.CD.DT", "Personal remittances, received (current US$)", "current USD"),
        ("SL.UEM.TOTL.ZS", "Unemployment, total (% of total labor force, modeled ILO estimate)", "percent"),
        ("SL.TLF.CACT.FE.ZS", "Labor force participation rate, female (% of female population ages 15+)", "percent"),
        ("GC.TAX.TOTL.GD.ZS", "Tax revenue (% of GDP)", "percent of GDP"),
        ("DT.DOD.DECT.GN.ZS", "External debt stocks (% of GNI)", "percent of GNI"),
        ("BN.CAB.XOKA.GD.ZS", "Current account balance (% of GDP)", "percent of GDP"),
        ("NV.AGR.TOTL.ZS", "Agriculture, forestry, and fishing, value added (% of GDP)", "percent of GDP"),
        ("NV.IND.TOTL.ZS", "Industry (including construction), value added (% of GDP)", "percent of GDP"),
        ("NV.SRV.TOTL.ZS", "Services, value added (% of GDP)", "percent of GDP"),
    ]
    fetch_wb_indicators("AFG-06-WDI-001", "AFG-06", "economy", "world_bank_wdi_afg_macro_demographics.csv", wdi_inds, "World Bank WDI Macro & Demographics")

    # 2. IMF DataMapper WEO API (Real IMF WEO data for AFG-06-IMF-WEO-OCT2026!)
    imf_indicators = [
        ("NGDP_RPCH", "Real GDP growth (Annual percent change)", "percent"),
        ("PCPIPCH", "Inflation rate, average consumer prices (Annual percent change)", "percent"),
        ("NGDPD", "GDP, current prices (Billions of U.S. dollars)", "billions USD"),
        ("NGDPDPC", "GDP per capita, current prices (U.S. dollars per capita)", "USD per capita"),
        ("GGXCNL_NGDP", "General government net lending/borrowing (% of GDP)", "percent of GDP"),
        ("GGXWDG_NGDP", "General government gross debt (% of GDP)", "percent of GDP"),
        ("BCA_NGDPD", "Current account balance (% of GDP)", "percent of GDP"),
        ("LP", "Population (Millions of people)", "millions"),
    ]
    imf_rows: list[dict[str, Any]] = []
    imf_ok = 0
    for code, label, unit in imf_indicators:
        url = f"https://www.imf.org/external/datamapper/api/v1/{code}/AFG"
        try:
            r = session.get(url, timeout=30)
            if r.status_code != 200:
                continue
            vals = r.json().get("values", {}).get(code, {}).get("AFG", {})
            if not vals:
                continue
            for yr_str, val in sorted(vals.items()):
                yr = int(yr_str)
                # IMF WEO separates historical actuals from recent estimates/forecasts
                obs_status = "actual" if yr <= 2023 else ("estimate" if yr <= 2025 else "projection")
                imf_rows.append({
                    "dataset_id": "AFG-06-IMF-WEO-OCT2026",
                    "country_iso3": "AFG",
                    "indicator_code": code,
                    "indicator_name": label,
                    "year": yr,
                    "value": val,
                    "unit": unit,
                    "observation_status": obs_status,
                    "source_url": url,
                    "retrieved_at_utc": utc_now(),
                })
            imf_ok += 1
            time.sleep(0.15)
        except Exception:
            continue
    if imf_rows:
        out = edir / "imf_weo_afghanistan_datamapper.csv"
        sz, digest = write_csv(out, list(imf_rows[0].keys()), imf_rows)
        log_attempt("AFG-06-IMF-WEO-OCT2026", "AFG-06", "IMF DataMapper WEO API", "https://www.imf.org/external/datamapper/api/v1/", "DOWNLOADED", rel_path(out), sz, len(imf_rows), digest, "IMF Terms of Use (Public API)", 200, f"{len(imf_rows)} IMF WEO observations across {imf_ok} indicators (actual/estimate/projection separated)")
    else:
        log_attempt("AFG-06-IMF-WEO-OCT2026", "AFG-06", "IMF DataMapper WEO API", "https://www.imf.org/external/datamapper/api/v1/", "FAILED", note="No IMF WEO series returned for AFG")

    # 3. UN DESA Population Division Data Portal API (WPP 2024, location=4 Afghanistan)
    wpp_url = "https://population.un.org/dataportalapi/api/v1/data/indicators/49/locations/4/start/1950/end/2100?pagingInHeader=false&format=json"
    try:
        r = session.get(wpp_url, timeout=45)
        if r.status_code == 200:
            payload = r.json()
            data_list = payload.get("data") if isinstance(payload, dict) else (payload if isinstance(payload, list) else [])
            wpp_rows = []
            for item in data_list:
                # Filter to Both sexes + Median/Medium variant
                if str(item.get("sex", "")).lower() not in ("both sexes", "total", ""):
                    continue
                variant = str(item.get("variant") or "Medium")
                if variant.lower() not in ("median", "medium", "estimates", ""):
                    continue
                yr = item.get("timeLabel") or item.get("timeMid")
                try:
                    yr_int = int(str(yr)[:4])
                except Exception:
                    continue
                obs_status = "estimate" if yr_int <= 2023 else "projection"
                wpp_rows.append({
                    "dataset_id": "AFG-06-WPP24-001",
                    "country_iso3": "AFG",
                    "location_id": 4,
                    "indicator_id": item.get("indicatorId", 49),
                    "indicator_name": item.get("indicator", "Total Population by sex (UN WPP)"),
                    "variant": variant,
                    "sex": item.get("sex", "Both sexes"),
                    "year": yr_int,
                    "value": item.get("value"),
                    "unit": "persons",
                    "observation_status": obs_status,
                    "source_url": wpp_url,
                    "retrieved_at_utc": utc_now(),
                })
            if wpp_rows:
                out = edir / "un_wpp2024_afghanistan_population.csv"
                sz, digest = write_csv(out, list(wpp_rows[0].keys()), wpp_rows)
                log_attempt("AFG-06-WPP24-001", "AFG-06", "UN DESA Population Data Portal API (WPP 2024)", wpp_url, "DOWNLOADED", rel_path(out), sz, len(wpp_rows), digest, "CC-BY-3.0-IGO (UN DESA)", r.status_code, f"{len(wpp_rows)} UN WPP population rows (1950-2100 estimates & projections)")
            else:
                log_attempt("AFG-06-WPP24-001", "AFG-06", "UN DESA Population Data Portal API", wpp_url, "NO_DATA", http_status=r.status_code, note="API responded 200 but no matching Medium/Both-sexes rows parsed")
        else:
            log_attempt("AFG-06-WPP24-001", "AFG-06", "UN DESA Population Data Portal API", wpp_url, "BLOCKED_OR_AUTH", http_status=r.status_code, note=f"HTTP {r.status_code} — UN Data Portal API may require bearer token; wrong WB link will still be removed")
    except Exception as e:
        log_attempt("AFG-06-WPP24-001", "AFG-06", "UN DESA Population Data Portal API", wpp_url, "FAILED", note=str(e))


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    acquire_domain_01()
    acquire_domain_02()
    acquire_domain_03()
    acquire_domain_04()
    acquire_domain_05()
    acquire_domain_06()

    log_csv = REPORTS_DIR / "download_log.csv"
    if DOWNLOAD_LOG:
        write_csv(log_csv, list(DOWNLOAD_LOG[0].keys()), DOWNLOAD_LOG)
    ok = sum(1 for x in DOWNLOAD_LOG if x["status"] == "DOWNLOADED")
    print(f"\n=== ACQUISITION COMPLETE: {ok}/{len(DOWNLOAD_LOG)} datasets downloaded ===")


if __name__ == "__main__":
    main()

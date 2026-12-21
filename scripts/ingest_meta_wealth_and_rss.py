#!/usr/bin/env python3
"""
Acquire & Ingest Two 100% Legal, High-Commercial-Value Feeds for Afghanistan:
  1. Meta Data for Good — Official Afghanistan Relative Wealth Index (RWI) via HDX (CC-BY-4.0)
     Spacially joined to all 34 Afghanistan provinces -> `meta_provincial_wealth_index`
  2. Legal Afghanistan News & Economic Pulse RSS Metadata Tracker (Titles, Dates, Topics & URLs ONLY — zero copyrighted body text)
     -> `afghan_news_pulse`
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import io
import json
import sqlite3
import statistics
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCK = ROOT / "database" / "afghanistan_datasets.duckdb"
SCHEMA = ROOT / "database" / "schema.sql"
RAW_ECON = ROOT / "data" / "raw" / "economy"
RAW_NEWS = ROOT / "data" / "raw" / "news"
API_DIR = ROOT / "docs" / "api" / "v1"

UA = {"User-Agent": "Awesome-Afghanistan-Datasets/5.1 (Open-Data-Research)"}
UTC_NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def point_in_ring(lon: float, lat: float, ring: list[list[float]]) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def load_adm1_polygons() -> list[dict[str, Any]]:
    gj = json.loads((ROOT / "data" / "raw" / "geography" / "geoboundaries_AFG_ADM1_simplified.geojson").read_text(encoding="utf-8"))
    polys = []
    for ft in gj.get("features", []):
        props = ft.get("properties") or {}
        geom = ft.get("geometry") or {}
        coords = geom.get("coordinates") or []
        rings = [coords[0]] if geom.get("type") == "Polygon" and coords else [p[0] for p in coords if p] if geom.get("type") == "MultiPolygon" else []
        pts = [pt for r in rings for pt in r]
        if not pts:
            continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        polys.append({"name_en": props.get("shapeName") or "", "pcode": props.get("shapeISO") or "", "rings": rings, "bbox": (min(xs), min(ys), max(xs), max(ys))})
    return polys


def locate_province(lat: float, lon: float, polys: list[dict[str, Any]]) -> str | None:
    for p in polys:
        minx, miny, maxx, maxy = p["bbox"]
        if not (minx <= lon <= maxx and miny <= lat <= maxy):
            continue
        for ring in p["rings"]:
            if point_in_ring(lon, lat, ring):
                return p["name_en"]
    return None


def fetch_meta_rwi(conn: sqlite3.Connection) -> int:
    print("=== 1. Fetching Official Meta Relative Wealth Index (AFG) from HDX (CC-BY-4.0) ===")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS meta_provincial_wealth_index (
            province_en TEXT PRIMARY KEY,
            province_fa TEXT,
            grid_tiles_count INTEGER NOT NULL,
            mean_rwi REAL NOT NULL,
            median_rwi REAL NOT NULL,
            min_rwi REAL NOT NULL,
            max_rwi REAL NOT NULL,
            mean_error REAL NOT NULL,
            wealth_rank INTEGER NOT NULL,
            source_license TEXT NOT NULL,
            retrieved_at_utc TEXT NOT NULL
        )
    """)

    raw_csv = RAW_ECON / "meta_afg_relative_wealth_index.csv"
    if not raw_csv.exists():
        # Discover official AFG RWI CSV directly from HDX package `relative-wealth-index`
        r = requests.get("https://data.humdata.org/api/3/action/package_show?id=relative-wealth-index", headers=UA, timeout=30)
        r.raise_for_status()
        resources = (r.json().get("result") or {}).get("resources") or []
        afg_res = next((res for res in resources if "afg" in (res.get("name") or "").lower() or "afghanistan" in (res.get("name") or "").lower()), None)
        if not afg_res:
            print("[WARN] AFG resource not found in HDX relative-wealth-index package")
            return 0
        dl = requests.get(afg_res["url"], headers=UA, timeout=90)
        dl.raise_for_status()
        RAW_ECON.mkdir(parents=True, exist_ok=True)
        if afg_res["url"].lower().endswith(".zip") or dl.content[:2] == b"PK":
            with zipfile.ZipFile(io.BytesIO(dl.content)) as z:
                csv_name = next((n for n in z.namelist() if n.lower().endswith(".csv") and "afg" in n.lower()), z.namelist()[0])
                raw_csv.write_bytes(z.read(csv_name))
        else:
            raw_csv.write_bytes(dl.content)
        print(f"[DOWNLOADED] Meta RWI Afghanistan: {raw_csv.stat().st_size / 1024:.1f} KB")

    # Spatial join every Meta 2.4km grid tile to its Afghanistan province!
    polys = load_adm1_polygons()
    fa_map = {r[0]: r[1] for r in cur.execute("SELECT name_en, name_fa FROM administrative_units WHERE admin_level=1").fetchall()}
    buckets: dict[str, list[tuple[float, float]]] = {}
    total_tiles = 0
    with open(raw_csv, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            try:
                lat = float(row["latitude"])
                lon = float(row["longitude"])
                rwi = float(row["rwi"])
                err = float(row.get("error") or 0.0)
            except (ValueError, KeyError):
                continue
            total_tiles += 1
            prov = locate_province(lat, lon, polys)
            if prov:
                buckets.setdefault(prov, []).append((rwi, err))

    stats_rows = []
    for prov, pairs in buckets.items():
        rwis = [x[0] for x in pairs]
        errs = [x[1] for x in pairs]
        stats_rows.append({
            "province_en": prov,
            "province_fa": fa_map.get(prov),
            "grid_tiles_count": len(pairs),
            "mean_rwi": round(statistics.mean(rwis), 4),
            "median_rwi": round(statistics.median(rwis), 4),
            "min_rwi": round(min(rwis), 4),
            "max_rwi": round(max(rwis), 4),
            "mean_error": round(statistics.mean(errs), 4),
        })
    stats_rows.sort(key=lambda x: x["mean_rwi"], reverse=True)

    cur.execute("DELETE FROM meta_provincial_wealth_index")
    for rank, s in enumerate(stats_rows, 1):
        cur.execute(
            "INSERT INTO meta_provincial_wealth_index VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (s["province_en"], s["province_fa"], s["grid_tiles_count"], s["mean_rwi"], s["median_rwi"], s["min_rwi"], s["max_rwi"], s["mean_error"], rank, "CC-BY-4.0 (Meta Data for Good / HDX)", UTC_NOW),
        )
    conn.commit()
    print(f"[OK] Meta RWI spatially joined: {total_tiles:,} 2.4km tiles -> {len(stats_rows)} provinces (Top: {stats_rows[0]['province_en']} RWI={stats_rows[0]['mean_rwi']})")
    return len(stats_rows)


def classify_topic(title: str) -> str:
    t = title.lower()
    if any(k in t for k in ["econom", "trade", "bank", "afghani", "dollar", "market", "export", "import", "customs", "business", "اقتصاد", "تجارت", "بازار", "دالر", "افغانی", "صادرات", "واردات", "سرمایه"]):
        return "economy_trade"
    if any(k in t for k in ["cricket", "football", "sport", "match", "کرکت", "فوتبال", "ورزش"]):
        return "sports"
    if any(k in t for k in ["school", "university", "education", "health", "hospital", "مکتب", "دانشگاه", "آموزش", "صحت", "شفاخانه"]):
        return "health_education"
    if any(k in t for k in ["earthquake", "flood", "drought", "climate", "زلزله", "سیلاب", "خشکسالی", "اقلیم"]):
        return "climate_hazards"
    return "general_news"


def fetch_legal_rss_pulse(conn: sqlite3.Connection) -> int:
    print("=== 2. Fetching Legal Afghanistan News & Market Pulse RSS Metadata (Titles & Links Only) ===")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS afghan_news_pulse (
            item_id TEXT PRIMARY KEY,
            source_name TEXT NOT NULL,
            language TEXT NOT NULL,
            title TEXT NOT NULL,
            published_at TEXT,
            topic_tag TEXT NOT NULL,
            article_url TEXT NOT NULL,
            retrieved_at_utc TEXT NOT NULL
        )
    """)

    feeds = [
        ("BBC Persian (Afghanistan)", "fa", "https://feeds.bbci.co.uk/persian/afghanistan/rss.xml"),
        ("BBC Pashto", "ps", "https://feeds.bbci.co.uk/pashto/rss.xml"),
        ("Khaama Press", "en", "https://www.khaama.com/feed/"),
        ("TOLOnews", "en", "https://tolonews.com/rss.xml"),
        ("Google News — Afghanistan Economy", "en", "https://news.google.com/rss/search?q=Afghanistan+economy+OR+trade+OR+business&hl=en-US&gl=US&ceid=US:en"),
    ]
    inserted = 0
    for src_name, lang, url in feeds:
        try:
            r = requests.get(url, headers=UA, timeout=20)
            if r.status_code != 200 or "<rss" not in r.text[:1000].lower() and "<feed" not in r.text[:1000].lower():
                continue
            root = ET.fromstring(r.content)
            items = root.findall(".//item")[:40]
            src_cnt = 0
            for it in items:
                title = (it.findtext("title") or "").strip()
                link = (it.findtext("link") or "").strip()
                pub = (it.findtext("pubDate") or "").strip()
                if not title or not link:
                    continue
                iid = hashlib.sha256(f"{src_name}|{link}".encode("utf-8")).hexdigest()[:16]
                cur.execute(
                    "INSERT OR REPLACE INTO afghan_news_pulse VALUES (?,?,?,?,?,?,?,?)",
                    (iid, src_name, lang, title, pub, classify_topic(title), link, UTC_NOW),
                )
                src_cnt += 1
                inserted += 1
            print(f"  [OK] {src_name}: {src_cnt} metadata headlines")
        except Exception as exc:
            print(f"  [SKIP] {src_name}: {exc}")

    conn.commit()
    RAW_NEWS.mkdir(parents=True, exist_ok=True)
    all_rows = [dict(r) for r in conn.execute("SELECT * FROM afghan_news_pulse ORDER BY retrieved_at_utc DESC, source_name").fetchall()]
    if all_rows:
        with open(RAW_NEWS / "afghan_news_rss_metadata_pulse.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys())); w.writeheader(); w.writerows(all_rows)
    print(f"[OK] Total legal RSS metadata records in afghan_news_pulse: {len(all_rows)}")
    return inserted


def export_apis_and_duckdb(conn: sqlite3.Connection) -> None:
    API_DIR.mkdir(parents=True, exist_ok=True)
    rwi = [dict(r) for r in conn.execute("SELECT * FROM meta_provincial_wealth_index ORDER BY wealth_rank").fetchall()]
    news = [dict(r) for r in conn.execute("SELECT * FROM afghan_news_pulse ORDER BY retrieved_at_utc DESC LIMIT 120").fetchall()]
    (API_DIR / "meta_provincial_wealth.json").write_text(
        json.dumps({"api_version": "1.0.0", "database_version": "5.1.0", "license": "CC-BY-4.0 (Meta Data for Good / HDX)", "count": len(rwi), "data": rwi}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (API_DIR / "news_pulse_metadata.json").write_text(
        json.dumps({"api_version": "1.0.0", "database_version": "5.1.0", "license": "Metadata & Official Links Only (No Article Bodies)", "count": len(news), "data": news}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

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
    print(f"[OK] Exported meta_provincial_wealth.json + news_pulse_metadata.json & updated DuckDB ({len(sq_tables)} tables + 6 views)!")


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    fetch_meta_rwi(conn)
    fetch_legal_rss_pulse(conn)
    export_apis_and_duckdb(conn)
    conn.close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Export compact v5.0.0 JSON & GeoJSON assets for the GitHub Pages interactive dashboard (docs/)."""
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
        "tables_count": cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchone()[0],
        "views_count": cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone()[0],
        "earthquakes_total": cur.execute("SELECT COUNT(*) FROM earthquakes").fetchone()[0],
        "health_facilities": cur.execute("SELECT COUNT(*) FROM facilities_health").fetchone()[0],
        "education_facilities": cur.execute("SELECT COUNT(*) FROM facilities_education").fetchone()[0],
        "gazetteer_places": cur.execute("SELECT COUNT(*) FROM gazetteer_places").fetchone()[0],
        "notables_count": cur.execute("SELECT COUNT(*) FROM afghan_notables").fetchone()[0],
        "nlp_docs": cur.execute("SELECT COUNT(*) FROM nlp_corpus_documents").fetchone()[0],
    }

    domains = [
        dict(r)
        for r in cur.execute("""
            SELECT section_id, MAX(section_name) AS section_name, COUNT(*) AS total,
                   SUM(raw_file_available) AS raw_files,
                   SUM(processed_file_available) AS processed_files
            FROM datasets
            GROUP BY section_id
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

    # 34-Province comprehensive profiles (with Dari/Pashto names, facilities, earthquakes & warming delta!)
    warming_map = {
        r["city"].lower(): dict(r)
        for r in cur.execute("SELECT * FROM v_climate_warming_by_province").fetchall()
    }
    provinces = []
    for r in cur.execute("SELECT * FROM v_province_profile").fetchall():
        d = dict(r)
        w = warming_map.get((d["province_en"] or "").lower())
        if not w:
            for k, v in warming_map.items():
                if k[:5] == (d["province_en"] or "").lower()[:5]:
                    w = v
                    break
        d["mean_temp_1981_1995"] = w["mean_temp_1981_1995"] if w else None
        d["mean_temp_2011_2025"] = w["mean_temp_2011_2025"] if w else None
        d["warming_delta_c"] = w["warming_delta_c"] if w else None
        provinces.append(d)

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

    # NASA POWER annual mean T2M & PRECTOTCORR across ALL 34 provinces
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

    # Airports (81)
    airports = [
        dict(r)
        for r in cur.execute("SELECT name, type, municipality, province_en, latitude AS lat, longitude AS lon FROM airports").fetchall()
    ]

    # Major Historical Earthquakes (M >= 5.5 for clean fast map visualization; all 10,393 in SQLite!)
    major_earthquakes = [
        dict(r)
        for r in cur.execute("""
            SELECT time_utc, year, magnitude, depth_km, place, province_en,
                   ROUND(latitude, 4) AS lat, ROUND(longitude, 4) AS lon
            FROM earthquakes
            WHERE magnitude >= 5.5
            ORDER BY magnitude DESC
            LIMIT 500
        """).fetchall()
    ]

    # Health Facilities sample (all 641 with coordinates)
    health_points = [
        dict(r)
        for r in cur.execute("""
            SELECT COALESCE(name, amenity, 'Health Facility') AS name, amenity, province_en,
                   ROUND(latitude, 4) AS lat, ROUND(longitude, 4) AS lon
            FROM facilities_health
        """).fetchall()
    ]

    # Culture, Heritage, Timeline & NLP showcase slices (rich bilingual v4.2!)
    heritage_sample = [
        dict(r)
        for r in cur.execute("""
            SELECT heritage_id, name, name_fa, name_ps, unesco_status, historical_era,
                   province_en, latitude, longitude, description_en, description_fa, wikidata_uri
            FROM cultural_heritage
            ORDER BY CASE WHEN description_en IS NOT NULL THEN 0 ELSE 1 END, heritage_id
        """).fetchall()
    ]
    # Verified historical reference URLs & Persian descriptions for all 13 timeline eras
    tl_meta = {
        "HIST-01": ("https://en.wikipedia.org/wiki/Bactria%E2%80%93Margiana_Archaeological_Complex", "نخستین سکونتگاه‌های شهری و تجارت لاجورد بدخشان به بین‌النهرین و مصر باستان."),
        "HIST-02": ("https://en.wikipedia.org/wiki/Bactria", "ادغام در امپراتوری هخامنشی و شکوفایی چهارراه جاده ابریشم در بلخ و هرات."),
        "HIST-03": ("https://en.wikipedia.org/wiki/Greco-Bactrian_Kingdom", "ترکیب کم‌نظیر هنر و معماری یونانی و آسیای مرکزی در شهر باستانی آی‌خانم و باختر."),
        "HIST-04": ("https://en.wikipedia.org/wiki/Kushan_Empire", "عصر طلایی تجارت جاده ابریشم، هنر گندهارا، مجسمه‌های بامیان و کتیبه سرخ‌کوتل."),
        "HIST-05": ("https://en.wikipedia.org/wiki/Samanid_Empire", "احیای زبان و ادبیات فارسی/دری و شکوفایی علم با چهره‌هایی چون رابعه بلخی و ابن‌سینا."),
        "HIST-06": ("https://en.wikipedia.org/wiki/Ghaznavids", "تبدیل غزنی به یکی از مهم‌ترین مراکز علم، نجوم (ابوریحان بیرونی)، معماری و شعر."),
        "HIST-07": ("https://en.wikipedia.org/wiki/Ghurid_dynasty", "ساخت شاهکار جهانی منار جام (ثبت یونسکو) و توسعه معماری برجسته اسلامی."),
        "HIST-08": ("https://en.wikipedia.org/wiki/Timurid_Renaissance", "اوج نقاشی مینیاتور (بهزاد)، ادبیات (جامی و نوایی) و معماری مصلای گوهرشاد در هرات."),
        "HIST-09": ("https://en.wikipedia.org/wiki/Hotak_dynasty", "پایه‌گذاری حکومت مستقل در قندهار توسط میرویس هوتک و زمینه‌سازی دولت مدرن افغانستان."),
        "HIST-10": ("https://en.wikipedia.org/wiki/Durrani_Empire", "انتخاب احمدشاه درانی در لویه جرگه ۱۷۴۷ و بنیان‌گذاری دولت متحد افغانستان معاصر."),
        "HIST-11": ("https://en.wikipedia.org/wiki/Anglo-Afghan_Treaty_of_1919", "احیای استقلال کامل سیاسی (۱۹۱۹)، تصویب نخستین قانون اساسی (۱۹۲۳) و نوسازی آموزشی."),
        "HIST-12": ("https://en.wikipedia.org/wiki/1964_Constitution_of_Afghanistan", "دهه قانون اساسی ۱۹۶۴، توسعه پارلمان، آزادی مطبوعات و گسترش دانشگاه‌ها."),
        "HIST-13": ("https://en.wikipedia.org/wiki/Afghanistan", "رشد جمعیت به بیش از ۴۰ میلیون نفر، ثبت آثار در یونسکو، صعود کریکت به سطح جهانی و حرکت به سوی داده‌های باز."),
    }
    timeline_rows = []
    for r in cur.execute("SELECT * FROM historical_timeline ORDER BY year_start").fetchall():
        d = dict(r)
        ref_url, sig_fa = tl_meta.get(d["era_id"], ("https://en.wikipedia.org/wiki/History_of_Afghanistan", d["significance_en"]))
        d["reference_url"] = ref_url
        d["significance_fa"] = sig_fa
        timeline_rows.append(d)

    # Brown University Impact Afghanistan (top 150 recent), Afghan Biographies (200), Live AFN FX, News Pulse
    brown_pubs = [dict(r) for r in cur.execute("SELECT pub_id, title, author, date_of_pub, type_of_pub, topics, doi_or_link, reference_url FROM academic_publications_brown ORDER BY COALESCE(pub_year,0) DESC LIMIT 150").fetchall()] if cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='academic_publications_brown'").fetchone() else []
    # Afghan Biographies is Reference-Only in v5.0.0 (zero redistributed rows)
    afghan_bios = []
    fx_rates = [dict(r) for r in cur.execute("SELECT rate_date, currency_code, afn_per_unit FROM exchange_rates_afn WHERE rate_date=(SELECT MAX(rate_date) FROM exchange_rates_afn) ORDER BY currency_code").fetchall()] if cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='exchange_rates_afn'").fetchone() else []
    news_pulse = [dict(r) for r in cur.execute("SELECT source_name, language, title, published_at, topic_tag, article_url FROM afghan_news_pulse ORDER BY retrieved_at_utc DESC LIMIT 80").fetchall()] if cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='afghan_news_pulse'").fetchone() else []
    notables_sample = [
        dict(r)
        for r in cur.execute("""
            SELECT name, name_fa, name_ps, role_category, occupation_or_sport,
                   birth_date, death_date, era_century, birthplace, is_featured, wikidata_uri
            FROM afghan_notables
            ORDER BY is_featured DESC, role_category, name
            LIMIT 300
        """).fetchall()
    ]
    nlp_sample = [
        dict(r)
        for r in cur.execute("""
            SELECT doc_type, language, title_or_lemma, dialect_provenance, license, source_url
            FROM nlp_corpus_documents
            ORDER BY doc_type, language
            LIMIT 150
        """).fetchall()
    ]

    # Catalogue (191 datasets)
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

    summary = {
        "total": len(catalogue),
        "raw": sum(int(row.get("raw_file_available") or 0) == 1 for row in catalogue),
        "processed": sum(int(row.get("processed_file_available") or 0) == 1 for row in catalogue),
        "both": sum(int(row.get("raw_file_available") or 0) == 1 and int(row.get("processed_file_available") or 0) == 1 for row in catalogue),
        "local": sum(int(row.get("raw_file_available") or 0) == 1 or int(row.get("processed_file_available") or 0) == 1 for row in catalogue),
        "grade_counts": {grade: sum(row.get("verification_status") == grade for row in catalogue) for grade in ("A", "B", "C", "X")},
    }

    # Keep the first-paint payload small. Large feature collections are loaded by tab.
    dashboard = {
        "kpis": kpis,
        "domains": domains,
        "obs_status": obs_status,
        "provinces": provinces,
        "catalogue_summary": summary,
    }
    figures_source = ROOT / "data" / "processed" / "culture" / "curated_cultural_figures.json"
    figures_document = json.loads(figures_source.read_text(encoding="utf-8"))
    curated_figures = figures_document.get("figures")
    if not isinstance(curated_figures, list):
        raise ValueError(f"Invalid curated figures source: {figures_source}")

    api_dir = ROOT / "docs" / "api" / "v1"
    api_dir.mkdir(parents=True, exist_ok=True)
    cultural_figures_api = {
        "api_version": "1.0.0",
        "dataset_version": figures_document.get("version", 1),
        "count": len(curated_figures),
        "data": curated_figures,
    }
    (api_dir / "cultural_figures.json").write_text(
        json.dumps(cultural_figures_api, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    chunks = {
        "macro_data.json": {"wpp": wpp, "imf": imf, "fx_rates": fx_rates},
        "climate_data.json": {"climate": climate, "wfp": wfp},
        "map_data.json": {"spatial": spatial, "airports": airports, "major_earthquakes": major_earthquakes, "health_points": health_points, "heritage": heritage_sample},
        "culture_data.json": {"heritage": heritage_sample, "timeline": timeline_rows, "figures": curated_figures, "notables": notables_sample, "brown_pubs": brown_pubs, "afghan_bios": afghan_bios, "news_pulse": news_pulse, "nlp": nlp_sample},
        "catalogue_data.json": {"catalogue": catalogue},
    }
    written = []
    for filename, document in {"dashboard_data.json": dashboard, **chunks}.items():
        output_path = DOCS_DATA / filename
        output_path.write_text(json.dumps(document, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        written.append((filename, output_path.stat().st_size))
    for filename, size in written:
        print(f"Exported {filename} ({size / 1024:.1f} KB)")
    adm1_src = ROOT / "data" / "raw" / "geography" / "geoboundaries_AFG_ADM1_simplified.geojson"
    if adm1_src.exists():
        shutil.copy2(adm1_src, DOCS_DATA / "afg_adm1.geojson")

    conn.close()
    print("Dashboard summary and all lazy-loaded section payloads exported successfully.")


if __name__ == "__main__":
    main()

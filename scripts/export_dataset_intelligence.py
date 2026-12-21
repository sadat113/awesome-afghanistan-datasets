#!/usr/bin/env python3
"""Build explainable, per-dataset intelligence profiles from the authoritative SQLite database.

The exporter never invents freshness, quality scores, geographic coverage or translations.
Unknown values remain null/empty and the front end labels them as unavailable.
"""
from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
OUT = ROOT / "docs" / "data" / "dataset_intelligence.json"
TRANSLATIONS = ROOT / "docs" / "data" / "dataset_translations.json"


def fetch_all(cur: sqlite3.Cursor, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
    return [dict(row) for row in cur.execute(sql, params).fetchall()]


def grouped(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        result[str(row[key])].append(row)
    return result


def main() -> None:
    if not DB.exists():
        raise FileNotFoundError(f"SQLite database not found: {DB}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    datasets = fetch_all(cur, "SELECT * FROM datasets ORDER BY section_id, dataset_id")
    ids = {d["dataset_id"] for d in datasets}

    provenance = fetch_all(cur, """
        SELECT p.dataset_id, p.provenance_id, p.source_id, p.extraction_method,
               p.retrieval_url, p.retrieved_at_utc, p.transformation_notes,
               p.lineage_parent_dataset_id
        FROM provenance p
        ORDER BY p.dataset_id, p.retrieved_at_utc DESC, p.provenance_id DESC
    """)
    sources = fetch_all(cur, """
        SELECT ds.dataset_id, ds.relationship_role, s.source_id, s.title,
               s.publisher, s.source_type, s.publication_date, s.reference_period,
               s.url, s.data_extracted, s.redistribution_status, s.quality_note
        FROM dataset_sources ds
        JOIN sources s ON s.source_id = ds.source_id
        ORDER BY ds.dataset_id, ds.relationship_role, s.title
    """)
    quality = fetch_all(cur, """
        SELECT dataset_id, check_id, check_timestamp_utc, completeness_score,
               accuracy_score, consistency_score, validity_score, uniqueness_score,
               timeliness_score, geographic_coverage_score, temporal_coverage_score,
               licensing_clarity_score, provenance_score, overall_score, passed,
               check_notes
        FROM (
          SELECT q.*,
                 ROW_NUMBER() OVER (
                   PARTITION BY dataset_id
                   ORDER BY check_timestamp_utc DESC, check_id DESC
                 ) AS rn
          FROM data_quality_checks q
        )
        WHERE rn = 1
        ORDER BY dataset_id
    """)
    versions = fetch_all(cur, """
        SELECT dataset_id, version_label, release_date, change_summary, is_current
        FROM dataset_versions
        ORDER BY dataset_id, is_current DESC, release_date DESC, version_id DESC
    """)
    files = fetch_all(cur, """
        SELECT df.dataset_id, df.file_role, df.is_primary, f.filename,
               f.relative_path, f.file_format, f.file_size_bytes,
               f.record_count, f.column_count, f.sha256, f.encoding,
               f.created_at_utc
        FROM dataset_files df
        JOIN files f ON f.file_id = df.file_id
        ORDER BY df.dataset_id, df.is_primary DESC, df.file_role, f.filename
    """)
    ai_rows = fetch_all(cur, "SELECT * FROM ai_dataset_readiness ORDER BY dataset_id")
    spatial_rows = fetch_all(cur, "SELECT * FROM spatial_layer_metadata ORDER BY dataset_id, layer_id")
    survey_rows = fetch_all(cur, "SELECT * FROM survey_metadata ORDER BY dataset_id, survey_id")

    obs_summary = fetch_all(cur, """
        SELECT o.dataset_id,
               COUNT(*) AS normalized_observation_count,
               SUM(CASE WHEN o.value_numeric IS NOT NULL THEN 1 ELSE 0 END) AS numeric_value_count,
               SUM(CASE WHEN o.value_text IS NOT NULL THEN 1 ELSE 0 END) AS text_value_count,
               SUM(CASE WHEN o.is_derived = 1 THEN 1 ELSE 0 END) AS derived_count,
               SUM(CASE WHEN o.is_derived = 0 THEN 1 ELSE 0 END) AS primary_count,
               COUNT(DISTINCT o.indicator_id) AS indicator_count,
               COUNT(DISTINCT o.geography_id) AS geography_count,
               MIN(t.year) AS first_year,
               MAX(t.year) AS last_year
        FROM observations o
        LEFT JOIN time_dimensions t ON t.time_id = o.time_id
        GROUP BY o.dataset_id
    """)
    time_rows = fetch_all(cur, """
        SELECT o.dataset_id, t.year, o.observation_status AS status,
               COUNT(*) AS records
        FROM observations o
        JOIN time_dimensions t ON t.time_id = o.time_id
        WHERE t.year IS NOT NULL
        GROUP BY o.dataset_id, t.year, o.observation_status
        ORDER BY o.dataset_id, t.year, o.observation_status
    """)
    indicator_rows = fetch_all(cur, """
        SELECT o.dataset_id, i.indicator_id, i.indicator_code,
               i.indicator_name, i.domain, i.category,
               COALESCE(o.unit, i.unit) AS unit, COUNT(*) AS records,
               SUM(CASE WHEN o.value_numeric IS NOT NULL THEN 1 ELSE 0 END) AS numeric_records
        FROM observations o
        JOIN indicators i ON i.indicator_id = o.indicator_id
        GROUP BY o.dataset_id, i.indicator_id, i.indicator_code,
                 i.indicator_name, i.domain, i.category, COALESCE(o.unit, i.unit)
        ORDER BY o.dataset_id, records DESC, i.indicator_name
    """)
    geography_rows = fetch_all(cur, """
        SELECT o.dataset_id, g.geography_level, g.name_en, g.name_local,
               g.pcode, COUNT(*) AS records
        FROM observations o
        JOIN geographies g ON g.geography_id = o.geography_id
        GROUP BY o.dataset_id, g.geography_level, g.name_en, g.name_local, g.pcode
        ORDER BY o.dataset_id, records DESC, g.name_en
    """)
    sample_rows = fetch_all(cur, """
        SELECT dataset_id, observation_id, indicator_code, indicator_name,
               geography_level, geography_name, geography_local, pcode,
               year, period_label, value_numeric, value_text, unit,
               observation_status, is_derived, disaggregation_dimension,
               disaggregation_value, notes
        FROM (
          SELECT o.dataset_id, o.observation_id, i.indicator_code,
                 i.indicator_name, g.geography_level, g.name_en AS geography_name,
                 g.name_local AS geography_local, g.pcode, t.year, t.period_label,
                 o.value_numeric, o.value_text, o.unit, o.observation_status,
                 o.is_derived, o.disaggregation_dimension, o.disaggregation_value,
                 o.notes,
                 ROW_NUMBER() OVER (
                   PARTITION BY o.dataset_id
                   ORDER BY COALESCE(t.year, 999999) DESC, o.observation_id DESC
                 ) AS rn
          FROM observations o
          JOIN indicators i ON i.indicator_id = o.indicator_id
          JOIN geographies g ON g.geography_id = o.geography_id
          JOIN time_dimensions t ON t.time_id = o.time_id
        )
        WHERE rn <= 8
        ORDER BY dataset_id, year DESC, observation_id DESC
    """)

    # Dedicated entity tables can contain useful records even when they are not
    # represented in the central observations fact table. Only explicit FK columns
    # or the small, documented one-to-one mappings below are used.
    excluded_dataset_link_tables = {
        "datasets", "dataset_sources", "dataset_files", "provenance",
        "data_quality_checks", "dataset_versions", "ai_dataset_readiness",
        "spatial_layer_metadata", "survey_metadata", "observations"
    }
    entity_counts: dict[str, list[dict[str, Any]]] = defaultdict(list)
    entity_table_names = {
        row[0] for row in cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
    }
    for table_name in sorted(entity_table_names - excluded_dataset_link_tables):
        columns = {
            row[1] for row in cur.execute(
                f'PRAGMA table_info("{table_name.replace(chr(34), chr(34)*2)}")'
            ).fetchall()
        }
        if "dataset_id" not in columns:
            continue
        quoted = '"' + table_name.replace('"', '""') + '"'
        for row in cur.execute(
            f"SELECT dataset_id, COUNT(*) AS record_count FROM {quoted} "
            "WHERE dataset_id IS NOT NULL GROUP BY dataset_id"
        ).fetchall():
            if row["dataset_id"] in ids and int(row["record_count"] or 0) > 0:
                entity_counts[row["dataset_id"]].append({
                    "table": table_name,
                    "record_count": int(row["record_count"]),
                    "linkage_basis": "dataset_id foreign-key column"
                })

    # Tables without a dataset_id column are associated only where the repository's
    # source inventory defines a single, unambiguous dataset/table relationship.
    explicit_entity_links = {
        "earthquakes": {"AFG-01-USGS-EARTHQUAKES"},
        "gazetteer_places": {"AFG-GEONAMES-COUNTRY-EXTRACT"},
        "biodiversity_occurrences": {"AFG-03-GBIF-OCCURRENCES"},
        "cultural_heritage": {"AFG05-KG-015"},
        "afghan_notables": {"AFG05-KG-015"},
        "academic_publications_brown": {"AFG-05-BROWN-IMPACT-DB"}
    }
    for table_name, dataset_ids in explicit_entity_links.items():
        if table_name not in entity_table_names:
            continue
        columns = {
            row[1] for row in cur.execute(
                f'PRAGMA table_info("{table_name.replace(chr(34), chr(34)*2)}")'
            ).fetchall()
        }
        if "dataset_id" in columns:
            continue
        quoted = '"' + table_name.replace('"', '""') + '"'
        count = int(cur.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0] or 0)
        if count <= 0:
            continue
        for did in dataset_ids:
            if did in ids:
                entity_counts[did].append({
                    "table": table_name,
                    "record_count": count,
                    "linkage_basis": "explicit repository source-to-table mapping"
                })

    for did in list(entity_counts):
        entity_counts[did].sort(
            key=lambda item: (-item["record_count"], item["table"])
        )

    by_prov = grouped(provenance, "dataset_id")
    by_source = grouped(sources, "dataset_id")
    by_quality = {x["dataset_id"]: x for x in quality}
    by_versions = grouped(versions, "dataset_id")
    by_files = grouped(files, "dataset_id")
    by_ai = {x["dataset_id"]: x for x in ai_rows}
    by_spatial = grouped(spatial_rows, "dataset_id")
    by_survey = grouped(survey_rows, "dataset_id")
    by_summary = {x["dataset_id"]: x for x in obs_summary}
    by_time = grouped(time_rows, "dataset_id")
    by_indicators = grouped(indicator_rows, "dataset_id")
    by_geographies = grouped(geography_rows, "dataset_id")
    by_sample = grouped(sample_rows, "dataset_id")

    translations: dict[str, Any] = {}
    if TRANSLATIONS.exists():
        translations = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))

    profiles: list[dict[str, Any]] = []
    for ds in datasets:
        did = ds["dataset_id"]
        prov = by_prov.get(did, [])
        source_list = by_source.get(did, [])
        quality_check = by_quality.get(did)
        summary = by_summary.get(did, {})
        source_file_rows = by_files.get(did, [])
        downloadable_files = []
        for f in source_file_rows:
            item = dict(f)
            # Do not publish a direct file link where redistribution is not explicitly permitted.
            item["download_url"] = (
                "https://raw.githubusercontent.com/sadat113/awesome-afghanistan-datasets/main/"
                + str(f["relative_path"]).lstrip("/")
                if int(ds.get("redistribution_allowed") or 0) == 1
                else None
            )
            downloadable_files.append(item)

        fields_for_completeness = [
            "description", "publisher", "source_url", "license", "file_format",
            "access_method", "geographic_coverage", "temporal_coverage_start",
            "temporal_coverage_end", "provenance", "limitations"
        ]
        filled = sum(1 for field in fields_for_completeness if ds.get(field) not in (None, ""))
        completeness = round(100 * filled / len(fields_for_completeness), 1)

        ds_translation = translations.get("datasets", {}).get(did, {})
        time_distribution = by_time.get(did, [])
        # Cap chart payloads without altering the underlying observation summary.
        if len(time_distribution) > 160:
            time_distribution = time_distribution[-160:]
        indicators = by_indicators.get(did, [])[:12]
        geographies = by_geographies.get(did, [])[:12]

        profiles.append({
            "dataset": ds,
            "translation": ds_translation,
            "metadata_completeness_percent": completeness,
            "quality_check": quality_check,
            "provenance": prov,
            "sources": source_list,
            "versions": by_versions.get(did, []),
            "files": downloadable_files,
            "ai_readiness": by_ai.get(did),
            "entity_table_counts": entity_counts.get(did, []),
            "entity_record_count": sum(x["record_count"] for x in entity_counts.get(did, [])),
            "spatial_layers": by_spatial.get(did, []),
            "surveys": by_survey.get(did, []),
            "observation_summary": summary or {
                "normalized_observation_count": 0,
                "numeric_value_count": 0,
                "text_value_count": 0,
                "derived_count": 0,
                "primary_count": 0,
                "indicator_count": 0,
                "geography_count": 0,
                "first_year": None,
                "last_year": None
            },
            "time_distribution": time_distribution,
            "indicator_breakdown": indicators,
            "geography_breakdown": geographies,
            "sample": by_sample.get(did, [])
        })

    output = {
        "schema_version": "1.0.0",
        "database_version": "5.0.0",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset_count": len(profiles),
        "observation_basis": (
            "Observation counts and sample rows are derived from the normalized observations table. "
            "They are not assumed to equal the source catalogue's record_count."
        ),
        "quality_basis": (
            "Quality scores are copied from the latest stored data_quality_checks record. "
            "Metadata completeness is a separate calculated documentation-coverage measure, not a data-quality score."
        ),
        "profiles": profiles
    }
    OUT.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    conn.close()
    print(f"Exported {len(profiles)} dataset intelligence profiles to {OUT}")
    print(f"Profiles with normalized observations: {sum(1 for p in profiles if p['observation_summary']['normalized_observation_count'])}")
    print(f"Profiles with stored quality checks: {sum(1 for p in profiles if p['quality_check'])}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate a complete, database-backed data dictionary and catalogue.

The database-data-dictionary workflow publishes these outputs after verifying
that they match the checked-in SQLite snapshot.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "afghanistan_datasets.sqlite"
DICT_PATH = ROOT / "metadata" / "data_dictionary.json"
CATALOG_PATH = ROOT / "metadata" / "database_catalog.json"
SCHEMA_PATH = ROOT / "metadata" / "database_catalog.schema.json"
DOC_PATH = ROOT / "docs" / "data-dictionary.md"
DATABASE_VERSION = "5.0.0"

TABLE_DESCRIPTIONS = {
    "licenses": "Registry of licence identifiers, redistribution permissions, attribution rules and licence notes.",
    "sources": "Registry of upstream publishers, source URLs, reference periods, extraction status and redistribution notes.",
    "datasets": "Master catalogue of Afghanistan dataset records, coverage, publisher, access, licence and verification metadata.",
    "files": "Inventory of physical repository files with format, size, checksum and file-role metadata.",
    "dataset_sources": "Many-to-many links that record which upstream sources support each catalogue dataset.",
    "dataset_files": "Many-to-many links between catalogue records and local files, including raw and processed roles.",
    "indicators": "Dimension table describing statistical indicators, codes, domains, units and definitions.",
    "geographies": "Geographic dimension for Afghanistan and related administrative, settlement and point-level locations.",
    "administrative_units": "Version-aware administrative units with P-codes, parent codes, multilingual names and spatial attributes.",
    "time_dimensions": "Time dimension used to identify calendar, fiscal, monthly, quarterly and snapshot periods.",
    "observations": "Unified typed statistical observations linked to datasets, sources, indicators, geographies and time periods.",
    "survey_metadata": "Survey design and microdata-access metadata, including sampling frame, method and limitations.",
    "data_quality_checks": "Per-dataset quality assessment results, component scores, pass status and audit notes.",
    "provenance": "Dataset lineage records describing retrieval, extraction methods, transformations and parent datasets.",
    "dataset_versions": "Version history for catalogue datasets, including release dates and change summaries.",
    "processing_runs": "ETL and data-processing run log with timestamps, stage, status and processed-record counts.",
    "spatial_layer_metadata": "GIS layer validation metadata including CRS, feature count, geometry type and validity metrics.",
    "ai_dataset_readiness": "Dataset suitability metadata for tabular, text, geospatial and other AI/ML use cases.",
    "orphan_audit_log": "Audit trail for legacy orphan records and their resolution actions.",
    "earthquakes": "Historical earthquake event records sourced from the USGS catalogue.",
    "facilities_health": "Geolocated health-facility records sourced from the HOTOSM/OpenStreetMap workflow.",
    "facilities_education": "Geolocated schools and education-facility records sourced from the HOTOSM/OpenStreetMap workflow.",
    "airports": "Airport and airfield reference records sourced from OurAirports.",
    "gazetteer_places": "Afghanistan gazetteer place names and geographic features sourced from GeoNames.",
    "cultural_heritage": "Cultural and heritage site reference records curated from Wikidata and related heritage sources.",
    "afghan_notables": "Afghan writers, poets, scholars, athletes and other notable-person reference records curated from Wikidata.",
    "biodiversity_occurrences": "Biodiversity occurrence records from GBIF; record-level licence terms must be retained.",
    "nlp_corpus_documents": "Dari/Persian and Pashto corpus and lexicon document records with language and dialect provenance.",
    "historical_timeline": "Historical periods and timeline entries for Afghanistan, with year bounds and multilingual descriptions where available.",
    "academic_publications_brown": "Academic publication metadata from the Brown University Impact Afghanistan collection.",
    "meta_provincial_wealth_index": "Provincial relative-wealth-index indicators from the Meta/HDX publication workflow.",
    "afghan_bios_directory_index": "Reference-only index metadata for Afghan Biographies; the table is not a licence to redistribute profile content.",
    "afghan_news_pulse": "Publisher news/RSS reference metadata collected for the Afghanistan news pulse; consult each publisher's terms.",
}

TABLE_SOURCES = {
    "licenses": "Repository-maintained licence registry; each dataset retains its own upstream terms.",
    "sources": "Multiple upstream publishers; see source rows and dataset_sources relationships.",
    "datasets": "Multiple upstream publishers; see publisher, source_url and dataset_sources for each record.",
    "files": "Repository file inventory; underlying data licences remain source-specific.",
    "dataset_sources": "Relational links to the repository sources registry.",
    "dataset_files": "Relational links to the repository files inventory.",
    "indicators": "Multiple statistical publishers; inspect indicator definition and linked dataset/source records.",
    "geographies": "Administrative and gazetteer sources; see individual geography records and linked datasets.",
    "administrative_units": "UN OCHA COD-AB and geoBoundaries administrative-boundary sources.",
    "time_dimensions": "Time periods referenced by the repository's source datasets.",
    "observations": "Multiple publishers, including WHO, World Bank, IMF, UN, WFP and NASA POWER.",
    "survey_metadata": "Survey-specific publishers; see dataset_id and linked source records.",
    "data_quality_checks": "Repository-generated validation records; scores are project checks, not external certification.",
    "provenance": "Repository-generated lineage linked to upstream source records.",
    "dataset_versions": "Repository-managed dataset release and version metadata.",
    "processing_runs": "Repository ETL pipeline audit log.",
    "spatial_layer_metadata": "Repository GIS validation; underlying layers retain their upstream publishers and licences.",
    "ai_dataset_readiness": "Repository-maintained assessment metadata; suitability is not a licence grant.",
    "orphan_audit_log": "Repository remediation audit log.",
    "earthquakes": "USGS earthquake catalogue; verify event-level references and terms at USGS.",
    "facilities_health": "HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date.",
    "facilities_education": "HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date.",
    "airports": "OurAirports; verify current operational status with the relevant aviation authority.",
    "gazetteer_places": "GeoNames; follow the GeoNames attribution and reuse terms.",
    "cultural_heritage": "Wikidata/Wikimedia structured knowledge; verify individual references and record terms.",
    "afghan_notables": "Wikidata/Wikimedia structured knowledge; entries are reference leads, not an authority on identity or biography.",
    "biodiversity_occurrences": "GBIF; licence and attribution requirements may vary by occurrence record.",
    "nlp_corpus_documents": "Mixed Dari/Persian and Pashto resources; check each record's source_url and licence.",
    "historical_timeline": "Repository-curated historical timeline with Wikidata and other cited reference sources.",
    "academic_publications_brown": "Brown University Watson Institute, Impact Afghanistan collection.",
    "meta_provincial_wealth_index": "Meta Relative Wealth Index published through the Humanitarian Data Exchange (HDX).",
    "afghan_bios_directory_index": "Afghan Biographies external directory; reference-only and no profile-content redistribution.",
    "afghan_news_pulse": "External publisher RSS feeds; records are pointers/metadata, not republished article content.",
}

VIEW_DESCRIPTIONS = {
    "v_province_profile": "Province-level profile joining administrative units with health, education, airports and earthquake summaries.",
    "v_earthquake_summary_by_province": "Aggregated historical earthquake-event counts and magnitude summaries by province.",
    "v_climate_warming_by_province": "Province-level NASA POWER climate comparison and warming indicators.",
    "v_macro_latest": "Latest available macroeconomic and demographic indicators with observation status preserved.",
    "v_wfp_food_price_trends": "Annual Afghanistan food-price trend aggregation based on WFP source records.",
    "v_experimental_infrastructure_coverage": "Experimental, unweighted infrastructure-coverage proxy; it is not an investment or commercial index.",
}

def qident(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'

def rows_as_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    names = [item[0] for item in cursor.description or []]
    return [dict(zip(names, row)) for row in cursor.fetchall()]

def temporal_coverage(conn: sqlite3.Connection, table: str, column_names: set[str]) -> dict[str, Any]:
    cur = conn.cursor()
    if table == "observations" and "time_id" in column_names:
        try:
            row = cur.execute(
                "SELECT MIN(t.year), MAX(t.year) FROM observations o "
                "JOIN time_dimensions t ON t.time_id = o.time_id WHERE t.year IS NOT NULL"
            ).fetchone()
            if row and row[0] is not None:
                return {"status": "available", "start": row[0], "end": row[1], "basis": "time_dimensions.year joined through observations.time_id"}
        except sqlite3.Error:
            pass
    if table == "datasets" and {"temporal_coverage_start", "temporal_coverage_end"} <= column_names:
        row = cur.execute(
            "SELECT MIN(temporal_coverage_start), MAX(temporal_coverage_end) "
            "FROM datasets WHERE temporal_coverage_start IS NOT NULL OR temporal_coverage_end IS NOT NULL"
        ).fetchone()
        if row and (row[0] is not None or row[1] is not None):
            return {"status": "available", "start": row[0], "end": row[1], "basis": "dataset-level coverage metadata; not every record has a range"}
    for left, right in (("year_start", "year_end"), ("start_year", "end_year")):
        if left in column_names and right in column_names:
            row = cur.execute(f"SELECT MIN({qident(left)}), MAX({qident(right)}) FROM {qident(table)}").fetchone()
            if row and (row[0] is not None or row[1] is not None):
                return {"status": "available", "start": row[0], "end": row[1], "basis": f"{left}/{right}"}
    for candidate in ("year", "pub_year"):
        if candidate in column_names:
            row = cur.execute(f"SELECT MIN({qident(candidate)}), MAX({qident(candidate)}) FROM {qident(table)}").fetchone()
            if row and row[0] is not None:
                return {"status": "available", "start": row[0], "end": row[1], "basis": candidate}
    for candidate in ("time_utc", "date_of_pub", "publication_date", "published_at", "event_date"):
        if candidate in column_names:
            row = cur.execute(f"SELECT MIN({qident(candidate)}), MAX({qident(candidate)}) FROM {qident(table)} WHERE {qident(candidate)} IS NOT NULL").fetchone()
            if row and (row[0] is not None or row[1] is not None):
                return {"status": "record_dates_available", "start": row[0], "end": row[1], "basis": candidate, "note": "Record-date range; it is not necessarily the full temporal coverage of the underlying dataset."}
    return {"status": "not_encoded", "note": "No recognised temporal coverage field is present in this table."}

def build_outputs() -> dict[str, str]:
    if not DB_PATH.is_file():
        raise FileNotFoundError(f"SQLite database not found: {DB_PATH}")
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        table_names = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )]
        view_names = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"
        )]
        if len(table_names) != 36:
            raise ValueError(f"Expected 36 user tables in database v{DATABASE_VERSION}; found {len(table_names)}.")
        if len(view_names) != 6:
            raise ValueError(f"Expected 6 analytical views in database v{DATABASE_VERSION}; found {len(view_names)}.")

        dictionary: dict[str, list[dict[str, Any]]] = {}
        catalog_tables: list[dict[str, Any]] = []
        total_rows = 0

        for table in table_names:
            quoted = qident(table)
            columns = rows_as_dicts(conn.execute(f"PRAGMA table_info({quoted})"))
            fk_rows = rows_as_dicts(conn.execute(f"PRAGMA foreign_key_list({quoted})"))
            count = int(conn.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
            total_rows += count
            pk = [c["name"] for c in sorted(columns, key=lambda x: x["pk"]) if c["pk"]]
            column_names = {c["name"] for c in columns}
            dictionary[table] = [
                {
                    "table": table,
                    "column": c["name"],
                    "type": c["type"] or "",
                    "not_null": int(c["notnull"]),
                    "primary_key": int(c["pk"]),
                }
                for c in columns
            ]
            catalog_tables.append({
                "name": table,
                "description": TABLE_DESCRIPTIONS.get(
                    table, f"Database table {table.replace('_', ' ')}. See its columns, foreign keys and linked dataset/source records."
                ),
                "row_count": count,
                "primary_key": pk,
                "source": TABLE_SOURCES.get(
                    table, "No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records."
                ),
                "temporal_coverage": temporal_coverage(conn, table, column_names),
                "columns": [
                    {
                        "name": c["name"],
                        "type": c["type"] or "",
                        "nullable": not bool(c["notnull"]),
                        "primary_key_order": int(c["pk"]),
                        "default": c["dflt_value"],
                    }
                    for c in columns
                ],
                "foreign_keys": [
                    {
                        "referenced_table": fk["table"],
                        "from_column": fk["from"],
                        "to_column": fk["to"],
                        "on_update": fk["on_update"],
                        "on_delete": fk["on_delete"],
                    }
                    for fk in fk_rows
                ],
            })

        catalog_views: list[dict[str, Any]] = []
        for view in view_names:
            view_columns = rows_as_dicts(conn.execute(f"PRAGMA table_info({qident(view)})"))
            definition_row = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='view' AND name=?", (view,)
            ).fetchone()
            catalog_views.append({
                "name": view,
                "description": VIEW_DESCRIPTIONS.get(view, f"Analytical SQL view {view}."),
                "row_count": None,
                "row_count_note": "Views are query definitions; row count depends on query execution and is not stored as a fixed snapshot.",
                "columns": [{"name": c["name"], "type": c["type"] or ""} for c in view_columns],
                "definition": definition_row[0] if definition_row else None,
            })

        schema_shape = {
            "tables": [{k: t[k] for k in ("name", "columns", "primary_key", "foreign_keys")} for t in catalog_tables],
            "views": [{k: v[k] for k in ("name", "columns", "definition")} for v in catalog_views],
        }
        fingerprint = hashlib.sha256(
            json.dumps(schema_shape, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        catalog = {
            "catalog_version": "1.0.0",
            "database_version": DATABASE_VERSION,
            "database_engine": "SQLite (source of truth); DuckDB 2.0 mirror",
            "schema_fingerprint_sha256": fingerprint,
            "source_schema": "database/schema.sql plus versioned upgrade and ingestion scripts",
            "summary": {
                "user_table_count": len(table_names),
                "view_count": len(view_names),
                "total_rows_across_tables": total_rows,
                "total_rows_note": "Sum of table row counts; relationally linked records are counted in each table and must not be interpreted as unique entities.",
            },
            "tables": catalog_tables,
            "views": catalog_views,
            "references": {
                "database_sqlite": "../database/afghanistan_datasets.sqlite",
                "database_duckdb": "../database/afghanistan_datasets.duckdb",
                "api_manifest": "../docs/api/v1/index.json",
                "openapi": "../docs/api/v1/openapi.json",
            },
        }
        options = {"ensure_ascii": False, "indent": 2}
        dictionary_json = json.dumps(dictionary, **options) + "\n"
        catalog_json = json.dumps(catalog, **options) + "\n"
        schema_json = json.dumps(catalog_json_schema(), **options) + "\n"
        markdown = render_markdown(catalog, fingerprint)
        return {
            str(DICT_PATH): dictionary_json,
            str(CATALOG_PATH): catalog_json,
            str(SCHEMA_PATH): schema_json,
            str(DOC_PATH): markdown,
        }
    finally:
        conn.close()

def catalog_json_schema() -> dict[str, Any]:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "Awesome Afghanistan Datasets database catalogue",
        "type": "object",
        "required": ["catalog_version", "database_version", "summary", "tables", "views"],
        "properties": {
            "catalog_version": {"type": "string"},
            "database_version": {"type": "string"},
            "database_engine": {"type": "string"},
            "schema_fingerprint_sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
            "source_schema": {"type": "string"},
            "summary": {
                "type": "object",
                "required": ["user_table_count", "view_count", "total_rows_across_tables"],
                "properties": {
                    "user_table_count": {"type": "integer", "minimum": 0},
                    "view_count": {"type": "integer", "minimum": 0},
                    "total_rows_across_tables": {"type": "integer", "minimum": 0},
                    "total_rows_note": {"type": "string"},
                },
            },
            "tables": {"type": "array", "items": {"$ref": "#/$defs/table"}},
            "views": {"type": "array", "items": {"$ref": "#/$defs/view"}},
        },
        "$defs": {
            "column": {
                "type": "object",
                "required": ["name", "type"],
                "properties": {
                    "name": {"type": "string"},
                    "type": {"type": "string"},
                    "nullable": {"type": "boolean"},
                    "primary_key_order": {"type": "integer"},
                    "default": {},
                },
            },
            "foreignKey": {
                "type": "object",
                "required": ["referenced_table", "from_column", "to_column"],
                "properties": {
                    "referenced_table": {"type": "string"},
                    "from_column": {"type": "string"},
                    "to_column": {"type": "string"},
                    "on_update": {"type": "string"},
                    "on_delete": {"type": "string"},
                },
            },
            "table": {
                "type": "object",
                "required": ["name", "description", "row_count", "primary_key", "source", "temporal_coverage", "columns", "foreign_keys"],
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "row_count": {"type": "integer", "minimum": 0},
                    "primary_key": {"type": "array", "items": {"type": "string"}},
                    "source": {"type": "string"},
                    "temporal_coverage": {"type": "object"},
                    "columns": {"type": "array", "items": {"$ref": "#/$defs/column"}},
                    "foreign_keys": {"type": "array", "items": {"$ref": "#/$defs/foreignKey"}},
                },
            },
            "view": {
                "type": "object",
                "required": ["name", "description", "row_count", "columns", "definition"],
                "properties": {
                    "name": {"type": "string"},
                    "description": {"type": "string"},
                    "row_count": {"type": ["integer", "null"]},
                    "row_count_note": {"type": "string"},
                    "columns": {"type": "array", "items": {"$ref": "#/$defs/column"}},
                    "definition": {"type": ["string", "null"]},
                },
            },
        },
    }

def render_markdown(catalog: dict[str, Any], fingerprint: str) -> str:
    summary = catalog["summary"]
    lines = [
        "# Afghanistan database data dictionary",
        "",
        f"**Database version:** {catalog['database_version']}  ",
        f"**Schema:** {summary['user_table_count']} user tables + {summary['view_count']} analytical views  ",
        f"**Rows across tables:** {summary['total_rows_across_tables']:,} (sum of table rows; linked entities can be counted in more than one table)  ",
        f"**Schema fingerprint (SHA-256):** {fingerprint}",
        "",
        "This reference is generated from the repository's SQLite database. Table names, columns, primary keys, foreign keys and row counts are read directly from the checked-in database file. Dataset sources and temporal coverage are descriptive metadata; where the table does not encode a reliable range, this document explicitly says so.",
        "",
        "- [Machine-readable catalogue](../metadata/database_catalog.json)",
        "- [JSON Schema for the catalogue](../metadata/database_catalog.schema.json)",
        "- [SQLite DDL and indexes](../database/schema.sql)",
        "- [Static REST API manifest](./api/v1/index.json)",
        "- [OpenAPI specification](./api/v1/openapi.json)",
        "",
        "## Table summary",
        "",
        "| Table | Rows | Primary key | Main source / notes | Temporal coverage |",
        "|---|---:|---|---|---|",
    ]
    for table in catalog["tables"]:
        pk = ", ".join(table["primary_key"]) or "—"
        temporal = table["temporal_coverage"]
        if temporal.get("status") == "available":
            period = f"{temporal.get('start')}–{temporal.get('end')}"
        elif temporal.get("status") == "record_dates_available":
            period = f"record dates: {temporal.get('start')}–{temporal.get('end')}"
        else:
            period = "not encoded"
        source = table["source"].replace("|", "\\|")
        lines.append(f"| {table['name']} | {table['row_count']:,} | {pk} | {source} | {period} |")

    lines += ["", "## Table definitions", ""]
    for table in catalog["tables"]:
        lines += [
            f"### {table['name']}",
            "",
            table["description"],
            "",
            f"- **Rows in this database snapshot:** {table['row_count']:,}",
            f"- **Primary key:** {', '.join(table['primary_key']) or 'none declared'}",
            f"- **Main source:** {table['source']}",
        ]
        temporal = table["temporal_coverage"]
        if temporal.get("status") in ("available", "record_dates_available"):
            lines.append(f"- **Temporal fields:** {temporal.get('basis')} ({temporal.get('start')}–{temporal.get('end')}).")
        else:
            lines.append(f"- **Temporal coverage:** {temporal.get('note', 'Not encoded in this table.')}")
        if table["foreign_keys"]:
            relations = ", ".join(
                f"{fk['from_column']} -> {fk['referenced_table']}.{fk['to_column']}"
                for fk in table["foreign_keys"]
            )
            lines.append(f"- **Foreign keys:** {relations}")
        lines += [
            "",
            "| Column | SQLite type | Nullable | PK order |",
            "|---|---|---:|---:|",
        ]
        for col in table["columns"]:
            lines.append(
                f"| {col['name']} | {col['type'] or 'not declared'} | "
                f"{'yes' if col['nullable'] else 'no'} | {col['primary_key_order'] or '—'} |"
            )
        lines.append("")

    lines += [
        "## Analytical views",
        "",
        "Views are query definitions rather than stored tables. Their result row counts can change with the underlying data and are therefore not presented as fixed counts.",
        "",
    ]
    for view in catalog["views"]:
        lines += [
            f"### {view['name']}",
            "",
            view["description"],
            "",
            f"**Columns:** {', '.join(c['name'] for c in view['columns'])}",
            "",
        ]
    lines += [
        "## Interpreting counts, sources and licences",
        "",
        "- Table row counts describe this exact SQLite snapshot and are recalculated by the generator whenever the database is refreshed.",
        "- Counts across tables are not additive measures of unique records: junction tables, dimensions, and audit tables describe linked entities or relationships.",
        "- The source listed for a table is a guide. For dataset-specific provenance, consult datasets, sources, dataset_sources, and provenance.",
        "- Temporal ranges are emitted only when a recognised date/year field or a documented time-dimension relationship exists. A not-encoded status does not mean that the real-world dataset has no time coverage.",
        "- The MIT licence covers project code and documentation only. Third-party datasets retain their own publisher terms; consult licensing.html before reuse.",
        "",
    ]
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated outputs differ from the committed files.")
    args = parser.parse_args()
    try:
        outputs = build_outputs()
    except Exception as exc:
        print(f"Data dictionary generation failed: {exc}", file=sys.stderr)
        return 1
    mismatches = []
    for path_text, content in outputs.items():
        path = Path(path_text)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                mismatches.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"Wrote {path.relative_to(ROOT)}")
    if args.check and mismatches:
        print("Generated data dictionary is stale: " + ", ".join(mismatches), file=sys.stderr)
        return 1
    if args.check:
        print("Data dictionary is current and matches the checked-in SQLite database.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

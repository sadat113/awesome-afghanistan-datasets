# Afghanistan database data dictionary

**Database version:** 5.0.0  
**Schema:** 36 user tables + 6 analytical views  
**Rows across tables:** 133,879 (sum of table rows; linked entities can be counted in more than one table)  
**Schema fingerprint (SHA-256):** 904156c5d68bfd9d56ed9d0dd0e2a1af1b63443b00d8ceb16db334e941a3c604

This reference is generated from the repository's SQLite database. Table names, columns, primary keys, foreign keys and row counts are read directly from the checked-in database file. Dataset sources and temporal coverage are descriptive metadata; where the table does not encode a reliable range, this document explicitly says so.

- [Machine-readable catalogue](../metadata/database_catalog.json)
- [JSON Schema for the catalogue](../metadata/database_catalog.schema.json)
- [SQLite DDL and indexes](../database/schema.sql)
- [Static REST API manifest](./api/v1/index.json)
- [OpenAPI specification](./api/v1/openapi.json)

## Table summary

| Table | Rows | Primary key | Main source / notes | Temporal coverage |
|---|---:|---|---|---|
| academic_publications_brown | 1,715 | pub_id | Brown University Watson Institute, Impact Afghanistan collection. | 2008–2026 |
| administrative_units | 432 | admin_unit_id | UN OCHA COD-AB and geoBoundaries administrative-boundary sources. | not encoded |
| afghan_bios_directory_index | 0 | entry_id | Afghan Biographies external directory; reference-only and no profile-content redistribution. | not encoded |
| afghan_news_pulse | 186 | item_id | External publisher RSS feeds; records are pointers/metadata, not republished article content. | record dates: –Wed, 30 Dec 2026 21:11:32 GMT |
| afghan_notables | 513 | notable_id | Wikidata/Wikimedia structured knowledge; entries are reference leads, not an authority on identity or biography. | not encoded |
| ai_dataset_readiness | 191 | dataset_id | Repository-maintained assessment metadata; suitability is not a licence grant. | not encoded |
| airports | 81 | airport_id | OurAirports; verify current operational status with the relevant aviation authority. | not encoded |
| biodiversity_occurrences | 300 | gbif_id | GBIF; licence and attribution requirements may vary by occurrence record. | 2024–2026 |
| commercial_market_indicators | 337 | indicator_code, year | No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records. | 1960–2025 |
| cultural_heritage | 36 | heritage_id | Wikidata/Wikimedia structured knowledge; verify individual references and record terms. | not encoded |
| data_quality_checks | 191 | check_id | Repository-generated validation records; scores are project checks, not external certification. | not encoded |
| dataset_files | 92 | dataset_id, file_id | Relational links to the repository files inventory. | not encoded |
| dataset_sources | 27 | dataset_id, source_id, relationship_role | Relational links to the repository sources registry. | not encoded |
| dataset_versions | 192 | version_id | Repository-managed dataset release and version metadata. | not encoded |
| datasets | 191 | dataset_id | Multiple upstream publishers; see publisher, source_url and dataset_sources for each record. | –Unknown |
| discovered_datasets_queue | 1 | package_id | No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records. | not encoded |
| earthquakes | 10,400 | event_id | USGS earthquake catalogue; verify event-level references and terms at USGS. | 1902–2026 |
| exchange_rates_afn | 12 | rate_date, currency_code | No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records. | not encoded |
| facilities_education | 3,456 | facility_id | HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date. | not encoded |
| facilities_health | 641 | facility_id | HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date. | not encoded |
| files | 91 | file_id | Repository file inventory; underlying data licences remain source-specific. | not encoded |
| gazetteer_places | 47,050 | geoname_id | GeoNames; follow the GeoNames attribution and reuse terms. | not encoded |
| geographies | 480 | geography_id | Administrative and gazetteer sources; see individual geography records and linked datasets. | not encoded |
| historical_timeline | 13 | era_id | Repository-curated historical timeline with Wikidata and other cited reference sources. | -3000–2026 |
| indicators | 363 | indicator_id | Multiple statistical publishers; inspect indicator definition and linked dataset/source records. | not encoded |
| licenses | 10 | license_id | Repository-maintained licence registry; each dataset retains its own upstream terms. | not encoded |
| meta_provincial_wealth_index | 0 | province_en | Meta Relative Wealth Index published through the Humanitarian Data Exchange (HDX). | not encoded |
| nlp_corpus_documents | 1,036 | doc_id | Mixed Dari/Persian and Pashto resources; check each record's source_url and licence. | not encoded |
| observations | 64,839 | observation_id | Multiple publishers, including WHO, World Bank, IMF, UN, WFP and NASA POWER. | 1950–2100 |
| orphan_audit_log | 49 | audit_id | Repository remediation audit log. | not encoded |
| processing_runs | 4 | run_id | Repository ETL pipeline audit log. | not encoded |
| provenance | 192 | provenance_id | Repository-generated lineage linked to upstream source records. | not encoded |
| sources | 29 | source_id | Multiple upstream publishers; see source rows and dataset_sources relationships. | record dates: 2020 survey; catalog record current–Live portal |
| spatial_layer_metadata | 4 | layer_id | Repository GIS validation; underlying layers retain their upstream publishers and licences. | not encoded |
| survey_metadata | 6 | survey_id | Survey-specific publishers; see dataset_id and linked source records. | not encoded |
| time_dimensions | 719 | time_id | Time periods referenced by the repository's source datasets. | 1950–2101 |

## Table definitions

### academic_publications_brown

Academic publication metadata from the Brown University Impact Afghanistan collection.

- **Rows in this database snapshot:** 1,715
- **Primary key:** pub_id
- **Main source:** Brown University Watson Institute, Impact Afghanistan collection.
- **Temporal fields:** pub_year (2008–2026).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| pub_id | INTEGER | yes | 1 |
| title | TEXT | no | — |
| author | TEXT | yes | — |
| date_of_pub | TEXT | yes | — |
| pub_year | INTEGER | yes | — |
| country_of_publication | TEXT | yes | — |
| type_of_pub | TEXT | yes | — |
| associated_orgs | TEXT | yes | — |
| topics | TEXT | yes | — |
| summary | TEXT | yes | — |
| doi_or_link | TEXT | yes | — |
| reference_source | TEXT | no | — |
| reference_url | TEXT | no | — |

### administrative_units

Version-aware administrative units with P-codes, parent codes, multilingual names and spatial attributes.

- **Rows in this database snapshot:** 432
- **Primary key:** admin_unit_id
- **Main source:** UN OCHA COD-AB and geoBoundaries administrative-boundary sources.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** source_dataset_id -> datasets.dataset_id, geography_id -> geographies.geography_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| admin_unit_id | TEXT | yes | 1 |
| geography_id | TEXT | yes | — |
| admin_level | INTEGER | no | — |
| pcode | TEXT | no | — |
| parent_pcode | TEXT | yes | — |
| name_en | TEXT | no | — |
| name_fa | TEXT | yes | — |
| name_ps | TEXT | yes | — |
| cod_version | TEXT | no | — |
| area_sqkm | REAL | yes | — |
| centroid_lat | REAL | yes | — |
| centroid_lon | REAL | yes | — |
| source_dataset_id | TEXT | yes | — |

### afghan_bios_directory_index

Reference-only index metadata for Afghan Biographies; the table is not a licence to redistribute profile content.

- **Rows in this database snapshot:** 0
- **Primary key:** entry_id
- **Main source:** Afghan Biographies external directory; reference-only and no profile-content redistribution.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| entry_id | INTEGER | yes | 1 |
| name | TEXT | no | — |
| role_function | TEXT | yes | — |
| short_note | TEXT | yes | — |
| last_modified | TEXT | yes | — |
| profile_url | TEXT | no | — |
| reference_source | TEXT | no | — |
| retrieved_at_utc | TEXT | no | — |

### afghan_news_pulse

Publisher news/RSS reference metadata collected for the Afghanistan news pulse; consult each publisher's terms.

- **Rows in this database snapshot:** 186
- **Primary key:** item_id
- **Main source:** External publisher RSS feeds; records are pointers/metadata, not republished article content.
- **Temporal fields:** published_at (–Wed, 30 Dec 2026 21:11:32 GMT).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| item_id | TEXT | yes | 1 |
| source_name | TEXT | no | — |
| language | TEXT | no | — |
| title | TEXT | no | — |
| published_at | TEXT | yes | — |
| topic_tag | TEXT | no | — |
| article_url | TEXT | no | — |
| retrieved_at_utc | TEXT | no | — |

### afghan_notables

Afghan writers, poets, scholars, athletes and other notable-person reference records curated from Wikidata.

- **Rows in this database snapshot:** 513
- **Primary key:** notable_id
- **Main source:** Wikidata/Wikimedia structured knowledge; entries are reference leads, not an authority on identity or biography.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| notable_id | TEXT | yes | 1 |
| wikidata_uri | TEXT | no | — |
| name | TEXT | no | — |
| name_fa | TEXT | yes | — |
| name_ps | TEXT | yes | — |
| role_category | TEXT | no | — |
| occupation_or_sport | TEXT | yes | — |
| birth_date | TEXT | yes | — |
| death_date | TEXT | yes | — |
| era_century | TEXT | yes | — |
| birthplace | TEXT | yes | — |
| is_featured | INTEGER | no | — |

### ai_dataset_readiness

Dataset suitability metadata for tabular, text, geospatial and other AI/ML use cases.

- **Rows in this database snapshot:** 191
- **Primary key:** dataset_id
- **Main source:** Repository-maintained assessment metadata; suitability is not a licence grant.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| dataset_id | TEXT | yes | 1 |
| modality | TEXT | no | — |
| training_suitable | INTEGER | no | — |
| evaluation_suitable | INTEGER | no | — |
| retrieval_suitable | INTEGER | no | — |
| statistical_analysis_suitable | INTEGER | no | — |
| not_suitable_for_ml | INTEGER | no | — |
| language_codes | TEXT | yes | — |
| dialect_provenance | TEXT | yes | — |
| text_encoding | TEXT | yes | — |
| deduplication_status | TEXT | yes | — |
| contamination_risk | TEXT | yes | — |
| privacy_review_status | TEXT | yes | — |
| consent_status | TEXT | yes | — |
| notes | TEXT | yes | — |

### airports

Airport and airfield reference records sourced from OurAirports.

- **Rows in this database snapshot:** 81
- **Primary key:** airport_id
- **Main source:** OurAirports; verify current operational status with the relevant aviation authority.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| airport_id | TEXT | yes | 1 |
| ident | TEXT | yes | — |
| type | TEXT | yes | — |
| name | TEXT | no | — |
| latitude | REAL | no | — |
| longitude | REAL | no | — |
| elevation_ft | INTEGER | yes | — |
| municipality | TEXT | yes | — |
| iata_code | TEXT | yes | — |
| province_en | TEXT | yes | — |
| province_pcode | TEXT | yes | — |
| dataset_id | TEXT | yes | — |

### biodiversity_occurrences

Biodiversity occurrence records from GBIF; record-level licence terms must be retained.

- **Rows in this database snapshot:** 300
- **Primary key:** gbif_id
- **Main source:** GBIF; licence and attribution requirements may vary by occurrence record.
- **Temporal fields:** year (2024–2026).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| gbif_id | TEXT | yes | 1 |
| scientific_name | TEXT | no | — |
| kingdom | TEXT | yes | — |
| phylum | TEXT | yes | — |
| tax_class | TEXT | yes | — |
| tax_order | TEXT | yes | — |
| family | TEXT | yes | — |
| species | TEXT | yes | — |
| latitude | REAL | yes | — |
| longitude | REAL | yes | — |
| year | INTEGER | yes | — |
| basis_of_record | TEXT | yes | — |
| license | TEXT | yes | — |

### commercial_market_indicators

Database table commercial market indicators. See its columns, foreign keys and linked dataset/source records.

- **Rows in this database snapshot:** 337
- **Primary key:** indicator_code, year
- **Main source:** No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records.
- **Temporal fields:** year (1960–2025).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| indicator_code | TEXT | no | 1 |
| indicator_name | TEXT | no | — |
| sector | TEXT | no | — |
| year | INTEGER | no | 2 |
| value_numeric | REAL | no | — |
| unit | TEXT | yes | — |
| source_url | TEXT | yes | — |

### cultural_heritage

Cultural and heritage site reference records curated from Wikidata and related heritage sources.

- **Rows in this database snapshot:** 36
- **Primary key:** heritage_id
- **Main source:** Wikidata/Wikimedia structured knowledge; verify individual references and record terms.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| heritage_id | TEXT | yes | 1 |
| wikidata_uri | TEXT | no | — |
| name | TEXT | no | — |
| name_fa | TEXT | yes | — |
| name_ps | TEXT | yes | — |
| unesco_status | TEXT | yes | — |
| historical_era | TEXT | yes | — |
| province_en | TEXT | yes | — |
| latitude | REAL | yes | — |
| longitude | REAL | yes | — |
| description_en | TEXT | yes | — |
| description_fa | TEXT | yes | — |

### data_quality_checks

Per-dataset quality assessment results, component scores, pass status and audit notes.

- **Rows in this database snapshot:** 191
- **Primary key:** check_id
- **Main source:** Repository-generated validation records; scores are project checks, not external certification.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| check_id | INTEGER | yes | 1 |
| dataset_id | TEXT | no | — |
| check_timestamp_utc | TEXT | no | — |
| completeness_score | REAL | yes | — |
| accuracy_score | REAL | yes | — |
| consistency_score | REAL | yes | — |
| validity_score | REAL | yes | — |
| uniqueness_score | REAL | yes | — |
| timeliness_score | REAL | yes | — |
| geographic_coverage_score | REAL | yes | — |
| temporal_coverage_score | REAL | yes | — |
| licensing_clarity_score | REAL | yes | — |
| provenance_score | REAL | yes | — |
| overall_score | REAL | no | — |
| passed | INTEGER | no | — |
| check_notes | TEXT | yes | — |

### dataset_files

Many-to-many links between catalogue records and local files, including raw and processed roles.

- **Rows in this database snapshot:** 92
- **Primary key:** dataset_id, file_id
- **Main source:** Relational links to the repository files inventory.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** file_id -> files.file_id, dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| dataset_id | TEXT | no | 1 |
| file_id | TEXT | no | 2 |
| file_role | TEXT | no | — |
| is_primary | INTEGER | no | — |

### dataset_sources

Many-to-many links that record which upstream sources support each catalogue dataset.

- **Rows in this database snapshot:** 27
- **Primary key:** dataset_id, source_id, relationship_role
- **Main source:** Relational links to the repository sources registry.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** source_id -> sources.source_id, dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| dataset_id | TEXT | no | 1 |
| source_id | TEXT | no | 2 |
| relationship_role | TEXT | no | 3 |

### dataset_versions

Version history for catalogue datasets, including release dates and change summaries.

- **Rows in this database snapshot:** 192
- **Primary key:** version_id
- **Main source:** Repository-managed dataset release and version metadata.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| version_id | INTEGER | yes | 1 |
| dataset_id | TEXT | no | — |
| version_label | TEXT | no | — |
| release_date | TEXT | yes | — |
| change_summary | TEXT | yes | — |
| is_current | INTEGER | no | — |

### datasets

Master catalogue of Afghanistan dataset records, coverage, publisher, access, licence and verification metadata.

- **Rows in this database snapshot:** 191
- **Primary key:** dataset_id
- **Main source:** Multiple upstream publishers; see publisher, source_url and dataset_sources for each record.
- **Temporal fields:** dataset-level coverage metadata; not every record has a range (–Unknown).
- **Foreign keys:** parent_dataset_id -> datasets.dataset_id, license_id -> licenses.license_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| dataset_id | TEXT | yes | 1 |
| section_id | TEXT | no | — |
| section_name | TEXT | no | — |
| title | TEXT | no | — |
| description | TEXT | yes | — |
| category | TEXT | no | — |
| subcategory | TEXT | yes | — |
| publisher | TEXT | no | — |
| source_url | TEXT | yes | — |
| download_url | TEXT | yes | — |
| access_method | TEXT | no | — |
| file_format | TEXT | yes | — |
| file_size_bytes | INTEGER | yes | — |
| record_count | INTEGER | yes | — |
| column_count | INTEGER | yes | — |
| language | TEXT | yes | — |
| country_iso3 | TEXT | no | — |
| geographic_coverage | TEXT | yes | — |
| temporal_coverage_start | TEXT | yes | — |
| temporal_coverage_end | TEXT | yes | — |
| publication_date | TEXT | yes | — |
| last_updated | TEXT | yes | — |
| access_date | TEXT | yes | — |
| license_id | TEXT | yes | — |
| license | TEXT | yes | — |
| redistribution_allowed | INTEGER | no | — |
| raw_file_available | INTEGER | no | — |
| processed_file_available | INTEGER | no | — |
| source_verified | INTEGER | no | — |
| download_verified | INTEGER | no | — |
| technical_validation | TEXT | no | — |
| provenance | TEXT | yes | — |
| extraction_method | TEXT | yes | — |
| sha256 | TEXT | yes | — |
| limitations | TEXT | yes | — |
| quality_score | REAL | yes | — |
| verification_status | TEXT | no | — |
| is_derived | INTEGER | no | — |
| parent_dataset_id | TEXT | yes | — |
| raw_file_paths | TEXT | yes | — |
| processed_file_paths | TEXT | yes | — |

### discovered_datasets_queue

Database table discovered datasets queue. See its columns, foreign keys and linked dataset/source records.

- **Rows in this database snapshot:** 1
- **Primary key:** package_id
- **Main source:** No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| package_id | TEXT | yes | 1 |
| title | TEXT | no | — |
| organization | TEXT | yes | — |
| license_id | TEXT | yes | — |
| last_modified | TEXT | yes | — |
| num_resources | INTEGER | yes | — |
| hdx_url | TEXT | no | — |
| commercial_relevance | TEXT | yes | — |
| discovered_at_utc | TEXT | no | — |

### earthquakes

Historical earthquake event records sourced from the USGS catalogue.

- **Rows in this database snapshot:** 10,400
- **Primary key:** event_id
- **Main source:** USGS earthquake catalogue; verify event-level references and terms at USGS.
- **Temporal fields:** year (1902–2026).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| event_id | TEXT | yes | 1 |
| time_utc | TEXT | no | — |
| year | INTEGER | no | — |
| latitude | REAL | no | — |
| longitude | REAL | no | — |
| depth_km | REAL | yes | — |
| magnitude | REAL | no | — |
| mag_type | TEXT | yes | — |
| place | TEXT | yes | — |
| province_en | TEXT | yes | — |
| province_pcode | TEXT | yes | — |
| status | TEXT | yes | — |
| usgs_url | TEXT | yes | — |

### exchange_rates_afn

Database table exchange rates afn. See its columns, foreign keys and linked dataset/source records.

- **Rows in this database snapshot:** 12
- **Primary key:** rate_date, currency_code
- **Main source:** No single publisher is assigned at table level; inspect this table's foreign keys and linked dataset/source records.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| rate_date | TEXT | no | 1 |
| currency_code | TEXT | no | 2 |
| afn_per_unit | REAL | no | — |
| usd_per_unit | REAL | yes | — |
| source_name | TEXT | no | — |
| retrieved_at_utc | TEXT | no | — |

### facilities_education

Geolocated schools and education-facility records sourced from the HOTOSM/OpenStreetMap workflow.

- **Rows in this database snapshot:** 3,456
- **Primary key:** facility_id
- **Main source:** HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| facility_id | TEXT | yes | 1 |
| name | TEXT | yes | — |
| amenity | TEXT | yes | — |
| operator | TEXT | yes | — |
| latitude | REAL | no | — |
| longitude | REAL | no | — |
| province_en | TEXT | yes | — |
| province_pcode | TEXT | yes | — |
| dataset_id | TEXT | yes | — |

### facilities_health

Geolocated health-facility records sourced from the HOTOSM/OpenStreetMap workflow.

- **Rows in this database snapshot:** 641
- **Primary key:** facility_id
- **Main source:** HOTOSM/OpenStreetMap; community-mapped data can be incomplete or out of date.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| facility_id | TEXT | yes | 1 |
| name | TEXT | yes | — |
| amenity | TEXT | yes | — |
| healthcare | TEXT | yes | — |
| operator | TEXT | yes | — |
| latitude | REAL | no | — |
| longitude | REAL | no | — |
| province_en | TEXT | yes | — |
| province_pcode | TEXT | yes | — |
| dataset_id | TEXT | yes | — |

### files

Inventory of physical repository files with format, size, checksum and file-role metadata.

- **Rows in this database snapshot:** 91
- **Primary key:** file_id
- **Main source:** Repository file inventory; underlying data licences remain source-specific.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| file_id | TEXT | yes | 1 |
| relative_path | TEXT | no | — |
| filename | TEXT | no | — |
| file_role | TEXT | no | — |
| file_format | TEXT | no | — |
| file_size_bytes | INTEGER | no | — |
| sha256 | TEXT | no | — |
| record_count | INTEGER | yes | — |
| column_count | INTEGER | yes | — |
| encoding | TEXT | yes | — |
| is_derived | INTEGER | no | — |
| created_at_utc | TEXT | no | — |

### gazetteer_places

Afghanistan gazetteer place names and geographic features sourced from GeoNames.

- **Rows in this database snapshot:** 47,050
- **Primary key:** geoname_id
- **Main source:** GeoNames; follow the GeoNames attribution and reuse terms.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| geoname_id | INTEGER | yes | 1 |
| name | TEXT | no | — |
| asciiname | TEXT | yes | — |
| latitude | REAL | no | — |
| longitude | REAL | no | — |
| feature_class | TEXT | yes | — |
| feature_code | TEXT | yes | — |
| admin1_code | TEXT | yes | — |
| population | INTEGER | yes | — |
| elevation_m | INTEGER | yes | — |
| dem_m | INTEGER | yes | — |

### geographies

Geographic dimension for Afghanistan and related administrative, settlement and point-level locations.

- **Rows in this database snapshot:** 480
- **Primary key:** geography_id
- **Main source:** Administrative and gazetteer sources; see individual geography records and linked datasets.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** parent_geography_id -> geographies.geography_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| geography_id | TEXT | yes | 1 |
| geography_level | TEXT | no | — |
| name_en | TEXT | no | — |
| name_local | TEXT | yes | — |
| country_iso3 | TEXT | no | — |
| pcode | TEXT | yes | — |
| parent_geography_id | TEXT | yes | — |
| latitude | REAL | yes | — |
| longitude | REAL | yes | — |
| crs | TEXT | yes | — |

### historical_timeline

Historical periods and timeline entries for Afghanistan, with year bounds and multilingual descriptions where available.

- **Rows in this database snapshot:** 13
- **Primary key:** era_id
- **Main source:** Repository-curated historical timeline with Wikidata and other cited reference sources.
- **Temporal fields:** year_start/year_end (-3000–2026).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| era_id | TEXT | yes | 1 |
| year_start | INTEGER | no | — |
| year_end | INTEGER | no | — |
| era_name_en | TEXT | no | — |
| era_name_fa | TEXT | no | — |
| capital_or_center | TEXT | yes | — |
| significance_en | TEXT | no | — |

### indicators

Dimension table describing statistical indicators, codes, domains, units and definitions.

- **Rows in this database snapshot:** 363
- **Primary key:** indicator_id
- **Main source:** Multiple statistical publishers; inspect indicator definition and linked dataset/source records.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| indicator_id | TEXT | yes | 1 |
| indicator_code | TEXT | yes | — |
| indicator_name | TEXT | no | — |
| domain | TEXT | no | — |
| category | TEXT | yes | — |
| unit | TEXT | yes | — |
| methodology_note | TEXT | yes | — |
| source_definition_url | TEXT | yes | — |

### licenses

Registry of licence identifiers, redistribution permissions, attribution rules and licence notes.

- **Rows in this database snapshot:** 10
- **Primary key:** license_id
- **Main source:** Repository-maintained licence registry; each dataset retains its own upstream terms.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| license_id | TEXT | yes | 1 |
| license_name | TEXT | no | — |
| spdx_id | TEXT | yes | — |
| license_status | TEXT | no | — |
| redistribution_allowed | INTEGER | no | — |
| attribution_required | INTEGER | no | — |
| share_alike | INTEGER | no | — |
| commercial_use_allowed | INTEGER | yes | — |
| license_url | TEXT | yes | — |
| notes | TEXT | yes | — |

### meta_provincial_wealth_index

Provincial relative-wealth-index indicators from the Meta/HDX publication workflow.

- **Rows in this database snapshot:** 0
- **Primary key:** province_en
- **Main source:** Meta Relative Wealth Index published through the Humanitarian Data Exchange (HDX).
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| province_en | TEXT | yes | 1 |
| province_fa | TEXT | yes | — |
| grid_tiles_count | INTEGER | no | — |
| mean_rwi | REAL | no | — |
| median_rwi | REAL | no | — |
| min_rwi | REAL | no | — |
| max_rwi | REAL | no | — |
| mean_error | REAL | no | — |
| wealth_rank | INTEGER | no | — |
| source_license | TEXT | no | — |
| retrieved_at_utc | TEXT | no | — |

### nlp_corpus_documents

Dari/Persian and Pashto corpus and lexicon document records with language and dialect provenance.

- **Rows in this database snapshot:** 1,036
- **Primary key:** doc_id
- **Main source:** Mixed Dari/Persian and Pashto resources; check each record's source_url and licence.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| doc_id | TEXT | yes | 1 |
| dataset_id | TEXT | yes | — |
| doc_type | TEXT | no | — |
| language | TEXT | no | — |
| dialect_provenance | TEXT | no | — |
| title_or_lemma | TEXT | no | — |
| text_content | TEXT | yes | — |
| char_count | INTEGER | yes | — |
| source_url | TEXT | yes | — |
| license | TEXT | no | — |

### observations

Unified typed statistical observations linked to datasets, sources, indicators, geographies and time periods.

- **Rows in this database snapshot:** 64,839
- **Primary key:** observation_id
- **Main source:** Multiple publishers, including WHO, World Bank, IMF, UN, WFP and NASA POWER.
- **Temporal fields:** time_dimensions.year joined through observations.time_id (1950–2100).
- **Foreign keys:** time_id -> time_dimensions.time_id, geography_id -> geographies.geography_id, indicator_id -> indicators.indicator_id, source_id -> sources.source_id, dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| observation_id | INTEGER | yes | 1 |
| dataset_id | TEXT | no | — |
| source_id | TEXT | yes | — |
| indicator_id | TEXT | no | — |
| geography_id | TEXT | no | — |
| time_id | TEXT | no | — |
| disaggregation_dimension | TEXT | yes | — |
| disaggregation_value | TEXT | yes | — |
| value_numeric | REAL | yes | — |
| value_text | TEXT | yes | — |
| unit | TEXT | yes | — |
| observation_status | TEXT | no | — |
| is_derived | INTEGER | no | — |
| source_table | TEXT | yes | — |
| source_page | TEXT | yes | — |
| notes | TEXT | yes | — |

### orphan_audit_log

Audit trail for legacy orphan records and their resolution actions.

- **Rows in this database snapshot:** 49
- **Primary key:** audit_id
- **Main source:** Repository remediation audit log.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| audit_id | INTEGER | yes | 1 |
| entity_type | TEXT | no | — |
| legacy_orphan_id | TEXT | no | — |
| source_table | TEXT | no | — |
| resolution_action | TEXT | no | — |
| resolved_parent_id | TEXT | yes | — |
| notes | TEXT | yes | — |

### processing_runs

ETL and data-processing run log with timestamps, stage, status and processed-record counts.

- **Rows in this database snapshot:** 4
- **Primary key:** run_id
- **Main source:** Repository ETL pipeline audit log.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| run_id | TEXT | yes | 1 |
| run_timestamp_utc | TEXT | no | — |
| pipeline_stage | TEXT | no | — |
| status | TEXT | no | — |
| records_processed | INTEGER | no | — |
| files_processed | INTEGER | no | — |
| notes | TEXT | yes | — |

### provenance

Dataset lineage records describing retrieval, extraction methods, transformations and parent datasets.

- **Rows in this database snapshot:** 192
- **Primary key:** provenance_id
- **Main source:** Repository-generated lineage linked to upstream source records.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** lineage_parent_dataset_id -> datasets.dataset_id, source_id -> sources.source_id, dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| provenance_id | INTEGER | yes | 1 |
| dataset_id | TEXT | no | — |
| source_id | TEXT | yes | — |
| extraction_method | TEXT | no | — |
| retrieval_url | TEXT | yes | — |
| retrieved_at_utc | TEXT | no | — |
| transformation_notes | TEXT | yes | — |
| lineage_parent_dataset_id | TEXT | yes | — |

### sources

Registry of upstream publishers, source URLs, reference periods, extraction status and redistribution notes.

- **Rows in this database snapshot:** 29
- **Primary key:** source_id
- **Main source:** Multiple upstream publishers; see source rows and dataset_sources relationships.
- **Temporal fields:** publication_date (2020 survey; catalog record current–Live portal).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| source_id | TEXT | yes | 1 |
| title | TEXT | no | — |
| publisher | TEXT | no | — |
| source_type | TEXT | yes | — |
| publication_date | TEXT | yes | — |
| reference_period | TEXT | yes | — |
| url | TEXT | yes | — |
| data_extracted | INTEGER | no | — |
| redistribution_status | TEXT | yes | — |
| quality_note | TEXT | yes | — |

### spatial_layer_metadata

GIS layer validation metadata including CRS, feature count, geometry type and validity metrics.

- **Rows in this database snapshot:** 4
- **Primary key:** layer_id
- **Main source:** Repository GIS validation; underlying layers retain their upstream publishers and licences.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** file_id -> files.file_id, dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| layer_id | TEXT | yes | 1 |
| dataset_id | TEXT | no | — |
| file_id | TEXT | yes | — |
| crs | TEXT | yes | — |
| feature_count | INTEGER | no | — |
| geometry_type | TEXT | yes | — |
| bbox_minx | REAL | yes | — |
| bbox_miny | REAL | yes | — |
| bbox_maxx | REAL | yes | — |
| bbox_maxy | REAL | yes | — |
| null_geometry_count | INTEGER | no | — |
| valid_geometry_rate | REAL | yes | — |
| validation_notes | TEXT | yes | — |

### survey_metadata

Survey design and microdata-access metadata, including sampling frame, method and limitations.

- **Rows in this database snapshot:** 6
- **Primary key:** survey_id
- **Main source:** Survey-specific publishers; see dataset_id and linked source records.
- **Temporal coverage:** No recognised temporal coverage field is present in this table.
- **Foreign keys:** dataset_id -> datasets.dataset_id

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| survey_id | TEXT | yes | 1 |
| dataset_id | TEXT | no | — |
| survey_name | TEXT | no | — |
| survey_period | TEXT | yes | — |
| producer | TEXT | yes | — |
| geography_coverage | TEXT | yes | — |
| sample_size | INTEGER | yes | — |
| sampling_frame | TEXT | yes | — |
| sampling_method | TEXT | yes | — |
| population_weight_available | INTEGER | yes | — |
| confidence_interval_note | TEXT | yes | — |
| standard_error_note | TEXT | yes | — |
| questionnaire_version | TEXT | yes | — |
| microdata_access_status | TEXT | yes | — |
| limitations | TEXT | yes | — |

### time_dimensions

Time dimension used to identify calendar, fiscal, monthly, quarterly and snapshot periods.

- **Rows in this database snapshot:** 719
- **Primary key:** time_id
- **Main source:** Time periods referenced by the repository's source datasets.
- **Temporal fields:** year (1950–2101).

| Column | SQLite type | Nullable | PK order |
|---|---|---:|---:|
| time_id | TEXT | yes | 1 |
| period_label | TEXT | no | — |
| period_type | TEXT | no | — |
| year | INTEGER | yes | — |
| month | INTEGER | yes | — |
| quarter | INTEGER | yes | — |
| start_date | TEXT | yes | — |
| end_date | TEXT | yes | — |
| calendar_system | TEXT | no | — |

## Analytical views

Views are query definitions rather than stored tables. Their result row counts can change with the underlying data and are therefore not presented as fixed counts.

### v_climate_warming_by_province

Province-level NASA POWER climate comparison and warming indicators.

**Columns:** city, mean_temp_1981_1995, mean_temp_2011_2025, warming_delta_c

### v_earthquake_summary_by_province

Aggregated historical earthquake-event counts and magnitude summaries by province.

**Columns:** province_en, total_events, events_m5_plus, events_m6_plus, max_magnitude, avg_depth_km, first_year, latest_year

### v_experimental_infrastructure_coverage

Experimental, unweighted infrastructure-coverage proxy; it is not an investment or commercial index.

**Columns:** pcode, province_en, province_fa, health_facilities, education_facilities, airports_count, earthquakes_total, infrastructure_score

### v_macro_latest

Latest available macroeconomic and demographic indicators with observation status preserved.

**Columns:** dataset_id, indicator_code, indicator_name, latest_year, value_numeric, unit, observation_status

### v_province_profile

Province-level profile joining administrative units with health, education, airports and earthquake summaries.

**Columns:** pcode, province_en, province_fa, province_ps, centroid_lat, centroid_lon, health_facilities, education_facilities, airports_count, earthquakes_total, max_earthquake_mag

### v_wfp_food_price_trends

Annual Afghanistan food-price trend aggregation based on WFP source records.

**Columns:** commodity, year, provinces_reporting, avg_price_afn, min_price_afn, max_price_afn, unit

## Interpreting counts, sources and licences

- Table row counts describe this exact SQLite snapshot and are recalculated by the generator whenever the database is refreshed.
- Counts across tables are not additive measures of unique records: junction tables, dimensions, and audit tables describe linked entities or relationships.
- The source listed for a table is a guide. For dataset-specific provenance, consult datasets, sources, dataset_sources, and provenance.
- Temporal ranges are emitted only when a recognised date/year field or a documented time-dimension relationship exists. A not-encoded status does not mean that the real-world dataset has no time coverage.
- The MIT licence covers project code and documentation only. Third-party datasets retain their own publisher terms; consult licensing.html before reuse.

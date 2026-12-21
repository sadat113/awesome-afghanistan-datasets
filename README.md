# Awesome Afghanistan Datasets — Version 3.0

[![Live Demo](https://img.shields.io/badge/Live%20Dashboard-GitHub%20Pages-10b981?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/)
![Version](https://img.shields.io/badge/version-3.0.0-blue)
![Database](https://img.shields.io/badge/database-SQLite%20%2B%20DuckDB%202.0-green)
![Observations](https://img.shields.io/badge/observations-28%2C824%20typed-brightgreen)
![Domains](https://img.shields.io/badge/domains-6%2F6%20populated-success)
![License](https://img.shields.io/badge/code%20license-MIT-lightgrey)

> **Live Interactive Explorer & SQLite Playground:** https://sadat113.github.io/awesome-afghanistan-datasets/

A production-ready, normalized, multi-domain open-data platform and relational database (**SQLite + DuckDB 2.0**) for **Afghanistan (`ISO3: AFG`)**, built for academic research, statistical analysis, GIS/geospatial workflows, and AI/NLP engineering.

---

## Architecture & Entity-Relationship Diagram (19 Normalized Tables)

```mermaid
erDiagram
    LICENSES ||--o{ DATASETS : governs
    DATASETS ||--o{ DATASET_SOURCES : cites
    SOURCES ||--o{ DATASET_SOURCES : referenced_by
    DATASETS ||--o{ DATASET_FILES : contains
    FILES ||--o{ DATASET_FILES : linked_to
    DATASETS ||--o{ OBSERVATIONS : provides
    SOURCES ||--o{ OBSERVATIONS : originates
    INDICATORS ||--o{ OBSERVATIONS : measures
    GEOGRAPHIES ||--o{ OBSERVATIONS : locates
    TIME_DIMENSIONS ||--o{ OBSERVATIONS : dates
    GEOGRAPHIES ||--o{ ADMINISTRATIVE_UNITS : maps_to
    DATASETS ||--o{ SPATIAL_LAYER_METADATA : validates_gis
    DATASETS ||--|| AI_DATASET_READINESS : classifies_ai
    DATASETS ||--o{ DATA_QUALITY_CHECKS : audited_by
    DATASETS ||--o{ PROVENANCE : tracks_lineage
    DATASETS ||--o{ DATASET_VERSIONS : versioned_as
    DATASETS ||--o{ SURVEY_METADATA : documents_survey
```

---

## Key Achievements in Version 3.0

1. **All P0 Audit Errors Remediated**:
   - **`AFG-06-WPP24-001`**: Removed erroneous World Bank WDI link; acquired official **UN DESA World Population Prospects 2024** (`152` annual rows, `1950–2100`) separating `estimate` (`1950–2023`) from `projection` (`2024–2100`).
   - **`AFG-06-IMF-WEO-OCT2026`**: Removed erroneous World Bank Indicator Catalog link; acquired official **IMF DataMapper WEO API** observations (`190` observations across `8` indicators) separating `actual`, `estimate`, and `projection`.
   - **48 Orphan `dataset_id`s & 1 Orphan `source_id`**: Resolved every orphan reference to its verified parent and recorded all 49 resolutions in `orphan_audit_log` (`0` SQLite foreign-key errors).
   - **File & Deduplication Integrity**: Eliminated 67 stale paths (`0` missing disk files) and flagged derived aggregates (`world_bank_development_update_2018_2028_long.csv`, `population_total_world_bank_1976_2025_long.csv`) as `is_derived = 1`.

2. **Real Open Data Across All 6 Domains**:
   - **Domain 01 (Geography & Infrastructure)**: geoBoundaries ADM1 (`34` provinces) & ADM2 (`398` districts) GeoJSON, OCHA COD-AB P-codes, GeoNames (`75,843` features), OurAirports (`81` airports).
   - **Domain 02 (Health, Education & Humanitarian)**: HOTOSM Health (`641` facilities) & Education (`3,456` facilities) GeoJSON, World Bank WDI Health/WASH (`469` obs) & Education (`208` obs), UNHCR displacement.
   - **Domain 03 (Agriculture, Environment & Climate)**: WFP Food Prices (`46,209` market records), NASA POWER monthly modelled climate for 12 provincial capitals (`1981–2025`, `6,480` rows), WDI Agriculture/Environment (`653` obs), GBIF biodiversity (`300` geocoded sample).
   - **Domain 04 (Dari, Pashto, Languages & AI)**: Pashto Wikipedia Afghanistan corpus, Afghanistan-scoped `fa.wikipedia.org` corpus (with explicit mixed-dialect provenance), and Wiktionary Pashto Lexicon (`500` lemmas) — `CC-BY-SA-4.0`.
   - **Domain 05 (History, Culture, News, Media & Sports)**: Executed Wikidata SPARQL extracts (`CC0-1.0`) for heritage sites (`374`), writers & poets (`4,292`), and cricket/football athletes (`4,099`).
   - **Domain 06 (Demographics, Economy & Finance)**: 36 preserved curated economy tables + live World Bank WDI (`771` obs) + live IMF WEO (`190` obs) + live UN WPP 2024 (`152` rows).

---

## Quick Start

### 1. Run Integrity & Checksum Verification
```bash
python scripts/validate.py
python scripts/deduplicate.py
python scripts/verify_checksums.py
```

### 2. Launch Interactive Streamlit Explorer
```bash
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```

### 3. Open the Analytical Showcase Notebook
Open `notebooks/afghanistan_data_showcase.ipynb` in Jupyter / VS Code to run DuckDB analytical queries and visualizations.

### 4. Publish to GitHub, Zenodo & Hugging Face / Kaggle
- **GitHub Actions CI/CD** is pre-configured in `.github/workflows/validate.yml` and `.github/workflows/monthly_refresh.yml`.
- **Zenodo DOI**: Connect your GitHub repository to Zenodo and publish Release `v3.0.0` (uses `CITATION.cff`).
- **Hugging Face / Kaggle**: Upload `DATASET_CARD.md` alongside the database and processed files.

---

## Citation
See [CITATION.cff](CITATION.cff) for BibTeX / APA citation metadata.

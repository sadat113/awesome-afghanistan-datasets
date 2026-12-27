# Afghanistan Open Datasets & Database | دیتاست و پایگاه داده افغانستان | د افغانستان پرانیستي ډیټاسیټونه

[![Live Dashboard](https://img.shields.io/badge/Explore-Live%20Afghanistan%20Data-10b981?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/)
[![Database](https://img.shields.io/badge/Database-SQLite%20%2B%20DuckDB-2563eb?style=flat-square)](https://github.com/sadat113/awesome-afghanistan-datasets)
[![Datasets](https://img.shields.io/badge/Catalogue-191%20datasets-0d9488?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/catalogue/)

**Afghanistan Open Datasets** is a research-oriented open-data catalogue and normalized relational database for Afghanistan (ISO 3166-1 alpha-3: `AFG`). It brings together documented datasets, statistical observations, provincial and district geography, GIS resources, climate, economy, health, education, culture, history, and Dari/Pashto language resources. The project provides SQLite and DuckDB database files, a Python SDK, a REST API, and a bilingual research website. Dataset availability, coverage, provenance, and reuse conditions vary by source; consult the catalogue and licensing notes before reuse.

**دری / فارسی:** این پروژه یک مرجع پژوهشی برای دیتاست افغانستان و داده‌های باز کشور است. در آن می‌توانید مجموعه‌داده‌های آماری، اطلاعات ۳۴ ولایت، نقشه‌های GIS و داده‌های جغرافیایی، آمار اقتصادی، داده‌های زلزله، اقلیم، صحت، آموزش، تاریخ و میراث فرهنگی را جست‌وجو کنید. ساختار پایگاه داده بر SQLite و DuckDB استوار است و ابزارهای Python SDK و REST API نیز برای تحلیل و استفاده برنامه‌نویسی فراهم شده‌اند. اطلاعات منبع، روش گردآوری، وضعیت تأیید و مجوز هر مجموعه‌داده باید جداگانه بررسی شود؛ همه داده‌ها الزاماً مجوز یکسان یا فایل قابل دانلود ندارند.

**پښتو:** دا پروژه د افغانستان د پرانیستو معلوماتو او څېړنیزو ډیټاسیټونو یو منظم کتلاګ او اړوند ډیټابېس دی. په دې سرچینه کې د افغانستان د ۳۴ ولایتونو جغرافیایي معلومات، GIS نقشې، اقتصادي احصایې، د زلزلو معلومات، اقلیم، روغتیا، ښوونه او روزنه، تاریخ، کلتوري میراث او د دري او پښتو ژبو سرچینې موندل کېدای شي. ډیټابېس د SQLite او DuckDB پر بنسټ دی او د Python SDK او REST API له لارې د پروګرامونو په مرسته هم کارول کېدای شي. د هرې سرچینې جواز، د معلوماتو د راټولولو طریقه او د معلوماتو د لاسرسي حالت باید جلا وکتل شي.

## Project overview

| Item | Current repository snapshot |
|---|---|
| Geographic scope | Afghanistan (AFG), including 34 provinces |
| Database | SQLite and DuckDB 2.0 |
| Relational schema | 36 user tables + 6 analytical views |
| Catalogue | 191 documented dataset records |
| Typed observations | 64,839 |
| Research domains | 6 |
| Language resources | Dari/Persian and Pashto, alongside English documentation |
| Interfaces | Bilingual GitHub Pages explorer, REST API, Python SDK |
| Data formats | SQLite, DuckDB, CSV, JSON and GeoJSON (availability varies by dataset) |
| Code and documentation licence | MIT; underlying datasets retain source-specific terms |
| Live catalogue | [Open the Afghanistan data explorer](https://sadat113.github.io/awesome-afghanistan-datasets/) |

> **Counting and licensing note:** the figures above describe the v5.0.0 repository snapshot documented below. The database has 36 user tables and 6 views; views are not additional tables. The catalogue's 191 records are not all locally downloadable datasets. Never assume that the repository's MIT code licence applies to third-party data.

## Quick start

### Python SDK

```bash
git clone https://github.com/sadat113/awesome-afghanistan-datasets.git
cd awesome-afghanistan-datasets
python -m pip install -e .
python -m afgdata stats
```

### REST API

The API implementation is in `api/server.py`. Install its dependencies and run the local development server:

```bash
python -m pip install -r api/requirements.txt
uvicorn api.server:app --reload --port 8000
```

### SQLite and DuckDB

Use the published database artifacts included in the repository's data directories. Check the current file names and data dictionary before opening a database; the repository may publish refreshed snapshots as the data pipeline evolves. The Python SDK quick start above is the supported first step when the exact artifact path is not known.

## زبان‌ها / Languages

- [دری / فارسی — وب‌سایت پژوهشی](https://sadat113.github.io/awesome-afghanistan-datasets/)
- [English research catalogue](https://sadat113.github.io/awesome-afghanistan-datasets/en/)
- [د افغانستان د معلوماتو سرچینه](https://sadat113.github.io/awesome-afghanistan-datasets/)

---

[![Live Demo](https://img.shields.io/badge/Live%20Dashboard-GitHub%20Pages-10b981?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/)
![Version](https://img.shields.io/badge/version-5.0.0-blue)
![Database](https://img.shields.io/badge/database-SQLite%20%2B%20DuckDB%202.0-green)
![Tables](https://img.shields.io/badge/schema-36%20tables%20%2B%206%20views-teal)
![Datasets](https://img.shields.io/badge/datasets-191%20catalogued-blue)
![Observations](https://img.shields.io/badge/observations-64%2C839%20typed-brightgreen)
![Domains](https://img.shields.io/badge/domains-6%2F6%20populated-success)
![License](https://img.shields.io/badge/code%20license-MIT-lightgrey)

> **Live Interactive Explorer & SQLite Playground:** https://sadat113.github.io/awesome-afghanistan-datasets/

A production-ready, normalized, multi-domain open-data platform and relational database (**SQLite + DuckDB 2.0**) for **Afghanistan (`ISO3: AFG`)**, built for academic research, statistical analysis, GIS/geospatial workflows, and AI/NLP engineering.

---

## Explore the live Afghanistan data catalogue

- [Awesome Afghanistan Datasets — the bilingual open research data catalogue](https://sadat113.github.io/awesome-afghanistan-datasets/)
- [Afghanistan culture, history, poets, scholars and cultural heritage datasets](https://sadat113.github.io/awesome-afghanistan-datasets/culture/)
- [English culture, history and heritage research hub](https://sadat113.github.io/awesome-afghanistan-datasets/en/culture/)

## GitHub repository traffic panel

The homepage includes a 14-day repository traffic panel for GitHub **repository views, unique visitors, clones and unique cloners**. These metrics describe visits and clones of the GitHub repository, not visits to the published GitHub Pages website.

To enable the official figures:

1. Create a fine-grained personal access token restricted to this repository, with **Administration: Read-only** permission. The token owner must have write access to the repository.
2. In **Settings → Secrets and variables → Actions**, add the secret REPO_TRAFFIC_TOKEN and paste the token value.
3. Open **Actions → Repository Traffic Metrics → Run workflow** once. The workflow refreshes the 14-day snapshot daily afterwards.

The token is used only inside GitHub Actions. It is never committed, placed in the generated HTML, or sent to site visitors. If the secret is not configured, the homepage displays a setup notice instead of fabricated counts.

## GitHub Pages website visitor metrics

The homepage also displays **all-time website page views** and **views in the past month**. Website traffic is collected separately from GitHub repository traffic using [GoatCounter](https://www.goatcounter.com/), a privacy-focused analytics service.

1. Create a GoatCounter site for `sadat113.github.io/awesome-afghanistan-datasets/`.
2. In the GoatCounter site settings, enable **Allow adding visitor counts on your website**. This explicitly makes the visitor counter publicly readable.
3. Replace the empty `site_code` value in `docs/data/site_analytics.json` with the site code from your GoatCounter subdomain (for example, the code in `https://YOUR-CODE.goatcounter.com`), then commit the file to `main`.

The site code is a public identifier, not an API key; no GoatCounter secret or private token is stored in this repository. The tracking script is loaded across the site's pages after the code is configured. Website counts start from the date tracking is enabled, so visits before installation cannot be reconstructed. GoatCounter documents that public counter results may be cached for up to four hours.

## Verified v5.0.0 Database Snapshot

| Metric | Verified Count |
|---|---|
| User tables (SQLite & DuckDB 2.0 mirror, zero `sqlite_sequence` leak) | **36** |
| Analytical SQL views | **6** (`v_province_profile`, `v_earthquake_summary_by_province`, `v_climate_warming_by_province`, `v_macro_latest`, `v_wfp_food_price_trends`, `v_experimental_infrastructure_coverage`) |
| Catalogued datasets (`provenance`: 191/191, `data_quality_checks`: 191/191) | **191** |
| Unified typed observations (`0` primary duplicate key groups) | **64,839** (`64,829` primary + `10` derived) |
| USGS historical earthquakes (`1900–2026`, `M >= 4.0`) | **10,393** |
| GeoNames gazetteer places | **47,050** |
| HOTOSM health & education facilities | **4,097** (`641` health + `3,456` education) |
| OurAirports airfields | **81** |
| Brown University Impact Afghanistan publications | **1,715** |
| Dari/Persian & Pashto NLP documents & lemmas | **1,036** |
| OCHA COD-AB v04 ↔ geoBoundaries crosswalk | **34** ADM1 + **457** ADM2 (`398` polygons) |

---

## Architecture & Entity-Relationship Diagram (36 User Tables + 6 Views)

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

## Key Achievements in Version 5.0.0

1. **All P0 & P1 Audit Findings Remediated**:
   - **Compliance (`AFG-05-AFGHAN-BIOS-INDEX`)**: Converted to strict **Reference-Only** mode (`redistribution_allowed = 0`, `license_id = 'REVIEW-REQUIRED'`). Removed redistributed CSV and table rows while preserving the empty schema table and official portal link.
   - **Clean DuckDB 2.0 Mirror**: Eliminated `sqlite_sequence` system-table leakage; DuckDB mirrors all **36 user tables + 6 views** cleanly.
   - **100% Provenance & Quality Coverage**: Backfilled `provenance` (`191/191`) and `data_quality_checks` (`191/191`).
   - **Zero Duplicate Primary Observation Keys**: Resolved all **45** duplicate key groups in `is_derived = 0`:
     - `35` groups in `AFG-02-WHO-GHO` (`WHO-MDG_0000000007`) enriched with official WHO GHO API `Dim3` `wealth_quintile` disaggregation (`243/243` rows matched).
     - `1` report-converted USD duplicate in `AFG-06-P2-WB-PUBLIC-FINANCE` flagged `is_derived = 1`.
     - `9` rounded display snapshot duplicates in `AFG-06-WDI-001` flagged `is_derived = 1`.
   - **OCHA COD-AB v04 Parsing & geoBoundaries Crosswalk (Shapely 2.2.0)**: Parsed `afg_admin_boundaries.xlsx` (`1` ADM0, `34` ADM1, `457` ADM2, `457` capitals; `valid_from = 2026-06-23`), generated crosswalk CSVs under `data/processed/geography/`, enriched ADM1 `area_sqkm`, and fixed the upstream geoBoundaries `Ghanzi` -> `Ghazni` typo across normalized tables.
   - **Experimental View Naming**: Renamed `v_provincial_commercial_index` to `v_experimental_infrastructure_coverage` to reflect its actual methodology as an experimental unweighted infrastructure proxy (not a commercial/investment index).
   - **Automated Refresh Pipeline**: Completed `.github/workflows/monthly_refresh.yml` with full v5.0.0 refresh, validation, deduplication, unit tests, and SHA-256 checksum updates.

2. **Real Open Data Across All 6 Domains**:
   - **Domain 01 (Geography & Infrastructure)**: geoBoundaries ADM1 (`34` provinces) & ADM2 (`398` districts) GeoJSON, OCHA COD-AB v04 parsed tables & Shapely crosswalk (`457` districts), GeoNames (`47,050` gazetteer places in SQLite), OurAirports (`81` airports), USGS earthquakes (`10,393` events, `1900–2026`).
   - **Domain 02 (Health, Education & Humanitarian)**: HOTOSM Health (`641` facilities) & Education (`3,456` facilities) GeoJSON, WHO GHO (`375` obs with wealth-quintile disaggregation), World Bank WDI Health/WASH & Education, UNHCR displacement.
   - **Domain 03 (Agriculture, Environment & Climate)**: WFP Food Prices, NASA POWER monthly modelled climate across all **34 provinces** (`1981–2025`), WDI Agriculture/Environment, GBIF biodiversity (`300` geocoded occurrences).
   - **Domain 04 (Dari, Pashto, Languages & AI)**: Pashto Wikipedia Afghanistan corpus, Afghanistan-scoped `fa.wikipedia.org` corpus (mixed-dialect provenance), Wiktionary Pashto & Persian/Dari shared vocabulary lemmas (`1,036` NLP documents total).
   - **Domain 05 (History, Culture, News, Media & Sports)**: Wikidata SPARQL extracts (`CC0-1.0`) for heritage sites (`36` curated), Afghan notables (`513`), Brown University Impact Afghanistan (`1,715` publications), legal RSS metadata pulse (`103`), and Reference-Only pointer for Afghan Biographies.
   - **Domain 06 (Demographics, Economy & Finance)**: Curated economy tables + live World Bank WDI + live IMF WEO + live UN WPP 2024 (`1950–2100`) + AFN FX rates & commercial market indicators.

---

## Quick Start

### 1. Run Integrity, Deduplication, Tests & Checksum Verification
```bash
python scripts/validate.py
python scripts/deduplicate.py
python -m unittest discover -s tests -v
python scripts/verify_checksums.py
```

### 2. Python SDK (`afgdata`) & Enterprise REST API
```bash
pip install -e .
python -m afgdata stats
```
Or launch FastAPI (`api/server.py`):
```bash
pip install -r api/requirements.txt
uvicorn api.server:app --reload --port 8000
```

### 3. Launch Interactive Streamlit Explorer or Showcase Notebook
```bash
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```
Open `notebooks/afghanistan_data_showcase.ipynb` in Jupyter / VS Code for DuckDB 2.0 analytical queries.

---

## Citation
See [CITATION.cff](CITATION.cff) for BibTeX / APA citation metadata.


## Interdisciplinary Research Hub

The bilingual [Interdisciplinary Research Hub](https://sadat113.github.io/awesome-afghanistan-datasets/research.html) helps students and researchers discover catalogue records by 12 academic fields, filter by verification and file availability, inspect dataset profiles and sample previews, and start reproducible research projects. Discipline mappings are discovery aids: always review each dataset's provenance, methods, licence and limitations.


## Curated research sources

The bilingual Research Hub links selected sources for law and justice (Ministry of Justice, FAOLEX, ILO NATLEX), political science (World Bank WGI 2026 and V-Dem v16), education (UNESCO UIS), labour statistics (ILOSTAT) and geospatial land-cover research (ICIMOD NLCMS). These are external sources, not locally mirrored datasets. Review document-level rights, source methodology and access requirements before reuse.


## Dari–Iranian Persian Lexicon

The **Dari–Iranian Persian Lexicon** is a searchable, bilingual starter resource for documented vocabulary and semantic differences between Afghan Dari/Persian varieties and common Iranian Persian equivalents.

- [Open the lexicon explorer](https://sadat113.github.io/awesome-afghanistan-datasets/dari-lexicon.html)
- [CSV data](data/processed/languages/dari_iranian_persian_lexicon.csv)
- [Separate ASJP Dari candidate inventory (92 transcribed forms)](data/processed/languages/darwazi_asjp_candidates.csv)

- [Methodology, provenance and 50,000-entry expansion plan](docs/dari-lexicon-methodology.md)

Release 0.7.0 contains **441 main lexicon entries**: 75 source-documented entries and 366 candidates pending native-speaker review. It also publishes a separate **92-form ASJP candidate inventory** from a 100-concept Dari wordlist (8 concepts have no recorded form). The ASJP transcriptions are preserved as-is and are not counted as main lexicon entries because they need Persian-script transcription and regional review. The corpus archive extractor can process local ZIP/TAR.GZ, UTF-8, .xz/.gz and MMAX XML files without exporting raw source text. The dataset remains a seed lexicon, not a completed 50,000-entry dictionary.



### Topic sections

Release 0.7.0 retains 18 topic sections and organizes all entries into **18 topic sections**, including food and drinks, daily conversations, family, home, clothing, transport, education, health, government and law, work and money, media and technology, geography, culture and leisure, social customs, time, descriptions, verbs and general vocabulary. The explorer shows each section's count and supports topic filtering while retaining the finer semantic `domain` filter.

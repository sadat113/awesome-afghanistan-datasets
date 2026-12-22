---
language:
  - en
  - ps
  - fa
license: mit
multilinguality:
  - multilingual
size_categories:
  - 10K<n<100K
task_categories:
  - tabular-regression
  - time-series-forecasting
  - text-retrieval
  - other
tags:
  - afghanistan
  - open-data
  - sqlite
  - duckdb
  - geospatial
  - macroeconomics
  - climate
  - humanitarian
  - dari
  - pashto
pretty_name: Awesome Afghanistan Datasets v5.0.0
---

# Dataset Card for Awesome Afghanistan Datasets (v5.0.0)

## Dataset Summary
**Awesome Afghanistan Datasets v5.0.0** is a normalized, multi-domain open-data collection and relational database (**SQLite + DuckDB 2.0**) covering **Afghanistan (`ISO3: AFG`)** across 6 core domains:
1. **Geography & Infrastructure**: 34 provincial (`ADM1`) and 398 district (`ADM2`) GeoJSON boundaries (geoBoundaries), OCHA COD-AB v04 parsed tables & Shapely 2.2.0 crosswalk (457 districts; `Ghanzi`->`Ghazni` typo remediated), GeoNames gazetteer (47,050 places in SQLite), OurAirports (81 airports), USGS historical earthquakes (10,393 events, 1900–2026).
2. **Health, Education & Humanitarian**: HOTOSM Health Facilities (641), HOTOSM Education Facilities (3,456), WHO GHO (375 obs with wealth-quintile disaggregation), World Bank WDI Health/WASH & Education, UNHCR displacement.
3. **Agriculture, Environment & Climate**: WFP Market Food Prices, NASA POWER monthly modelled climate series for all **34 Afghan provincial capitals** (1981–2025), World Bank WDI Agriculture/Environment, GBIF geocoded biodiversity occurrences (300).
4. **Dari, Pashto, Languages & AI**: Pashto Wikipedia Afghanistan corpus (`ps`), Afghanistan-scoped `fa.wikipedia.org` corpus (mixed-dialect provenance), Wiktionary Pashto & Persian/Dari shared vocabulary lemmas (`1,036` NLP documents).
5. **History, Culture, News, Media & Sports**: Wikidata SPARQL extracts (`CC0-1.0`) for heritage sites (36 curated) & notables (513), Brown University Impact Afghanistan (1,715 publications), legal RSS metadata pulse (103), and Reference-Only metadata pointer for Afghan Biographies (`AFG-05-AFGHAN-BIOS-INDEX`).
6. **Demographics, Economy & Finance**: UN DESA WPP 2024 (1950–2100 estimates & projections), IMF DataMapper WEO, World Bank WDI macro series, AFN FX rates, commercial market indicators, plus curated economic/poverty/trade tables.

## Database Structure
- **36 user tables** + **6 analytical SQL views** (`v_province_profile`, `v_earthquake_summary_by_province`, `v_climate_warming_by_province`, `v_macro_latest`, `v_wfp_food_price_trends`, `v_experimental_infrastructure_coverage`).
- **191 catalogued datasets** with **191/191** `provenance` and **191/191** `data_quality_checks` coverage.
- **64,839 unified typed observations** (`64,829` primary with `0` duplicate key groups + `10` derived flagged `is_derived = 1`).
- Cleanly mirrored in both `database/afghanistan_datasets.sqlite` and `database/afghanistan_datasets.duckdb` (zero `sqlite_sequence` leakage).

## Licensing & Provenance
- Code, schema, and documentation: **MIT License**.
- Third-party datasets retain their respective upstream licenses (`CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC-BY-IGO`, `CC-BY-3.0-IGO`, `ODbL-1.0`, IMF Terms of Use), itemized per dataset in `catalogue/licenses.csv` and `reports/licensing_report.md`.
- `AFG-05-AFGHAN-BIOS-INDEX` (`redistribution_allowed = 0`, `license_id = 'REVIEW-REQUIRED'`) is **Reference-Only** with zero redistributed payload rows or CSVs.
- Zero PII, zero private medical records, and zero copyrighted full-text news/books are redistributed.

## Citation
Please cite using `CITATION.cff` or the Zenodo DOI generated for Release `v5.0.0`.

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
pretty_name: Awesome Afghanistan Datasets v3.0
---

# Dataset Card for Awesome Afghanistan Datasets (v3.0)

## Dataset Summary
**Awesome Afghanistan Datasets v3.0** is a normalized, multi-domain open-data collection and relational database (**SQLite + DuckDB**) covering **Afghanistan (`ISO3: AFG`)** across 6 core domains:
1. **Geography & Infrastructure**: 34 provincial (`ADM1`) and 398 district (`ADM2`) GeoJSON boundaries (geoBoundaries), OCHA COD-AB P-codes, GeoNames gazetteer (75,843 features), OurAirports (81 airports).
2. **Health, Education & Humanitarian**: HOTOSM Health Facilities (641 GeoJSON features), HOTOSM Education Facilities (3,456 GeoJSON features), World Bank WDI Health/WASH & Education series, UNHCR displacement time series.
3. **Agriculture, Environment & Climate**: WFP Market Food Prices (46,209 records), NASA POWER monthly modelled climate series for 12 Afghan provincial capitals (1981–2025, 6,480 rows), World Bank WDI Agriculture/Environment, GBIF geocoded biodiversity occurrences.
4. **Dari, Pashto, Languages & AI**: Pashto Wikipedia Afghanistan corpus (`ps`), Afghanistan-scoped `fa.wikipedia.org` corpus (explicitly tagged as mixed Dari/Iranian Persian editorial provenance), and Wiktionary Pashto Lexicon (500 lemmas).
5. **History, Culture, News, Media & Sports**: Executed Wikidata SPARQL extracts (`CC0-1.0`) for heritage sites, writers/poets, and cricket/football athletes.
6. **Demographics, Economy & Finance**: Official UN DESA WPP 2024 (1950–2100 estimates & medium projections), IMF DataMapper WEO (actual/estimate/projection separated), World Bank WDI macro series, plus 36 preserved curated economic/poverty/trade tables.

## Database Structure
- **19 normalized tables** with enforced `PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, and `UNIQUE` constraints.
- **28,824 unified typed observations** in `observations` (`modelled`, `reported`, `projection`, `actual`, `estimate` strictly separated; derived duplicates excluded from primary counts).
- Available in both `database/afghanistan_datasets.sqlite` and `database/afghanistan_datasets.duckdb`.

## Licensing & Provenance
- Code, schema, and documentation: **MIT License**.
- Third-party datasets retain their respective open upstream licenses (`CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC-BY-IGO`, `CC-BY-3.0-IGO`, `ODbL-1.0`, IMF Terms of Use), itemized per dataset in `catalogue/licenses.csv` and `reports/licensing_report.md`.
- Zero PII, zero private medical records, and zero copyrighted full-text news/books are redistributed.

## Citation
Please cite using `CITATION.cff` or the Zenodo DOI generated for Release `v3.0.0`.

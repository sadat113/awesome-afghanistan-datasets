# OCHA COD-AB (v04) Parsing & geoBoundaries Spatial Crosswalk Report

- **Generated UTC:** `2026-12-21T22:06:57Z`
- **Source Workbook:** `data/raw/geography/afg_admin_boundaries.xlsx` (parsed via stdlib `zipfile` + XML)
- **Spatial Engine:** `Shapely 2.2.0` (`STRtree` point-in-polygon + nearest-edge tolerance)
- **Target Polygons:** geoBoundaries ADM1 (`34` provinces) & ADM2 (`398` districts)

## Critical Version Audit Finding

Inspection of `afg_admin_boundaries.xlsx` confirmed it is **OCHA COD-AB v04** (`valid_from = 2026-06-23`, `updated = 2026-12-18`, `afg_admincapitals` labeled `v04`), containing:
- **ADM0:** `1` country record (`641,814.37 km²`)
- **ADM1:** `34` provinces (`AFG.001` – `AFG.034` / `AF01` – `AF34`)
- **ADM2:** `457` districts (`+59` districts vs geoBoundaries `398` ADM2 polygons)
- **Capitals:** `457` admin capital coordinates

## ADM1 Crosswalk Summary

- **Matched:** `34 / 34` (`100%`)
- **Shapely Point-in-Polygon verified:** `31 / 34`
- **Upstream Typo Remediated:** geoBoundaries ADM1 misspelled **Ghazni** as `Ghanzi` (`AF-GHA`). Fixed in SQLite normalized tables (`administrative_units`, `geographies`, `earthquakes`, `facilities_health`, `facilities_education`, `airports`) and populated `name_fa = غزنی`, `name_ps = غزني`.
- **Area Enrichment:** Populated official OCHA `area_sqkm` on `34 / 34` ADM1 rows in `administrative_units`.

## ADM2 Crosswalk Summary (457 OCHA v04 ↔ 398 geoBoundaries)

- **Unique geoBoundaries ADM2 polygons linked:** `392 / 398`

| Match Method | OCHA ADM2 Districts |
|---|---|
| `exact_name_and_spatial` | 201 |
| `spatial_capital_in_polygon` | 188 |
| `v04_split_inside_gb_polygon` | 61 |
| `normalized_name_and_spatial` | 7 |

## Generated Artifacts

| File | Rows | Columns |
|---|---|---|
| `data/processed/geography/ocha_codab_afg_admin0.csv` | 1 | 6 |
| `data/processed/geography/ocha_codab_afg_admin1.csv` | 34 | 9 |
| `data/processed/geography/ocha_codab_afg_admin2.csv` | 457 | 11 |
| `data/processed/geography/ocha_codab_afg_capitals.csv` | 457 | 12 |
| `data/processed/geography/ocha_geoboundaries_crosswalk_adm1.csv` | 34 | 11 |
| `data/processed/geography/ocha_geoboundaries_crosswalk_adm2.csv` | 457 | 13 |

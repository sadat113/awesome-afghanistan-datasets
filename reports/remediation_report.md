# Remediation Report — Awesome Afghanistan Datasets v3.0

## Executive Summary
All P0 integrity, linkage, provenance, deduplication, and schema issues identified in the independent audit of v2.0 have been remediated and verified in v3.0.

## P0 Fixes Executed & Verified
1. **P0-1 (`AFG-06-WPP24-001` Mislink Fixed)**:
   - Removed erroneous link to `data/processed/economy/world_bank_population_1976_2025.csv`.
   - Acquired official **UN DESA World Population Prospects 2024** (`WPP2024_Demographic_Indicators_Medium.csv.gz`), filtered to `ISO3_code = 'AFG'` (152 rows, 1950–2100), and ingested with explicit `estimate` (1950–2023) vs `projection` (2024–2100) observation statuses.
2. **P0-2 (`AFG-06-IMF-WEO-OCT2026` Mislink Fixed)**:
   - Removed erroneous link to `data/catalogue/world_bank_indicator_catalog.csv`.
   - Acquired official **IMF DataMapper WEO API** observations for Afghanistan (190 observations across 8 macroeconomic indicators) with `actual`, `estimate`, and `projection` statuses separated.
3. **P0-3 (48 Orphan `dataset_id`s + 1 Orphan `source_id` Resolved)**:
   - Remapped `AFG-06-UNSYB25-001`..`035` (35 row-level IDs) -> `AFG-06-UNSYB-2025`.
   - Remapped `AFG-06-WB-*` (10 indicator-level IDs) -> `AFG-06-WDI-001`.
   - Remapped `AFG-06-IE-LFS-2019-2020-MICRODATA` -> `AFG-06-P2-IELFS-2019-20`, and `AFG-06-WB-ES-2025-FORMAL/INFORMAL-MICRODATA` -> `AFG-06-WB-ES-2025-SUMMARY`.
   - Remapped orphan source `SRC-IE-LFS-2019-2020` -> `SRC-WB-IELFS-CATALOG`.
   - Total resolved & logged in `orphan_audit_log`: **49** (0 unresolved orphans; 0 SQLite FK errors).
4. **P0-4 (File Path Integrity)**:
   - Eliminated all 67 stale/broken `local_payload_paths` entries from v2.0.
   - All **79** files registered in `files` exist on disk with verified SHA-256 checksums (`missing_disk_files = 0`).
5. **P0-5 (Deduplication & Derived Datasets)**:
   - Verified `world_bank_development_update_2018_2028_long.csv` (1,199 rows) = exact union of Annex Tables 3–6 (396 + 286 + 341 + 176 = 1,199). Flagged `is_derived = 1` in `files` / `dataset_files` and excluded from `observations` to prevent double counting.
   - Flagged `population_total_world_bank_1976_2025_long.csv` (50 rows) as `is_derived = 1` (duplicate of `world_bank_population_1976_2025.csv`).
6. **Architecture Upgrade**:
   - Rebuilt from flat 52-table TEXT dump into a normalized **19-table relational schema** with enforced Primary Keys, Foreign Keys, typed columns, and analytical indexes in both **SQLite** and **DuckDB 2.0**.

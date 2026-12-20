# Scientific & Technical Data Quality Report — Version 3.0

## Database Integrity Verification
- SQLite `PRAGMA integrity_check`: **ok**
- SQLite `PRAGMA foreign_key_check`: **0 errors**
- DuckDB 2.0 mirror verified: **True** (28,824 observations mirrored)
- Unified Indicators: **357** | Geographies: **474** | Administrative Units (ADM1+ADM2): **432**

## Observation Status Separation (No Conflation of Actuals, Estimates, Projections & Modelled Series)

| Observation Status | Row Count |
|---|---:|
| `modelled` | 19,440 |
| `reported` | 6,787 |
| `projection` | 943 |
| `actual` | 937 |
| `estimate` | 717 |

## AI & Machine Learning Readiness (`ai_dataset_readiness`)

| Modality | Datasets | Training Suitable | Eval Suitable | Retrieval Suitable | Statistical Suitable |
|---|---:|---:|---:|---:|---:|
| `metadata_only` | 132 | 0 | 0 | 0 | 0 |
| `tabular` | 44 | 2 | 0 | 42 | 44 |
| `geospatial` | 7 | 0 | 0 | 7 | 7 |
| `text` | 3 | 3 | 2 | 3 | 0 |

## Dialect & Methodological Safeguards
- **Dari vs Iranian Persian**: `AFG-04-WIKI-DARI-FA` (`fa.wikipedia.org` Category:Afghanistan) is explicitly tagged as mixed editorial provenance (`fa`), NOT mislabelled as pure Afghan Dari (`prs`).
- **NASA POWER Climate**: Explicitly tagged `observation_status = 'modelled'` and documented as 12 provincial-capital point reanalysis series (not a national average).
- **Zero PII / Privacy**: No personal medical records, individual survey microdata, or sensitive security locations are included.

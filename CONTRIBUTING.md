# Contributing to Awesome Afghanistan Datasets

Contributions of openly licensed, verifiable datasets covering Afghanistan (`ISO3: AFG`) are welcome.

## Requirements for New Datasets
1. **Verified Publisher & Open License**: Only submit datasets with clear open redistribution rights (e.g., `CC0-1.0`, `CC-BY-4.0`, `CC-BY-SA-4.0`, `CC-BY-IGO`, `ODbL-1.0`). Do not submit paywalled, scraped, copyrighted, or private/PII data.
2. **Dialect & Provenance Accuracy**: For Dari (`prs`) and Pashto (`ps`/`pbt`) corpora, explicitly document dialect origin; do not merge Iranian Persian (`pes`) or Pakistani Pashto unlabeled as Afghan dialects.
3. **Observation Status Separation**: Clearly distinguish `actual`, `estimate`, `projection`, `modelled`, and `census` values.
4. **Reproducible ETL**: Add acquisition logic to `scripts/download.py` and ingestion logic to `scripts/build_database.py`, then run:
   - `python scripts/validate.py`
   - `python scripts/verify_checksums.py`

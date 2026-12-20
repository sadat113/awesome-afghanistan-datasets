# Missing Data, Blocked Sources & Acquisition Gaps — Version 3.0

While Version 3.0 closed the primary domain-level data vacuum by acquiring real, openly licensed datasets across **all 6 domains**, the following specific gaps and external endpoint limitations are documented transparently:

## Endpoints Blocked or Unavailable During Live Run
1. **HuggingFace Datasets Server (`openlanguagedata/flores_plus`)**: Returned non-200 / gated access for `prs_Arab` and `pbt_Arab` during automated fetch. Replaced/complemented in v3.0 with CC-BY-SA-4.0 Pashto Wikipedia, Afghanistan-scoped Persian Wikipedia (with explicit dialect provenance), and 500 Wiktionary Pashto lemmas. Users with a HuggingFace token can download FLORES+ directly.
2. **GDELT v2 DOC API (`api.gdeltproject.org`)**: Timed out / connection reset across retries during execution.
3. **ReliefWeb v1 API (`api.reliefweb.int/v1/reports`)**: Returned HTTP `410 Gone` (endpoint deprecated/changed by OCHA).
4. **UN DESA Data Portal API (`population.un.org/dataportalapi`)**: Returned HTTP `401 Unauthorized` (requires bearer token). **Resolved** via official UN DESA bulk CSV (`WPP2024_Demographic_Indicators_Medium.csv.gz`, HTTP 200), yielding 152 verified Afghanistan rows (1950–2100).

## Remaining Domain Gaps (Future Releases)
- **Domain 01**: Full national road network / OSM PBF extract (`afghanistan-latest.osm.pbf`, >100 MB) and high-resolution GeoTIFF DEM are intentionally excluded from the core ZIP for size; reproducible download instructions are retained in `scripts/`.
- **Domain 02**: Individual-level DHS/MICS/ALCS/IE-LFS survey microdata require registration on IHSN/World Bank Microdata Library and are not redistributed.
- **Domain 03**: Gridded NetCDF/GeoTIFF rasters (CHIRPS, ERA5, SoilGrids) are excluded from the portable ZIP due to multi-GB size.
- **Domain 04**: Pure Afghan Dari (`prs`) and Pashto (`ps`) ASR/TTS audio corpora (e.g., Common Voice) require registration/large multi-GB downloads and speaker-consent review.
- **Domain 05**: Copyrighted full-text news articles and contemporary books are excluded; only CC0 Wikidata knowledge-graph extracts and metadata are bundled.

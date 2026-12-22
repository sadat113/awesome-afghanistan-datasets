-- Awesome Afghanistan Datasets v5.0.0 — Production Normalized Relational Schema
-- Compatible with SQLite 3.35+ and DuckDB 2.0 (36 user tables + 6 views; no sqlite_% leakage)
PRAGMA foreign_keys = ON;

-- 1. Licenses Registry
CREATE TABLE IF NOT EXISTS licenses (
    license_id TEXT PRIMARY KEY,
    license_name TEXT NOT NULL,
    spdx_id TEXT,
    license_status TEXT NOT NULL,
    redistribution_allowed INTEGER NOT NULL CHECK (redistribution_allowed IN (0, 1)),
    attribution_required INTEGER NOT NULL DEFAULT 1 CHECK (attribution_required IN (0, 1)),
    share_alike INTEGER NOT NULL DEFAULT 0 CHECK (share_alike IN (0, 1)),
    commercial_use_allowed INTEGER CHECK (commercial_use_allowed IN (0, 1)),
    license_url TEXT,
    notes TEXT
);

-- 2. Sources Registry
CREATE TABLE IF NOT EXISTS sources (
    source_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    publisher TEXT NOT NULL,
    source_type TEXT,
    publication_date TEXT,
    reference_period TEXT,
    url TEXT,
    data_extracted INTEGER NOT NULL DEFAULT 0 CHECK (data_extracted IN (0, 1)),
    redistribution_status TEXT,
    quality_note TEXT
);

-- 3. Datasets Master Catalogue (Section 8 + Section 10 metadata)
CREATE TABLE IF NOT EXISTS datasets (
    dataset_id TEXT PRIMARY KEY,
    section_id TEXT NOT NULL,
    section_name TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL,
    subcategory TEXT,
    publisher TEXT NOT NULL,
    source_url TEXT,
    download_url TEXT,
    access_method TEXT NOT NULL,
    file_format TEXT,
    file_size_bytes INTEGER CHECK (file_size_bytes IS NULL OR file_size_bytes >= 0),
    record_count INTEGER CHECK (record_count IS NULL OR record_count >= 0),
    column_count INTEGER CHECK (column_count IS NULL OR column_count >= 0),
    language TEXT,
    country_iso3 TEXT NOT NULL DEFAULT 'AFG',
    geographic_coverage TEXT,
    temporal_coverage_start TEXT,
    temporal_coverage_end TEXT,
    publication_date TEXT,
    last_updated TEXT,
    access_date TEXT,
    license_id TEXT REFERENCES licenses(license_id),
    license TEXT,
    redistribution_allowed INTEGER NOT NULL DEFAULT 0 CHECK (redistribution_allowed IN (0, 1)),
    raw_file_available INTEGER NOT NULL DEFAULT 0 CHECK (raw_file_available IN (0, 1)),
    processed_file_available INTEGER NOT NULL DEFAULT 0 CHECK (processed_file_available IN (0, 1)),
    source_verified INTEGER NOT NULL DEFAULT 0 CHECK (source_verified IN (0, 1)),
    download_verified INTEGER NOT NULL DEFAULT 0 CHECK (download_verified IN (0, 1)),
    technical_validation TEXT NOT NULL DEFAULT 'NOT_VALIDATED',
    provenance TEXT,
    extraction_method TEXT,
    sha256 TEXT,
    limitations TEXT,
    quality_score REAL CHECK (quality_score IS NULL OR (quality_score >= 0.0 AND quality_score <= 5.0)),
    verification_status TEXT NOT NULL DEFAULT 'C',
    is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0, 1)),
    parent_dataset_id TEXT REFERENCES datasets(dataset_id),
    raw_file_paths TEXT,
    processed_file_paths TEXT
);

-- 4. Physical Files Inventory
CREATE TABLE IF NOT EXISTS files (
    file_id TEXT PRIMARY KEY,
    relative_path TEXT NOT NULL UNIQUE,
    filename TEXT NOT NULL,
    file_role TEXT NOT NULL CHECK (file_role IN ('raw', 'processed', 'catalogue', 'database', 'metadata', 'script', 'report', 'documentation', 'checksum', 'archive')),
    file_format TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL CHECK (file_size_bytes >= 0),
    sha256 TEXT NOT NULL,
    record_count INTEGER CHECK (record_count IS NULL OR record_count >= 0),
    column_count INTEGER CHECK (column_count IS NULL OR column_count >= 0),
    encoding TEXT,
    is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0, 1)),
    created_at_utc TEXT NOT NULL
);

-- 5. Many-to-Many: Datasets <-> Sources
CREATE TABLE IF NOT EXISTS dataset_sources (
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    source_id TEXT NOT NULL REFERENCES sources(source_id) ON DELETE CASCADE,
    relationship_role TEXT NOT NULL DEFAULT 'primary_source',
    PRIMARY KEY (dataset_id, source_id, relationship_role)
);

-- 6. Many-to-Many: Datasets <-> Files
CREATE TABLE IF NOT EXISTS dataset_files (
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id) ON DELETE CASCADE,
    file_id TEXT NOT NULL REFERENCES files(file_id) ON DELETE CASCADE,
    file_role TEXT NOT NULL CHECK (file_role IN ('raw', 'processed', 'metadata', 'derived')),
    is_primary INTEGER NOT NULL DEFAULT 0 CHECK (is_primary IN (0, 1)),
    PRIMARY KEY (dataset_id, file_id)
);

-- 7. Indicators Dimension
CREATE TABLE IF NOT EXISTS indicators (
    indicator_id TEXT PRIMARY KEY,
    indicator_code TEXT,
    indicator_name TEXT NOT NULL,
    domain TEXT NOT NULL,
    category TEXT,
    unit TEXT,
    methodology_note TEXT,
    source_definition_url TEXT
);

-- 8. Geographies Dimension
CREATE TABLE IF NOT EXISTS geographies (
    geography_id TEXT PRIMARY KEY,
    geography_level TEXT NOT NULL CHECK (geography_level IN ('country', 'region', 'province', 'district', 'city', 'settlement', 'point', 'corridor', 'urban_rural')),
    name_en TEXT NOT NULL,
    name_local TEXT,
    country_iso3 TEXT NOT NULL DEFAULT 'AFG',
    pcode TEXT,
    parent_geography_id TEXT REFERENCES geographies(geography_id),
    latitude REAL,
    longitude REAL,
    crs TEXT DEFAULT 'EPSG:4326'
);

-- 9. Administrative Units (Version-aware Provinces & Districts)
CREATE TABLE IF NOT EXISTS administrative_units (
    admin_unit_id TEXT PRIMARY KEY,
    geography_id TEXT REFERENCES geographies(geography_id),
    admin_level INTEGER NOT NULL CHECK (admin_level IN (0, 1, 2, 3)),
    pcode TEXT NOT NULL,
    parent_pcode TEXT,
    name_en TEXT NOT NULL,
    name_fa TEXT,
    name_ps TEXT,
    cod_version TEXT NOT NULL,
    area_sqkm REAL,
    centroid_lat REAL,
    centroid_lon REAL,
    source_dataset_id TEXT REFERENCES datasets(dataset_id),
    UNIQUE (pcode, cod_version)
);

-- 10. Time Dimensions
CREATE TABLE IF NOT EXISTS time_dimensions (
    time_id TEXT PRIMARY KEY,
    period_label TEXT NOT NULL,
    period_type TEXT NOT NULL CHECK (period_type IN ('calendar_year', 'fiscal_year', 'year_month', 'quarter', 'date', 'multi_year', 'snapshot')),
    year INTEGER,
    month INTEGER CHECK (month IS NULL OR (month >= 1 AND month <= 13)),
    quarter INTEGER CHECK (quarter IS NULL OR (quarter >= 1 AND quarter <= 4)),
    start_date TEXT,
    end_date TEXT,
    calendar_system TEXT NOT NULL DEFAULT 'Gregorian'
);

-- 11. Unified Typed Observations Fact Table
CREATE TABLE IF NOT EXISTS observations (
    observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    source_id TEXT REFERENCES sources(source_id),
    indicator_id TEXT NOT NULL REFERENCES indicators(indicator_id),
    geography_id TEXT NOT NULL REFERENCES geographies(geography_id),
    time_id TEXT NOT NULL REFERENCES time_dimensions(time_id),
    disaggregation_dimension TEXT,
    disaggregation_value TEXT,
    value_numeric REAL,
    value_text TEXT,
    unit TEXT,
    observation_status TEXT NOT NULL DEFAULT 'reported' CHECK (observation_status IN ('actual', 'estimate', 'projection', 'modelled', 'reported', 'preliminary', 'revised', 'census')),
    is_derived INTEGER NOT NULL DEFAULT 0 CHECK (is_derived IN (0, 1)),
    source_table TEXT,
    source_page TEXT,
    notes TEXT
);

-- 12. Survey Metadata
CREATE TABLE IF NOT EXISTS survey_metadata (
    survey_id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    survey_name TEXT NOT NULL,
    survey_period TEXT,
    producer TEXT,
    geography_coverage TEXT,
    sample_size INTEGER,
    sampling_frame TEXT,
    sampling_method TEXT,
    population_weight_available INTEGER CHECK (population_weight_available IN (0, 1)),
    confidence_interval_note TEXT,
    standard_error_note TEXT,
    questionnaire_version TEXT,
    microdata_access_status TEXT,
    limitations TEXT
);

-- 13. Data Quality Checks
CREATE TABLE IF NOT EXISTS data_quality_checks (
    check_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    check_timestamp_utc TEXT NOT NULL,
    completeness_score REAL CHECK (completeness_score >= 0.0 AND completeness_score <= 5.0),
    accuracy_score REAL CHECK (accuracy_score >= 0.0 AND accuracy_score <= 5.0),
    consistency_score REAL CHECK (consistency_score >= 0.0 AND consistency_score <= 5.0),
    validity_score REAL CHECK (validity_score >= 0.0 AND validity_score <= 5.0),
    uniqueness_score REAL CHECK (uniqueness_score >= 0.0 AND uniqueness_score <= 5.0),
    timeliness_score REAL CHECK (timeliness_score >= 0.0 AND timeliness_score <= 5.0),
    geographic_coverage_score REAL CHECK (geographic_coverage_score >= 0.0 AND geographic_coverage_score <= 5.0),
    temporal_coverage_score REAL CHECK (temporal_coverage_score >= 0.0 AND temporal_coverage_score <= 5.0),
    licensing_clarity_score REAL CHECK (licensing_clarity_score >= 0.0 AND licensing_clarity_score <= 5.0),
    provenance_score REAL CHECK (provenance_score >= 0.0 AND provenance_score <= 5.0),
    overall_score REAL NOT NULL CHECK (overall_score >= 0.0 AND overall_score <= 5.0),
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    check_notes TEXT
);

-- 14. Provenance & Lineage
CREATE TABLE IF NOT EXISTS provenance (
    provenance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    source_id TEXT REFERENCES sources(source_id),
    extraction_method TEXT NOT NULL,
    retrieval_url TEXT,
    retrieved_at_utc TEXT NOT NULL,
    transformation_notes TEXT,
    lineage_parent_dataset_id TEXT REFERENCES datasets(dataset_id)
);

-- 15. Dataset Versions
CREATE TABLE IF NOT EXISTS dataset_versions (
    version_id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    version_label TEXT NOT NULL,
    release_date TEXT,
    change_summary TEXT,
    is_current INTEGER NOT NULL DEFAULT 1 CHECK (is_current IN (0, 1)),
    UNIQUE (dataset_id, version_label)
);

-- 16. Processing Runs (ETL Audit Trail)
CREATE TABLE IF NOT EXISTS processing_runs (
    run_id TEXT PRIMARY KEY,
    run_timestamp_utc TEXT NOT NULL,
    pipeline_stage TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('started', 'completed', 'partial', 'failed')),
    records_processed INTEGER NOT NULL DEFAULT 0,
    files_processed INTEGER NOT NULL DEFAULT 0,
    notes TEXT
);

-- 17. Geospatial Layer Validation Metadata (Domain 01/02/03)
CREATE TABLE IF NOT EXISTS spatial_layer_metadata (
    layer_id TEXT PRIMARY KEY,
    dataset_id TEXT NOT NULL REFERENCES datasets(dataset_id),
    file_id TEXT REFERENCES files(file_id),
    crs TEXT,
    feature_count INTEGER NOT NULL CHECK (feature_count >= 0),
    geometry_type TEXT,
    bbox_minx REAL,
    bbox_miny REAL,
    bbox_maxx REAL,
    bbox_maxy REAL,
    null_geometry_count INTEGER NOT NULL DEFAULT 0,
    valid_geometry_rate REAL CHECK (valid_geometry_rate >= 0.0 AND valid_geometry_rate <= 1.0),
    validation_notes TEXT
);

-- 18. AI & ML Readiness Registry (Section 10)
CREATE TABLE IF NOT EXISTS ai_dataset_readiness (
    dataset_id TEXT PRIMARY KEY REFERENCES datasets(dataset_id),
    modality TEXT NOT NULL CHECK (modality IN ('tabular', 'text', 'audio', 'geospatial', 'image', 'multimodal', 'metadata_only')),
    training_suitable INTEGER NOT NULL DEFAULT 0 CHECK (training_suitable IN (0, 1)),
    evaluation_suitable INTEGER NOT NULL DEFAULT 0 CHECK (evaluation_suitable IN (0, 1)),
    retrieval_suitable INTEGER NOT NULL DEFAULT 0 CHECK (retrieval_suitable IN (0, 1)),
    statistical_analysis_suitable INTEGER NOT NULL DEFAULT 0 CHECK (statistical_analysis_suitable IN (0, 1)),
    not_suitable_for_ml INTEGER NOT NULL DEFAULT 0 CHECK (not_suitable_for_ml IN (0, 1)),
    language_codes TEXT,
    dialect_provenance TEXT,
    text_encoding TEXT,
    deduplication_status TEXT,
    contamination_risk TEXT,
    privacy_review_status TEXT,
    consent_status TEXT,
    notes TEXT
);

-- 19. Remediation & Orphan Resolution Audit Log
CREATE TABLE IF NOT EXISTS orphan_audit_log (
    audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    legacy_orphan_id TEXT NOT NULL,
    source_table TEXT NOT NULL,
    resolution_action TEXT NOT NULL,
    resolved_parent_id TEXT,
    notes TEXT
);

-- Indexes for analytical performance
CREATE INDEX IF NOT EXISTS idx_datasets_section ON datasets(section_id);
CREATE INDEX IF NOT EXISTS idx_datasets_category ON datasets(category);
CREATE INDEX IF NOT EXISTS idx_datasets_verification ON datasets(verification_status);
CREATE INDEX IF NOT EXISTS idx_datasets_raw_avail ON datasets(raw_file_available);
CREATE INDEX IF NOT EXISTS idx_files_role ON files(file_role);
CREATE INDEX IF NOT EXISTS idx_obs_dataset ON observations(dataset_id);
CREATE INDEX IF NOT EXISTS idx_obs_indicator ON observations(indicator_id);
CREATE INDEX IF NOT EXISTS idx_obs_geography ON observations(geography_id);
CREATE INDEX IF NOT EXISTS idx_obs_time ON observations(time_id);
CREATE INDEX IF NOT EXISTS idx_obs_status ON observations(observation_status);
CREATE INDEX IF NOT EXISTS idx_obs_derived ON observations(is_derived);
CREATE INDEX IF NOT EXISTS idx_admin_pcode ON administrative_units(pcode);
CREATE INDEX IF NOT EXISTS idx_admin_level ON administrative_units(admin_level);
CREATE INDEX IF NOT EXISTS idx_geo_level ON geographies(geography_level);

-- ============================================================================
-- VERSION 4.0 EXPANSION: 9 DEDICATED ENTITY TABLES + 5 ANALYTICAL SQL VIEWS
-- ============================================================================

-- 20. Historical Earthquakes (USGS Public Domain, 1900-2026, M>=4.0)
CREATE TABLE IF NOT EXISTS earthquakes (
    event_id TEXT PRIMARY KEY,
    time_utc TEXT NOT NULL,
    year INTEGER NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    depth_km REAL,
    magnitude REAL NOT NULL,
    mag_type TEXT,
    place TEXT,
    province_en TEXT,
    province_pcode TEXT,
    status TEXT,
    usgs_url TEXT
);

-- 21. Health Facilities (HOTOSM / OpenStreetMap, 641 facilities)
CREATE TABLE IF NOT EXISTS facilities_health (
    facility_id TEXT PRIMARY KEY,
    name TEXT,
    amenity TEXT,
    healthcare TEXT,
    operator TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    province_en TEXT,
    province_pcode TEXT,
    dataset_id TEXT REFERENCES datasets(dataset_id)
);

-- 22. Education Facilities (HOTOSM / OpenStreetMap, 3,456 facilities)
CREATE TABLE IF NOT EXISTS facilities_education (
    facility_id TEXT PRIMARY KEY,
    name TEXT,
    amenity TEXT,
    operator TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    province_en TEXT,
    province_pcode TEXT,
    dataset_id TEXT REFERENCES datasets(dataset_id)
);

-- 23. Airports & Airfields (OurAirports Public Domain, 81 facilities)
CREATE TABLE IF NOT EXISTS airports (
    airport_id TEXT PRIMARY KEY,
    ident TEXT,
    type TEXT,
    name TEXT NOT NULL,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    elevation_ft INTEGER,
    municipality TEXT,
    iata_code TEXT,
    province_en TEXT,
    province_pcode TEXT,
    dataset_id TEXT REFERENCES datasets(dataset_id)
);

-- 24. GeoNames Gazetteer Places (47,050+ populated places, mountains, rivers, admin)
CREATE TABLE IF NOT EXISTS gazetteer_places (
    geoname_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    asciiname TEXT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    feature_class TEXT,
    feature_code TEXT,
    admin1_code TEXT,
    population INTEGER,
    elevation_m INTEGER,
    dem_m INTEGER
);

-- 25. Cultural Heritage Sites (Wikidata SPARQL CC0)
CREATE TABLE IF NOT EXISTS cultural_heritage (
    heritage_id TEXT PRIMARY KEY,
    wikidata_uri TEXT NOT NULL,
    name TEXT NOT NULL,
    heritage_designation TEXT,
    latitude REAL,
    longitude REAL,
    province_en TEXT
);

-- 26. Afghan Notables: Writers, Poets & Athletes (Wikidata SPARQL CC0)
CREATE TABLE IF NOT EXISTS afghan_notables (
    notable_id TEXT PRIMARY KEY,
    wikidata_uri TEXT NOT NULL,
    name TEXT NOT NULL,
    role_category TEXT NOT NULL,
    occupation_or_sport TEXT,
    birth_date TEXT,
    death_date TEXT
);

-- 27. Biodiversity Occurrences (GBIF CC0 / CC-BY-4.0)
CREATE TABLE IF NOT EXISTS biodiversity_occurrences (
    gbif_id TEXT PRIMARY KEY,
    scientific_name TEXT NOT NULL,
    kingdom TEXT,
    phylum TEXT,
    tax_class TEXT,
    tax_order TEXT,
    family TEXT,
    species TEXT,
    latitude REAL,
    longitude REAL,
    year INTEGER,
    basis_of_record TEXT,
    license TEXT
);

-- 28. NLP Corpus & Lexicon Documents (Dari/Persian & Pashto, CC-BY-SA-4.0)
CREATE TABLE IF NOT EXISTS nlp_corpus_documents (
    doc_id TEXT PRIMARY KEY,
    dataset_id TEXT REFERENCES datasets(dataset_id),
    doc_type TEXT NOT NULL CHECK (doc_type IN ('article', 'lemma', 'sentence')),
    language TEXT NOT NULL,
    dialect_provenance TEXT NOT NULL,
    title_or_lemma TEXT NOT NULL,
    text_content TEXT,
    char_count INTEGER,
    source_url TEXT,
    license TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_eq_year ON earthquakes(year);
CREATE INDEX IF NOT EXISTS idx_eq_mag ON earthquakes(magnitude);
CREATE INDEX IF NOT EXISTS idx_eq_prov ON earthquakes(province_en);
CREATE INDEX IF NOT EXISTS idx_fh_prov ON facilities_health(province_en);
CREATE INDEX IF NOT EXISTS idx_fe_prov ON facilities_education(province_en);
CREATE INDEX IF NOT EXISTS idx_ap_prov ON airports(province_en);
CREATE INDEX IF NOT EXISTS idx_gaz_class ON gazetteer_places(feature_class);
CREATE INDEX IF NOT EXISTS idx_notables_role ON afghan_notables(role_category);
CREATE INDEX IF NOT EXISTS idx_nlp_lang ON nlp_corpus_documents(language);

-- ============================================================================
-- ANALYTICAL SQL VIEWS (Ready-to-Use Research & Dashboard Views)
-- ============================================================================

-- View 1: Comprehensive 34-Province Profile
CREATE VIEW IF NOT EXISTS v_province_profile AS
SELECT
    a.pcode,
    a.name_en AS province_en,
    a.name_fa AS province_fa,
    a.name_ps AS province_ps,
    a.centroid_lat,
    a.centroid_lon,
    (SELECT COUNT(*) FROM facilities_health fh WHERE fh.province_en = a.name_en) AS health_facilities,
    (SELECT COUNT(*) FROM facilities_education fe WHERE fe.province_en = a.name_en) AS education_facilities,
    (SELECT COUNT(*) FROM airports ap WHERE ap.province_en = a.name_en) AS airports_count,
    (SELECT COUNT(*) FROM earthquakes eq WHERE eq.province_en = a.name_en) AS earthquakes_total,
    (SELECT ROUND(MAX(eq.magnitude), 1) FROM earthquakes eq WHERE eq.province_en = a.name_en) AS max_earthquake_mag
FROM administrative_units a
WHERE a.admin_level = 1
ORDER BY a.name_en;

-- View 2: Earthquake Summary by Province
CREATE VIEW IF NOT EXISTS v_earthquake_summary_by_province AS
SELECT
    COALESCE(province_en, 'Border / Surrounding') AS province_en,
    COUNT(*) AS total_events,
    SUM(CASE WHEN magnitude >= 5.0 THEN 1 ELSE 0 END) AS events_m5_plus,
    SUM(CASE WHEN magnitude >= 6.0 THEN 1 ELSE 0 END) AS events_m6_plus,
    ROUND(MAX(magnitude), 1) AS max_magnitude,
    ROUND(AVG(depth_km), 1) AS avg_depth_km,
    MIN(year) AS first_year,
    MAX(year) AS latest_year
FROM earthquakes
GROUP BY COALESCE(province_en, 'Border / Surrounding')
ORDER BY total_events DESC;

-- View 3: Climate Warming Delta (1981-1995 vs 2011-2025) by Province
CREATE VIEW IF NOT EXISTS v_climate_warming_by_province AS
WITH city_yr AS (
    SELECT g.name_en AS city, t.year, AVG(o.value_numeric) AS avg_t2m
    FROM observations o
    JOIN indicators i ON o.indicator_id = i.indicator_id
    JOIN geographies g ON o.geography_id = g.geography_id
    JOIN time_dimensions t ON o.time_id = t.time_id
    WHERE o.dataset_id = 'AFG03-AIR-001' AND i.indicator_code = 'T2M'
    GROUP BY g.name_en, t.year
)
SELECT
    city,
    ROUND(AVG(CASE WHEN year BETWEEN 1981 AND 1995 THEN avg_t2m END), 2) AS mean_temp_1981_1995,
    ROUND(AVG(CASE WHEN year BETWEEN 2011 AND 2025 THEN avg_t2m END), 2) AS mean_temp_2011_2025,
    ROUND(
        AVG(CASE WHEN year BETWEEN 2011 AND 2025 THEN avg_t2m END) -
        AVG(CASE WHEN year BETWEEN 1981 AND 1995 THEN avg_t2m END),
        2
    ) AS warming_delta_c
FROM city_yr
GROUP BY city
ORDER BY warming_delta_c DESC;

-- View 4: Latest Macroeconomic Snapshot (ANSI SQL compatible with SQLite & DuckDB)
CREATE VIEW IF NOT EXISTS v_macro_latest AS
WITH ranked AS (
    SELECT
        o.dataset_id,
        i.indicator_code,
        i.indicator_name,
        t.year AS latest_year,
        o.value_numeric,
        o.unit,
        o.observation_status,
        ROW_NUMBER() OVER (PARTITION BY o.dataset_id, i.indicator_code ORDER BY t.year DESC) AS rn
    FROM observations o
    JOIN indicators i ON o.indicator_id = i.indicator_id
    JOIN time_dimensions t ON o.time_id = t.time_id
    WHERE o.dataset_id IN ('AFG-06-IMF-WEO-OCT2026', 'AFG-06-WDI-001', 'AFG-06-WPP24-001')
      AND o.observation_status IN ('actual', 'estimate', 'reported')
)
SELECT dataset_id, indicator_code, indicator_name, latest_year, value_numeric, unit, observation_status
FROM ranked
WHERE rn = 1
ORDER BY dataset_id, indicator_code;

-- View 5: WFP Annual Food Price Trends
CREATE VIEW IF NOT EXISTS v_wfp_food_price_trends AS
SELECT
    i.indicator_name AS commodity,
    t.year,
    COUNT(*) AS provinces_reporting,
    ROUND(AVG(o.value_numeric), 2) AS avg_price_afn,
    ROUND(MIN(o.value_numeric), 2) AS min_price_afn,
    ROUND(MAX(o.value_numeric), 2) AS max_price_afn,
    MAX(o.unit) AS unit
FROM observations o
JOIN indicators i ON o.indicator_id = i.indicator_id
JOIN time_dimensions t ON o.time_id = t.time_id
WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES'
GROUP BY i.indicator_name, t.year
ORDER BY i.indicator_name, t.year;

-- View 6: Experimental Infrastructure Coverage Proxy (Unweighted Prototype — NOT a Commercial/Investment Index)
CREATE VIEW IF NOT EXISTS v_experimental_infrastructure_coverage AS
SELECT
    p.pcode,
    p.province_en,
    p.province_fa,
    p.health_facilities,
    p.education_facilities,
    p.airports_count,
    p.earthquakes_total,
    ROUND(
        (p.airports_count * 12.0) +
        (p.health_facilities * 1.5) +
        (p.education_facilities * 0.25) -
        (CASE WHEN p.earthquakes_total > 500 THEN 15.0 WHEN p.earthquakes_total > 100 THEN 5.0 ELSE 0.0 END),
        2
    ) AS infrastructure_score
FROM v_province_profile p
ORDER BY infrastructure_score DESC;


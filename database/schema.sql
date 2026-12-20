-- Awesome Afghanistan Datasets v3.0 — Production Normalized Relational Schema
-- Compatible with SQLite 3.35+ and DuckDB (via build_database.py mirror)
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

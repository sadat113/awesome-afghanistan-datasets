// TypeScript definitions for Awesome Afghanistan Datasets API v1.0 (DB v5.0.0)
// Usage: fetch('https://sadat113.github.io/awesome-afghanistan-datasets/api/v1/provinces.json')

export interface ApiEnvelope<T> {
  api_version: string;
  database_version: string;
  generated_at_utc: string;
  count: number;
  data: T[];
}

export interface ProvinceProfile {
  pcode: string;
  province_en: string;
  province_fa: string | null;
  province_ps: string | null;
  centroid_lat: number | null;
  centroid_lon: number | null;
  health_facilities: number;
  education_facilities: number;
  airports_count: number;
  earthquakes_total: number;
  max_earthquake_mag: number | null;
  mean_temp_1981_1995_c: number | null;
  mean_temp_2011_2025_c: number | null;
  warming_delta_45y_c: number | null;
}

export interface District {
  pcode: string;
  district_en: string;
  cod_version: string;
}

export interface Airport {
  airport_id: string;
  ident: string | null;
  iata_code: string | null;
  type: string | null;
  name: string;
  municipality: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
  elevation_ft: number | null;
}

export interface Facility {
  facility_id: string;
  name: string | null;
  amenity: string | null;
  healthcare?: string | null;
  operator: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
}

export interface EarthquakeEvent {
  event_id: string;
  time_utc: string;
  year: number;
  magnitude: number;
  mag_type: string | null;
  depth_km: number | null;
  place: string | null;
  province_en: string | null;
  province_pcode: string | null;
  latitude: number;
  longitude: number;
  usgs_url: string | null;
}

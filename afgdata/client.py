"""
afgdata.client — Production Python SDK for Awesome Afghanistan Datasets v5.0.0.

Zero external dependencies (uses Python stdlib sqlite3). Supports optional
pandas DataFrame conversion via `to_dataframe=True` when pandas is installed.
"""
from __future__ import annotations

import csv
import json
import math
import sqlite3
from pathlib import Path
from typing import Any


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle geodesic distance between two WGS84 coordinates in kilometers."""
    r = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    return round(2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a)), 3)


def _default_db_path() -> Path:
    return Path(__file__).resolve().parents[1] / "database" / "afghanistan_datasets.sqlite"


class AFGDatabase:
    """Read-only high-level client for the 36-table, 6-view Afghanistan Open Database."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path else _default_db_path()
        if not self.db_path.exists():
            raise FileNotFoundError(f"SQLite database not found at: {self.db_path}")
        uri = f"file:{self.db_path.as_posix()}?mode=ro"
        self._conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "AFGDatabase":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _rows(self, sql: str, params: tuple[Any, ...] = (), to_dataframe: bool = False) -> Any:
        rows = [dict(r) for r in self._conn.execute(sql, params).fetchall()]
        if to_dataframe:
            import pandas as pd
            return pd.DataFrame(rows)
        return rows

    def stats(self) -> dict[str, int]:
        """Return high-level database inventory counts."""
        return {
            "datasets": self._conn.execute("SELECT COUNT(*) FROM datasets").fetchone()[0],
            "observations": self._conn.execute("SELECT COUNT(*) FROM observations").fetchone()[0],
            "provinces": self._conn.execute("SELECT COUNT(*) FROM administrative_units WHERE admin_level=1").fetchone()[0],
            "districts": self._conn.execute("SELECT COUNT(*) FROM administrative_units WHERE admin_level=2").fetchone()[0],
            "earthquakes": self._conn.execute("SELECT COUNT(*) FROM earthquakes").fetchone()[0],
            "health_facilities": self._conn.execute("SELECT COUNT(*) FROM facilities_health").fetchone()[0],
            "education_facilities": self._conn.execute("SELECT COUNT(*) FROM facilities_education").fetchone()[0],
            "airports": self._conn.execute("SELECT COUNT(*) FROM airports").fetchone()[0],
            "gazetteer_places": self._conn.execute("SELECT COUNT(*) FROM gazetteer_places").fetchone()[0],
            "afghan_notables": self._conn.execute("SELECT COUNT(*) FROM afghan_notables").fetchone()[0],
            "cultural_heritage": self._conn.execute("SELECT COUNT(*) FROM cultural_heritage").fetchone()[0],
            "nlp_documents": self._conn.execute("SELECT COUNT(*) FROM nlp_corpus_documents").fetchone()[0],
        }

    def provinces(self, search: str | None = None, to_dataframe: bool = False) -> Any:
        """List all 34 provinces (EN/Dari/Pashto names, facilities, seismic & climate stats)."""
        if search:
            like = f"%{search.strip()}%"
            return self._rows(
                "SELECT * FROM v_province_profile WHERE province_en LIKE ? OR province_fa LIKE ? OR province_ps LIKE ? OR pcode LIKE ?",
                (like, like, like, like),
                to_dataframe=to_dataframe,
            )
        return self._rows("SELECT * FROM v_province_profile", to_dataframe=to_dataframe)

    def districts(self, search: str | None = None, to_dataframe: bool = False) -> Any:
        """List all 398 ADM2 districts."""
        if search:
            like = f"%{search.strip()}%"
            return self._rows(
                "SELECT pcode, name_en AS district_en, cod_version FROM administrative_units WHERE admin_level=2 AND (name_en LIKE ? OR pcode LIKE ?) ORDER BY name_en",
                (like, like),
                to_dataframe=to_dataframe,
            )
        return self._rows(
            "SELECT pcode, name_en AS district_en, cod_version FROM administrative_units WHERE admin_level=2 ORDER BY name_en",
            to_dataframe=to_dataframe,
        )

    def search_places(
        self,
        query: str,
        feature_class: str | None = None,
        limit: int = 50,
        to_dataframe: bool = False,
    ) -> Any:
        """Search 47,050+ GeoNames populated places, mountains, rivers & admin features."""
        like = f"%{query.strip()}%"
        if feature_class:
            return self._rows(
                "SELECT * FROM gazetteer_places WHERE (name LIKE ? OR asciiname LIKE ?) AND feature_class=? ORDER BY COALESCE(population,0) DESC LIMIT ?",
                (like, like, feature_class.upper(), limit),
                to_dataframe=to_dataframe,
            )
        return self._rows(
            "SELECT * FROM gazetteer_places WHERE name LIKE ? OR asciiname LIKE ? ORDER BY COALESCE(population,0) DESC LIMIT ?",
            (like, like, limit),
            to_dataframe=to_dataframe,
        )

    def nearest_facilities(
        self,
        lat: float,
        lon: float,
        kind: str = "health",
        limit: int = 10,
        max_km: float | None = None,
        to_dataframe: bool = False,
    ) -> Any:
        """Find nearest health facilities, schools, or airports to any GPS coordinate using Haversine distance."""
        table_map = {
            "health": ("facilities_health", "facility_id, name, amenity, healthcare, operator, province_en, latitude, longitude"),
            "education": ("facilities_education", "facility_id, name, amenity, operator, province_en, latitude, longitude"),
            "airport": ("airports", "airport_id, ident, iata_code, type, name, municipality, province_en, latitude, longitude, elevation_ft"),
        }
        if kind not in table_map:
            raise ValueError(f"Unsupported kind '{kind}'. Choose from: {list(table_map.keys())}")
        tbl, cols = table_map[kind]
        rows = self._rows(f"SELECT {cols} FROM {tbl}")
        scored = []
        for r in rows:
            dist = haversine_km(lat, lon, float(r["latitude"]), float(r["longitude"]))
            if max_km is not None and dist > max_km:
                continue
            r["distance_km"] = dist
            scored.append(r)
        scored.sort(key=lambda x: x["distance_km"])
        out = scored[:limit]
        if to_dataframe:
            import pandas as pd
            return pd.DataFrame(out)
        return out

    def earthquakes(
        self,
        province: str | None = None,
        min_mag: float = 4.0,
        year_from: int | None = None,
        year_to: int | None = None,
        limit: int = 100,
        to_dataframe: bool = False,
    ) -> Any:
        """Query 10,393 USGS historical earthquakes in Afghanistan (1900-2026)."""
        clauses = ["magnitude >= ?"]
        params: list[Any] = [min_mag]
        if province:
            clauses.append("province_en LIKE ?")
            params.append(f"%{province.strip()}%")
        if year_from is not None:
            clauses.append("year >= ?")
            params.append(year_from)
        if year_to is not None:
            clauses.append("year <= ?")
            params.append(year_to)
        params.append(limit)
        sql = f"SELECT * FROM earthquakes WHERE {' AND '.join(clauses)} ORDER BY time_utc DESC LIMIT ?"
        return self._rows(sql, tuple(params), to_dataframe=to_dataframe)

    def macro(
        self,
        indicator_query: str | None = None,
        dataset_id: str | None = None,
        status: str | None = None,
        limit: int = 200,
        to_dataframe: bool = False,
    ) -> Any:
        """Query IMF WEO, World Bank WDI, UN WPP 2024 & curated macroeconomic time series."""
        clauses = ["1=1"]
        params: list[Any] = []
        if indicator_query:
            clauses.append("(i.indicator_name LIKE ? OR i.indicator_code LIKE ?)")
            like = f"%{indicator_query.strip()}%"
            params.extend([like, like])
        if dataset_id:
            clauses.append("o.dataset_id = ?")
            params.append(dataset_id)
        if status:
            clauses.append("o.observation_status = ?")
            params.append(status)
        params.append(limit)
        sql = f"""
            SELECT o.dataset_id, i.indicator_code, i.indicator_name, t.year,
                   o.value_numeric, o.unit, o.observation_status
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE {' AND '.join(clauses)}
            ORDER BY i.indicator_code, t.year DESC
            LIMIT ?
        """
        return self._rows(sql, tuple(params), to_dataframe=to_dataframe)

    def climate(
        self,
        province: str,
        param: str = "T2M",
        year_from: int = 1981,
        year_to: int = 2025,
        to_dataframe: bool = False,
    ) -> Any:
        """Annual mean NASA POWER climate series for any of the 34 Afghan provinces."""
        return self._rows(
            """
            SELECT g.name_en AS province, t.year, i.indicator_code AS param,
                   ROUND(AVG(o.value_numeric), 2) AS annual_mean, MAX(o.unit) AS unit
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN geographies g ON o.geography_id = g.geography_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE o.dataset_id = 'AFG03-AIR-001'
              AND g.name_en LIKE ?
              AND i.indicator_code = ?
              AND t.year BETWEEN ? AND ?
            GROUP BY g.name_en, t.year, i.indicator_code
            ORDER BY t.year
            """,
            (f"%{province.strip()}%", param.upper(), year_from, year_to),
            to_dataframe=to_dataframe,
        )

    def food_prices(self, commodity: str | None = None, year_from: int | None = None, to_dataframe: bool = False) -> Any:
        """Query WFP annual Afghanistan food price trends."""
        clauses = ["1=1"]
        params: list[Any] = []
        if commodity:
            clauses.append("commodity LIKE ?")
            params.append(f"%{commodity.strip()}%")
        if year_from is not None:
            clauses.append("year >= ?")
            params.append(year_from)
        return self._rows(
            f"SELECT * FROM v_wfp_food_price_trends WHERE {' AND '.join(clauses)}",
            tuple(params),
            to_dataframe=to_dataframe,
        )

    def notables(self, query: str | None = None, role: str | None = None, limit: int = 50, to_dataframe: bool = False) -> Any:
        """Query 8,391 Afghan writers, poets, and athletes (Wikidata CC0)."""
        clauses = ["name NOT LIKE 'Q%'"]
        params: list[Any] = []
        if query:
            clauses.append("(name LIKE ? OR occupation_or_sport LIKE ?)")
            like = f"%{query.strip()}%"
            params.extend([like, like])
        if role:
            clauses.append("role_category = ?")
            params.append(role)
        params.append(limit)
        return self._rows(
            f"SELECT * FROM afghan_notables WHERE {' AND '.join(clauses)} LIMIT ?",
            tuple(params),
            to_dataframe=to_dataframe,
        )

    def nlp_documents(self, language: str | None = None, doc_type: str | None = None, limit: int = 50, to_dataframe: bool = False) -> Any:
        """Query Dari/Persian & Pashto NLP corpora and lexicons with explicit dialect provenance."""
        clauses = ["1=1"]
        params: list[Any] = []
        if language:
            clauses.append("language = ?")
            params.append(language)
        if doc_type:
            clauses.append("doc_type = ?")
            params.append(doc_type)
        params.append(limit)
        return self._rows(
            f"SELECT * FROM nlp_corpus_documents WHERE {' AND '.join(clauses)} LIMIT ?",
            tuple(params),
            to_dataframe=to_dataframe,
        )

    def brown_publications(
        self,
        query: str | None = None,
        topic: str | None = None,
        year_from: int | None = None,
        limit: int = 50,
        to_dataframe: bool = False,
    ) -> Any:
        """Query 1,715 curated academic publications from Brown University Impact Afghanistan (with DOIs & references)."""
        clauses = ["1=1"]
        params: list[Any] = []
        if query:
            like = f"%{query.strip()}%"
            clauses.append("(title LIKE ? OR author LIKE ? OR summary LIKE ?)")
            params.extend([like, like, like])
        if topic:
            clauses.append("topics LIKE ?")
            params.append(f"%{topic.strip()}%")
        if year_from is not None:
            clauses.append("pub_year >= ?")
            params.append(year_from)
        params.append(limit)
        return self._rows(
            f"SELECT * FROM academic_publications_brown WHERE {' AND '.join(clauses)} ORDER BY COALESCE(pub_year,0) DESC LIMIT ?",
            tuple(params),
            to_dataframe=to_dataframe,
        )

    def query(self, sql: str, params: tuple[Any, ...] = (), to_dataframe: bool = False) -> Any:
        """Execute a safe read-only SELECT / WITH SQL query."""
        cleaned = sql.strip().lower()
        if not (cleaned.startswith("select") or cleaned.startswith("with")):
            raise PermissionError("AFGDatabase.query() permits read-only SELECT / WITH queries only.")
        return self._rows(sql, params, to_dataframe=to_dataframe)

    @staticmethod
    def export_csv(rows: list[dict[str, Any]], out_path: str | Path) -> Path:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        if rows:
            with open(out, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
        return out

    @staticmethod
    def export_json(rows: Any, out_path: str | Path) -> Path:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
        return out

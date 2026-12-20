#!/usr/bin/env python3
"""
Awesome Afghanistan Datasets v3.0 — Interactive Open Data Explorer (Streamlit)
Run locally: streamlit run app/streamlit_app.py
Deploy free on Streamlit Community Cloud by pointing to app/streamlit_app.py.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SQLITE_DB = ROOT / "database" / "afghanistan_datasets.sqlite"

st.set_page_config(
    page_title="Awesome Afghanistan Datasets v3.0",
    page_icon="🇦🇫",
    layout="wide",
)


@st.cache_resource
def get_conn() -> sqlite3.Connection:
    # Read-only URI mode for safe public deployment
    uri = f"file:{SQLITE_DB.as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True, check_same_thread=False)


@st.cache_data(ttl=3600)
def query_df(sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, get_conn(), params=params)


def main() -> None:
    st.title("🇦🇫 Awesome Afghanistan Datasets — Version 3.0")
    st.caption(
        "Normalized 19-table Open Data Platform (SQLite & DuckDB) | 6 Domains | Full Provenance, Licensing & SHA-256 Verification"
    )

    if not SQLITE_DB.exists():
        st.error(f"Database not found at `{SQLITE_DB}`. Run `python scripts/build_database.py` first.")
        st.stop()

    # Top-level KPIs
    kpi = query_df("""
        SELECT
            (SELECT COUNT(*) FROM datasets) AS total_datasets,
            (SELECT COUNT(*) FROM datasets WHERE raw_file_available = 1) AS raw_datasets,
            (SELECT COUNT(*) FROM observations) AS total_observations,
            (SELECT COUNT(*) FROM administrative_units) AS admin_units,
            (SELECT COUNT(*) FROM orphan_audit_log) AS orphans_resolved
    """).iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Catalogued Datasets", f"{int(kpi['total_datasets']):,}")
    c2.metric("Datasets w/ Raw Files", f"{int(kpi['raw_datasets']):,}")
    c3.metric("Typed Observations", f"{int(kpi['total_observations']):,}")
    c4.metric("Admin Units (ADM1+2)", f"{int(kpi['admin_units']):,}")
    c5.metric("P0 Orphans Resolved", f"{int(kpi['orphans_resolved']):,}")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Overview & Catalogue",
        "Demographics & Macro",
        "Climate & Food Prices",
        "Geospatial & Facilities",
        "SQL Playground",
    ])

    # ------------------------------------------------------------------
    # TAB 1: Overview & Catalogue
    # ------------------------------------------------------------------
    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Coverage Across All 6 Domains")
            dom = query_df("""
                SELECT section_id || ' — ' || section_name AS Domain,
                       COUNT(*) AS Total,
                       SUM(raw_file_available) AS Raw_Files,
                       SUM(processed_file_available) AS Processed_Files
                FROM datasets
                GROUP BY section_id, section_name
                ORDER BY section_id
            """)
            st.dataframe(dom, use_container_width=True, hide_index=True)

        with col_b:
            st.subheader("Observations by Verification Status")
            st_df = query_df("""
                SELECT observation_status AS Status, COUNT(*) AS Count
                FROM observations
                GROUP BY observation_status
                ORDER BY Count DESC
            """)
            st.bar_chart(st_df.set_index("Status"))

        st.subheader("Interactive Dataset Catalogue")
        f1, f2, f3 = st.columns([1, 1, 2])
        sections = ["All"] + query_df("SELECT DISTINCT section_id FROM datasets ORDER BY section_id")["section_id"].tolist()
        sel_sec = f1.selectbox("Filter by Domain", sections)
        only_raw = f2.checkbox("Only datasets with bundled raw files", value=False)
        search_q = f3.text_input("Search title, publisher, or category", "")

        ds_df = query_df("""
            SELECT dataset_id, section_id, title, publisher, category,
                   license, record_count, raw_file_available, processed_file_available, verification_status
            FROM datasets
            ORDER BY raw_file_available DESC, section_id, dataset_id
        """)
        if sel_sec != "All":
            ds_df = ds_df[ds_df["section_id"] == sel_sec]
        if only_raw:
            ds_df = ds_df[ds_df["raw_file_available"] == 1]
        if search_q.strip():
            q = search_q.strip().lower()
            ds_df = ds_df[
                ds_df["title"].fillna("").str.lower().str.contains(q)
                | ds_df["publisher"].fillna("").str.lower().str.contains(q)
                | ds_df["category"].fillna("").str.lower().str.contains(q)
            ]
        st.dataframe(ds_df, use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # TAB 2: Demographics & Macroeconomics
    # ------------------------------------------------------------------
    with tab2:
        st.subheader("UN DESA World Population Prospects 2024 (1950–2100)")
        wpp = query_df("""
            SELECT t.year, o.observation_status, o.value_numeric / 1000.0 AS population_millions
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE o.dataset_id = 'AFG-06-WPP24-001'
              AND i.indicator_code = 'TPopulation1July'
            ORDER BY t.year
        """)
        if not wpp.empty:
            piv = wpp.pivot(index="year", columns="observation_status", values="population_millions")
            st.line_chart(piv)
            st.caption("Estimates (1950–2023) and Medium Projections (2024–2100) are strictly separated.")

        st.subheader("IMF World Economic Outlook (WEO) Explorer")
        imf_inds = query_df("""
            SELECT DISTINCT i.indicator_code, i.indicator_name
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            WHERE o.dataset_id = 'AFG-06-IMF-WEO-OCT2026'
            ORDER BY i.indicator_code
        """)
        if not imf_inds.empty:
            labels = [f"{r.indicator_code} — {r.indicator_name}" for r in imf_inds.itertuples()]
            chosen = st.selectbox("Select IMF WEO Indicator", labels)
            code = chosen.split(" — ")[0]
            imf_ts = query_df("""
                SELECT t.year, o.observation_status, o.value_numeric, o.unit
                FROM observations o
                JOIN indicators i ON o.indicator_id = i.indicator_id
                JOIN time_dimensions t ON o.time_id = t.time_id
                WHERE o.dataset_id = 'AFG-06-IMF-WEO-OCT2026' AND i.indicator_code = ?
                ORDER BY t.year
            """, (code,))
            st.line_chart(imf_ts.pivot(index="year", columns="observation_status", values="value_numeric"))
            st.dataframe(imf_ts.tail(15), use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # TAB 3: Climate & Food Prices
    # ------------------------------------------------------------------
    with tab3:
        st.subheader("NASA POWER Modelled Climate Trends (1981–2025, 12 Provincial Capitals)")
        cities = query_df("""
            SELECT DISTINCT g.name_en
            FROM observations o
            JOIN geographies g ON o.geography_id = g.geography_id
            WHERE o.dataset_id = 'AFG03-AIR-001'
            ORDER BY g.name_en
        """)["name_en"].tolist()
        if cities:
            cc1, cc2 = st.columns(2)
            sel_cities = cc1.multiselect("Select Provincial Capitals", cities, default=cities[:3])
            sel_param = cc2.selectbox("Climate Parameter", ["T2M (Temperature °C)", "PRECTOTCORR (Precipitation mm/day)", "RH2M (Relative Humidity %)"])
            pcode = sel_param.split(" ")[0]
            if sel_cities:
                placeholders = ",".join("?" for _ in sel_cities)
                clim = query_df(f"""
                    SELECT t.year, g.name_en AS city, ROUND(AVG(o.value_numeric), 2) AS annual_mean
                    FROM observations o
                    JOIN indicators i ON o.indicator_id = i.indicator_id
                    JOIN geographies g ON o.geography_id = g.geography_id
                    JOIN time_dimensions t ON o.time_id = t.time_id
                    WHERE o.dataset_id = 'AFG03-AIR-001'
                      AND i.indicator_code = ?
                      AND g.name_en IN ({placeholders})
                    GROUP BY t.year, g.name_en
                    ORDER BY t.year
                """, tuple([pcode] + sel_cities))
                st.line_chart(clim.pivot(index="year", columns="city", values="annual_mean"))

        st.subheader("WFP Market Food Prices (Annual Provincial Averages)")
        comms = query_df("""
            SELECT DISTINCT i.indicator_name
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES'
            ORDER BY i.indicator_name
        """)["indicator_name"].tolist()
        if comms:
            sel_comm = st.selectbox("Select Commodity", comms)
            wfp_ts = query_df("""
                SELECT t.year, ROUND(AVG(o.value_numeric), 2) AS avg_afn
                FROM observations o
                JOIN indicators i ON o.indicator_id = i.indicator_id
                JOIN time_dimensions t ON o.time_id = t.time_id
                WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES' AND i.indicator_name = ?
                GROUP BY t.year
                ORDER BY t.year
            """, (sel_comm,))
            st.line_chart(wfp_ts.set_index("year"))

    # ------------------------------------------------------------------
    # TAB 4: Geospatial & Facilities
    # ------------------------------------------------------------------
    with tab4:
        st.subheader("Validated GeoJSON Layers (`spatial_layer_metadata`)")
        sp = query_df("SELECT * FROM spatial_layer_metadata ORDER BY layer_id")
        st.dataframe(sp, use_container_width=True, hide_index=True)

        st.subheader("Geocoded Points: Afghan Provincial Capitals & Airports")
        airports_csv = ROOT / "data" / "processed" / "geography" / "ourairports_afghanistan.csv"
        if airports_csv.exists():
            ap = pd.read_csv(airports_csv)
            ap_map = ap[["latitude_deg", "longitude_deg"]].dropna().rename(columns={"latitude_deg": "lat", "longitude_deg": "lon"})
            st.map(ap_map)
            st.caption(f"Showing {len(ap_map)} Afghanistan airports & airfields from OurAirports (Public Domain).")

    # ------------------------------------------------------------------
    # TAB 5: Read-Only SQL Playground
    # ------------------------------------------------------------------
    with tab5:
        st.subheader("Interactive Read-Only SQL Playground")
        presets = {
            "Domain Coverage Summary": "SELECT section_id, section_name, COUNT(*) AS datasets, SUM(raw_file_available) AS with_raw FROM datasets GROUP BY 1, 2 ORDER BY 1;",
            "Latest UN WPP 2024 vs Projections": "SELECT t.year, o.observation_status, ROUND(o.value_numeric, 1) AS pop_thousands FROM observations o JOIN indicators i ON o.indicator_id=i.indicator_id JOIN time_dimensions t ON o.time_id=t.time_id WHERE o.dataset_id='AFG-06-WPP24-001' AND i.indicator_code='TPopulation1July' AND t.year IN (1980, 2000, 2020, 2023, 2030, 2050, 2100) ORDER BY t.year;",
            "Orphan Audit Log (P0 Remediation)": "SELECT entity_type, legacy_orphan_id, resolved_parent_id, resolution_action FROM orphan_audit_log LIMIT 25;",
            "AI Readiness Summary": "SELECT modality, COUNT(*) AS datasets, SUM(training_suitable) AS train_ok, SUM(retrieval_suitable) AS rag_ok FROM ai_dataset_readiness GROUP BY modality;",
        }
        preset_name = st.selectbox("Load Example Query", list(presets.keys()))
        sql_input = st.text_area("SQL Query (SELECT only)", value=presets[preset_name], height=120)
        if st.button("Run Query", type="primary"):
            cleaned = sql_input.strip().lower()
            if not cleaned.startswith("select") and not cleaned.startswith("with"):
                st.warning("Only read-only SELECT / WITH queries are permitted.")
            else:
                try:
                    res = query_df(sql_input)
                    st.success(f"Returned {len(res)} rows.")
                    st.dataframe(res, use_container_width=True, hide_index=True)
                except Exception as exc:
                    st.error(f"SQL Error: {exc}")


if __name__ == "__main__":
    main()

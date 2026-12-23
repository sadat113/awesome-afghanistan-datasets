#!/usr/bin/env python3
"""رابط تعاملی دری برای کاوش مجموعه‌داده‌های افغانستان در Streamlit."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SQLITE_DB = ROOT / "database" / "afghanistan_datasets.sqlite"

STATUS_FA = {
    "actual": "واقعی",
    "estimate": "برآورد",
    "projection": "پیش‌بینی",
    "modelled": "مدل‌سازی‌شده",
    "reported": "گزارش‌شده",
    "preliminary": "مقدماتی",
    "revised": "بازنگری‌شده",
    "census": "سرشماری",
}

st.set_page_config(
    page_title="پلتفرم پژوهش و داده‌های افغانستان",
    page_icon="🇦🇫",
    layout="wide",
)

st.markdown(
    """
    <style>
      html, body, [data-testid="stAppViewContainer"] { direction: rtl; }
      [data-testid="stHeader"], [data-testid="stSidebar"] { direction: rtl; }
      [data-testid="stMarkdownContainer"], label, p, h1, h2, h3 { text-align: right; }
      textarea, .stCode, pre, code { direction: ltr !important; text-align: left !important; }
      [data-testid="stDataFrame"] { direction: rtl; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_conn() -> sqlite3.Connection:
    # اتصال فقط‌خواندنی برای جلوگیری از تغییر پایگاه دادهٔ منتشرشده
    uri = f"file:{SQLITE_DB.as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True, check_same_thread=False)


@st.cache_data(ttl=3600)
def query_df(sql: str, params: tuple = ()) -> pd.DataFrame:
    return pd.read_sql_query(sql, get_conn(), params=params)


def localize_status(series: pd.Series) -> pd.Series:
    return series.astype(str).map(lambda value: STATUS_FA.get(value.lower(), value))


def main() -> None:
    st.title("🇦🇫 پلتفرم پژوهش و داده‌های افغانستان")
    st.caption(
        "کاوش مجموعه‌داده‌ها، شاخص‌های ملی و ولایتی، نقشه‌ها و ابزارهای تحلیل بازتولیدپذیر "
        "با SQLite و DuckDB. نام رسمی ناشران و منابع در صورت نیاز به شکل اصلی حفظ می‌شود."
    )

    if not SQLITE_DB.exists():
        st.error(
            f"پایگاه داده در مسیر `{SQLITE_DB}` پیدا نشد. "
            "ابتدا دستور `python scripts/build_database.py` را اجرا کنید."
        )
        st.stop()

    kpi = query_df(
        """
        SELECT
            (SELECT COUNT(*) FROM datasets) AS total_datasets,
            (SELECT COUNT(*) FROM datasets WHERE raw_file_available = 1) AS raw_datasets,
            (SELECT COUNT(*) FROM observations) AS total_observations,
            (SELECT COUNT(*) FROM administrative_units) AS admin_units,
            (SELECT COUNT(*) FROM orphan_audit_log) AS orphans_resolved
        """
    ).iloc[0]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("مجموعه‌داده‌های ثبت‌شده", f"{int(kpi['total_datasets']):,}")
    c2.metric("مجموعه‌داده‌های دارای فایل خام", f"{int(kpi['raw_datasets']):,}")
    c3.metric("ردیف‌های مشاهده", f"{int(kpi['total_observations']):,}")
    c4.metric("واحدهای اداری (سطح ۱ و ۲)", f"{int(kpi['admin_units']):,}")
    c5.metric("موارد یتیم رفع‌شده", f"{int(kpi['orphans_resolved']):,}")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "نمای کلی و فهرست داده‌ها",
            "جمعیت و اقتصاد کلان",
            "اقلیم و بهای مواد خوراکی",
            "داده‌های مکانی و تأسیسات",
            "محیط اجرای SQL",
        ]
    )

    with tab1:
        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("پوشش داده‌ها در شش حوزه")
            dom = query_df(
                """
                SELECT section_id || ' — ' || section_name AS Domain,
                       COUNT(*) AS Total,
                       SUM(raw_file_available) AS Raw_Files,
                       SUM(processed_file_available) AS Processed_Files
                FROM datasets
                GROUP BY section_id, section_name
                ORDER BY section_id
                """
            )
            dom = dom.rename(
                columns={
                    "Domain": "حوزه",
                    "Total": "شمار مجموعه‌داده‌ها",
                    "Raw_Files": "فایل‌های خام",
                    "Processed_Files": "فایل‌های پردازش‌شده",
                }
            )
            st.dataframe(dom, use_container_width=True, hide_index=True)

        with col_b:
            st.subheader("مشاهدات بر اساس وضعیت ثبت")
            st_df = query_df(
                """
                SELECT observation_status AS Status, COUNT(*) AS Count
                FROM observations
                GROUP BY observation_status
                ORDER BY Count DESC
                """
            )
            st_df["وضعیت"] = localize_status(st_df["Status"])
            st_df = st_df[["وضعیت", "Count"]].rename(columns={"Count": "شمار"})
            st.bar_chart(st_df.set_index("وضعیت"))

        st.subheader("فهرست تعاملی مجموعه‌داده‌ها")
        f1, f2, f3 = st.columns([1, 1, 2])
        sections = ["همه"] + query_df(
            "SELECT DISTINCT section_id FROM datasets ORDER BY section_id"
        )["section_id"].tolist()
        sel_sec = f1.selectbox("فیلتر بر اساس حوزه", sections)
        only_raw = f2.checkbox("فقط موارد دارای فایل خام در مخزن", value=False)
        search_q = f3.text_input("جست‌وجو در عنوان، ناشر یا دسته‌بندی", "")

        ds_df = query_df(
            """
            SELECT dataset_id, section_id, title, publisher, category,
                   license, record_count, raw_file_available,
                   processed_file_available, verification_status
            FROM datasets
            ORDER BY raw_file_available DESC, section_id, dataset_id
            """
        )
        if sel_sec != "همه":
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
        display_df = ds_df.rename(
            columns={
                "dataset_id": "شناسه",
                "section_id": "کد حوزه",
                "title": "عنوان اصلی منبع",
                "publisher": "ناشر",
                "category": "دسته‌بندی",
                "license": "جواز استفاده",
                "record_count": "شمار رکوردها",
                "raw_file_available": "فایل خام",
                "processed_file_available": "فایل پردازش‌شده",
                "verification_status": "درجهٔ اعتبارسنجی",
            }
        )
        st.caption("عنوان و نام ناشر به شکل اصلی منبع حفظ شده‌اند تا هویت منبع تغییر نکند.")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("چشم‌انداز جمعیت جهان ۲۰۲۴ سازمان ملل (۱۹۵۰–۲۱۰۰)")
        wpp = query_df(
            """
            SELECT t.year, o.observation_status, o.value_numeric / 1000.0 AS population_millions
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            JOIN time_dimensions t ON o.time_id = t.time_id
            WHERE o.dataset_id = 'AFG-06-WPP24-001'
              AND i.indicator_code = 'TPopulation1July'
            ORDER BY t.year
            """
        )
        if not wpp.empty:
            piv = wpp.pivot(index="year", columns="observation_status", values="population_millions")
            piv.columns = [STATUS_FA.get(str(col).lower(), str(col)) for col in piv.columns]
            st.line_chart(piv)
            st.caption(
                "برآوردهای تاریخی (۱۹۵۰–۲۰۲۳) و پیش‌بینی‌های میانه (۲۰۲۴–۲۱۰۰) "
                "به‌صورت جداگانه نمایش داده می‌شوند."
            )

        st.subheader("کاوشگر چشم‌انداز اقتصاد جهانی صندوق بین‌المللی پول (WEO)")
        imf_inds = query_df(
            """
            SELECT DISTINCT i.indicator_code, i.indicator_name
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            WHERE o.dataset_id = 'AFG-06-IMF-WEO-OCT2026'
            ORDER BY i.indicator_code
            """
        )
        if not imf_inds.empty:
            labels = [f"{r.indicator_code} — {r.indicator_name}" for r in imf_inds.itertuples()]
            chosen = st.selectbox("شاخص مورد نظر در WEO", labels)
            code = chosen.split(" — ")[0]
            imf_ts = query_df(
                """
                SELECT t.year, o.observation_status, o.value_numeric, o.unit
                FROM observations o
                JOIN indicators i ON o.indicator_id = i.indicator_id
                JOIN time_dimensions t ON o.time_id = t.time_id
                WHERE o.dataset_id = 'AFG-06-IMF-WEO-OCT2026' AND i.indicator_code = ?
                ORDER BY t.year
                """,
                (code,),
            )
            pivot = imf_ts.pivot(
                index="year", columns="observation_status", values="value_numeric"
            )
            pivot.columns = [STATUS_FA.get(str(col).lower(), str(col)) for col in pivot.columns]
            st.line_chart(pivot)
            display_imf = imf_ts.tail(15).rename(
                columns={
                    "year": "سال",
                    "observation_status": "وضعیت مشاهده",
                    "value_numeric": "مقدار",
                    "unit": "واحد",
                }
            )
            display_imf["وضعیت مشاهده"] = localize_status(display_imf["وضعیت مشاهده"])
            st.dataframe(display_imf, use_container_width=True, hide_index=True)

    with tab3:
        st.subheader("روندهای اقلیمی مدل‌سازی‌شدهٔ NASA POWER (۱۹۸۱–۲۰۲۵، ۱۲ مرکز ولایات)")
        cities = query_df(
            """
            SELECT DISTINCT g.name_en
            FROM observations o
            JOIN geographies g ON o.geography_id = g.geography_id
            WHERE o.dataset_id = 'AFG03-AIR-001'
            ORDER BY g.name_en
            """
        )["name_en"].tolist()
        if cities:
            cc1, cc2 = st.columns(2)
            sel_cities = cc1.multiselect(
                "انتخاب مرکزهای ولایت‌ها", cities, default=cities[:3]
            )
            sel_param = cc2.selectbox(
                "پارامتر اقلیمی",
                [
                    "T2M — دما (°C)",
                    "PRECTOTCORR — بارندگی (میلی‌متر در روز)",
                    "RH2M — رطوبت نسبی (%)",
                ],
            )
            pcode = sel_param.split(" ")[0]
            if sel_cities:
                placeholders = ",".join("?" for _ in sel_cities)
                clim = query_df(
                    f"""
                    SELECT t.year, g.name_en AS city,
                           ROUND(AVG(o.value_numeric), 2) AS annual_mean
                    FROM observations o
                    JOIN indicators i ON o.indicator_id = i.indicator_id
                    JOIN geographies g ON o.geography_id = g.geography_id
                    JOIN time_dimensions t ON o.time_id = t.time_id
                    WHERE o.dataset_id = 'AFG03-AIR-001'
                      AND i.indicator_code = ?
                      AND g.name_en IN ({placeholders})
                    GROUP BY t.year, g.name_en
                    ORDER BY t.year
                    """,
                    tuple([pcode] + sel_cities),
                )
                st.line_chart(
                    clim.pivot(index="year", columns="city", values="annual_mean")
                )

        st.subheader("بهای مواد خوراکی در بازارها بر اساس داده‌های WFP")
        comms = query_df(
            """
            SELECT DISTINCT i.indicator_name
            FROM observations o
            JOIN indicators i ON o.indicator_id = i.indicator_id
            WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES'
            ORDER BY i.indicator_name
            """
        )["indicator_name"].tolist()
        if comms:
            sel_comm = st.selectbox("انتخاب کالای خوراکی", comms)
            wfp_ts = query_df(
                """
                SELECT t.year, ROUND(AVG(o.value_numeric), 2) AS avg_afn
                FROM observations o
                JOIN indicators i ON o.indicator_id = i.indicator_id
                JOIN time_dimensions t ON o.time_id = t.time_id
                WHERE o.dataset_id = 'AFG-03-WFP-FOOD-PRICES' AND i.indicator_name = ?
                GROUP BY t.year
                ORDER BY t.year
                """,
                (sel_comm,),
            )
            st.line_chart(wfp_ts.set_index("year"))

    with tab4:
        st.subheader("لایه‌های مکانی GeoJSON با اعتبارسنجی ثبت‌شده")
        sp = query_df("SELECT * FROM spatial_layer_metadata ORDER BY layer_id")
        sp = sp.rename(
            columns={
                "layer_id": "شناسهٔ لایه",
                "name": "نام",
                "source": "منبع",
                "license": "جواز",
                "geometry_type": "نوع هندسه",
                "feature_count": "شمار عارضه‌ها",
            }
        )
        st.dataframe(sp, use_container_width=True, hide_index=True)

        st.subheader("نقاط جغرافیایی: مرکزهای ولایات و میدان‌های هوایی افغانستان")
        airports_csv = ROOT / "data" / "processed" / "geography" / "ourairports_afghanistan.csv"
        if airports_csv.exists():
            ap = pd.read_csv(airports_csv)
            ap_map = ap[["latitude_deg", "longitude_deg"]].dropna().rename(
                columns={"latitude_deg": "عرض جغرافیایی", "longitude_deg": "طول جغرافیایی"}
            )
            st.map(ap_map)
            st.caption(
                f"{len(ap_map):,} میدان هوایی و فرودگاه افغانستان از OurAirports "
                "(دادهٔ مالکیت عمومی) نمایش داده می‌شود."
            )

    with tab5:
        st.subheader("محیط تعاملی اجرای پرس‌وجوی فقط‌خواندنی SQL")
        presets = {
            "خلاصهٔ پوشش حوزه‌ها": "SELECT section_id, section_name, COUNT(*) AS datasets, SUM(raw_file_available) AS with_raw FROM datasets GROUP BY 1, 2 ORDER BY 1;",
            "جمعیت سازمان ملل: داده‌های تاریخی و پیش‌بینی": "SELECT t.year, o.observation_status, ROUND(o.value_numeric, 1) AS pop_thousands FROM observations o JOIN indicators i ON o.indicator_id=i.indicator_id JOIN time_dimensions t ON o.time_id=t.time_id WHERE o.dataset_id='AFG-06-WPP24-001' AND i.indicator_code='TPopulation1July' AND t.year IN (1980, 2000, 2020, 2023, 2030, 2050, 2100) ORDER BY t.year;",
            "گزارش اصلاح موارد یتیم": "SELECT entity_type, legacy_orphan_id, resolved_parent_id, resolution_action FROM orphan_audit_log LIMIT 25;",
            "خلاصهٔ آمادگی هوش مصنوعی": "SELECT modality, COUNT(*) AS datasets, SUM(training_suitable) AS train_ok, SUM(retrieval_suitable) AS rag_ok FROM ai_dataset_readiness GROUP BY modality;",
        }
        preset_name = st.selectbox("بارگذاری پرس‌وجوی نمونه", list(presets.keys()))
        sql_input = st.text_area("پرس‌وجوی SQL (فقط SELECT و WITH)", value=presets[preset_name], height=120)
        st.caption("برای حفظ ایمنی، فقط دستورهای خواندنی SELECT و WITH پذیرفته می‌شوند؛ نام جدول‌ها و ستون‌ها همان نام فنی پایگاه داده است.")
        if st.button("اجرای پرس‌وجو", type="primary"):
            cleaned = sql_input.strip().lower()
            if not cleaned.startswith("select") and not cleaned.startswith("with"):
                st.warning("فقط پرس‌وجوهای خواندنی SELECT و WITH مجاز است.")
            else:
                try:
                    res = query_df(sql_input)
                    st.success(f"{len(res):,} ردیف بازگردانده شد.")
                    st.dataframe(res, use_container_width=True, hide_index=True)
                except Exception as exc:
                    st.error(f"خطای SQL: {exc}")


if __name__ == "__main__":
    main()

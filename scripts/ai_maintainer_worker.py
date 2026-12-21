#!/usr/bin/env python3
"""
Awesome Afghanistan Datasets — Autonomous Chief Data Director Worker (v5.0)

Acts as an autonomous, strictly grounded Chief Data Director:
  1. Refreshes core official open data (USGS Earthquakes, WHO GHO, NASA POWER, Wiktionary)
  2. Acquires High-Value Commercial & Economic Intelligence Feeds:
     - Live AFN Exchange Rates (USD, EUR, AED, PKR, IRR, CNY, GBP, TRY) -> `exchange_rates_afn`
     - World Bank Commercial, Trade, Telecom, Energy, Banking & FDI Series -> `commercial_market_indicators`
     - Live HDX Commercial/Trade/Market Dataset Discovery -> `discovered_datasets_queue`
     - Builds `v_provincial_commercial_index` ranking all 34 provinces for market/infrastructure readiness
  3. Rebuilds SQLite + DuckDB mirror, Static REST API v1 (including commercial_intelligence.json & exchange_rates_afn.json), and Dashboard JSON
  4. Runs Local Cached Ollama (`qwen2.5:7b` ~4.7GB) as Chief Data Director to produce:
     - reports/ai_director_supervision.md (Bilingual EN + Dari/Persian Executive Audit & Commercial Intelligence Brief)
     - reports/ai_upgrade_roadmap.md      (Prioritized High-Value Commercial & Technical Expansion Plan)
  5. Enforces 100% Quality Gate: validate.py + unittest + SHA-256 checksums
"""
from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCK = ROOT / "database" / "afghanistan_datasets.duckdb"
SCHEMA = ROOT / "database" / "schema.sql"
REPORTS = ROOT / "reports"
API_DIR = ROOT / "docs" / "api" / "v1"
RAW_ECON = ROOT / "data" / "raw" / "economy"

UTC_NOW = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
UA = {"User-Agent": "Awesome-Afghanistan-Datasets-Director/5.0"}


def run_step(cmd: list[str], label: str, allow_fail: bool = False) -> bool:
    print(f"\n>>> [{label}] Running: {' '.join(cmd)}")
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print(f"!!! [{label}] exited with code {res.returncode}")
        if not allow_fail:
            sys.exit(res.returncode)
        return False
    return True


def ensure_commercial_tables(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.executescript("""
        -- 30. Live & Historical AFN Exchange Rates (accumulates every weekly run!)
        CREATE TABLE IF NOT EXISTS exchange_rates_afn (
            rate_date TEXT NOT NULL,
            currency_code TEXT NOT NULL,
            afn_per_unit REAL NOT NULL,
            usd_per_unit REAL,
            source_name TEXT NOT NULL,
            retrieved_at_utc TEXT NOT NULL,
            PRIMARY KEY (rate_date, currency_code)
        );

        -- 31. Commercial, Telecom, Energy, Banking & Trade Intelligence Indicators
        CREATE TABLE IF NOT EXISTS commercial_market_indicators (
            indicator_code TEXT NOT NULL,
            indicator_name TEXT NOT NULL,
            sector TEXT NOT NULL,
            year INTEGER NOT NULL,
            value_numeric REAL NOT NULL,
            unit TEXT,
            source_url TEXT,
            PRIMARY KEY (indicator_code, year)
        );

        -- 32. Autonomous HDX Commercial/Economic Dataset Discovery Queue
        CREATE TABLE IF NOT EXISTS discovered_datasets_queue (
            package_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            organization TEXT,
            license_id TEXT,
            last_modified TEXT,
            num_resources INTEGER,
            hdx_url TEXT NOT NULL,
            commercial_relevance TEXT,
            discovered_at_utc TEXT NOT NULL
        );

        -- View 6: Provincial Commercial & Infrastructure Attractiveness Index
        CREATE VIEW IF NOT EXISTS v_provincial_commercial_index AS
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
    """)
    conn.commit()


def fetch_live_afn_fx(conn: sqlite3.Connection) -> int:
    """Fetch live open FX rates for Afghan Afghani (AFN) vs major trade currencies."""
    print("\n>>> [Commercial Feed 1] Fetching Live AFN Exchange Rates...")
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        r = requests.get(url, headers=UA, timeout=25)
        r.raise_for_status()
        rates = r.json().get("rates") or {}
        afn_per_usd = rates.get("AFN")
        if not afn_per_usd:
            return 0
        trade_currencies = ["USD", "EUR", "GBP", "AED", "SAR", "PKR", "IRR", "CNY", "INR", "TRY", "RUB", "UZS"]
        cur = conn.cursor()
        inserted = 0
        for code in trade_currencies:
            per_usd = rates.get(code)
            if not per_usd:
                continue
            afn_per_unit = round(float(afn_per_usd) / float(per_usd), 4)
            usd_per_unit = round(1.0 / float(per_usd), 6)
            cur.execute(
                "INSERT OR REPLACE INTO exchange_rates_afn VALUES (?,?,?,?,?,?)",
                (TODAY, code, afn_per_unit, usd_per_unit, "ExchangeRate-API Open Access", UTC_NOW),
            )
            inserted += 1
        conn.commit()
        # Save snapshot CSV
        RAW_ECON.mkdir(parents=True, exist_ok=True)
        rows = [dict(x) for x in conn.execute("SELECT * FROM exchange_rates_afn ORDER BY rate_date DESC, currency_code").fetchall()]
        with open(RAW_ECON / "afn_exchange_rates_history.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
        print(f"[OK] AFN FX rates stored ({inserted} trade currencies; 1 USD = {afn_per_usd} AFN)")
        return inserted
    except Exception as exc:
        print(f"[WARN] FX fetch skipped: {exc}")
        return 0


def fetch_commercial_wdi(conn: sqlite3.Connection) -> int:
    """Fetch high-value commercial, telecom, energy, banking, logistics & trade WDI series."""
    print("\n>>> [Commercial Feed 2] Fetching Commercial, Telecom, Energy, Banking & Trade WDI Series...")
    commercial_inds = [
        ("IT.CEL.SETS.P2", "Mobile cellular subscriptions (per 100 people)", "Telecom & Digital", "per 100 people"),
        ("IT.NET.USER.ZS", "Individuals using the Internet (% of population)", "Telecom & Digital", "percent"),
        ("EG.ELC.ACCS.ZS", "Access to electricity (% of population)", "Energy & Utilities", "percent"),
        ("EG.ELC.ACCS.UR.ZS", "Access to electricity, urban (% of urban population)", "Energy & Utilities", "percent"),
        ("BX.KLT.DINV.CD.WD", "Foreign direct investment, net inflows (BoP, current US$)", "Investment & FDI", "current USD"),
        ("FS.AST.PRVT.GD.ZS", "Domestic credit to private sector (% of GDP)", "Banking & Finance", "percent of GDP"),
        ("TM.VAL.MRCH.CD.WT", "Merchandise imports (current US$)", "International Trade", "current USD"),
        ("TX.VAL.MRCH.CD.WT", "Merchandise exports (current US$)", "International Trade", "current USD"),
        ("LP.LPI.OVRL.XQ", "Logistics performance index: Overall (1=low to 5=high)", "Logistics & Supply Chain", "score 1-5"),
        ("IC.REG.DURS", "Time required to start a business (days)", "Business Environment", "days"),
        ("NY.GNS.ICTR.ZS", "Gross savings (% of GDP)", "Banking & Finance", "percent of GDP"),
        ("NE.GDI.TOTL.ZS", "Gross capital formation (% of GDP)", "Investment & FDI", "percent of GDP"),
    ]
    cur = conn.cursor()
    total = 0
    for code, name, sector, unit in commercial_inds:
        url = f"https://api.worldbank.org/v2/country/AFG/indicator/{code}?format=json&per_page=100"
        try:
            r = requests.get(url, headers=UA, timeout=20)
            if r.status_code != 200:
                continue
            payload = r.json()
            if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
                continue
            for obs in payload[1]:
                val = obs.get("value")
                yr = obs.get("date")
                if val is None or not yr:
                    continue
                cur.execute(
                    "INSERT OR REPLACE INTO commercial_market_indicators VALUES (?,?,?,?,?,?,?)",
                    (code, (obs.get("indicator") or {}).get("value") or name, sector, int(yr), float(val), unit, url),
                )
                total += 1
            time.sleep(0.06)
        except Exception:
            continue
    conn.commit()
    if total > 0:
        rows = [dict(x) for x in conn.execute("SELECT * FROM commercial_market_indicators ORDER BY sector, indicator_code, year DESC").fetchall()]
        with open(RAW_ECON / "afghanistan_commercial_market_indicators.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"[OK] Stored {total} commercial market intelligence observations across 12 B2B/trade indicators!")
    return total


def discover_new_hdx_commercial_datasets(conn: sqlite3.Connection) -> int:
    """Autonomously scan HDX open data catalog for newly updated economic, trade & market datasets."""
    print("\n>>> [Commercial Feed 3] Scanning HDX Catalog for New High-Value Economic/Trade Datasets...")
    url = "https://data.humdata.org/api/3/action/package_search"
    params = {
        "q": "afghanistan (economy OR trade OR market OR prices OR infrastructure OR energy OR telecom)",
        "rows": 25,
        "sort": "metadata_modified desc",
    }
    try:
        r = requests.get(url, params=params, headers=UA, timeout=30)
        r.raise_for_status()
        results = (r.json().get("result") or {}).get("results") or []
        cur = conn.cursor()
        count = 0
        for pkg in results:
            pid = pkg.get("name") or pkg.get("id")
            if not pid:
                continue
            org = (pkg.get("organization") or {}).get("title") or "HDX"
            lic = pkg.get("license_id") or "check-terms"
            mod = (pkg.get("metadata_modified") or "")[:10]
            nres = len(pkg.get("resources") or [])
            hdx_url = f"https://data.humdata.org/dataset/{pid}"
            cur.execute(
                "INSERT OR REPLACE INTO discovered_datasets_queue VALUES (?,?,?,?,?,?,?,?,?)",
                (pid, pkg.get("title") or pid, org, lic, mod, nres, hdx_url, "High-Value Commercial / Economic", UTC_NOW),
            )
            count += 1
        conn.commit()
        print(f"[OK] Discovered & catalogued {count} latest HDX economic/market datasets!")
        return count
    except Exception as exc:
        print(f"[WARN] HDX discovery skipped: {exc}")
        return 0


def export_commercial_api_and_duckdb(conn: sqlite3.Connection) -> None:
    """Export commercial_intelligence.json & exchange_rates_afn.json + mirror all tables into DuckDB."""
    API_DIR.mkdir(parents=True, exist_ok=True)
    fx_rows = [dict(r) for r in conn.execute("SELECT * FROM exchange_rates_afn ORDER BY rate_date DESC, currency_code").fetchall()]
    comm_latest = [
        dict(r)
        for r in conn.execute("""
            WITH ranked AS (
                SELECT *, ROW_NUMBER() OVER (PARTITION BY indicator_code ORDER BY year DESC) AS rn
                FROM commercial_market_indicators
            )
            SELECT indicator_code, indicator_name, sector, year AS latest_year, value_numeric, unit
            FROM ranked WHERE rn = 1 ORDER BY sector, indicator_code
        """).fetchall()
    ]
    prov_idx = [dict(r) for r in conn.execute("SELECT * FROM v_provincial_commercial_index").fetchall()]
    disc = [dict(r) for r in conn.execute("SELECT * FROM discovered_datasets_queue ORDER BY last_modified DESC LIMIT 25").fetchall()]

    (API_DIR / "exchange_rates_afn.json").write_text(
        json.dumps({"api_version": "1.0.0", "database_version": "5.0.0", "generated_at_utc": UTC_NOW, "count": len(fx_rows), "data": fx_rows}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    (API_DIR / "commercial_intelligence.json").write_text(
        json.dumps({
            "api_version": "1.0.0", "database_version": "5.0.0", "generated_at_utc": UTC_NOW,
            "latest_indicators": comm_latest,
            "provincial_commercial_index": prov_idx,
            "discovered_hdx_queue": disc,
        }, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Refresh DuckDB 2.0 mirror with all 33 tables + 6 views
    import duckdb
    if DUCK.exists():
        DUCK.unlink()
    dconn = duckdb.connect(str(DUCK))
    dconn.execute("LOAD sqlite;")
    dconn.execute(f"ATTACH '{DB.as_posix()}' AS sq (TYPE SQLITE);")
    sq_tables = [r[0] for r in dconn.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = 'sq' ORDER BY table_name").fetchall()]
    for t in sq_tables:
        dconn.execute(f'CREATE TABLE "{t}" AS SELECT * FROM sq."{t}";')
    dconn.execute("DETACH sq;")
    views_sql = "-- View 1:" + SCHEMA.read_text(encoding="utf-8").split("-- View 1:")[1]
    dconn.execute(views_sql)
    dconn.execute("""
        CREATE VIEW IF NOT EXISTS v_provincial_commercial_index AS
        SELECT p.pcode, p.province_en, p.province_fa, p.health_facilities, p.education_facilities,
               p.airports_count, p.earthquakes_total,
               ROUND((p.airports_count * 12.0) + (p.health_facilities * 1.5) + (p.education_facilities * 0.25) -
               (CASE WHEN p.earthquakes_total > 500 THEN 15.0 WHEN p.earthquakes_total > 100 THEN 5.0 ELSE 0.0 END), 2) AS infrastructure_score
        FROM v_province_profile p ORDER BY infrastructure_score DESC;
    """)
    dconn.close()
    print(f"[OK] Exported commercial APIs & updated DuckDB ({len(sq_tables)} tables + 6 views)!")


def collect_director_telemetry(conn: sqlite3.Connection) -> dict[str, Any]:
    cur = conn.cursor()
    return {
        "generated_at_utc": UTC_NOW,
        "counts": {
            "datasets": cur.execute("SELECT COUNT(*) FROM datasets").fetchone()[0],
            "observations": cur.execute("SELECT COUNT(*) FROM observations").fetchone()[0],
            "earthquakes": cur.execute("SELECT COUNT(*) FROM earthquakes").fetchone()[0],
            "commercial_indicators_rows": cur.execute("SELECT COUNT(*) FROM commercial_market_indicators").fetchone()[0],
            "fx_rates_rows": cur.execute("SELECT COUNT(*) FROM exchange_rates_afn").fetchone()[0],
            "discovered_hdx_datasets": cur.execute("SELECT COUNT(*) FROM discovered_datasets_queue").fetchone()[0],
        },
        "latest_afn_fx": [dict(r) for r in cur.execute("SELECT rate_date, currency_code, afn_per_unit FROM exchange_rates_afn WHERE rate_date = (SELECT MAX(rate_date) FROM exchange_rates_afn) ORDER BY currency_code").fetchall()],
        "top_commercial_provinces": [dict(r) for r in cur.execute("SELECT province_en, province_fa, airports_count, health_facilities, education_facilities, infrastructure_score FROM v_provincial_commercial_index LIMIT 8").fetchall()],
        "commercial_kpis": [dict(r) for r in cur.execute("WITH r AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY indicator_code ORDER BY year DESC) rn FROM commercial_market_indicators) SELECT sector, indicator_name, year, ROUND(value_numeric,2) AS val, unit FROM r WHERE rn=1").fetchall()],
        "newly_discovered_hdx": [dict(r) for r in cur.execute("SELECT title, organization, license_id, last_modified, hdx_url FROM discovered_datasets_queue ORDER BY last_modified DESC LIMIT 6").fetchall()],
        "brown_university_publications_count": cur.execute("SELECT COUNT(*) FROM academic_publications_brown").fetchone()[0] if cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='academic_publications_brown'").fetchone() else 0,
        "afghan_bios_recent_entries": [dict(r) for r in cur.execute("SELECT name, role_function, last_modified, profile_url FROM afghan_bios_directory_index ORDER BY last_modified DESC LIMIT 8").fetchall()] if cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='afghan_bios_directory_index'").fetchone() else [],
    }


def get_ollama_model_info(model: str, host: str) -> dict[str, Any]:
    """Return the exact locally-installed Ollama model metadata, including its content digest."""
    response = requests.get(f"{host.rstrip('/')}/api/tags", timeout=(5, 25))
    response.raise_for_status()
    payload = response.json()
    models = payload.get("models") or []
    match = next(
        (
            item for item in models
            if item.get("name") == model or item.get("model") == model
        ),
        None,
    )
    if match is None:
        installed = sorted({item.get("name") or item.get("model") or "unknown" for item in models})
        raise RuntimeError(
            f"Requested Ollama model '{model}' is not installed. "
            f"Installed models: {installed or 'none'}"
        )

    digest = str(match.get("digest") or "").strip()
    if not digest:
        raise RuntimeError(f"Ollama returned no digest for model '{model}'.")

    details = match.get("details") or {}
    return {
        "requested_model": model,
        "installed_model": match.get("name") or match.get("model") or model,
        "digest": digest,
        "size_bytes": match.get("size"),
        "modified_at": match.get("modified_at"),
        "family": details.get("family"),
        "parameter_size": details.get("parameter_size"),
        "quantization_level": details.get("quantization_level"),
    }


def call_local_ollama(
    prompt: str,
    model: str,
    host: str | None = None,
    status: dict[str, Any] | None = None,
) -> str | None:
    """Call the local runner's Ollama API with model verification and bounded retries."""
    host = (host or os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")).rstrip("/")
    run_status = status if status is not None else {}
    run_status.update({
        "model": model,
        "ollama_host": host,
        "status": "running",
        "started_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })

    last_error = None
    for attempt in range(1, 3):
        try:
            model_info = get_ollama_model_info(model, host)
            run_status["model_info"] = model_info

            response = requests.post(
                f"{host}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "keep_alive": "30m",
                    "options": {"temperature": 0.2, "num_predict": 1500},
                },
                timeout=(10, 900),
            )
            response.raise_for_status()
            payload = response.json()
            output = (payload.get("response") or "").strip()
            if not output:
                raise RuntimeError("Ollama returned an empty response.")

            run_status.update({
                "status": "success",
                "attempt": attempt,
                "completed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "response_model": payload.get("model"),
                "prompt_eval_count": payload.get("prompt_eval_count"),
                "eval_count": payload.get("eval_count"),
                "total_duration_ns": payload.get("total_duration"),
                "load_duration_ns": payload.get("load_duration"),
                "response_characters": len(output),
            })
            return output
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            print(f"[WARN] Ollama attempt {attempt}/2 failed ({model}): {last_error}")
            if attempt < 2:
                time.sleep(3 * attempt)

    run_status.update({
        "status": "failed",
        "completed_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "error": last_error,
    })
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description="Autonomous Chief Data Director Worker v5.0")
    ap.add_argument("--model", default=os.environ.get("OLLAMA_MODEL", "qwen2.5:7b"))
    ap.add_argument(
        "--ollama-host",
        default=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434"),
        help="Ollama API host used by this runner",
    )
    ap.add_argument("--skip-download", action="store_true", help="Skip core v4 API refresh")
    ap.add_argument("--skip-llm", action="store_true", help="Skip LLM generation")
    args = ap.parse_args()

    # Phase 1: Core open data refresh
    if not args.skip_download:
        run_step([sys.executable, "scripts/download_v4_expansion.py"], "Refresh Core Open APIs", allow_fail=True)
        run_step([sys.executable, "scripts/upgrade_v4_database.py"], "Rebuild SQLite & DuckDB Core")
        run_step([sys.executable, "scripts/upgrade_culture_heritage.py"], "Refresh Culture & Heritage Tables")

    # Phase 2: High-Value Commercial, FX, Meta RWI, Legal RSS & Trade Intelligence Expansion
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    ensure_commercial_tables(conn)
    fetch_live_afn_fx(conn)
    fetch_commercial_wdi(conn)
    discover_new_hdx_commercial_datasets(conn)
    export_commercial_api_and_duckdb(conn)
    conn.close()

    # Ingest Meta Data for Good RWI + Legal Afghanistan News/Market RSS Metadata Pulse
    run_step([sys.executable, "scripts/ingest_meta_wealth_and_rss.py"], "Ingest Meta RWI & Legal RSS News Pulse", allow_fail=True)
    # Ingest Brown University Impact Afghanistan & Afghan Biographies Public Directory Metadata Index
    run_step([sys.executable, "scripts/ingest_brown_impact_afg.py"], "Refresh Brown University Impact Afghanistan DB", allow_fail=True)
    run_step([sys.executable, "scripts/ingest_afghan_bios_index.py"], "Refresh Afghan Biographies Directory Metadata Index", allow_fail=True)

    # Refresh dashboard & static APIs
    run_step([sys.executable, "scripts/export_dashboard_data.py"], "Export Dashboard JSON")
    run_step([sys.executable, "scripts/build_static_api.py"], "Rebuild Static REST API v1")

    # Phase 3: Chief Data Director AI Supervision (strictly grounded in live SQL telemetry)
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    telemetry = collect_director_telemetry(conn)
    conn.close()
    telem_json = json.dumps(telemetry, indent=2, ensure_ascii=False)

    ollama_status: dict[str, Any] = {
        "status": "skipped" if args.skip_llm else "pending",
        "model": args.model,
        "ollama_host": args.ollama_host,
        "generated_at_utc": UTC_NOW,
    }
    if not args.skip_llm:
        director_prompt = f"""You are the Autonomous Chief Data Director (مدیر کل هوشمند پروژه) of 'Awesome Afghanistan Datasets'.
Your role is to write a cautious, evidence-grounded review of the database telemetry and suggest research priorities.
STRICT RULES:
- Use ONLY figures explicitly present in the JSON below. Never invent statistics, sources, licenses, or dataset updates.
- Distinguish reported, observed, estimated, modelled, and projected data whenever the telemetry exposes that distinction.
- Exchange-rate values are snapshots from the named provider, not an official Afghan market rate.
- Do not provide financial or investment advice.
- Do not describe any province as the "best" or "safest" investment destination.
- The existing infrastructure_score is a heuristic based on manually selected weights, not a validated commercial-attractiveness model. If mentioned, label it experimental and explain that its weights are not empirically validated. Prefer reporting the underlying counts separately.
- Treat discovered HDX packages as candidates requiring source, license, and content review; discovery does not mean approval or permission to redistribute.

LIVE SQL TELEMETRY:
{telem_json}

Write a bilingual Markdown report with these three sections:
1. **Executive Data & Market Intelligence Brief (English)**: Summarize the available AFN exchange-rate snapshot, the latest available telecom/energy/trade/FDI indicators, relevant underlying provincial infrastructure counts, and newly discovered HDX candidate datasets. State data dates and important limitations.
2. **گزارش مدیریتی و هوش داده به فارسی / دری**: Translate and carefully explain the same verified indicators, their dates, and their limitations. Do not make unsupported investment claims.
3. **Next-Sprint Data Directives**: Propose five specific datasets or API improvements to investigate next. For each, state why it is useful and what source/licensing verification would be required. Do not claim that a candidate has already been acquired."""
        out = call_local_ollama(director_prompt, args.model, host=args.ollama_host, status=ollama_status)
        if out and len(out) >= 500:
            REPORTS.mkdir(parents=True, exist_ok=True)
            report_path = REPORTS / "ai_director_supervision.md"
            header = (
                f"# Autonomous Chief Data Director — Supervision & Commercial Intelligence Report\n\n"
                f"- **Generated UTC:** `{UTC_NOW}`\n"
                f"- **Director Model:** `{args.model}` (local Ollama runner)\n"
                f"- **Model digest:** `{(ollama_status.get('model_info') or {}).get('digest', 'unavailable')}`\n"
                f"- **Grounding:** Live SQLite telemetry; see the attached machine-readable status record.\n\n---\n\n"
            )
            report_text = header + out.rstrip() + "\n"
            report_path.write_text(report_text, encoding="utf-8")
            ollama_status["report"] = {
                "path": report_path.relative_to(ROOT).as_posix(),
                "characters": len(report_text),
                "sha256": hashlib.sha256(report_text.encode("utf-8")).hexdigest(),
            }
            print("Wrote reports/ai_director_supervision.md")
        else:
            ollama_status["status"] = "failed"
            if out:
                ollama_status["error"] = "Model response was too short to publish safely."
            elif not ollama_status.get("error"):
                ollama_status["error"] = "Model did not return a publishable report."
            print(f"[WARN] AI report not updated: {ollama_status.get('error')}")

    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "ollama_model_status.json").write_text(
        json.dumps(ollama_status, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Phase 4: Strict Automated Quality Gate
    from verify_checksums import regenerate_checksums
    n_sums = regenerate_checksums()
    print(f"Refreshed SHA256SUMS.txt ({n_sums} files).")
    run_step([sys.executable, "scripts/validate.py"], "Validate SQLite & DuckDB Integrity")
    run_step([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], "Run SDK & Static API Unit Tests")
    run_step([sys.executable, "scripts/verify_checksums.py"], "Verify 100% SHA-256 Checksums")
    print("\n=== CHIEF DATA DIRECTOR WORKER v5.0 COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()

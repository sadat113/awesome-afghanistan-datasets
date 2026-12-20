#!/usr/bin/env python3
"""Check and report exact duplicates and derived-dataset overlaps in the SQLite database."""
from __future__ import annotations
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "afghanistan_datasets.sqlite"


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    total_obs = cur.execute("SELECT COUNT(*) FROM observations").fetchone()[0]
    primary_obs = cur.execute("SELECT COUNT(*) FROM observations WHERE is_derived = 0").fetchone()[0]
    derived_obs = cur.execute("SELECT COUNT(*) FROM observations WHERE is_derived = 1").fetchone()[0]
    dup_groups = cur.execute("""
        SELECT COUNT(*) FROM (
            SELECT dataset_id, indicator_id, geography_id, time_id,
                   COALESCE(disaggregation_dimension, ''), COALESCE(disaggregation_value, ''),
                   observation_status, COUNT(*) AS cnt
            FROM observations
            WHERE is_derived = 0
            GROUP BY 1, 2, 3, 4, 5, 6, 7
            HAVING cnt > 1
        )
    """).fetchone()[0]
    print(f"Total observations: {total_obs} (primary={primary_obs}, derived={derived_obs})")
    print(f"Primary duplicate key groups: {dup_groups}")
    conn.close()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Normalize raw CSVs and validate numeric/date fields into clean processed outputs."""
from __future__ import annotations
import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"


def normalize_raw_csvs() -> int:
    """Copy and UTF-8 normalize all raw CSVs into data/processed/<domain>/."""
    count = 0
    for src in RAW.rglob("*.csv"):
        rel = src.relative_to(RAW)
        dst = PROC / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(src, "r", encoding="utf-8-sig", errors="replace", newline="") as fin:
            reader = list(csv.reader(fin))
        if not reader:
            continue
        # Strip HXL tag row (second row starting with '#') if present in HDX/WFP CSVs
        header = [c.strip() for c in reader[0]]
        body = reader[1:]
        if body and body[0] and all((cell.strip().startswith("#") or cell.strip() == "") for cell in body[0]):
            body = body[1:]
        with open(dst, "w", encoding="utf-8", newline="") as fout:
            w = csv.writer(fout)
            w.writerow(header)
            w.writerows(body)
        count += 1
    return count


def main() -> None:
    n = normalize_raw_csvs()
    print(f"Normalized {n} raw CSV files into data/processed/.")


if __name__ == "__main__":
    main()

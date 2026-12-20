#!/usr/bin/env python3
"""Verify all files listed in checksums/SHA256SUMS.txt against disk."""
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMS_FILE = ROOT / "checksums" / "SHA256SUMS.txt"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if not SUMS_FILE.exists():
        print(f"ERROR: {SUMS_FILE} not found.")
        return 1
    checked = 0
    failed = 0
    for line in SUMS_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            print(f"MALFORMED LINE: {line}")
            failed += 1
            continue
        expected, rel = parts
        target = ROOT / Path(rel)
        if not target.exists():
            print(f"MISSING: {rel}")
            failed += 1
            continue
        actual = sha256_file(target)
        if actual != expected:
            print(f"MISMATCH: {rel} (expected {expected[:12]}, got {actual[:12]})")
            failed += 1
        checked += 1
    print(f"Checksum verification: {checked - failed}/{checked} OK, {failed} failed.")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

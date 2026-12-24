#!/usr/bin/env python3
"""Verify all files listed in checksums/SHA256SUMS.txt against disk (cross-platform LF-normalized for text)."""
from __future__ import annotations
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMS_FILE = ROOT / "checksums" / "SHA256SUMS.txt"

TEXT_EXTS = {
    ".csv", ".json", ".geojson", ".md", ".py", ".js", ".mjs", ".cjs", ".css",
    ".sql", ".yml", ".yaml", ".txt", ".html", ".ts", ".ipynb", ".cff", ".toml",
    ".gitignore", ".gitattributes",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    if path.suffix.lower() in TEXT_EXTS or path.name in {"LICENSE", "Dockerfile", ".gitignore", ".gitattributes"}:
        data = path.read_bytes().replace(b"\r\n", b"\n")
        h.update(data)
    else:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
    return h.hexdigest()


def should_include(path: Path) -> bool:
    if not path.is_file():
        return False
    if path == SUMS_FILE:
        return False
    if ".git" in path.parts or "__pycache__" in path.parts:
        return False
    if path.suffix.lower() in {".pyc", ".pyo", ".part", ".tmp"}:
        return False
    if path.relative_to(ROOT).as_posix() == "reports/validation_summary.json":
        return False
    return True


def regenerate_checksums() -> int:
    lines = []
    for f in sorted(ROOT.rglob("*")):
        if should_include(f):
            rel = f.relative_to(ROOT).as_posix()
            lines.append(f"{sha256_file(f)}  {rel}")
    SUMS_FILE.parent.mkdir(parents=True, exist_ok=True)
    SUMS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(lines)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--update":
        n = regenerate_checksums()
        print(f"Updated SHA256SUMS.txt: {n} files.")
        return 0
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

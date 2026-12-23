#!/usr/bin/env python3
"""Run the review-only candidate pipeline for the public-domain VOA Dari corpus."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import lzma
import re
import subprocess
import sys
from pathlib import Path

TOKEN_RE = re.compile(r"[\u0621-\u064A\u066E-\u06D3\u06FA-\u06FC\u0750-\u077F]+")
SOURCE_ID = "SRC-VOA-DARI-CORPUS"
SOURCE_PAGE = "https://jon.dehdari.org/corpora/"
SOURCE_DOWNLOAD = "https://jon.dehdari.org/corpora/voa_dari_2011.txt.xz"


def read_source_text(path: Path) -> str:
    opener = lzma.open if path.suffix.lower() == ".xz" else open
    with opener(path, "rt", encoding="utf-8", errors="strict") as handle:
        return handle.read()


def choose_analysis_unit(text: str) -> tuple[str, int, str]:
    stripped = text.strip()
    if not stripped:
        raise ValueError("The downloaded corpus is empty.")
    paragraphs = [
        item.strip()
        for item in re.split(r"(?:\r?\n[ \t]*){2,}", stripped)
        if item.strip()
    ]
    if len(paragraphs) >= 2:
        return "paragraph", len(paragraphs), "blank_line_delimited_paragraph"
    lines = [line.strip() for line in stripped.splitlines() if line.strip()]
    if len(lines) >= 2:
        return "line", len(lines), "non_empty_line"
    return "whole", 1, "single_source_file"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="Downloaded VOA corpus file (.xz or UTF-8 text)")
    parser.add_argument("--output", required=True, type=Path,
                        help="Review-only candidate CSV output")
    parser.add_argument("--stats-output", required=True, type=Path,
                        help="Provenance and extraction statistics JSON")
    parser.add_argument("--minimum-frequency", type=int, default=3)
    parser.add_argument("--minimum-document-frequency", type=int, default=2)
    parser.add_argument("--max-ngram", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--minimum-token-length", type=int, default=2)
    args = parser.parse_args()

    if args.minimum_frequency < 1 or args.minimum_document_frequency < 1:
        parser.error("frequency thresholds must be at least 1")
    if not args.input.is_file():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 2

    try:
        text = read_source_text(args.input)
        mode, unit_count, unit_label = choose_analysis_unit(text)
        checksum = hashlib.sha256(args.input.read_bytes()).hexdigest()
        source_bytes = args.input.stat().st_size
        uncompressed_bytes = len(text.encode("utf-8"))
        source_token_count = len(TOKEN_RE.findall(text))
        root = Path(__file__).resolve().parents[1]
        lexicon_csv = root / "data/processed/languages/dari_iranian_persian_lexicon.csv"
        shared_csv = root / "data/raw/languages/wiktionary_persian_dari_lemmas.csv"
        extractor = Path(__file__).resolve().parent / "extract_dari_archive_candidates.py"
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.stats_output.parent.mkdir(parents=True, exist_ok=True)
        intermediate_stats = args.stats_output.with_suffix(args.stats_output.suffix + ".extractor")

        effective_min_doc_frequency = (
            1 if mode == "whole" else args.minimum_document_frequency
        )
        command = [
            sys.executable, str(extractor),
            "--input", str(args.input),
            "--output", str(args.output),
            "--source-id", SOURCE_ID,
            "--minimum-frequency", str(args.minimum_frequency),
            "--minimum-document-frequency", str(effective_min_doc_frequency),
            "--max-ngram", str(args.max_ngram),
            "--minimum-token-length", str(args.minimum_token_length),
            "--document-mode", mode,
            "--existing-lexicon-csv", str(lexicon_csv),
            "--shared-reference-csv", str(shared_csv),
            "--shared-column", "lemma",
            "--stats-json", str(intermediate_stats),
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.stdout:
            print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, end="", file=sys.stderr)
        if result.returncode:
            return result.returncode

        stats = json.loads(intermediate_stats.read_text(encoding="utf-8"))
        intermediate_stats.unlink(missing_ok=True)
        with args.output.open("r", encoding="utf-8-sig", newline="") as handle:
            candidate_count = sum(1 for _ in csv.DictReader(handle))
        stats.update({
            "source_id": SOURCE_ID,
            "source_page": SOURCE_PAGE,
            "source_download_url": SOURCE_DOWNLOAD,
            "source_license_statement": "public_domain_as_stated_on_source_landing_page",
            "provider_reported_word_count_approx": 82000,
            "source_sha256": checksum,
            "compressed_source_bytes": source_bytes,
            "decompressed_utf8_bytes": uncompressed_bytes,
            "source_script_token_count": source_token_count,
            "analysis_unit": unit_label,
            "analysis_unit_count": unit_count,
            "minimum_document_frequency_effective": effective_min_doc_frequency,
            "candidate_rows_verified": candidate_count,
            "raw_corpus_retained": False,
            "raw_text_written": False,
            "model_training_performed": False,
            "review_status": "candidate_only_not_lexicon",
        })
        args.stats_output.write_text(
            json.dumps(stats, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Candidate rows verified: {candidate_count}")
        print(f"Analysis unit: {unit_label} ({unit_count})")
        print("Raw corpus retained/exported: no")
        return 0
    except (OSError, UnicodeError, ValueError, lzma.LZMAError,
            json.JSONDecodeError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

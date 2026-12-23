#!/usr/bin/env python3
"""Extract review-only Dari lexical candidates from local text corpora/archives.

Supports UTF-8 text, .xz/.gz, ZIP, TAR/TAR.GZ and MMAX-style XML with <word>
elements. It performs deterministic n-gram counting only: no model training,
translation, language-model inference, or raw-text export.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import lzma
import re
import sqlite3
import sys
import tarfile
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path
from typing import Iterator

TOKEN_RE = re.compile(r"[\u0621-\u064A\u066E-\u06D3\u06FA-\u06FC\u0750-\u077F]+")
FRONTMATTER_RE = re.compile(
    r"(?ms)^---[ \t]*\r?\n.*?^---[ \t]*\r?\n(.*?)(?=^---[ \t]*\r?\n|\Z)"
)
STOPWORDS = {
    "از", "به", "با", "در", "را", "که", "و", "یا", "اما", "اگر", "برای",
    "این", "آن", "یک", "هم", "تا", "بر", "من", "تو", "او", "ما", "شما",
    "آنها", "ایشان", "است", "هست", "بود", "شد", "شود", "می", "نمی", "نه",
}
SUPPORTED_SUFFIXES = {".txt", ".text", ".md", ".xml", ".mmax"}
MAX_MEMBER_BYTES = 256 * 1024 * 1024


def normalize_term(value: str) -> str:
    value = unicodedata.normalize("NFC", value or "")
    value = value.replace("ي", "ی").replace("ى", "ی").replace("ك", "ک")
    value = value.replace("ـ", "").replace("\u200c", " ")
    return re.sub(r"\s+", " ", value).strip()


def logical_suffix(name: str) -> str:
    lowered = name.lower()
    for suffix in (".xz", ".gz"):
        if lowered.endswith(suffix):
            lowered = lowered[:-len(suffix)]
            break
    return Path(lowered).suffix


def supported_member(name: str) -> bool:
    return logical_suffix(name) in SUPPORTED_SUFFIXES


def iter_input_files(path: Path) -> Iterator[tuple[str, bytes]]:
    if path.is_dir():
        for item in sorted(path.rglob("*")):
            if item.is_file() and supported_member(item.name):
                size = item.stat().st_size
                if size > MAX_MEMBER_BYTES:
                    raise ValueError(f"Input member exceeds size limit: {item}")
                yield str(item.relative_to(path)), item.read_bytes()
        return

    if not path.is_file():
        raise FileNotFoundError(f"Input does not exist: {path}")

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.is_dir() or not supported_member(info.filename):
                    continue
                if info.file_size > MAX_MEMBER_BYTES:
                    raise ValueError(f"ZIP member exceeds size limit: {info.filename}")
                yield info.filename, archive.read(info)
        return

    if tarfile.is_tarfile(path):
        with tarfile.open(path, mode="r:*") as archive:
            for member in archive.getmembers():
                if not member.isfile() or not supported_member(member.name):
                    continue
                if member.size > MAX_MEMBER_BYTES:
                    raise ValueError(f"TAR member exceeds size limit: {member.name}")
                stream = archive.extractfile(member)
                if stream is not None:
                    yield member.name, stream.read()
        return

    if not supported_member(path.name):
        raise ValueError(
            "Unsupported input. Use a directory, ZIP/TAR archive, UTF-8 text, "
            ".xz/.gz text, or MMAX-style XML."
        )
    yield path.name, path.read_bytes()


def decode_source(name: str, data: bytes) -> str:
    lowered = name.lower()
    if lowered.endswith(".xz"):
        data = lzma.decompress(data)
        lowered = lowered[:-3]
    elif lowered.endswith(".gz"):
        data = gzip.decompress(data)
        lowered = lowered[:-3]

    if len(data) > MAX_MEMBER_BYTES:
        raise ValueError(f"Decompressed input exceeds size limit: {name}")
    text = data.decode("utf-8-sig", errors="strict")

    if Path(lowered).suffix in {".xml", ".mmax"}:
        root = ET.fromstring(text)
        word_nodes = []
        for element in root.iter():
            tag = element.tag.rsplit("}", 1)[-1].lower()
            if tag in {"word", "token", "w"} and element.text and element.text.strip():
                word_nodes.append(element.text.strip())
        # MMAX project/annotation XML without base-data word elements is
        # deliberately ignored rather than flattening annotation metadata.
        return " ".join(word_nodes)
    return text


def split_documents(text: str, mode: str) -> list[str]:
    text = text.strip()
    if not text:
        return []

    frontmatter_docs = [m.group(1).strip() for m in FRONTMATTER_RE.finditer(text)]
    frontmatter_docs = [doc for doc in frontmatter_docs if doc]
    if mode in {"auto", "frontmatter"} and frontmatter_docs:
        return frontmatter_docs
    if mode == "frontmatter":
        return [text]
    if mode in {"auto", "whole"}:
        return [text]
    if mode == "line":
        return [line.strip() for line in text.splitlines() if line.strip()]
    return [
        part.strip()
        for part in re.split(r"(?:\r?\n[ \t]*){2,}", text)
        if part.strip()
    ]


def load_reference_terms(path: str | None, column: str) -> set[str]:
    if not path:
        return set()
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Reference CSV not found: {source}")
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if column not in (reader.fieldnames or []):
            raise ValueError(f"Column {column!r} not found in {source}")
        return {
            normalize_term(row.get(column, ""))
            for row in reader
            if normalize_term(row.get(column, ""))
        }


def document_ngram_counts(text: str, max_ngram: int, min_token_length: int) -> Counter[str]:
    tokens = [
        normalize_term(token)
        for token in TOKEN_RE.findall(text)
    ]
    tokens = [
        token for token in tokens
        if len(token) >= min_token_length and token not in STOPWORDS
    ]
    counts: Counter[str] = Counter()
    for size in range(1, max_ngram + 1):
        for index in range(len(tokens) - size + 1):
            gram = tokens[index:index + size]
            if any(token in STOPWORDS for token in gram):
                continue
            term = " ".join(gram)
            counts[term] += 1
    return counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="Directory, ZIP/TAR/TAR.GZ, UTF-8 file, .xz/.gz, or MMAX XML")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--source-id", required=True,
                        help="Stable source ID recorded alongside every candidate")
    parser.add_argument("--minimum-frequency", type=int, default=3)
    parser.add_argument("--minimum-document-frequency", type=int, default=2)
    parser.add_argument("--max-ngram", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--minimum-token-length", type=int, default=2)
    parser.add_argument("--document-mode",
                        choices=("auto", "frontmatter", "paragraph", "line", "whole"),
                        default="auto")
    parser.add_argument("--existing-lexicon-csv", type=Path)
    parser.add_argument("--existing-column", default="dari_term")
    parser.add_argument("--shared-reference-csv", type=Path,
                        help="Shared Persian/Dari reference list, used as a control list")
    parser.add_argument("--shared-column", default="lemma")
    parser.add_argument("--stats-json", type=Path,
                        help="Optional JSON summary; never contains raw article text")
    args = parser.parse_args()

    if args.minimum_frequency < 1 or args.minimum_document_frequency < 1:
        parser.error("frequency thresholds must be at least 1")
    if args.minimum_token_length < 1:
        parser.error("--minimum-token-length must be at least 1")
    if not args.input.exists():
        print(f"ERROR: input not found: {args.input}", file=sys.stderr)
        return 2

    try:
        existing_terms = load_reference_terms(
            str(args.existing_lexicon_csv) if args.existing_lexicon_csv else None,
            args.existing_column,
        )
        shared_terms = load_reference_terms(
            str(args.shared_reference_csv) if args.shared_reference_csv else None,
            args.shared_column,
        )

        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="dari-corpus-") as tmp:
            db_path = Path(tmp) / "counts.sqlite"
            connection = sqlite3.connect(db_path)
            connection.execute("PRAGMA journal_mode=OFF")
            connection.execute("PRAGMA synchronous=OFF")
            connection.execute(
                "CREATE TABLE counts (term TEXT PRIMARY KEY, ngram_size INTEGER NOT NULL, "
                "token_frequency INTEGER NOT NULL, document_frequency INTEGER NOT NULL) WITHOUT ROWID"
            )

            files_read = 0
            documents_analyzed = 0
            token_total = 0
            xml_without_words = 0
            for name, raw in iter_input_files(args.input):
                try:
                    text = decode_source(name, raw)
                except ET.ParseError:
                    xml_without_words += 1
                    continue
                if not text.strip():
                    if logical_suffix(name) in {".xml", ".mmax"}:
                        xml_without_words += 1
                    continue
                files_read += 1
                documents = split_documents(text, args.document_mode)
                for document in documents:
                    counts = document_ngram_counts(
                        document, args.max_ngram, args.minimum_token_length
                    )
                    if not counts:
                        continue
                    documents_analyzed += 1
                    token_total += sum(
                        len(normalize_term(token))
                        for token in TOKEN_RE.findall(document)
                    )
                    rows = [
                        (term, len(term.split()), frequency, 1)
                        for term, frequency in counts.items()
                    ]
                    connection.executemany(
                        """
                        INSERT INTO counts(term, ngram_size, token_frequency, document_frequency)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(term) DO UPDATE SET
                          token_frequency = token_frequency + excluded.token_frequency,
                          document_frequency = document_frequency + 1
                        """,
                        rows,
                    )
                    if documents_analyzed % 500 == 0:
                        connection.commit()
            connection.commit()

            cursor = connection.execute(
                """
                SELECT term, ngram_size, token_frequency, document_frequency
                FROM counts
                WHERE token_frequency >= ? AND document_frequency >= ?
                ORDER BY token_frequency DESC, document_frequency DESC, term ASC
                """,
                (args.minimum_frequency, args.minimum_document_frequency),
            )
            output_rows = []
            status_counts = Counter()
            with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow([
                    "candidate_term", "ngram_size", "token_frequency",
                    "document_frequency", "candidate_status", "source_id",
                ])
                for term, ngram_size, frequency, doc_frequency in cursor:
                    if term in existing_terms:
                        status = "already_in_lexicon"
                    elif term in shared_terms:
                        status = "shared_persian_reference"
                    else:
                        status = "new_candidate_unreviewed"
                    status_counts[status] += 1
                    writer.writerow([
                        term, ngram_size, frequency, doc_frequency, status, args.source_id
                    ])
                    output_rows.append(1)
            connection.close()

        stats = {
            "source_id": args.source_id,
            "input": str(args.input),
            "files_read": files_read,
            "documents_analyzed": documents_analyzed,
            "token_characters_processed": token_total,
            "candidate_rows": len(output_rows),
            "new_candidates": status_counts["new_candidate_unreviewed"],
            "shared_reference_matches": status_counts["shared_persian_reference"],
            "already_in_lexicon": status_counts["already_in_lexicon"],
            "minimum_frequency": args.minimum_frequency,
            "minimum_document_frequency": args.minimum_document_frequency,
            "max_ngram": args.max_ngram,
            "xml_or_mmax_files_without_word_nodes": xml_without_words,
            "raw_text_written": False,
            "model_training_performed": False,
        }
        if args.stats_json:
            args.stats_json.parent.mkdir(parents=True, exist_ok=True)
            args.stats_json.write_text(
                json.dumps(stats, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        print("NOTE: this is a frequency-ranked candidate bank, not a validated lexicon.")
        return 0
    except (OSError, UnicodeError, ValueError, sqlite3.Error, zipfile.BadZipFile,
            tarfile.TarError, lzma.LZMAError, gzip.BadGzipFile) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

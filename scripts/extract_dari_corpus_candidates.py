#!/usr/bin/env python3
"""Extract review-only lexical candidates from a local UTF-8 Dari corpus.

Counts normalized unigrams and short n-grams. It does not lemmatize,
translate, classify dialects, or add records to the published lexicon.
"""
from __future__ import annotations

import argparse
import csv
import lzma
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

TOKEN_RE = re.compile(r"[\\u0621-\\u064A\\u066E-\\u06D3\\u06FA-\\u06FC\\u0750-\\u077F]+")
STOPWORDS = {
    "از", "به", "با", "در", "را", "که", "و", "یا", "اما", "اگر", "برای",
    "این", "آن", "یک", "هم", "تا", "بر", "من", "تو", "او", "ما", "شما",
    "آنها", "ایشان", "است", "هست", "بود", "شد", "شود", "می", "نمی", "نه",
}


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFC", value)
    value = value.replace("ي", "ی").replace("ى", "ی").replace("ك", "ک")
    value = value.replace("ـ", "").replace("\u200c", " ")
    return re.sub(r"\\s+", " ", value).strip()


def read_corpus(path: Path) -> str:
    opener = lzma.open if path.suffix.lower() == ".xz" else open
    with opener(path, "rt", encoding="utf-8", errors="strict") as handle:
        return handle.read()


def split_documents(text: str, mode: str) -> list[str]:
    if mode == "whole":
        return [text] if text.strip() else []
    if mode == "line":
        return [line for line in text.splitlines() if line.strip()]
    chunks = [chunk for chunk in re.split(r"(?:\\r?\\n\\s*){2,}", text) if chunk.strip()]
    # Some plain-text corpora have one article or sentence per line and no
    # blank separators. In that case, lines are the least misleading unit.
    if len(chunks) <= 1:
        chunks = [line for line in text.splitlines() if line.strip()]
    return chunks


def extract_counts(
    documents: list[str], max_ngram: int
) -> tuple[Counter[str], Counter[str]]:
    token_frequency: Counter[str] = Counter()
    document_frequency: Counter[str] = Counter()
    for document in documents:
        tokens = [normalize_text(token) for token in TOKEN_RE.findall(document)]
        tokens = [token for token in tokens if token]
        found_in_document: set[str] = set()
        for size in range(1, max_ngram + 1):
            for index in range(len(tokens) - size + 1):
                gram = tokens[index:index + size]
                if gram[0] in STOPWORDS or gram[-1] in STOPWORDS:
                    continue
                term = " ".join(gram)
                token_frequency[term] += 1
                found_in_document.add(term)
        document_frequency.update(found_in_document)
    return token_frequency, document_frequency


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="UTF-8 text file, optionally .xz compressed")
    parser.add_argument("--output", required=True, type=Path,
                        help="Candidate CSV output path")
    parser.add_argument("--minimum-frequency", type=int, default=2)
    parser.add_argument("--minimum-document-frequency", type=int, default=2)
    parser.add_argument("--max-ngram", type=int, choices=(1, 2, 3), default=3)
    parser.add_argument("--document-mode", choices=("paragraph", "line", "whole"),
                        default="paragraph")
    args = parser.parse_args()

    if args.minimum_frequency < 1 or args.minimum_document_frequency < 1:
        parser.error("frequency thresholds must be at least 1")
    if not args.input.is_file():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 2

    try:
        text = read_corpus(args.input)
    except (OSError, UnicodeError, lzma.LZMAError) as exc:
        print(f"ERROR: could not read corpus: {exc}", file=sys.stderr)
        return 2

    documents = split_documents(text, args.document_mode)
    frequencies, doc_frequencies = extract_counts(documents, args.max_ngram)
    records = [
        (term, len(term.split()), frequency, doc_frequencies[term],
         "candidate_only_not_lexicon")
        for term, frequency in frequencies.items()
        if frequency >= args.minimum_frequency
        and doc_frequencies[term] >= args.minimum_document_frequency
    ]
    records.sort(key=lambda item: (-item[2], -item[3], item[0]))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "candidate_term", "ngram_size", "token_frequency",
            "document_frequency", "status",
        ])
        writer.writerows(records)

    print(f"Documents analyzed: {len(documents)}")
    print(f"Candidate rows written: {len(records)}")
    print("NOTE: frequency candidates are not validated dictionary entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

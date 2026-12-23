#!/usr/bin/env python3
"""Aggregate candidate Dari/Persian terms from an approved research export.

This is an offline post-processing utility. It does not log in to, scrape, or call
Meta/Facebook or TikTok. Only run it on exports whose use is permitted by the
relevant research approval, platform terms, institutional ethics review and law.
Raw text and row-level identifiers are never written to the output.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ARABIC_SCRIPT = re.compile(r"[\u0600-\u06FF]+")
STOPWORDS = {
    "از", "به", "با", "در", "را", "و", "که", "این", "آن", "برای", "تا",
    "اما", "اگر", "هم", "من", "تو", "او", "ما", "شما", "آنها", "یک",
    "است", "هست", "بود", "شد", "شود", "می", "نمی", "های", "ها", "نیز",
    "چه", "چرا", "چون", "همه", "بسیار", "روی", "یا", "نه", "بلی",
}


def norm(token: str) -> str:
    token = unicodedata.normalize("NFC", token)
    token = token.replace("ي", "ی").replace("ك", "ک")
    token = token.replace("ۀ", "ه").replace("ة", "ه")
    return token.strip("ـًٌٍَُِّْٰٔ‌")


def tokenize(text: str) -> list[str]:
    return [norm(t) for t in ARABIC_SCRIPT.findall(text or "") if len(norm(t)) >= 2]


def parse_month(value: str) -> str:
    if not value:
        return ""
    try:
        # Keep only YYYY-MM, not a row-level timestamp.
        return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%Y-%m")
    except ValueError:
        return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="Approved CSV export with platform, created_at and text columns")
    parser.add_argument("--output", required=True, type=Path,
                        help="Aggregate candidate CSV output")
    parser.add_argument("--minimum-frequency", type=int, default=3)
    parser.add_argument("--include-bigrams", action="store_true",
                        help="Also count adjacent two-token expressions")
    args = parser.parse_args()
    if args.minimum_frequency < 1:
        parser.error("--minimum-frequency must be >= 1")
    if not args.input.is_file():
        print(f"ERROR: input file not found: {args.input}", file=sys.stderr)
        return 2

    token_frequency: Counter[tuple[str, str]] = Counter()
    document_frequency: Counter[tuple[str, str]] = Counter()
    platform_by_term: dict[str, set[str]] = defaultdict(set)
    first_month: dict[str, str] = {}
    last_month: dict[str, str] = {}
    row_count = 0

    with args.input.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"platform", "text"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            print("ERROR: missing columns: " + ", ".join(sorted(missing)), file=sys.stderr)
            return 2
        for row in reader:
            row_count += 1
            platform = (row.get("platform") or "unspecified").strip().lower()[:40]
            month = parse_month(row.get("created_at", ""))
            terms = tokenize(row.get("text", ""))
            occurrences = Counter(terms)
            if args.include_bigrams:
                occurrences.update(
                    terms[i] + " " + terms[i + 1]
                    for i in range(len(terms) - 1)
                )
            for term, count in occurrences.items():
                if all(part in STOPWORDS for part in term.split()):
                    continue
                key = (term, platform)
                token_frequency[key] += count
                document_frequency[key] += 1
                platform_by_term[term].add(platform)
                if month:
                    first_month[term] = min(first_month.get(term, month), month)
                    last_month[term] = max(last_month.get(term, month), month)

    totals: Counter[str] = Counter()
    docs: Counter[str] = Counter()
    for (term, _platform), count in token_frequency.items():
        totals[term] += count
    for (term, _platform), count in document_frequency.items():
        docs[term] += count

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "candidate_term", "token_frequency", "document_frequency",
            "source_platforms", "first_month", "last_month", "review_status",
        ])
        for term, count in sorted(totals.items(), key=lambda item: (-item[1], item[0])):
            if count < args.minimum_frequency:
                continue
            writer.writerow([
                term, count, docs[term], ";".join(sorted(platform_by_term[term])),
                first_month.get(term, ""), last_month.get(term, ""),
                "candidate_only_requires_language_and_native_speaker_review",
            ])

    kept = sum(1 for count in totals.values() if count >= args.minimum_frequency)
    print(f"Input rows processed: {row_count}")
    print(f"Unique normalized candidates: {len(totals)}")
    print(f"Candidates written (min token frequency {args.minimum_frequency}): {kept}")
    print("Output includes token frequency and document frequency separately.")
    print("No post text, usernames, account IDs, post IDs, URLs or quotations were written.")
    print("Confirm that aggregate export is permitted before sharing or publishing the output.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

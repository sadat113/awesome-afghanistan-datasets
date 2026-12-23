# Dari VOA 2011 corpus candidate pipeline

This is the first reproducible corpus-frequency stage for the Dari–Iranian Persian lexicon.

## Source and rights note

The corpus collection page lists a **small 2011 VOA Dari corpus** of approximately 82,000 words and describes it as public domain:

- Landing page: https://jon.dehdari.org/corpora/
- File: https://jon.dehdari.org/corpora/voa_dari_2011.txt.xz

The public-domain description is the source curator's statement. Preserve attribution and review applicable jurisdictional requirements before downstream redistribution. The raw compressed corpus is downloaded temporarily by GitHub Actions and is not committed to this repository.

## What the pipeline does

1. Downloads the XZ file and verifies that the archive is readable.
2. Records the SHA-256 digest and basic source-size/token metadata.
3. Chooses paragraph, non-empty-line, or whole-file counting units based on the source structure.
4. Extracts normalized 1–3-grams with token frequency and analysis-unit frequency.
5. Flags exact normalized matches against the main lexicon and the shared Persian/Dari Wiktionary control list.
6. Uploads only the review-only candidate CSV and provenance/statistics JSON as a 30-day Actions artifact.

It does **not** export source article text, translate words, train a model, or merge candidates into the main lexicon.

## Run locally

    curl -L --fail https://jon.dehdari.org/corpora/voa_dari_2011.txt.xz -o voa_dari_2011.txt.xz
    python scripts/run_dari_voa_candidate_pipeline.py --input voa_dari_2011.txt.xz --output dari_voa_2011_candidates.csv --stats-output dari_voa_2011_stats.json

## Run on GitHub

Open **Actions → Dari VOA public-domain corpus candidates → Run workflow**. The workflow also runs automatically when its pipeline, extractor, control lists, tests, or methodology documentation changes on main.

## Interpretation rules

A frequency candidate is not automatically a Dari headword. The corpus is a single 2011 news source and does not represent every Afghan region or conversational register. Candidate rows must be deduplicated, lemmatized, checked for proper names and code-switching, compared semantically with Iranian Persian, assigned a regional/register scope, and reviewed by native speakers before they can become dictionary entries.

The candidate artifact is deliberately separate from the published lexicon and must not be added to its entry count.

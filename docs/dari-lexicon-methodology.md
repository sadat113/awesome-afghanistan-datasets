# Dari–Iranian Persian Lexicon: methodology and data status

**Dataset ID:** `AFG-04-DARI-IRANIAN-PERSIAN-LEXICON`  
**Release:** `0.7.0` · **Snapshot date:** 2026-12-24  
**Current seed size:** 441 main entries (not 50,000); separate ASJP candidate inventory: 92 raw forms

## Scope and linguistic policy

This resource records lexical and semantic contrasts between Dari/Persian varieties used in Afghanistan and common Iranian Persian equivalents. It does **not** assume that every entry is exclusive to Afghanistan, or that Afghanistan has one uniform spoken variety. The documented Kabul variety is only one part of Afghan Persian: regional varieties include Herat, Farah, Badghis, Mazar-e Sharif, Ghor, Hazarajat, Panjshir and Badakhshan. Standard written Persian in Afghanistan and Iran is also much closer than everyday spoken vocabulary might suggest.

The term “Dari” is used for the Afghan standard variety and for relevant spoken Afghan Persian usage. Each item must be interpreted with its `dialect_scope`, contrast type and usage notes. A mapped equivalent is context-dependent, not a claim of perfect semantic identity.

## Dataset-level rights status

The seed lexicon currently carries `REVIEW-REQUIRED` as its dataset-level redistribution status. The repository's MIT code licence does **not** automatically grant a licence to all data. The Iranica source is copyrighted, and the relevant source terms/attribution must be reviewed before bulk redistribution. Do not describe this dataset as fully open-licensed until a separate data licence and source-rights review are complete.

## What is in this release

- `data/processed/languages/dari_iranian_persian_lexicon.csv`: research and data-science format.
- `docs/data/dari_iranian_persian_lexicon.json`: web explorer payload.
- `docs/dari-lexicon.html`: bilingual searchable browser.
- Release 0.2.0 added 69 entries from an educational language source and a community-maintained reference.
- Release 0.3.0 adds 91 AI-assisted model-curated candidates; all remain pending native-speaker review.
- Release 0.5.0 added 63 source-attributed candidates from the CeLCAR Dari Phrasebook and Cambridge's glossary for Afghan Persian.
- Release 0.6.0 adds 146 previously absent candidate forms from the DariBERT v1.0 training-vocabulary list. All are attributed to the source and remain pending native-speaker review.
- Current status: 75 `source_documented` entries and 366 candidates pending native-speaker review.

Additional source for release 0.2.0: Persian Language Online's educational article on Afghan Persian vocabulary and expressions (https://persianlanguageonline.com/introduction-to-afghan-persian-dari-part-2-vocabulary-and-expressions/). Community-maintained Wikibooks entries are kept as candidates pending native-speaker review (https://fa.wikibooks.org/wiki/ویکی‌کتاب:فارسی_افغانستان). Neither source is treated as an exhaustive or uniform description of all Dari speakers.

The current repository also contains a Wiktionary-derived list of Persian lemmas. That list is useful for shared Persian vocabulary and spelling coverage, but it is **not** treated as an Afghan-Dari-only dictionary. The existing Afghanistan-scoped Persian Wikipedia corpus is likewise labelled as mixed Dari/Iranian Persian provenance; it must not be used as if every text were written by an Afghan Dari speaker.

## Model-curated additions in release 0.3.0

The new source ID `SRC-MODEL-CURATED-2026` identifies candidate suggestions drafted from general model knowledge. These are **not external citations** and are not scholarly evidence. All 91 additions are explicitly marked `editorial_seed_pending_native_review`. They should be checked by Dari speakers from Kabul, Herat, northern Afghanistan and other relevant regions, including spelling, sense, pragmatics, frequency and Iranian equivalents. Items that are shared Persian vocabulary rather than a meaningful contrast should be retained only as shared-vocabulary references or removed from the contrast lexicon.

## 50,000-entry target: what it should mean

The long-term target should be **50,000 distinct, normalized lexical headwords or multiword expressions with useful linguistic metadata**, not 50,000 raw tokens. The final count must exclude:
- inflectional variants already represented by a lemma;
- duplicate spellings and Unicode variants;
- usernames, hashtags, URLs, account names, phone numbers and place/person identifiers;
- code-switching tokens that have not been language-identified;
- Persian words shared across Afghanistan and Iran when no meaningful difference is documented;
- unsupported machine-generated translations.

A candidate becomes a validated lexicon entry only after a human reviewer confirms its spelling, sense, regional scope, Iranian equivalent, English gloss and provenance. Ambiguous words may have multiple senses and multiple equivalents.

## Source and acquisition plan

### Academic and open reference sources

1. **Encyclopaedia Iranica — KĀBOLI**  
   https://www.iranicaonline.org/articles/kaboli-colloquial-persian/  
   A scholarly account of Kabul colloquial Persian, regional variation, phonology, grammar and selected everyday lexical contrasts. This release cites/paraphrases its lexical examples rather than reproducing the article.

2. **VOA Dari corpus (2011)**  
   https://jon.dehdari.org/corpora/  
   The corpus page describes a public-domain Dari corpus of approximately 82,000 words (2011). It is a text corpus, not an 82,000-entry dictionary. The repository now includes `scripts/extract_dari_corpus_candidates.py` for normalized token and 1–3-gram frequency extraction from a local UTF-8 or `.xz` corpus. Its output remains a review-only candidate bank; lemmatization, language identification, Iranian-Persian comparison and native-speaker review are still required.

3. **Wiktionary Persian/Dari-related lemmas**  
   The repository's existing `wiktionary_persian_dari_lemmas.csv` is a shared Persian lemma inventory with CC BY-SA 4.0 provenance. It must remain labelled as shared vocabulary and must not be relabelled wholesale as distinct Dari vocabulary.

4. **Glottolog — Dari (prs)**  
   https://glottolog.org/resource/languoid/id/dari1249  
   Useful for language identifiers and reference metadata. Use `prs` for Dari in compatible language metadata; distinguish it from generic Persian `fa` where a source provides that distinction.

5. **CeLCAR — Dari Phrasebook for Refugee Assistance (2021)**  
   https://celcar.indiana.edu/materials/phrasebooks2/dari_phrasebook_5x7.pdf  
   A 57-page themed phrasebook covering greetings, family, occupations, time, directions, health, food and daily activities. It is copyrighted by the Trustees of Indiana University; this project references short lexical facts and does not republish the phrasebook. Redistribution rights remain under review.

6. **Cambridge University Press — glossary of standard Persian/Farsi used in Afghanistan**  
   https://www.cambridge.org/core/services/aop-cambridge-core/content/view/24B77F1A734DC95BCB3BB0E846D02B8E/9781108838313gsy_xiii-xvii.pdf/glossary.pdf  
   A scholarly glossary with Afghan cultural, culinary, kinship, administrative and social vocabulary. The source is copyrighted; bulk reproduction is not assumed.

7. **International Assistance Mission (IAM) Dari materials**  
   https://www.iam-afghanistan.org/lcp/online-resources/  
   The organization states that its language-learning resources are licensed CC BY-NC-SA 4.0. Useful for future non-commercial research batches, subject to attribution, share-alike and compatibility review.


### Corpus resources for the 50,000-entry expansion

These resources are recorded for a future extraction and comparison phase. They have **not** been bulk-imported into the lexicon.

8. **Aim Foundation Dari Literature Corpus** — more than 700,000 Dari tokens, literary and non-fiction texts, distributed as TXT in a TAR.GZ archive. License: CC BY-NC 4.0. The provider page also lists an additional restriction for organizations with annual revenue above USD 1 million. Use only after checking those conditions and the intended project's non-commercial status.  
   https://mozilladatacollective.com/datasets/cmiq9ulwl004ao207pglxpszv

9. **Dari Literature Corpus by Anjuman e Adabi Nayestan** — approximately 1 million tokens across 25 files, UTF-8 text. License: CC BY-NC 4.0; proper acknowledgement of Anjuman e Adabi Nayestan is required and commercial redistribution is not allowed without permission.  
   https://mozilladatacollective.com/datasets/cmmdpikpq003imh077foix53d

10. **ASJP Database v21 — Dari wordlist** — CC BY 4.0. The ASJP page exposes a 100-concept list for doculect `DARI` (`prs`, Glottocode `dari1249`); 92 concepts have a form and 8 are missing. The ASJP page cites Beck & Beyer (2013), *A Sociolinguistic Assessment of the Darwazi Speech Variety in Afghanistan*. This release adds the 92 non-missing records to a **separate** candidate inventory, preserving their ASJP transcription exactly. They are not main lexicon entries because ASJP notation is not Persian-script spelling and the regional scope must not be generalized to all Afghanistan.  
    https://asjp.clld.org/languages/DARI  
    Data repository: https://github.com/lexibank/asjp

11. **DariCoref — Dari Dataset for Coreference Resolution (2020)** — a 7.27 MB archive whose documents are described as collected from Dari VOA and Azadi Radio and annotated for coreference. DepositOnce records the bundle as GNU GPL-3.0. The actual archive must be downloaded and inspected before candidate extraction; verify underlying article-text rights and preserve the dataset licence/attribution.  
    https://depositonce.tu-berlin.de/items/6998b4c9-02a7-4b19-ad79-bc664ec5f718

12. **RFE/RL Afghan Dari News Text Corpus (2000–2026)** — 212,870 articles and about 50.47 million tokens, released through Mozilla Data Collective. Licence: CC BY-NC-SA 4.0, with extra RFE/RL attribution and integrity conditions. Sale, advertising/endorsement use, and using the content to train AI systems are prohibited. The archive requires an MDC API key and acceptance of dataset terms. It has **not** been downloaded in this session. The new extractor below only performs deterministic frequency counting; it is not an AI-training pipeline.  
    https://mozilladatacollective.com/datasets/cmobui7g400cbmd07kmfe7oj4

13. **Uppsala Persian Corpus (UPC)** — approximately 2.7 million tokens with 31 part-of-speech tags, developed by Mojgan Seraji. Its project page lists the GNU General Public License. This can support the Iranian-Persian comparison side, subject to GPL and derivative-data review.  
    https://sites.google.com/view/mojganseraji-com/home/upc

14. **DariBERT v1.0 vocabulary** — the project describes 211 manually curated entries (207 unique Dari forms) in 24 categories and identifies its release as Apache-2.0. It is an experimental resource without a large independent evaluation benchmark. Treat it as a cross-checking candidate source; do not assume every mapping is a validated dialect contrast or that model quality proves dictionary quality.  
    https://huggingface.co/hahang/DariBERT

The two CC BY-NC literary corpora are valuable for non-commercial research candidate extraction, but their restrictions are not interchangeable with CC BY, Apache-2.0 or a commercial/open-data licence. Keep their source IDs, acknowledgements and licence conditions attached to every derived candidate. Do not mix them into a freely reusable release until the project's redistribution terms have been reviewed.


8. **DariBERT v1.0 — manually curated Dari–Persian training vocabulary**  
   https://huggingface.co/hahang/DariBERT  
   The model card reports 211 training rows and 207 unique Dari forms. It explicitly describes the model as experimental and states that it has no large independent held-out Dari evaluation. The repository declares Apache-2.0. This release adds 146 previously absent forms as source-attributed candidates only; they are not treated as verified regional contrasts. Verify dataset-specific rights and the underlying ParsBERT terms before redistribution.

### Facebook / Meta and TikTok

The project must **not** scrape behind login walls, bypass rate limits, collect private posts, or evade platform controls.

- **Meta Content Library / API:** https://developers.facebook.com/documentation/meta-content-library/  
  Controlled-access research tools for public Meta content. Applications are screened; API research takes place in Meta's Secure Research Environment. Public availability does not automatically grant redistribution rights.
- **TikTok Research Tools:** https://developers.tiktok.com/products/research-api/  
  Access is application-based and limited to qualifying researchers/organizations, approved non-commercial public-interest research, and required data-security/ethics safeguards. A developer account alone does not grant Research API permission.

The included social-candidate utility only aggregates text from a **lawfully obtained and approved research export** supplied by the researcher. It emits term counts and coarse date/platform aggregates; it does not persist post text, user names, account IDs, post IDs, URLs or quotations. Platform terms may further restrict even aggregate outputs, so the researcher must check the approval and export rules before running it or publishing results. The script does not connect to, scrape or automate either platform.

## Data schema

| Field | Description |
|---|---|
| `entry_id` | Stable dataset identifier |
| `dari_term` | Headword or multiword expression |
| `transliteration` | Optional Latin transliteration |
| `iranian_persian_equivalent` | Most useful Iranian Persian equivalent(s) |
| `meaning_fa` / `meaning_en` | Meaning notes in Persian and English |
| `domain` | Semantic/domain label |
| `contrast_type` | Lexical substitution, semantic shift, register, administrative term, etc. |
| `dialect_scope` | Region/register to which the evidence applies |
| `usage_note_fa` / `usage_note_en` | Context and caveats |
| `source_ids` | Traceable source identifier(s) |
| `confidence` | `high` or `medium` |
| `review_status` | `source_documented` or `editorial_seed_pending_native_review` |
| `last_reviewed` | Snapshot/review date |

## Quality gates before expansion

1. Unicode normalization (NFC), normalize Arabic yeh/kaf to Persian ی/ک, preserve original spellings as variants.
2. De-duplicate normalized headwords without merging distinct senses.
3. Tag dialect, subregion, register, part of speech and semantic domain.
4. Keep corpus frequency separate from dictionary validity.
5. Require source traceability for every high-confidence item.
6. Have at least two independent native-speaker reviews for disputed/region-specific entries.
7. Keep a changelog and publish checksums for every released data snapshot.
8. Do not publish raw social-media content or personal identifiers.

## Reproducibility

Validate the seed dataset:

```bash
python scripts/validate_dari_iranian_lexicon.py
```


Extract candidate unigrams, bigrams and trigrams from the public-domain VOA corpus after downloading the compressed text file:

```bash
python scripts/extract_dari_corpus_candidates.py \
  --input voa_dari_2011.txt.xz \
  --output voa_dari_candidates.csv \
  --minimum-frequency 2 \
  --minimum-document-frequency 2 \
  --max-ngram 3 \
  --document-mode paragraph
```

The CSV reports token frequency and document frequency separately. It does not create lexicon entries or infer Dari-vs-Iranian differences. Do not add its output directly to the release; first normalize, de-duplicate, identify language/register, compare senses, record provenance and obtain native-speaker review.



Extract review-only candidates from a local corpus archive (ZIP, TAR/TAR.GZ, UTF-8 text, .xz/.gz or MMAX-style XML). The script compares results with the existing lexicon and the shared Persian/Dari Wiktionary control list; it outputs only token and document frequencies, never raw article text:

```bash
python scripts/extract_dari_archive_candidates.py \\
  --input DariCoref.zip \\
  --output daricoref_candidates.csv \\
  --source-id SRC-DARICOREF-2020 \\
  --minimum-frequency 3 \\
  --minimum-document-frequency 2 \\
  --max-ngram 3 \\
  --existing-lexicon-csv data/processed/languages/dari_iranian_persian_lexicon.csv \\
  --shared-reference-csv data/raw/languages/wiktionary_persian_dari_lemmas.csv \\
  --shared-column lemma
```

For the RFE/RL archive, first obtain authorised access through Mozilla Data Collective, accept the dataset terms, and store the API key only in a local environment variable. Do not use the corpus for model training. The frequency-only extraction command is the same; set `--source-id SRC-RFERL-AFGHAN-DARI-NEWS-2026` and retain the licence restrictions with the output.

Aggregate lexical candidates from an approved local research export (CSV columns: `platform`, `created_at`, `text`):

```bash
python scripts/aggregate_social_lexicon_candidates.py \
  --input approved_research_export.csv \
  --output social_lexicon_candidates.csv \
  --minimum-frequency 3
```

The candidate output is **not** an approved dictionary. Review and enrich it before merging any term into the published lexicon.


## Topic classification (release 0.4.0)

Every entry now carries `category_id`, `category_fa` and `category_en` alongside the finer semantic `domain`. All records are assigned to one of 18 primary reader-facing sections: food and drinks; daily conversation and feelings; family and kinship; home and household; clothing and personal items; transport and travel; education and study; health and medicine; government, law and documents; work, business and money; media and technology; places and geography; culture, arts and leisure; social relations and customs; time and calendar; descriptions, adjectives and adverbs; verbs and actions; and general/function words.

The explorer displays clickable category cards and live entry counts. Category, semantic-domain, search and review-status filters work together. The original `domain` is preserved as the more precise linguistic subcategory. Counts are computed from records rather than hard-coded.


## Release 0.5.0 candidate expansion

The 63 new records were referenced to the CeLCAR Dari Phrasebook and Cambridge's Afghan-Persian glossary. They cover kinship, education, occupations, municipal administration, places and services, health, household and food vocabulary, colloquial expressions, time, and all 12 Afghan Solar Hijri month names. All 63 are marked `editorial_seed_pending_native_review`; inclusion in a reference does not by itself prove a form is exclusive to Afghanistan or that the proposed Iranian equivalent is exact. The dataset remains `REVIEW-REQUIRED` for redistribution/licensing.


## Release 0.6.0 candidate expansion

This release imports 146 previously absent forms from the DariBERT v1.0 vocabulary list. The source list has inconsistencies and some overly broad or doubtful mappings; each imported row therefore includes a caveat and remains `editorial_seed_pending_native_review`. Normalized duplicates were excluded. A candidate's presence in a manually curated ML training list does not establish regional exclusivity, frequency, or an exact Iranian equivalent.


## Release 0.7.0: separate ASJP inventory and archive extraction

The release includes `data/processed/languages/darwazi_asjp_candidates.csv` and a matching copy under `docs/data/`. It contains 92 non-missing ASJP forms from a 100-concept Dari wordlist; 8 concepts have no recorded form. Each row preserves the source's ASJP notation, leaves Persian-script spelling and Iranian equivalent blank, and is flagged for transcription and native-speaker review. This inventory is not counted in the 441 main lexicon entries.

The new `scripts/extract_dari_archive_candidates.py` supports local ZIP/TAR/TAR.GZ archives, directories, UTF-8 text, .xz/.gz and MMAX-style XML. It flags exact matches to the main lexicon and to a shared Persian/Dari reference list. It does not generate translations, train models, or store source article text. Candidate outputs must be reviewed before any merge into the published lexicon.


## 2026-12-24: first reproducible public-domain corpus pipeline

The next acquisition stage uses the **VOA Dari corpus (2011)** listed by Jon Dehdari as an approximately 82,000-word public-domain corpus. The landing page links the compressed source file directly:
https://jon.dehdari.org/corpora/voa_dari_2011.txt.xz

The repository now provides the script **scripts/run_dari_voa_candidate_pipeline.py** and the GitHub Actions workflow **Dari VOA public-domain corpus candidates**. The workflow downloads the source on a GitHub-hosted runner, verifies XZ integrity, selects paragraph/line/file analysis units from the text structure, and runs the archive-aware extractor against:
- the published Dari–Iranian Persian lexicon (exact normalized-form control);
- the shared Persian/Dari Wiktionary lemma list (shared-vocabulary control).

Only the review-only candidate CSV and a provenance/statistics JSON are uploaded as a workflow artifact. The raw corpus is not committed, displayed in logs, or included in the artifact. The candidate bank is not merged into the 441-entry main lexicon. Its frequency counts show usage in this particular 2011 corpus, not lexical validity, Afghan-wide frequency, or a Dari-vs-Iranian contrast. The corpus page's public-domain statement is recorded as source metadata; downstream redistribution should still preserve attribution and check applicable jurisdictional requirements.

To reproduce locally:

    curl -L --fail https://jon.dehdari.org/corpora/voa_dari_2011.txt.xz -o voa_dari_2011.txt.xz
    python scripts/run_dari_voa_candidate_pipeline.py --input voa_dari_2011.txt.xz --output dari_voa_2011_candidates.csv --stats-output dari_voa_2011_stats.json

The same pipeline can be started from the repository's Actions tab. Its artifact is a research candidate bank only; require normalization, duplicate/sense review, comparison with Iranian Persian, regional tagging, source checking, and native-speaker review before promoting any record.

# Afghanistan Open Datasets & Database | دیتاست و پایگاه داده افغانستان | د افغانستان پرانیستي ډیټاسیټونه

[![Live Dashboard](https://img.shields.io/badge/Explore-Live%20Afghanistan%20Data-10b981?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/)
[![Database](https://img.shields.io/badge/Database-SQLite%20%2B%20DuckDB-2563eb?style=flat-square)](https://github.com/sadat113/awesome-afghanistan-datasets)
[![Datasets](https://img.shields.io/badge/Catalogue-191%20datasets-0d9488?style=flat-square)](https://sadat113.github.io/awesome-afghanistan-datasets/catalogue/)

**Afghanistan Open Datasets** is a research-oriented open-data catalogue and normalized relational database for Afghanistan (ISO 3166-1 alpha-3: `AFG`). It brings together documented datasets, statistical observations, provincial and district geography, GIS resources, climate, economy, health, education, culture, history, and Dari/Pashto language resources. The project provides SQLite and DuckDB database files, a Python SDK, a REST API, and a bilingual research website. Dataset availability, coverage, provenance, and reuse conditions vary by source; consult the catalogue and licensing notes before reuse.

**دری / فارسی:** این پروژه یک مرجع پژوهشی برای دیتاست افغانستان و داده‌های باز کشور است. در آن می‌توانید مجموعه‌داده‌های آماری، اطلاعات ۳۴ ولایت، نقشه‌های GIS و داده‌های جغرافیایی، آمار اقتصادی، داده‌های زلزله، اقلیم، صحت، آموزش، تاریخ و میراث فرهنگی را جست‌وجو کنید. ساختار پایگاه داده بر SQLite و DuckDB استوار است و ابزارهای Python SDK و REST API نیز برای تحلیل و استفاده برنامه‌نویسی فراهم شده‌اند. اطلاعات منبع، روش گردآوری، وضعیت تأیید و مجوز هر مجموعه‌داده باید جداگانه بررسی شود؛ همه داده‌ها الزاماً مجوز یکسان یا فایل قابل دانلود ندارند.

**پښتو:** دا پروژه د افغانستان د پرانیستو معلوماتو او څېړنیزو ډیټاسیټونو یو منظم کتلاګ او اړوند ډیټابېس دی. په دې سرچینه کې د افغانستان د ۳۴ ولایتونو جغرافیایي معلومات، GIS نقشې، اقتصادي احصایې، د زلزلو معلومات، اقلیم، روغتیا، ښوونه او روزنه، تاریخ، کلتوري میراث او د دري او پښتو ژبو سرچینې موندل کېدای شي. ډیټابېس د SQLite او DuckDB پر بنسټ دی او د Python SDK او REST API له لارې د پروګرامونو په مرسته هم کارول کېدای شي. د هرې سرچینې جواز، د معلوماتو د راټولولو طریقه او د معلوماتو د لاسرسي حالت باید جلا وکتل شي.

## Project overview

| Item | Current repository snapshot |
|---|---|
| Geographic scope | Afghanistan (AFG), including 34 provinces |
| Database | SQLite and DuckDB 2.0 |
| Relational schema | 36 user tables + 6 analytical views |
| Catalogue | 191 documented dataset records |
| Typed observations | 64,839 |
| Research domains | 6 |
| Language resources | Dari/Persian and Pashto, alongside English documentation |
| Interfaces | Bilingual GitHub Pages explorer, REST API, Python SDK |
| Data formats | SQLite, DuckDB, CSV, JSON and GeoJSON (availability varies by dataset) |
| Code and documentation licence | MIT; underlying datasets retain source-specific terms |
| Live catalogue | [Open the Afghanistan data explorer](https://sadat113.github.io/awesome-afghanistan-datasets/) |

> **Counting and licensing note:** the figures above describe the v5.0.0 repository snapshot documented below. The database has 36 user tables and 6 views; views are not additional tables. The catalogue's 191 records are not all locally downloadable datasets. Never assume that the repository's MIT code licence applies to third-party data.

## Data dictionary and API documentation

- [Complete data dictionary: all 36 tables, 6 views, row counts, primary/foreign keys and column definitions](docs/data-dictionary.md)
- [Machine-readable database catalogue](metadata/database_catalog.json) · [JSON Schema](metadata/database_catalog.schema.json)
- [Static REST API manifest](docs/api/v1/index.json) · [OpenAPI specification](docs/api/v1/openapi.json)
- [REST API, Python SDK, SQLite and DuckDB usage guide](docs/api-and-sdk.md)

The data dictionary is generated from the checked-in SQLite database. Its table counts and keys are introspected from the actual database snapshot. Views are listed separately because their result row counts are query-dependent. Table-level source notes are guidance; use the dataset and provenance records for specific publisher and licence terms.

## Quick start

### Published REST API (no API key)

```bash
curl --fail --silent \
  "https://sadat113.github.io/awesome-afghanistan-datasets/api/v1/provinces.json" \
  | python -m json.tool
```

The static API returns a JSON envelope with `count` and `data`. Its complete endpoint list is in [docs/api/v1/index.json](docs/api/v1/index.json).

### Python SDK

```bash
git clone https://github.com/sadat113/awesome-afghanistan-datasets.git
cd awesome-afghanistan-datasets
python -m pip install -e .
python -m afgdata stats
```

```python
from afgdata import AFGDatabase

with AFGDatabase() as db:
    print(db.stats())
    print(db.provinces(search="Kabul"))
    print(db.query("SELECT COUNT(*) AS n FROM observations"))
```

### SQLite and DuckDB

```python
import sqlite3

with sqlite3.connect("database/afghanistan_datasets.sqlite") as conn:
    print(conn.execute("SELECT COUNT(*) FROM datasets").fetchone()[0])
```

```bash
python -m pip install duckdb
```

```python
import duckdb

with duckdb.connect("database/afghanistan_datasets.duckdb", read_only=True) as conn:
    print(conn.execute("SELECT * FROM v_province_profile LIMIT 5").fetchall())
```

### Self-hosted FastAPI

```bash
python -m pip install -r api/requirements.txt
uvicorn api.server:app --host 127.0.0.1 --port 8000
```

Swagger UI is available at `http://127.0.0.1:8000/docs`. The self-hosted FastAPI routes are distinct from the static JSON endpoints. See [docs/api-and-sdk.md](docs/api-and-sdk.md) for examples and route details.

---

## Citation
See [CITATION.cff](CITATION.cff) for BibTeX / APA citation metadata.


## Interdisciplinary Research Hub

The bilingual [Interdisciplinary Research Hub](https://sadat113.github.io/awesome-afghanistan-datasets/research.html) helps students and researchers discover catalogue records by 12 academic fields, filter by verification and file availability, inspect dataset profiles and sample previews, and start reproducible research projects. Discipline mappings are discovery aids: always review each dataset's provenance, methods, licence and limitations.


## Curated research sources

The bilingual Research Hub links selected sources for law and justice (Ministry of Justice, FAOLEX, ILO NATLEX), political science (World Bank WGI 2026 and V-Dem v16), education (UNESCO UIS), labour statistics (ILOSTAT) and geospatial land-cover research (ICIMOD NLCMS). These are external sources, not locally mirrored datasets. Review document-level rights, source methodology and access requirements before reuse.


## Dari–Iranian Persian Lexicon

The **Dari–Iranian Persian Lexicon** is a searchable, bilingual starter resource for documented vocabulary and semantic differences between Afghan Dari/Persian varieties and common Iranian Persian equivalents.

- [Open the lexicon explorer](https://sadat113.github.io/awesome-afghanistan-datasets/dari-lexicon.html)
- [CSV data](data/processed/languages/dari_iranian_persian_lexicon.csv)
- [Separate ASJP Dari candidate inventory (92 transcribed forms)](data/processed/languages/darwazi_asjp_candidates.csv)

- [Methodology, provenance and 50,000-entry expansion plan](docs/dari-lexicon-methodology.md)

Release 0.7.0 contains **441 main lexicon entries**: 75 source-documented entries and 366 candidates pending native-speaker review. It also publishes a separate **92-form ASJP candidate inventory** from a 100-concept Dari wordlist (8 concepts have no recorded form). The ASJP transcriptions are preserved as-is and are not counted as main lexicon entries because they need Persian-script transcription and regional review. The corpus archive extractor can process local ZIP/TAR.GZ, UTF-8, .xz/.gz and MMAX XML files without exporting raw source text. The dataset remains a seed lexicon, not a completed 50,000-entry dictionary.



### Topic sections

Release 0.7.0 retains 18 topic sections and organizes all entries into **18 topic sections**, including food and drinks, daily conversations, family, home, clothing, transport, education, health, government and law, work and money, media and technology, geography, culture and leisure, social customs, time, descriptions, verbs and general vocabulary. The explorer shows each section's count and supports topic filtering while retaining the finer semantic `domain` filter.

## Repository topics and discovery keywords | کلیدواژه‌های مرتبط با مخزن

This section lists only subjects represented in the Afghanistan data catalogue and technologies or formats used by the repository. It is not a claim that every topic has a separate downloadable dataset. Check each catalogue record for its source, coverage, availability and licence.

این بخش تنها حوزه‌هایی را نام می‌برد که در فهرست داده‌های افغانستان بازتاب دارند و فناوری‌ها یا قالب‌هایی را که در خود مخزن به‌کار رفته‌اند. درج یک موضوع به معنای موجودبودن یک فایل جداگانه و قابل‌دانلود برای آن نیست. برای آگاهی از منبع، پوشش، دسترسی و مجوز، صفحهٔ هر مجموعه‌داده را جداگانه بررسی کنید.

| English topic / technology | دری |
|---|---|
| `afghanistan` | افغانستان |
| `climate-data` | داده‌های اقلیمی افغانستان |
| `dari` | زبان دری |
| `datasets` | مجموعه‌داده‌ها |
| `duckdb` | پایگاه داده DuckDB |
| `earthquakes` | داده‌های زمین‌لرزه |
| `fastapi` | چارچوب FastAPI برای API پروژه |
| `geojson` | قالب دادهٔ جغرافیایی GeoJSON |
| `geospatial` | داده‌های مکانی و جغرافیایی |
| `macroeconomics` | داده‌های اقتصاد کلان |
| `nlp` | پردازش زبان طبیعی |
| `open-data` | داده‌های باز |
| `pashto` | زبان پشتو |
| `python-sdk` | کیت توسعهٔ پایتون پروژه |
| `rest-api` | رابط برنامه‌نویسی REST |
| `sqlite` | پایگاه داده SQLite |
| `wasm` | فناوری WebAssembly برای محیط SQL مرورگر |

### English discovery description

Afghanistan open datasets and database; climate and earthquake data; macroeconomic and geospatial data; GeoJSON; Dari and Pashto language resources; natural language processing; open data; SQLite and DuckDB; and the repository's Python SDK, REST API, FastAPI service and WebAssembly SQL playground.

### توضیح معرفی و جست‌وجو به زبان دری

مجموعه‌داده‌ها و پایگاه دادهٔ افغانستان؛ داده‌های اقلیمی و زمین‌لرزه؛ داده‌های اقتصاد کلان و جغرافیایی؛ قالب GeoJSON؛ منابع زبان‌های دری و پشتو؛ پردازش زبان طبیعی؛ داده‌های باز؛ پایگاه‌های دادهٔ SQLite و DuckDB؛ و ابزارهای واقعی همین مخزن شامل کیت توسعهٔ پایتون، رابط برنامه‌نویسی REST، سرویس FastAPI و محیط اجرای SQL مبتنی بر WebAssembly.

> **Scope note / یادداشت دامنه:** The removed labels `ai-datasets`, `awesome-list` and `data-engineering` were too broad to describe the repository's documented data coverage. This section intentionally avoids those claims. / برچسب‌های `ai-datasets`، `awesome-list` و `data-engineering` به دلیل گستردگی یا نبود ارتباط روشن با پوشش مستند داده‌ها حذف شدند و در این معرفی به‌کار نمی‌روند.

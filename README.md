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


## Afghanistan culture and history datasets | دیتاست‌های فرهنگ و تاریخ افغانستان

Explore the catalogue's Afghanistan-related culture, history, literature and heritage resources. The culture page presents people, historical references and heritage records; it should be read alongside the source and licence details for each record.

برای دیدن منابع مرتبط با فرهنگ، تاریخ، ادبیات و میراث افغانستان، صفحهٔ فرهنگ را ببینید. این صفحه چهره‌ها، منابع تاریخی و رکوردهای میراث فرهنگی را گردآوری می‌کند؛ منبع و مجوز هر رکورد باید جداگانه بررسی شود.

- [Dari culture and history data page | صفحهٔ دری داده‌های فرهنگ و تاریخ](https://sadat113.github.io/awesome-afghanistan-datasets/culture/)
- [English culture and history data page](https://sadat113.github.io/awesome-afghanistan-datasets/en/culture/)

## Dari–Iranian Persian Lexicon

The **Dari–Iranian Persian Lexicon** is a searchable, bilingual starter resource for documented vocabulary and semantic differences between Afghan Dari/Persian varieties and common Iranian Persian equivalents.

- [Open the lexicon explorer](https://sadat113.github.io/awesome-afghanistan-datasets/dari-lexicon.html)
- [CSV data](data/processed/languages/dari_iranian_persian_lexicon.csv)
- [Separate ASJP Dari candidate inventory (92 transcribed forms)](data/processed/languages/darwazi_asjp_candidates.csv)

- [Methodology, provenance and 50,000-entry expansion plan](docs/dari-lexicon-methodology.md)

Release 0.7.0 contains **441 main lexicon entries**: 75 source-documented entries and 366 candidates pending native-speaker review. It also publishes a separate **92-form ASJP candidate inventory** from a 100-concept Dari wordlist (8 concepts have no recorded form). The ASJP transcriptions are preserved as-is and are not counted as main lexicon entries because they need Persian-script transcription and regional review. The corpus archive extractor can process local ZIP/TAR.GZ, UTF-8, .xz/.gz and MMAX XML files without exporting raw source text. The dataset remains a seed lexicon, not a completed 50,000-entry dictionary.



### Topic sections

Release 0.7.0 retains 18 topic sections and organizes all entries into **18 topic sections**, including food and drinks, daily conversations, family, home, clothing, transport, education, health, government and law, work and money, media and technology, geography, culture and leisure, social customs, time, descriptions, verbs and general vocabulary. The explorer shows each section's count and supports topic filtering while retaining the finer semantic `domain` filter.

## Search keywords and repository topics | کلیدواژه‌های جست‌وجو و موضوعات مخزن

These search phrases describe the Afghanistan database, its documented dataset catalogue, Afghanistan-focused data domains, and the language resources actually included in the repository. They are intentionally written as meaningful search phrases rather than a list of unrelated software names. A catalogue entry does not necessarily mean that the underlying source file is hosted in this repository; check its availability, provenance and licence.

این عبارت‌ها برای معرفی و جست‌وجوی دیتابیس افغانستان، فهرست مجموعه‌داده‌های مستند، حوزه‌های اطلاعاتی مربوط به افغانستان و منابع زبانی موجود در مخزن نوشته شده‌اند. عبارت‌ها عمداً به شکل کلیدواژه‌های معنادار و چندواژه‌ای آمده‌اند، نه فهرستی از نام ابزارهای نامرتبط. ثبت یک منبع در فهرست لزوماً به معنای میزبانی فایل اصلی آن در همین مخزن نیست؛ وضعیت دسترسی، منبع و مجوز هر مورد را جداگانه بررسی کنید.

| English search phrase | عبارت جست‌وجو به زبان دری |
|---|---|
| Afghanistan database | دیتابیس افغانستان |
| Comprehensive Afghanistan data catalogue | کاتالوگ جامع داده‌های افغانستان |
| Afghanistan datasets | دیتاست‌های افغانستان |
| Afghanistan open data | داده‌های باز افغانستان |
| Afghanistan statistics datasets | مجموعه‌داده‌های آماری افغانستان |
| Afghanistan 34 provinces data | داده‌های ۳۴ ولایت افغانستان |
| Afghanistan geospatial data | داده‌های مکانی و جغرافیایی افغانستان |
| Afghanistan GIS datasets | دیتاست‌های GIS افغانستان |
| Afghanistan climate data | داده‌های اقلیمی افغانستان |
| Afghanistan earthquake data | داده‌های زمین‌لرزه افغانستان |
| Afghanistan macroeconomic data | داده‌های اقتصاد کلان افغانستان |
| Afghanistan health datasets | مجموعه‌داده‌های صحت افغانستان |
| Afghanistan education datasets | مجموعه‌داده‌های آموزشی افغانستان |
| Afghanistan culture and history data | داده‌های فرهنگ و تاریخ افغانستان |
| Afghanistan Dari language dataset | دیتاست زبان دری افغانستان |
| Dari–Iranian Persian lexicon | واژه‌نامه دری و فارسی ایران |
| Pashto language resources | منابع زبان پشتو |
| Dari NLP language data | داده‌های زبان دری برای پردازش زبان طبیعی |
| Afghanistan data API | رابط برنامه‌نویسی داده‌های افغانستان |
| Afghanistan SQLite and DuckDB database | دیتابیس افغانستان بر پایه SQLite و DuckDB |

### English description for search

Afghanistan database and data catalogue; Afghanistan datasets and open data; statistics for Afghanistan's 34 provinces; Afghanistan GIS and geospatial data; climate, earthquake and macroeconomic data; health, education, culture and history data; Dari language dataset and Dari–Iranian Persian lexicon; Pashto language resources; Dari NLP language data; and the Afghanistan data API with SQLite and DuckDB support.

### توضیحات دری برای جست‌وجو

دیتابیس و کاتالوگ داده‌های افغانستان؛ دیتاست‌ها و داده‌های باز افغانستان؛ آمار و اطلاعات ۳۴ ولایت؛ داده‌های GIS و جغرافیایی؛ داده‌های اقلیمی، زمین‌لرزه و اقتصاد کلان؛ داده‌های صحت، آموزش، فرهنگ و تاریخ؛ دیتاست زبان دری و واژه‌نامه دری و فارسی ایران؛ منابع زبان پشتو؛ داده‌های زبان دری برای پردازش زبان طبیعی؛ و رابط برنامه‌نویسی داده‌های افغانستان با پشتیبانی SQLite و DuckDB.

### GitHub topic slugs | شکل قابل ثبت در Topics گیت‌هاب

GitHub Topics must use lowercase English letters, numbers and hyphens, contain no more than 50 characters each, and a repository can have at most 20 topics. Persian/Dari phrases are documented above for readers and search engines; the GitHub Topics field itself requires URL-safe slugs.

موضوعات GitHub باید با حروف کوچک انگلیسی، اعداد و خط تیره نوشته شوند؛ هر موضوع حداکثر ۵۰ نویسه دارد و برای هر مخزن حداکثر ۲۰ موضوع می‌توان ثبت کرد. عبارت‌های دری برای خوانندگان و جست‌وجوی محتوای مخزن در بالا آمده‌اند؛ بخش Topics گیت‌هاب به شکل لاتینِ قابل استفاده در نشانی نیاز دارد.

```text
afghanistan-database
afghanistan-data-catalog
afghanistan-datasets
afghanistan-open-data
afghanistan-statistics
afghanistan-provinces-data
afghanistan-geospatial-data
afghanistan-gis-data
afghanistan-climate-data
afghanistan-earthquake-data
afghanistan-macroeconomic-data
afghanistan-health-data
afghanistan-education-data
afghanistan-culture-data
afghanistan-history-data
dari-language-dataset
dari-persian-lexicon
pashto-language-data
dari-nlp-data
afghanistan-data-api
```

> **Accuracy note / یادداشت دقت:** The project contains Dari language and NLP-related resources, but this repository should not be described as a complete, verified training corpus for every AI model. The wording above refers to Dari NLP resources and research use, not a guarantee of model-training readiness. / این پروژه منابع زبانی دری و داده‌های مرتبط با پردازش زبان طبیعی دارد؛ اما نباید آن را پیکرهٔ کامل و تأییدشده برای آموزش هر نوع مدل هوش مصنوعی معرفی کرد. عبارت‌های بالا به منابع دری برای پژوهش و پردازش زبان طبیعی اشاره دارند، نه تضمین آمادگی برای آموزش مدل.

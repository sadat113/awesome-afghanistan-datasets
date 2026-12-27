# Afghanistan API and Python SDK

This guide distinguishes the **published static JSON API** from the **self-hosted FastAPI server**. They are separate interfaces and use different routes.

## 1. Published static REST JSON API

The static API is published through GitHub Pages and requires no API key:

```bash
BASE_URL="https://sadat113.github.io/awesome-afghanistan-datasets/api/v1"
curl --fail --silent "$BASE_URL/provinces.json"
```

Pretty-print the response:

```bash
curl --fail --silent \
  "https://sadat113.github.io/awesome-afghanistan-datasets/api/v1/provinces.json" \
  | python -m json.tool
```

The response envelope contains a `count` and a `data` array. The following is an abbreviated example from the published provinces payload:

```json
{
  "count": 34,
  "data": [
    {
      "pcode": "AF-BDN",
      "province_en": "Badakhshan",
      "province_fa": "بدخشان",
      "province_ps": "بدخشان"
    }
  ]
}
```

### Published endpoints

| File | Contents |
|---|---|
| `provinces.json` | 34 provinces, multilingual names, P-codes and province-level indicators |
| `districts.json` | 398 ADM2 districts and geoBoundaries P-codes |
| `airports.json` | 81 airports and airfields |
| `health_facilities.json` | 641 mapped health facilities |
| `education_facilities.json` | 3,456 mapped schools and education facilities |
| `earthquakes_major.json` | USGS earthquake records with magnitude at least 5.0 |
| `macro_latest.json` | Latest available macroeconomic and demographic indicators |
| `climate_warming.json` | NASA POWER province-level climate comparison |
| `food_prices_trends.json` | WFP annual food-price trends |
| `datasets.json` | 191 catalogue records and their source/licence/verification metadata |

The authoritative endpoint manifest, current record counts and SHA-256 values are in [api/v1/index.json](./api/v1/index.json). The interface contract is in [api/v1/openapi.json](./api/v1/openapi.json). Counts describe the manifest snapshot and may change after a data refresh.

## 2. Install and use the Python SDK

The SDK is included in this repository and is not documented here as a PyPI package. Clone the repository to obtain the matching SQLite database, then install the project in editable mode:

```bash
git clone https://github.com/sadat113/awesome-afghanistan-datasets.git
cd awesome-afghanistan-datasets
python -m pip install -e .
python -m afgdata stats
```

Query the database using the standard-library-backed SDK:

```python
from afgdata import AFGDatabase

with AFGDatabase() as db:
    print(db.stats())

    for province in db.provinces(search="Kabul"):
        print(province["province_en"], province["pcode"])

    sample = db.query(
        "SELECT dataset_id, value_numeric, unit, observation_status "
        "FROM observations LIMIT 5"
    )
    print(sample)
```

The SDK opens the repository's `database/afghanistan_datasets.sqlite` in read-only mode by default. You can pass another SQLite file path to `AFGDatabase(path)`. Optional DataFrame conversion requires pandas:

```bash
python -m pip install ".[pandas]"
```

## 3. Read the database with Python's sqlite3

```python
import sqlite3

connection = sqlite3.connect("database/afghanistan_datasets.sqlite")
connection.row_factory = sqlite3.Row
try:
    rows = connection.execute(
        "SELECT pcode, name_en, name_fa, name_ps "
        "FROM administrative_units "
        "WHERE admin_level = 1 "
        "ORDER BY name_en"
    ).fetchall()
    for row in rows:
        print(dict(row))
finally:
    connection.close()
```

## 4. Read the DuckDB mirror

Install DuckDB separately; it is an optional dependency and is not required by the core SQLite SDK:

```bash
python -m pip install duckdb
```

```python
import duckdb

connection = duckdb.connect(
    "database/afghanistan_datasets.duckdb",
    read_only=True
)
try:
    result = connection.execute(
        "SELECT province_en, health_facilities, education_facilities "
        "FROM v_province_profile ORDER BY province_en LIMIT 5"
    ).fetchall()
    print(result)
finally:
    connection.close()
```

## 5. Self-host the FastAPI server

The self-hosted server wraps the SDK and exposes interactive documentation. It is not the same service as the static JSON API above.

```bash
python -m pip install -r api/requirements.txt
uvicorn api.server:app --host 127.0.0.1 --port 8000
```

Then open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health check: `http://127.0.0.1:8000/health`

Main server routes include `/v1/provinces`, `/v1/districts`, `/v1/nearest`, `/v1/places/search`, `/v1/earthquakes`, `/v1/macro`, `/v1/climate/{province}`, `/v1/food-prices`, `/v1/culture/notables` and `/v1/nlp`. Use the Swagger UI for parameter constraints and response details.

## 6. Licensing and provenance

The API and SDK code are covered by the repository's code licence. Underlying datasets do **not** inherit a blanket MIT data licence. Review each dataset's publisher, provenance, source licence, redistribution status and limitations in the catalogue before downloading, redistributing or using it in a publication.

See the [licensing page](./licensing.html), [dataset catalogue](./api/v1/datasets.json), and [database data dictionary](./data-dictionary.md).

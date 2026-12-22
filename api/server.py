#!/usr/bin/env python3
"""
Awesome Afghanistan Datasets v5.0.0 — Self-Hostable Production FastAPI REST Server

Run locally:
    pip install -r api/requirements.txt
    uvicorn api.server:app --reload --port 8000

Interactive Swagger UI: http://localhost:8000/docs
ReDoc Documentation:    http://localhost:8000/redoc
"""
from __future__ import annotations

import os
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from afgdata import AFGDatabase

app = FastAPI(
    title="Awesome Afghanistan Datasets — Enterprise REST API",
    version="5.0.0",
    description=(
        "Production REST API over the normalized 36-table, 6-view Afghanistan Open Database "
        "(191 datasets, 64,839 observations, 34 provinces, 398 districts, 47,050 gazetteer places, "
        "10,393 USGS earthquakes, 4,097 health & education facilities, 81 airports, "
        "IMF/WDI/WPP macroeconomics, 34-province NASA POWER climate, WFP food prices, culture & Dari/Pashto NLP)."
    ),
    license_info={"name": "MIT (Code & API)"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

_DB_PATH = os.environ.get("AFGDATA_DB_PATH")
db = AFGDatabase(_DB_PATH)


@app.get("/health", tags=["System"])
def health() -> dict[str, Any]:
    return {"status": "ok", "version": "5.0.0", "counts": db.stats()}


@app.get("/v1/provinces", tags=["Geography"])
def get_provinces(search: str | None = Query(None, description="Filter by EN, Dari, Pashto name or P-code")) -> dict[str, Any]:
    rows = db.provinces(search=search)
    return {"count": len(rows), "data": rows}


@app.get("/v1/districts", tags=["Geography"])
def get_districts(
    search: str | None = Query(None, description="Filter by district name or P-code"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
) -> dict[str, Any]:
    all_rows = db.districts(search=search)
    sliced = all_rows[offset : offset + limit]
    return {"total": len(all_rows), "count": len(sliced), "offset": offset, "data": sliced}


@app.get("/v1/nearest", tags=["Geospatial"])
def get_nearest_facilities(
    lat: float = Query(..., ge=28.0, le=40.0, description="Latitude (WGS84)"),
    lon: float = Query(..., ge=59.0, le=76.0, description="Longitude (WGS84)"),
    kind: str = Query("health", pattern="^(health|education|airport)$"),
    limit: int = Query(10, ge=1, le=100),
    max_km: float | None = Query(None, gt=0, description="Optional maximum radius in km"),
) -> dict[str, Any]:
    rows = db.nearest_facilities(lat=lat, lon=lon, kind=kind, limit=limit, max_km=max_km)
    return {"query": {"lat": lat, "lon": lon, "kind": kind, "max_km": max_km}, "count": len(rows), "data": rows}


@app.get("/v1/places/search", tags=["Geography"])
def search_places(
    q: str = Query(..., min_length=2, description="Place name query (47,050+ GeoNames records)"),
    feature_class: str | None = Query(None, description="GeoNames class: P (populated), A (admin), H (water), T (terrain)"),
    limit: int = Query(25, ge=1, le=200),
) -> dict[str, Any]:
    rows = db.search_places(query=q, feature_class=feature_class, limit=limit)
    return {"count": len(rows), "data": rows}


@app.get("/v1/earthquakes", tags=["Hazards"])
def get_earthquakes(
    province: str | None = Query(None),
    min_mag: float = Query(4.5, ge=4.0, le=9.5),
    year_from: int | None = Query(None, ge=1900, le=2026),
    year_to: int | None = Query(None, ge=1900, le=2026),
    limit: int = Query(100, ge=1, le=1000),
) -> dict[str, Any]:
    rows = db.earthquakes(province=province, min_mag=min_mag, year_from=year_from, year_to=year_to, limit=limit)
    return {"count": len(rows), "data": rows}


@app.get("/v1/macro", tags=["Economy & Demographics"])
def get_macro(
    q: str | None = Query(None, description="Indicator name or code search"),
    dataset_id: str | None = Query(None, description="e.g. AFG-06-IMF-WEO-OCT2026, AFG-06-WDI-001, AFG-06-WPP24-001"),
    status: str | None = Query(None, description="actual, estimate, projection, reported"),
    limit: int = Query(100, ge=1, le=500),
) -> dict[str, Any]:
    rows = db.macro(indicator_query=q, dataset_id=dataset_id, status=status, limit=limit)
    return {"count": len(rows), "data": rows}


@app.get("/v1/climate/{province}", tags=["Climate & Agriculture"])
def get_climate(
    province: str,
    param: str = Query("T2M", pattern="^(T2M|PRECTOTCORR|RH2M)$"),
    year_from: int = Query(1981, ge=1981, le=2025),
    year_to: int = Query(2025, ge=1981, le=2025),
) -> dict[str, Any]:
    rows = db.climate(province=province, param=param, year_from=year_from, year_to=year_to)
    if not rows:
        raise HTTPException(status_code=404, detail=f"No climate records found for province '{province}'")
    return {"province": province, "param": param, "count": len(rows), "data": rows}


@app.get("/v1/food-prices", tags=["Climate & Agriculture"])
def get_food_prices(
    commodity: str | None = Query(None, description="e.g. Wheat, Rice, Oil"),
    year_from: int | None = Query(None, ge=2000, le=2026),
) -> dict[str, Any]:
    rows = db.food_prices(commodity=commodity, year_from=year_from)
    return {"count": len(rows), "data": rows}


@app.get("/v1/culture/notables", tags=["Culture & NLP"])
def get_notables(
    q: str | None = Query(None),
    role: str | None = Query(None, pattern="^(writer_poet|athlete)$"),
    limit: int = Query(50, ge=1, le=300),
) -> dict[str, Any]:
    rows = db.notables(query=q, role=role, limit=limit)
    return {"count": len(rows), "data": rows}


@app.get("/v1/nlp", tags=["Culture & NLP"])
def get_nlp(
    language: str | None = Query(None, pattern="^(ps|fa)$"),
    doc_type: str | None = Query(None, pattern="^(article|lemma|sentence)$"),
    limit: int = Query(50, ge=1, le=300),
) -> dict[str, Any]:
    rows = db.nlp_documents(language=language, doc_type=doc_type, limit=limit)
    return {"count": len(rows), "data": rows}

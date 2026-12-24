#!/usr/bin/env python3
"""Validate the public homepage against the current published data payloads."""

from __future__ import annotations

import json
import subprocess
import tempfile
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class HomepageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: Counter[str] = Counter()
        self.inline_scripts: list[str] = []
        self._script_parts: list[str] | None = None
        self._script_is_jsonld = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.ids[element_id] += 1
        if tag.lower() == "script":
            src = values.get("src")
            script_type = (values.get("type") or "").lower()
            if not src and script_type != "application/ld+json":
                self._script_parts = []
                self._script_is_jsonld = False
            else:
                self._script_parts = None
                self._script_is_jsonld = script_type == "application/ld+json"

    def handle_data(self, data: str) -> None:
        if self._script_parts is not None:
            self._script_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._script_parts is not None:
            self.inline_scripts.append("".join(self._script_parts))
            self._script_parts = None
            self._script_is_jsonld = False


def load_json(path: Path) -> dict:
    if not path.is_file():
        raise AssertionError(f"Required JSON file is missing: {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def run_node_check(source: str, label: str) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write(source)
        filename = Path(handle.name)
    try:
        result = subprocess.run(
            ["node", "--check", str(filename)],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode:
            raise AssertionError(
                f"JavaScript syntax check failed for {label}:\n"
                f"{result.stdout}{result.stderr}"
            )
    finally:
        filename.unlink(missing_ok=True)


def main() -> None:
    dashboard_path = DOCS / "data" / "dashboard_data.json"
    catalogue_path = DOCS / "api" / "v1" / "datasets.json"
    manifest_path = DOCS / "api" / "v1" / "index.json"
    homepage_path = DOCS / "index.html"
    dashboard = load_json(dashboard_path)
    api_catalogue = load_json(catalogue_path)
    manifest = load_json(manifest_path)

    records = api_catalogue.get("data")
    if not isinstance(records, list):
        raise AssertionError("Static datasets.json must expose a data array.")
    dashboard_records = dashboard.get("catalogue")
    if not isinstance(dashboard_records, list):
        raise AssertionError("dashboard_data.json must expose a catalogue array.")

    ids = [row.get("dataset_id") for row in records]
    if not all(ids):
        raise AssertionError("Every catalogue row must have a dataset_id.")
    if len(ids) != len(set(ids)):
        raise AssertionError("Dataset IDs in the public catalogue must be unique.")
    dashboard_ids = [row.get("dataset_id") for row in dashboard_records]
    if set(dashboard_ids) != set(ids):
        raise AssertionError("Dashboard catalogue IDs do not match the public API catalogue IDs.")

    total = len(records)
    raw_count = sum(int(row.get("raw_file_available") or 0) == 1 for row in records)
    processed_count = sum(int(row.get("processed_file_available") or 0) == 1 for row in records)
    both_count = sum(
        int(row.get("raw_file_available") or 0) == 1
        and int(row.get("processed_file_available") or 0) == 1
        for row in records
    )
    local_count = sum(
        int(row.get("raw_file_available") or 0) == 1
        or int(row.get("processed_file_available") or 0) == 1
        for row in records
    )
    reference_count = total - local_count
    grades = Counter(str(row.get("verification_status") or "") for row in records)
    valid_grades = {"A", "B", "C", "X"}
    if set(grades) - valid_grades:
        raise AssertionError(f"Unknown verification labels: {sorted(set(grades)-valid_grades)}")

    kpis = dashboard.get("kpis") or {}
    expected_kpis = {
        "total_datasets": total,
        "raw_datasets": raw_count,
        "processed_datasets": processed_count,
    }
    for key, expected in expected_kpis.items():
        actual = int(kpis.get(key, -1))
        if actual != expected:
            raise AssertionError(f"dashboard_data.kpis.{key}={actual}, expected {expected} from catalogue.")

    statuses = dashboard.get("obs_status")
    if not isinstance(statuses, list) or not statuses:
        raise AssertionError("dashboard_data.json must include observation status rows.")
    observation_total = sum(int(row.get("count") or 0) for row in statuses)
    if observation_total != int(kpis.get("total_observations", -1)):
        raise AssertionError("Observation status rows do not sum to the dashboard KPI.")
    if len(dashboard.get("domains", [])) != 6:
        raise AssertionError("Expected six source domains in the dashboard payload.")

    endpoints = manifest.get("endpoints")
    if not isinstance(endpoints, list):
        raise AssertionError("API manifest must expose an endpoints array.")
    dataset_endpoint = next((ep for ep in endpoints if ep.get("path", "").endswith("/datasets.json")), None)
    if not dataset_endpoint or int(dataset_endpoint.get("record_count", -1)) != total:
        raise AssertionError("API manifest datasets.json record_count does not match the catalogue.")
    required_endpoint_paths = {
        "/api/v1/datasets.json",
        "/api/v1/provinces.json",
        "/api/v1/macro_latest.json",
        "/api/v1/climate_warming.json",
    }
    actual_paths = {ep.get("path") for ep in endpoints}
    if not required_endpoint_paths.issubset(actual_paths):
        raise AssertionError("One or more required API endpoints are missing from index.json.")

    source = homepage_path.read_text(encoding="utf-8")
    parser = HomepageParser()
    parser.feed(source)
    parser.close()
    critical_ids = [
        "home-title", "kpi-grid", "research-integrity",
        "integrity-availability", "integrity-verification",
        "integrity-observations", "api-manifest-time",
    ]
    for element_id in critical_ids:
        count = parser.ids[element_id]
        if count != 1:
            raise AssertionError(f"Homepage element id '{element_id}' must occur exactly once; found {count}.")

    forbidden_claims = [
        "191 verified Afghanistan open datasets",
        "6 / 6 Active",
        "37+6v",
        "Live Zero-Auth Static REST API",
    ]
    for phrase in forbidden_claims:
        if phrase in source:
            raise AssertionError(f"Outdated or misleading homepage claim remains: {phrase}")

    required_files = [
        DOCS / "assets" / "experience.css",
        DOCS / "assets" / "homepage.js",
        DOCS / "assets" / "experience.js",
        DOCS / "assets" / "kabul-skyline-snow.jpg",
        DOCS / "research.html",
        DOCS / "data" / "dashboard_data.json",
        DOCS / "api" / "v1" / "datasets.json",
        DOCS / "api" / "v1" / "index.json",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_files if not path.is_file()]
    if missing:
        raise AssertionError("Required homepage assets are missing: " + ", ".join(missing))

    for index, script in enumerate(parser.inline_scripts, start=1):
        run_node_check(script, f"docs/index.html inline script #{index}")
    run_node_check((DOCS / "assets" / "homepage.js").read_text(encoding="utf-8"), "docs/assets/homepage.js")
    run_node_check((DOCS / "assets" / "experience.js").read_text(encoding="utf-8"), "docs/assets/experience.js")
    run_node_check((DOCS / "assets" / "dari-localization.js").read_text(encoding="utf-8"), "docs/assets/dari-localization.js")

    print(
        "Homepage validation passed: "
        f"{total} catalogue records, {local_count} with local files, "
        f"{reference_count} reference-only, {raw_count} raw, {processed_count} processed, "
        f"{both_count} with both asset types, "
        f"grades A/B/C/X={grades.get('A',0)}/{grades.get('B',0)}/{grades.get('C',0)}/{grades.get('X',0)}, "
        f"{observation_total} observation rows, six domains, "
        f"{len(endpoints)} API endpoints, and inline/external JavaScript syntax valid."
    )


if __name__ == "__main__":
    main()

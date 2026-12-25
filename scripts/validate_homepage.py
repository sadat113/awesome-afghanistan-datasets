#!/usr/bin/env python3
"""Validate the public homepage against the current published data payloads."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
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
        self.external_scripts: list[str] = []
        self.jsonld_scripts: list[str] = []
        self._script_parts: list[str] | None = None
        self._jsonld_parts: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            self.ids[element_id] += 1
        if tag.lower() == "script":
            src = values.get("src")
            script_type = (values.get("type") or "").lower()
            if src:
                self.external_scripts.append(src)
                self._script_parts = None
                self._jsonld_parts = None
            elif script_type == "application/ld+json":
                self._script_parts = None
                self._jsonld_parts = []
            else:
                self._script_parts = []
                self._jsonld_parts = None

    def handle_data(self, data: str) -> None:
        if self._script_parts is not None:
            self._script_parts.append(data)
        if self._jsonld_parts is not None:
            self._jsonld_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script":
            if self._script_parts is not None:
                self.inline_scripts.append("".join(self._script_parts))
            if self._jsonld_parts is not None:
                self.jsonld_scripts.append("".join(self._jsonld_parts))
            self._script_parts = None
            self._jsonld_parts = None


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
    catalogue_payload = load_json(DOCS / "data" / "catalogue_data.json")
    dashboard_records = catalogue_payload.get("catalogue")
    if not isinstance(dashboard_records, list):
        raise AssertionError("catalogue_data.json must expose a catalogue array.")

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
    summary = dashboard.get("catalogue_summary") or {}
    expected_summary = {
        "total": total,
        "raw": raw_count,
        "processed": processed_count,
        "both": both_count,
        "local": local_count,
        "reference_only": reference_count,
    }
    for key, expected in expected_summary.items():
        actual = int(summary.get(key, reference_count if key == "reference_only" else -1))
        if actual != expected:
            raise AssertionError(f"dashboard_data.catalogue_summary.{key}={actual}, expected {expected}.")
    expected_grades = {grade: grades.get(grade, 0) for grade in ("A", "B", "C", "X")}
    if summary.get("grade_counts") != expected_grades:
        raise AssertionError("Dashboard grade summary does not match the public catalogue.")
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
    if "catalogue" in dashboard:
        raise AssertionError("First-paint dashboard payload must not include the full catalogue.")
    if dashboard_path.stat().st_size > 64 * 1024:
        raise AssertionError("First-paint dashboard payload exceeded the 64 KB budget.")
    section_contracts = {
        "macro_data.json": {"wpp", "imf", "fx_rates"},
        "climate_data.json": {"climate", "wfp"},
        "map_data.json": {"airports", "major_earthquakes", "health_points", "heritage"},
        "culture_data.json": {"heritage", "timeline", "figures", "notables", "brown_pubs", "afghan_bios", "news_pulse", "nlp"},
        "catalogue_data.json": {"catalogue"},
    }
    for filename, required_keys in section_contracts.items():
        section = load_json(DOCS / "data" / filename)
        missing_keys = required_keys - set(section)
        if missing_keys:
            raise AssertionError(f"{filename} is missing required fields: {sorted(missing_keys)}")
    if len(dashboard_records) != total:
        raise AssertionError("Lazy catalogue payload does not match the published API catalogue.")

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

    jsonld_documents: list[dict] = []
    for index, raw_jsonld in enumerate(parser.jsonld_scripts, start=1):
        try:
            parsed_jsonld = json.loads(raw_jsonld)
        except json.JSONDecodeError as error:
            raise AssertionError(
                f"Homepage JSON-LD block #{index} is invalid JSON: {error}"
            ) from error
        if not isinstance(parsed_jsonld, dict):
            raise AssertionError(f"Homepage JSON-LD block #{index} must be a JSON object.")
        jsonld_documents.append(parsed_jsonld)

    def has_schema_type(document: dict, expected: str) -> bool:
        schema_type = document.get("@type")
        return schema_type == expected or (
            isinstance(schema_type, list) and expected in schema_type
        )

    dataset_blocks = [
        document for document in jsonld_documents
        if has_schema_type(document, "Dataset")
    ]
    if len(dataset_blocks) != 1:
        raise AssertionError(
            "Homepage must contain exactly one schema.org Dataset JSON-LD block; "
            f"found {len(dataset_blocks)}."
        )
    dataset_jsonld = dataset_blocks[0]

    website_blocks = [
        document for document in jsonld_documents
        if has_schema_type(document, "WebSite")
    ]
    if len(website_blocks) != 1:
        raise AssertionError(
            "Homepage must contain exactly one schema.org WebSite JSON-LD block; "
            f"found {len(website_blocks)}."
        )
    website_jsonld = website_blocks[0]
    expected_website_id = "https://sadat113.github.io/awesome-afghanistan-datasets/#website"
    if website_jsonld.get("@id") != expected_website_id:
        raise AssertionError("Homepage WebSite JSON-LD has an incorrect @id.")
    if website_jsonld.get("url") != "https://sadat113.github.io/awesome-afghanistan-datasets/":
        raise AssertionError("Homepage WebSite JSON-LD has an incorrect canonical URL.")

    dataset_type = dataset_jsonld.get("@type")
    if dataset_type != "Dataset" and not (
        isinstance(dataset_type, list) and "Dataset" in dataset_type
    ):
        raise AssertionError("Homepage JSON-LD must describe a schema.org Dataset.")
    if not str(dataset_jsonld.get("name") or "").strip():
        raise AssertionError("Homepage Dataset JSON-LD is missing its name.")
    description = str(dataset_jsonld.get("description") or "").strip()
    if not 50 <= len(description) <= 5000:
        raise AssertionError("Homepage Dataset JSON-LD description must contain 50–5000 characters.")

    license_info = dataset_jsonld.get("license")
    if not isinstance(license_info, dict):
        raise AssertionError(
            "Homepage Dataset JSON-LD must explain source-specific licensing as a CreativeWork; "
            "do not assign one blanket licence to all datasets."
        )
    license_name = str(license_info.get("name") or "").strip().lower()
    license_url = str(license_info.get("url") or "").strip()
    expected_license_url = (
        "https://sadat113.github.io/awesome-afghanistan-datasets/licensing.html"
    )
    if license_info.get("@type") != "CreativeWork" or not license_name:
        raise AssertionError("Homepage Dataset JSON-LD has an incomplete license CreativeWork.")
    if "source-specific" not in license_name or "no blanket data licence" not in license_name:
        raise AssertionError(
            "Homepage Dataset JSON-LD must state that licensing is source-specific "
            "and that no blanket data licence applies."
        )
    if license_url != expected_license_url:
        raise AssertionError(
            "Homepage Dataset JSON-LD license.url must point to the canonical licensing policy page."
        )
    if dataset_jsonld.get("usageInfo") != expected_license_url:
        raise AssertionError(
            "Homepage Dataset JSON-LD usageInfo must point to the same licensing policy page."
        )

    page_definitions = {
        "overview": (homepage_path, "overview"),
        "geo": (DOCS / "geography" / "index.html", "geo"),
        "macro": (DOCS / "economy" / "index.html", "macro"),
        "climate": (DOCS / "climate" / "index.html", "climate"),
        "culture": (DOCS / "culture" / "index.html", "culture"),
        "catalogue": (DOCS / "catalogue" / "index.html", "catalogue"),
        "sql": (DOCS / "sql" / "index.html", "sql"),
        "dev": (DOCS / "developers" / "index.html", "dev"),
    }
    section_keys = ("overview", "geo", "macro", "climate", "culture", "catalogue", "sql", "dev")
    expected_scripts = ["assets/homepage.js", "assets/experience.js", "assets/dari-localization.js"]
    geojson_path = DOCS / "data" / "afg_adm1.geojson"
    try:
        province_geojson = json.loads(geojson_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise AssertionError(f"Province GeoJSON is invalid: {error}") from error
    if province_geojson.get("type") != "FeatureCollection" or len(province_geojson.get("features", [])) != 34:
        raise AssertionError("The map boundary file must contain all 34 Afghanistan province features.")
    map_shell = (ROOT / "templates" / "dashboard-shell.html").read_text(encoding="utf-8")
    if 'value="vector" selected' not in map_shell or "#map { width: 100%; min-height: 420px;" not in map_shell:
        raise AssertionError("The province map must default to a visible, offline-first vector viewport.")

    for page_key, (page_path, section_key) in page_definitions.items():
        if not page_path.is_file():
            raise AssertionError(f"Generated page is missing: {page_path.relative_to(ROOT)}")
        page_source = page_path.read_text(encoding="utf-8")
        page_parser = HomepageParser()
        page_parser.feed(page_source)
        page_parser.close()
        if f'data-page="{page_key}"' not in page_source:
            raise AssertionError(f"Wrong data-page key in {page_path.relative_to(ROOT)}.")
        if '<base href="/awesome-afghanistan-datasets/"' not in page_source:
            raise AssertionError(f"Missing GitHub Pages base URL in {page_path.relative_to(ROOT)}.")
        expected_id = "tab-" + section_key
        if page_parser.ids[expected_id] != 1:
            raise AssertionError(f"{page_path.relative_to(ROOT)} must contain exactly one {expected_id}.")
        for other in section_keys:
            if other != section_key and page_parser.ids["tab-" + other]:
                raise AssertionError(f"{page_path.relative_to(ROOT)} includes unrelated DOM: tab-{other}.")
        opening = re.search(r'<section\b[^>]*id="' + re.escape(expected_id) + r'"[^>]*>', page_source, re.IGNORECASE)
        if not opening or re.search(r'\bhidden\b', opening.group(0)):
            raise AssertionError(f"{page_path.relative_to(ROOT)} is not visible by default.")
        if page_parser.external_scripts != expected_scripts:
            raise AssertionError(f"Unexpected script order in {page_path.relative_to(ROOT)}.")
        if page_source.count("<script") != page_source.lower().count("</script>"):
            raise AssertionError(f"Unmatched script tag in {page_path.relative_to(ROOT)}.")
        if page_key not in {"overview", "geo"} and "data/dashboard_data.json" in page_source:
            raise AssertionError(f"Unrelated page preloads dashboard_data.json: {page_path.relative_to(ROOT)}.")
        if page_key != "overview" and page_parser.ids["kpi-grid"]:
            raise AssertionError("A non-overview page embeds overview KPI DOM.")
        if page_key == "overview":
            for element_id in ("home-title", "kpi-grid", "research-integrity"):
                if page_parser.ids[element_id] != 1:
                    raise AssertionError(f"Overview must contain exactly one {element_id}.")

    # Every dashboard route has a separate, crawlable English counterpart.
    expected_external_scripts = ["assets/homepage.js", "assets/experience.js", "assets/dari-localization.js"]
    folder_by_key = {
        "overview": "",
        "geo": "geography/",
        "macro": "economy/",
        "climate": "climate/",
        "culture": "culture/",
        "catalogue": "catalogue/",
        "sql": "sql/",
        "dev": "developers/",
    }
    site_base = "https://sadat113.github.io/awesome-afghanistan-datasets/"
    expected_alternates = {
        "fa-AF": None,
        "fa": None,
        "en": None,
        "x-default": None,
    }
    for page_key, (fa_page_path, section_key) in page_definitions.items():
        relative = folder_by_key[page_key]
        fa_url = site_base + relative
        en_url = site_base + "en/" + relative
        en_page_path = DOCS / "en" / (Path(relative) / "index.html" if relative else Path("index.html"))
        if not en_page_path.is_file():
            raise AssertionError(f"English dashboard page is missing: {en_page_path.relative_to(ROOT)}.")
        en_source = en_page_path.read_text(encoding="utf-8")
        en_parser = HomepageParser()
        en_parser.feed(en_source)
        en_parser.close()
        if not re.search(r'<html\b[^>]*lang="en"[^>]*dir="ltr"', en_source):
            raise AssertionError(f"English page has incorrect language/direction metadata: {en_page_path.relative_to(ROOT)}.")
        if f'data-page="{page_key}"' not in en_source:
            raise AssertionError(f"Wrong data-page key in {en_page_path.relative_to(ROOT)}.")
        if '<base href="/awesome-afghanistan-datasets/"' not in en_source:
            raise AssertionError(f"English page must resolve shared assets from the project root: {en_page_path.relative_to(ROOT)}.")
        if en_parser.ids["tab-" + section_key] != 1:
            raise AssertionError(f"English page is missing its expected section: {en_page_path.relative_to(ROOT)}.")
        if en_parser.external_scripts != expected_external_scripts:
            raise AssertionError(f"Unexpected script order in {en_page_path.relative_to(ROOT)}.")
        for source, expected_canonical in ((fa_page_path.read_text(encoding="utf-8"), fa_url), (en_source, en_url)):
            canonical_match = re.search(r'<link rel="canonical" href="([^"]+)"', source)
            if not canonical_match or canonical_match.group(1) != expected_canonical:
                raise AssertionError(f"Incorrect canonical URL for {page_key}: expected {expected_canonical}.")
            alternates = dict(re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', source))
            expected = {"fa-AF": fa_url, "fa": fa_url, "en": en_url, "x-default": fa_url}
            if alternates != expected:
                raise AssertionError(f"Incorrect or non-reciprocal hreflang declarations for {page_key}: {alternates}.")
    sitemap_path = DOCS / "sitemap.xml"
    sitemap_root = ET.parse(sitemap_path).getroot()
    sitemap_ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xhtml": "http://www.w3.org/1999/xhtml"}
    sitemap_urls = {
        (node.findtext("sm:loc", default="", namespaces=sitemap_ns) or "").strip(): node
        for node in sitemap_root.findall("sm:url", sitemap_ns)
    }
    for page_key, relative in folder_by_key.items():
        fa_url = site_base + relative
        en_url = site_base + "en/" + relative
        for target in (fa_url, en_url):
            node = sitemap_urls.get(target)
            if node is None:
                raise AssertionError(f"Multilingual sitemap is missing {target}.")
            alternate_hrefs = {
                link.attrib.get("hreflang"): link.attrib.get("href")
                for link in node.findall("xhtml:link", sitemap_ns)
            }
            if alternate_hrefs != {"fa-AF": fa_url, "fa": fa_url, "en": en_url, "x-default": fa_url}:
                raise AssertionError(f"Sitemap hreflang alternates are incomplete for {target}.")

    expected_external_scripts = [
        "assets/homepage.js",
        "assets/experience.js",
        "assets/dari-localization.js",
    ]
    if parser.external_scripts != expected_external_scripts:
        raise AssertionError(f"Unexpected homepage script order or duplication: {parser.external_scripts}")
    if source.count("<script") != source.lower().count("</script>"):
        raise AssertionError("Homepage has an unmatched script tag.")
    if not source.strip().endswith("</html>") or "L.createObjectURL(new Blob" in source:
        raise AssertionError("Homepage tail is malformed or contains an escaped JavaScript fragment.")
    if "cdn.tailwindcss.com" in source:
        raise AssertionError("Runtime Tailwind CDN must not be used by the production homepage.")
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
        ROOT / "templates" / "dashboard-shell.html",
        ROOT / "scripts" / "build_dashboard_pages.py",
        DOCS / "geography" / "index.html",
        DOCS / "economy" / "index.html",
        DOCS / "climate" / "index.html",
        DOCS / "culture" / "index.html",
        DOCS / "catalogue" / "index.html",
        DOCS / "sql" / "index.html",
        DOCS / "developers" / "index.html",
        DOCS / "assets" / "experience.css",
        DOCS / "assets" / "homepage.js",
        DOCS / "assets" / "experience.js",
        DOCS / "assets" / "dari-localization.js",
        DOCS / "assets" / "tailwind.generated.css",
        DOCS / "assets" / "vendor" / "chart.umd.min.js",
        DOCS / "assets" / "vendor" / "leaflet" / "leaflet.js",
        DOCS / "assets" / "vendor" / "leaflet" / "leaflet.css",
        DOCS / "assets" / "vendor" / "sql.js" / "sql-wasm.js",
        DOCS / "assets" / "vendor" / "sql.js" / "sql-wasm.wasm",
        DOCS / "assets" / "kabul-skyline-snow.jpg",
        DOCS / "research.html",
        DOCS / "licensing.html",
        DOCS / "data" / "dashboard_data.json",
        DOCS / "data" / "macro_data.json",
        DOCS / "data" / "climate_data.json",
        DOCS / "data" / "map_data.json",
        DOCS / "data" / "afg_adm1.geojson",
        DOCS / "data" / "culture_data.json",
        DOCS / "data" / "catalogue_data.json",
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
        f"{len(endpoints)} API endpoints, Dataset JSON-LD license metadata valid, and inline/external JavaScript syntax valid."
    )


if __name__ == "__main__":
    main()

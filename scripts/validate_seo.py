#!/usr/bin/env python3
"""Validate generated multilingual SEO pages, structured data and crawl files."""
from __future__ import annotations

import datetime as dt
import json
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "https://sadat113.github.io/awesome-afghanistan-datasets/"
SM = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xhtml": "http://www.w3.org/1999/xhtml"}


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.in_title = False
        self.h1 = []
        self.in_h1 = False
        self.jsonld = []
        self._jsonld = False
        self._jsonld_text = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1.append("")
            self.in_h1 = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self._jsonld = True
            self._jsonld_text = []
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "h1":
            self.in_h1 = False
        if tag == "script" and self._jsonld:
            raw = "".join(self._jsonld_text).strip()
            if raw:
                self.jsonld.append(json.loads(raw))
            self._jsonld = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_h1 and self.h1:
            self.h1[-1] += data
        if self._jsonld:
            self._jsonld_text.append(data)


def parse_page(path: Path):
    source = path.read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(source)
    parser.close()
    return source, parser


def one_schema(parser, schema_type):
    matches = [item for item in parser.jsonld
               if item.get("@type") == schema_type or schema_type in (item.get("@type") or [])]
    if len(matches) != 1:
        raise AssertionError(f"Expected exactly one {schema_type} schema, found {len(matches)}.")
    return matches[0]


def check_meta(source, canonical):
    required = [
        '<meta name="description"',
        '<meta property="og:title"',
        '<meta property="og:description"',
        '<meta property="og:url"',
        '<meta property="og:type"',
        '<meta property="og:locale"',
        '<meta name="twitter:card"',
        '<meta name="twitter:title"',
        '<meta name="twitter:description"',
        f'<link rel="canonical" href="{canonical}"'
    ]
    for item in required:
        if item not in source:
            raise AssertionError(f"Missing SEO metadata {item!r} in {canonical}.")
    if len(re.findall(r'<meta\s+name="description"', source)) != 1:
        raise AssertionError(f"Description meta tag is not unique in {canonical}.")


def main():
    homepage = DOCS / "index.html"
    source, parser = parse_page(homepage)
    expected_home = BASE
    check_meta(source, expected_home)
    if not parser.title.startswith("Awesome Afghanistan Datasets"):
        raise AssertionError("Homepage title must begin with 'Awesome Afghanistan Datasets'.")
    if len(parser.h1) != 1 or parser.h1[0].strip() != "Awesome Afghanistan Datasets":
        raise AssertionError("Homepage must contain one H1 with the exact brand phrase.")
    if not re.search(r'<html\b[^>]*lang="fa-AF"[^>]*dir="rtl"', source):
        raise AssertionError("Persian/Dari homepage must declare fa-AF and rtl.")
    catalog = one_schema(parser, "DataCatalog")
    if catalog.get("name") != "Awesome Afghanistan Datasets" or catalog.get("version") != "5.0.0":
        raise AssertionError("DataCatalog name/version is incorrect.")
    if not catalog.get("dataset"):
        raise AssertionError("DataCatalog has no linked key Dataset entries.")
    website = one_schema(parser, "WebSite")
    if website.get("name") != "Awesome Afghanistan Datasets":
        raise AssertionError("WebSite name is not the requested brand.")
    software = one_schema(parser, "SoftwareSourceCode")
    if software.get("license") != "https://opensource.org/licenses/MIT":
        raise AssertionError("MIT code licence metadata is missing.")
    if "source-specific" not in catalog.get("description", "").lower():
        raise AssertionError("DataCatalog must explain source-specific dataset licences.")

    page_keys = {
        "": "",
        "culture": "culture/",
        "catalogue": "catalogue/",
        "geography": "geography/",
        "economy": "economy/",
        "climate": "climate/",
        "sql": "sql/",
        "developers": "developers/"
    }
    for folder, relative in page_keys.items():
        fa_path = DOCS / folder / "index.html" if folder else homepage
        en_path = DOCS / "en" / folder / "index.html" if folder else DOCS / "en" / "index.html"
        fa_url = BASE + relative
        en_url = BASE + "en/" + relative
        for path, url, lang, direction in (
            (fa_path, fa_url, "fa-AF", "rtl"), (en_path, en_url, "en", "ltr")
        ):
            page_source, page = parse_page(path)
            check_meta(page_source, url)
            if not re.search(r'<html\b[^>]*lang="' + lang + r'"[^>]*dir="' + direction + r'"', page_source):
                raise AssertionError(f"Wrong lang/dir on {path.relative_to(ROOT)}.")
            alternates = dict(re.findall(
                r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"', page_source
            ))
            expected = {"fa-AF": fa_url, "fa": fa_url, "en": en_url, "x-default": fa_url}
            if alternates != expected:
                raise AssertionError(f"Incorrect hreflang on {path.relative_to(ROOT)}.")
        if folder == "culture":
            for path, lang in ((fa_path, "fa"), (en_path, "en")):
                page_source, page = parse_page(path)
                if len(page.h1) != 1:
                    raise AssertionError("Culture page must have exactly one H1.")
                if 'data-ssr-culture="true"' not in page_source:
                    raise AssertionError("Culture page does not contain pre-rendered crawlable content.")
                if "1,715" not in page_source or "36" not in page_source or "13" not in page_source:
                    raise AssertionError("Culture static content is missing verified Brown/heritage/timeline counts.")
                if "Afghan Bios (200)" in page_source or "افغان بایوگرافیز (۲۰۰)" in page_source:
                    raise AssertionError("The incorrect Afghan Biographies count must not remain.")
                if lang == "fa" and "Afghanistan Cultural Heritage, 5,000-Year History" in page_source:
                    raise AssertionError("Persian culture page contains an untranslated main heading.")
                one_schema(page, "Dataset")
                one_schema(page, "BreadcrumbList")

    dataset_pages = list((DOCS / "en" / "datasets").glob("*/index.html"))
    if not dataset_pages:
        raise AssertionError("No individually pre-rendered Dataset detail pages were produced.")
    for path in dataset_pages:
        page_source, page = parse_page(path)
        canonical_match = re.search(r'<link rel="canonical" href="([^"]+)"', page_source)
        if not canonical_match:
            raise AssertionError(f"Missing canonical on {path.relative_to(ROOT)}.")
        canonical = canonical_match.group(1)
        check_meta(page_source, canonical)
        if len(page.h1) != 1:
            raise AssertionError(f"Expected one H1 on {path.relative_to(ROOT)}.")
        dataset = one_schema(page, "Dataset")
        one_schema(page, "BreadcrumbList")
        for field in ("name", "description", "url", "license", "creator", "keywords", "spatialCoverage", "distribution"):
            if not dataset.get(field):
                raise AssertionError(f"Dataset schema missing {field} in {path.relative_to(ROOT)}.")
        if dataset["spatialCoverage"] != "Afghanistan":
            raise AssertionError("Dataset spatialCoverage must be Afghanistan.")
        if not dataset["distribution"]:
            raise AssertionError("Dataset schema has no real file distribution.")
        for distribution in dataset["distribution"]:
            content_url = distribution.get("contentUrl", "")
            prefix = "https://raw.githubusercontent.com/sadat113/awesome-afghanistan-datasets/main/"
            if not content_url.startswith(prefix):
                raise AssertionError(f"Non-repository or unverified distribution URL: {content_url}")
            local_path = ROOT / content_url[len(prefix):]
            if not local_path.is_file():
                raise AssertionError(f"Dataset distribution file does not exist: {local_path}")
        if not canonical.startswith(BASE):
            raise AssertionError("Dataset canonical URL is outside the site.")

    sitemap = ET.parse(DOCS / "sitemap.xml").getroot()
    sitemap_entries = {
        (node.findtext("sm:loc", default="", namespaces=SM) or "").strip(): node
        for node in sitemap.findall("sm:url", SM)
    }
    canonical_pages = []
    for path in DOCS.rglob("*.html"):
        page_source = path.read_text(encoding="utf-8")
        match = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', page_source, re.I)
        if match and match.group(1).startswith(BASE):
            canonical_pages.append(match.group(1))
    missing = sorted(set(canonical_pages) - set(sitemap_entries))
    if missing:
        raise AssertionError("Sitemap is missing canonical HTML URLs: " + ", ".join(missing[:5]))
    for url, node in sitemap_entries.items():
        lastmod = node.findtext("sm:lastmod", default="", namespaces=SM)
        try:
            dt.date.fromisoformat(lastmod)
        except ValueError as error:
            raise AssertionError(f"Invalid sitemap lastmod {lastmod!r} for {url}.") from error

    robots = (DOCS / "robots.txt").read_text(encoding="utf-8")
    if "User-agent: *" not in robots or "Allow: /" not in robots or "Sitemap: " + BASE + "sitemap.xml" not in robots:
        raise AssertionError("robots.txt does not allow crawl or point to the canonical sitemap.")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for url in (BASE, BASE + "culture/", BASE + "en/culture/"):
        if url not in readme:
            raise AssertionError(f"README is missing an explicit link to {url}.")
    homepage_source, _ = parse_page(homepage)
    for path in (homepage, DOCS / "culture" / "index.html", DOCS / "en" / "culture" / "index.html"):
        source, page = parse_page(path)
        if not any("culture/" in href for href in page.links):
            raise AssertionError(f"No crawlable culture anchor found in {path.relative_to(ROOT)}.")

    required_traffic_ids = [
        "github-traffic-panel", "github-traffic-views", "github-traffic-visitors",
        "github-traffic-clones", "github-traffic-cloners", "github-traffic-chart",
        "github-traffic-status"
    ]
    for element_id in required_traffic_ids:
        if f'id="{element_id}"' not in homepage_source:
            raise AssertionError(f"Homepage is missing the GitHub traffic element {element_id}.")
    if "graphs/traffic" not in homepage_source:
        raise AssertionError("Homepage traffic panel must link to the official GitHub traffic graph.")
    required_site_traffic_ids = [
        "site-traffic-panel", "site-traffic-total", "site-traffic-month", "site-traffic-status"
    ]
    for element_id in required_site_traffic_ids:
        if f'id="{element_id}"' not in homepage_source:
            raise AssertionError(f"Homepage is missing the website traffic element {element_id}.")
    site_analytics_file = DOCS / "data" / "site_analytics.json"
    if not site_analytics_file.is_file():
        raise AssertionError("The public website analytics configuration is missing.")
    site_analytics = json.loads(site_analytics_file.read_text(encoding="utf-8"))
    if site_analytics.get("provider") != "goatcounter":
        raise AssertionError("Website analytics provider must be GoatCounter.")
    site_code = site_analytics.get("site_code", "")
    if site_code and not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", site_code):
        raise AssertionError("The public GoatCounter site code has an invalid format.")
    traffic_file = DOCS / "data" / "github_traffic.json"
    if not traffic_file.is_file():
        raise AssertionError("The public GitHub traffic snapshot JSON is missing.")
    traffic = json.loads(traffic_file.read_text(encoding="utf-8"))
    if traffic.get("schema_version") != 1 or traffic.get("metric_scope") != "repository":
        raise AssertionError("The GitHub traffic snapshot has an unsupported schema or scope.")
    if traffic.get("status") not in {"setup_required", "permission_required", "ready"}:
        raise AssertionError("The GitHub traffic snapshot has an unknown status.")
    if traffic.get("status") == "ready":
        for section in ("views", "clones"):
            values = traffic.get(section) or {}
            if not isinstance(values.get("count"), int) or not isinstance(values.get("uniques"), int):
                raise AssertionError(f"GitHub traffic {section} totals must be integers.")
            if not isinstance(values.get("daily"), list) or len(values["daily"]) > 14:
                raise AssertionError(f"GitHub traffic {section} daily series must contain at most 14 points.")
            for point in values["daily"]:
                dt.datetime.fromisoformat(point["timestamp"].replace("Z", "+00:00"))
                if not isinstance(point.get("count"), int) or not isinstance(point.get("uniques"), int):
                    raise AssertionError(f"Invalid daily GitHub traffic point in {section}.")

    print(
        "SEO validation PASS: 16 bilingual dashboard pages, "
        + str(len(dataset_pages)) + " English Dataset pages, "
        + str(len(canonical_pages)) + " canonical URLs, crawl files and JSON-LD verified."
    )


if __name__ == "__main__":
    main()

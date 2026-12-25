#!/usr/bin/env python3
"""Build a lossless multi-page GitHub Pages frontend from the preserved dashboard shell."""
from __future__ import annotations
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
TEMPLATE = ROOT / "templates" / "dashboard-shell.html"
BASE_HREF = "/awesome-afghanistan-datasets/"
BASE_URL = "https://sadat113.github.io/awesome-afghanistan-datasets/"

PAGES = {
    "overview": ("", "overview", "overview", "Afghanistan Research Data Platform | Awesome Afghanistan Datasets",
                 "A bilingual Afghanistan open research data platform with documented datasets, national indicators, methods and reproducible research tools."),
    "geo": ("geography", "geo", "geo", "Afghanistan 34-Province Map & Risk | Awesome Afghanistan Datasets",
            "Explore Afghanistan provincial profiles, facilities, seismic history, geographic boundaries and climate indicators."),
    "macro": ("economy", "macro", "macro", "Afghanistan Economy & Demographics | Awesome Afghanistan Datasets",
              "Explore Afghanistan population prospects, IMF macroeconomic indicators and published Afghan Afghani exchange-rate snapshots."),
    "climate": ("climate", "climate", "climate", "Afghanistan Climate & Food Prices | Awesome Afghanistan Datasets",
                "Explore NASA POWER climate series across provincial-capital locations and World Food Programme food-price summaries."),
    "culture": ("culture", "culture", "culture", "Afghanistan Culture, Heritage & NLP | Awesome Afghanistan Datasets",
                "Explore cultural heritage, historical timeline, academic publications, biographies references, sports and language resources."),
    "catalogue": ("catalogue", "catalogue", "catalogue", "Afghanistan Dataset Catalogue | Awesome Afghanistan Datasets",
                  "Search the Afghanistan dataset catalogue, inspect publishers, licences, availability and dataset-specific evidence."),
    "sql": ("sql", "sql", "sql", "Afghanistan SQL Playground | Awesome Afghanistan Datasets",
            "Query the Afghanistan SQLite database in your browser using the opt-in WebAssembly SQL playground."),
    "dev": ("developers", "dev", "dev", "Afghanistan Data API & SDK | Awesome Afghanistan Datasets",
            "Explore the public static JSON API, OpenAPI specification, Python SDK and developer integration examples."),
}
ROUTES = {"overview": "./", "geo": "geography/", "macro": "economy/", "climate": "climate/",
          "culture": "culture/", "catalogue": "catalogue/", "sql": "sql/", "dev": "developers/"}
NAV = {
    "overview": ("nav_overview", "Executive Overview"),
    "geo": ("nav_geo", "34-Province Map & Risk"),
    "macro": ("nav_macro", "Demographics & Macro"),
    "climate": ("nav_climate", "34-Province Climate & WFP"),
    "culture": ("nav_culture", "Culture, Heritage & NLP"),
    "catalogue": ("nav_catalogue", "Dataset Catalogue"),
    "sql": ("nav_sql", "SQLite WASM Playground"),
    "dev": ("nav_dev", "Developers & API Hub"),
}

def extract_section(source: str, element_id: str) -> str:
    opening = re.compile(r"<section\b(?=[^>]*\bid=[\"']" + re.escape(element_id) + r"[\"'])[^>]*>", re.I).search(source)
    if not opening:
        raise RuntimeError(f"Required source section not found: {element_id}")
    depth = 0
    tokens = re.finditer(r"</?section\b[^>]*>", source[opening.start():], re.I)
    for token in tokens:
        raw = token.group(0)
        if raw.startswith("</"):
            depth -= 1
            if depth == 0:
                return source[opening.start():opening.start() + token.end()]
        elif not raw.endswith("/>"):
            depth += 1
    raise RuntimeError(f"Unclosed source section: {element_id}")

def visible_section(section: str) -> str:
    end = section.find(">")
    if end < 0:
        raise RuntimeError("Malformed section tag.")
    opening = section[:end + 1]
    opening = re.sub(r'\s+class="([^"]*)"', lambda m: ' class="' + " ".join(
        x for x in m.group(1).split() if x != "hidden") + '"', opening, count=1)
    opening = re.sub(r"\s+hidden(?=[\s>])", "", opening, count=1)
    return opening + section[end + 1:]

def page_heading(key: str) -> str:
    i18n, label = NAV[key]
    return f"""
        <section class="card rounded-2xl p-4 md:p-5 flex flex-wrap items-center justify-between gap-3" aria-label="Section introduction">
          <div class="space-y-1">
            <div class="text-[11px] uppercase tracking-wider text-[#d4af37] font-semibold">AFGHANISTAN · RESEARCH DATA</div>
            <h1 class="font-display text-xl md:text-2xl font-bold text-white" data-i18n="{i18n}">{label}</h1>
          </div>
          <a href="./" class="px-3.5 py-2 rounded-xl bg-white/5 hover:bg-white/10 border border-white/15 text-xs text-slate-200" data-i18n="nav_overview">Executive Overview</a>
        </section>
"""

def convert_navigation(document: str, active: str) -> str:
    start = document.find('id="sidebar-nav"')
    end = document.find("</nav>", start)
    if start < 0 or end < 0:
        raise RuntimeError("Sidebar navigation not found.")
    end += len("</nav>")
    block = document[start:end]
    def desktop(m: re.Match[str]) -> str:
        classes, key, content = m.groups()
        values = [x for x in classes.split() if x != "active"]
        if key == active:
            values.append("active")
        attrs = ' href="' + ROUTES[key] + '" class="' + " ".join(values) + '"'
        if key == active:
            attrs += ' aria-current="page"'
        return "<a" + attrs + ">" + content + "</a>"
    block, count = re.subn(r'<button class="([^"]*)" data-tab="([^"]+)">(.*?)</button>', desktop, block, flags=re.S)
    if count != len(PAGES):
        raise RuntimeError(f"Desktop nav expected {len(PAGES)} links, found {count}.")
    document = document[:start] + block + document[end:]

    start = document.find('id="mobile-nav"')
    end = document.find("</div>", start)
    if start < 0 or end < 0:
        raise RuntimeError("Mobile navigation not found.")
    end += len("</div>")
    block = document[start:end]
    def mobile(m: re.Match[str]) -> str:
        classes, key, i18n, content = m.groups()
        values = [x for x in classes.split() if x not in {
            "bg-emerald-600", "text-white", "bg-white/5", "text-slate-300"}]
        values += ["bg-emerald-600", "text-white"] if key == active else ["bg-white/5", "text-slate-300"]
        return '<a href="' + ROUTES[key] + '" class="' + " ".join(values) + '" data-i18n="' + i18n + '">' + content + "</a>"
    block, count = re.subn(
        r'<button class="([^"]*)" data-tab="([^"]+)" data-i18n="([^"]+)">(.*?)</button>',
        mobile, block, flags=re.S)
    if count != len(PAGES):
        raise RuntimeError(f"Mobile nav expected {len(PAGES)} links, found {count}.")
    return document[:start] + block + document[end:]

def set_metadata(document: str, key: str) -> str:
    folder, _section, _nav, title, description = PAGES[key]
    canonical = BASE_URL + (folder + "/" if folder else "")
    document = re.sub(r"<title>.*?</title>", "<title>" + title + "</title>", document, count=1, flags=re.S)
    document = re.sub(r'<meta name="description" content="[^"]*"',
                      '<meta name="description" content="' + description + '"', document, count=1)
    document = re.sub(r'<link rel="canonical" href="[^"]*"',
                      '<link rel="canonical" href="' + canonical + '"', document, count=1)
    document = re.sub(r'<meta property="og:url" content="[^"]*"',
                      '<meta property="og:url" content="' + canonical + '"', document, count=1)
    document = re.sub(r'<meta property="og:title" content="[^"]*"',
                      '<meta property="og:title" content="' + title + '"', document, count=1)
    document = re.sub(r'<meta name="twitter:title" content="[^"]*"',
                      '<meta name="twitter:title" content="' + title + '"', document, count=1)
    if key != "overview":
        document = re.sub(r'\s*<script type="application/ld\+json">.*?</script>\s*',
                          "\n", document, count=1, flags=re.S)
    if key not in {"overview", "geo"}:
        document = re.sub(r'\s*<link rel="preload" href="data/dashboard_data\.json" as="fetch" crossorigin />\s*',
                          "\n", document, count=1)
    if '<base href="' not in document:
        viewport = re.search(r'<meta name="viewport"[^>]*>', document)
        if not viewport:
            raise RuntimeError("Viewport meta tag missing.")
        document = document[:viewport.end()] + '\n  <base href="' + BASE_HREF + '" />' + document[viewport.end():]
    document = re.sub(r"<body\b([^>]*)>",
                      lambda m: "<body" + re.sub(r'\sdata-page="[^"]*"', "", m.group(1))
                      + ' data-page="' + key + '">', document, count=1)
    return document

def main() -> None:
    if not TEMPLATE.is_file():
        raise FileNotFoundError(f"Missing preserved source template: {TEMPLATE}")
    source = TEMPLATE.read_text(encoding="utf-8")
    main_open = re.search(r"<main\b[^>]*>", source, re.I)
    main_close = source.lower().rfind("</main>")
    if not main_open or main_close <= main_open.end():
        raise RuntimeError("Main document container is malformed.")
    begin = source.find("<!-- Academic research platform hero -->")
    finish = source.find("<!-- TAB 1: Overview --><!-- TAB 1: Overview -->")
    if begin < 0 or finish <= begin:
        raise RuntimeError("Cannot isolate the original overview summary.")
    summary = source[begin:finish]
    footer_begin = source.find("<footer", main_open.end(), main_close)
    footer_finish = source.find("</footer>", footer_begin, main_close) if footer_begin >= 0 else -1
    if footer_begin < 0 or footer_finish < 0:
        raise RuntimeError("Shared footer is missing.")
    footer = source[footer_begin:footer_finish + len("</footer>")]
    prefix, suffix = source[:main_open.end()], source[main_close:]

    for key, (folder, section, _nav, _title, _desc) in PAGES.items():
        content_section = visible_section(extract_section(source, "tab-" + section))
        body = summary + "\n" + content_section + "\n" + footer if key == "overview" else page_heading(key) + "\n" + content_section + "\n" + footer
        document = prefix + "\n" + body + "\n" + suffix
        document = convert_navigation(document, key)
        document = set_metadata(document, key)
        target = DOCS / folder / "index.html" if folder else DOCS / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document, encoding="utf-8", newline="\n")
        print(f"Built {target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)")
    print("All 8 static pages generated. No source dataset or JSON payload was modified.")

if __name__ == "__main__":
    main()

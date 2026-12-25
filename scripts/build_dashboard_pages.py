#!/usr/bin/env python3
"""Build a lossless multi-page GitHub Pages frontend from the preserved dashboard shell."""
from __future__ import annotations
import re
import json
import copy
import datetime as dt
import html
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
TEMPLATE = ROOT / "templates" / "dashboard-shell.html"
BASE_HREF = "/awesome-afghanistan-datasets/"
BASE_URL = "https://sadat113.github.io/awesome-afghanistan-datasets/"

PAGES = {
    "overview": ("", "overview", "overview", "Afghanistan Datasets & Open Data | Research Data Portal",
                 "Explore Afghanistan open data and research datasets: provincial statistics, geospatial maps, climate, economy, culture, Dari and Pashto language resources, and a public API."),
    "geo": ("geography", "geo", "geo", "Afghanistan Map & 34 Provinces | Geographic Data",
            "Explore an interactive map of Afghanistan's 34 provinces, district boundaries, health and education facilities, airports, earthquakes and climate indicators."),
    "macro": ("economy", "macro", "macro", "Afghanistan Economy & Population Data | Open Data",
              "Explore Afghanistan economic and population data, World Bank and IMF indicators, Afghan Afghani exchange-rate snapshots and demographic projections with sources."),
    "climate": ("climate", "climate", "climate", "Afghanistan Climate & Food Price Data | Open Data",
                "Explore Afghanistan climate data from NASA POWER and food-price trends from the World Food Programme, with provincial coverage and source documentation."),
    "culture": ("culture", "culture", "culture", "Afghanistan Culture, Heritage & Language Data",
                "Discover Afghanistan cultural heritage, historical records, academic publications, Dari and Pashto language resources, and linked research references."),
    "catalogue": ("catalogue", "catalogue", "catalogue", "Afghanistan Dataset Catalogue | Search & Metadata",
                  "Search Afghanistan research datasets and review publishers, source evidence, licences, file availability, coverage, quality checks and download links."),
    "sql": ("sql", "sql", "sql", "Afghanistan SQL Playground | SQLite Database",
            "Query the Afghanistan SQLite database in your browser with the WebAssembly SQL playground; explore tables, views and reproducible research examples."),
    "dev": ("developers", "dev", "dev", "Afghanistan Data API & Python SDK | Documentation",
            "Use the Afghanistan public JSON API and OpenAPI specification; find Python SDK setup, endpoint references and integration examples for research applications."),
}
ENGLISH_KEYWORDS = {
    "overview": ["Afghanistan datasets", "Afghanistan open data", "Afghanistan research data", "Afghanistan statistics", "Afghanistan provinces", "Afghanistan geospatial data", "Afghanistan climate data", "Afghanistan economy data", "Dari language data", "Pashto language data", "Afghanistan database", "Afghanistan public API"],
    "geo": ["Afghanistan map", "Afghanistan 34 provinces", "Afghanistan district boundaries", "Afghanistan geographic data", "Afghanistan health facilities", "Afghanistan education facilities", "Afghanistan earthquakes", "Afghanistan GIS data"],
    "macro": ["Afghanistan economy data", "Afghanistan population data", "Afghanistan demographics", "Afghanistan GDP indicators", "Afghan Afghani exchange rate", "World Bank Afghanistan data", "IMF Afghanistan data"],
    "climate": ["Afghanistan climate data", "Afghanistan weather research", "NASA POWER Afghanistan", "Afghanistan food prices", "WFP Afghanistan data", "Afghanistan climate trends", "Afghanistan provincial climate"],
    "culture": ["Afghanistan cultural heritage", "Afghanistan history data", "Afghanistan historical sites", "Afghan biographies references", "Dari language data", "Pashto language data", "Afghanistan academic publications"],
    "catalogue": ["Afghanistan dataset catalogue", "Afghanistan datasets search", "Afghanistan open data catalogue", "Afghanistan data sources", "Afghanistan dataset metadata", "Afghanistan data licences", "Afghanistan research data"],
    "sql": ["Afghanistan SQL database", "Afghanistan SQLite", "Afghanistan DuckDB", "Afghanistan database tables", "SQL open data Afghanistan", "Afghanistan research database"],
    "dev": ["Afghanistan data API", "Afghanistan JSON API", "Afghanistan OpenAPI", "Afghanistan Python SDK", "Afghanistan API documentation", "Afghanistan developer tools"],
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

PERSIAN_SEO = {
    "overview": {
        "title": "دیتاست افغانستان و داده‌های باز | آمار، نقشه و پژوهش",
        "description": "مرجع داده‌های باز افغانستان برای پژوهش؛ جست‌وجوی دیتاست‌های مستند، آمار ملی، داده‌های ۳۴ ولایت، نقشه، اقلیم، اقتصاد، فرهنگ، زبان‌های دری و پشتو و API عمومی.",
        "heading": "پلتفرم پژوهش و داده‌های افغانستان",
        "intro": "مجموعه‌داده‌ها و معلومات افغانستان را در یک مرجع پژوهشی بیابید؛ آمار ملی و ولایتی، نقشه ۳۴ ولایت، داده‌های جغرافیایی، اقتصادی و اقلیمی، منابع فرهنگی و ابزارهای تحلیل را بررسی کنید.",
        "keywords": [
            "داده‌های افغانستان", "دیتاست افغانستان", "دیتاست‌های افغانستان", "مجموعه‌داده افغانستان",
            "داده باز افغانستان", "اطلاعات افغانستان", "معلومات افغانستان", "آمار افغانستان",
            "آمار ۳۴ ولایت افغانستان", "نقشه افغانستان", "اقتصاد افغانستان", "اقلیم افغانستان",
            "آب و هوای افغانستان", "فرهنگ و تاریخ افغانستان", "زبان دری", "فارسی افغانستان",
            "داده‌های پشتو", "پایگاه داده افغانستان", "افغانستان پژوهش"
        ]
    },
    "geo": {
        "title": "نقشه افغانستان و ۳۴ ولایت | داده‌های جغرافیایی",
        "description": "نقشه تعاملی افغانستان و پروفایل ۳۴ ولایت؛ مرزهای ولایتی، مراکز صحی و آموزشی، میدان‌های هوایی، زلزله‌ها و شاخص‌های اقلیمی را بررسی کنید.",
        "heading": "نقشه تعاملی افغانستان و داده‌های ۳۴ ولایت",
        "intro": "نقشه افغانستان، مرزهای ۳۴ ولایت، اطلاعات جغرافیایی، مراکز صحی و آموزشی، میدان‌های هوایی، پیشینه زلزله‌ها و شاخص‌های اقلیمی را به تفکیک ولایت ببینید.",
        "keywords": [
            "نقشه افغانستان", "نقشه ۳۴ ولایت افغانستان", "ولایت‌های افغانستان", "ولایت افغانستان",
            "جغرافیای افغانستان", "داده‌های جغرافیایی افغانستان", "مرز ولایات افغانستان",
            "مراکز صحی افغانستان", "مکاتب افغانستان", "زلزله افغانستان", "اطلس افغانستان"
        ]
    },
    "macro": {
        "title": "اقتصاد افغانستان و آمار جمعیت | داده‌های اقتصادی",
        "description": "داده‌های اقتصادی افغانستان، روند جمعیت، شاخص‌های کلان اقتصادی، نرخ ارز افغانی و پیش‌بینی‌های جمعیتی را با منابع و روش‌شناسی بررسی کنید.",
        "heading": "اقتصاد و جمعیت افغانستان",
        "intro": "شاخص‌های اقتصاد افغانستان، آمار جمعیت، روندهای کلان اقتصادی، نرخ ارز افغانی و داده‌های مالی را با ارجاع به منابع اصلی بررسی کنید.",
        "keywords": [
            "اقتصاد افغانستان", "آمار اقتصادی افغانستان", "داده‌های اقتصادی افغانستان",
            "جمعیت افغانستان", "آمار نفوس افغانستان", "نرخ ارز افغانی", "نرخ دالر به افغانی",
            "GDP افغانستان", "تولید ناخالص داخلی افغانستان", "داده‌های مالی افغانستان"
        ]
    },
    "climate": {
        "title": "اقلیم و آب‌وهوای افغانستان | داده‌های اقلیمی و قیمت مواد غذایی",
        "description": "سری‌های اقلیمی افغانستان، بارندگی، دما، تغییرات اقلیمی و داده‌های قیمت مواد غذایی را با داده‌های منابع پژوهشی بررسی کنید.",
        "heading": "اقلیم، آب‌وهوا و قیمت مواد غذایی افغانستان",
        "intro": "داده‌های اقلیمی افغانستان، تغییرات دما، بارندگی، شاخص‌های آب‌وهوا و روند قیمت مواد غذایی را در مرکزهای ولایتی بررسی کنید.",
        "keywords": [
            "اقلیم افغانستان", "آب و هوای افغانستان", "تغییرات اقلیمی افغانستان",
            "داده‌های آب‌وهوا افغانستان", "بارندگی افغانستان", "دمای افغانستان",
            "قیمت مواد غذایی افغانستان", "قیمت خوراکه افغانستان", "داده‌های محیط زیستی افغانستان"
        ]
    },
    "culture": {
        "title": "فرهنگ و تاریخ افغانستان | شاعران، دانشمندان و میراث فرهنگی",
        "description": "تاریخ و میراث فرهنگی افغانستان، شاعران و ادیبان، دانشمندان، ورزشکاران، هنرمندان، زبان‌های دری و پشتو و منابع پژوهشی را مرور کنید.",
        "heading": "فرهنگ، تاریخ و میراث افغانستان",
        "intro": "با شاعران و ادیبان، دانشمندان و اندیشمندان، ورزشکاران، هنرمندان و تاریخ‌نگاران افغانستان آشنا شوید و میراث فرهنگی و منابع زبان‌های دری و پشتو را بررسی کنید.",
        "keywords": [
            "تاریخ افغانستان", "فرهنگ افغانستان", "میراث فرهنگی افغانستان", "شاعران افغانستان",
            "شاعران فارسی افغانستان", "شاعران دری", "مولانا بلخی", "سنایی غزنوی",
            "دقیقی بلخی", "دانشمندان افغانستان", "ابوریحان بیرونی", "ابن سینا",
            "ورزشکاران افغانستان", "زبان دری", "زبان پشتو", "ادبیات فارسی افغانستان"
        ]
    },
    "catalogue": {
        "title": "کاتالوگ دیتاست‌های افغانستان | فهرست مجموعه‌داده‌های باز",
        "description": "کاتالوگ داده‌های افغانستان را جست‌وجو کنید؛ ناشر، مجوز، تعداد رکوردها، فایل‌های موجود، وضعیت اعتبارسنجی و پیوند منبع هر دیتاست را ببینید.",
        "heading": "فهرست و کاتالوگ مجموعه‌داده‌های افغانستان",
        "intro": "برای یافتن دیتاست افغانستان و مجموعه‌داده‌های باز، بر اساس عنوان، حوزه، ناشر، مجوز استفاده و وضعیت دسترسی جست‌وجو کنید.",
        "keywords": [
            "کاتالوگ دیتاست افغانستان", "فهرست داده‌های افغانستان", "دیتاست افغانستان",
            "مجموعه داده افغانستان", "داده‌های باز افغانستان", "دانلود دیتاست افغانستان",
            "منابع داده افغانستان", "مجوز داده‌ها", "کاتالوگ پژوهشی افغانستان"
        ]
    },
    "sql": {
        "title": "پایگاه داده افغانستان و محیط SQL | SQLite و DuckDB",
        "description": "پایگاه داده پژوهشی افغانستان را با SQLite و DuckDB بررسی کنید؛ جدول‌ها، نماهای SQL و نمونه پرس‌وجوها را در مرورگر اجرا کنید.",
        "heading": "پایگاه داده افغانستان و محیط اجرای SQL",
        "intro": "ساختار پایگاه داده افغانستان، جدول‌های SQLite، نماهای تحلیلی DuckDB و نمونه پرس‌وجوهای SQL را برای تحلیل بازتولیدپذیر بررسی کنید.",
        "keywords": [
            "پایگاه داده افغانستان", "بانک اطلاعات افغانستان", "دیتابیس افغانستان",
            "SQLite افغانستان", "DuckDB افغانستان", "SQL افغانستان",
            "جدول‌های داده افغانستان", "پرس‌وجوی داده‌های افغانستان"
        ]
    },
    "dev": {
        "title": "API داده‌های افغانستان | مستندات برنامه‌نویسان و SDK",
        "description": "رابط برنامه‌نویسی داده‌های افغانستان، API عمومی JSON، مستندات OpenAPI، کتابخانه Python، نمونه کدها و شیوه دسترسی به داده‌ها را ببینید.",
        "heading": "API و ابزارهای برنامه‌نویسی داده‌های افغانستان",
        "intro": "از API داده‌های افغانستان، فایل‌های JSON، مستندات OpenAPI و SDK پایتون برای ساخت ابزارهای پژوهشی و برنامه‌های داده‌محور استفاده کنید.",
        "keywords": [
            "API افغانستان", "API داده‌های افغانستان", "Afghanistan API",
            "JSON API افغانستان", "OpenAPI افغانستان", "Python SDK افغانستان",
            "داده‌های افغانستان برای برنامه‌نویسان", "رابط برنامه‌نویسی افغانستان"
        ]
    }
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

def page_heading(key: str, locale: str = "fa") -> str:
    i18n, label = NAV[key]
    is_fa = locale == "fa"
    heading = PERSIAN_SEO[key]["heading"] if is_fa else label
    intro = PERSIAN_SEO[key]["intro"] if is_fa else PAGES[key][4]
    back_href = "en/" if locale == "en" else "./"
    eyebrow = "افغانستان · داده‌های پژوهشی" if is_fa else "AFGHANISTAN · RESEARCH DATA"
    back_label = "نمای کلی" if is_fa else "Executive Overview"
    return f"""
        <section class="card rounded-2xl p-4 md:p-5 flex flex-wrap items-center justify-between gap-3" aria-label="Section introduction">
          <div class="space-y-1">
            <div class="text-[11px] uppercase tracking-wider text-[#d4af37] font-semibold">{html.escape(eyebrow)}</div>
            <h1 class="font-display text-xl md:text-2xl font-bold text-white">{html.escape(heading)}</h1>
            <p class="text-sm text-slate-300 leading-relaxed max-w-4xl">{html.escape(intro)}</p>
          </div>
          <a href="{back_href}" class="px-3.5 py-2 rounded-xl bg-white/5 hover:bg-white/10 border border-white/15 text-xs text-slate-200">{html.escape(back_label)}</a>
        </section>
"""


def convert_navigation(document: str, active: str, locale: str = "fa") -> str:
    route_map = {
        key: (("en/" if route == "./" else "en/" + route) if locale == "en" else route)
        for key, route in ROUTES.items()
    }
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
        attrs = ' href="' + route_map[key] + '" class="' + " ".join(values) + '"'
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
        return '<a href="' + route_map[key] + '" class="' + " ".join(values) + '" data-i18n="' + i18n + '">' + content + "</a>"
    block, count = re.subn(
        r'<button class="([^"]*)" data-tab="([^"]+)" data-i18n="([^"]+)">(.*?)</button>',
        mobile, block, flags=re.S)
    if count != len(PAGES):
        raise RuntimeError(f"Mobile nav expected {len(PAGES)} links, found {count}.")
    return document[:start] + block + document[end:]


def _set_meta_content(document: str, attribute: str, name: str, content: str) -> str:
    escaped = html.escape(content, quote=True)
    pattern = re.compile(r'<meta\b(?=[^>]*\b' + re.escape(attribute) + r'=["\']' + re.escape(name) + r'["\'])[^>]*>', re.I)
    match = pattern.search(document)
    if match:
        tag = match.group(0)
        if re.search(r'\bcontent=["\'][^"\']*["\']', tag, re.I):
            tag = re.sub(r'\bcontent=["\'][^"\']*["\']', 'content="' + escaped + '"', tag, count=1, flags=re.I)
        else:
            tag = tag[:-1] + ' content="' + escaped + '">'
        return document[:match.start()] + tag + document[match.end():]
    tag = '<meta ' + attribute + '="' + html.escape(name, quote=True) + '" content="' + escaped + '" />'
    return document.replace("</head>", "  " + tag + "\n</head>", 1)


def _replace_i18n_text(document: str, key: str, value: str) -> str:
    pattern = re.compile(
        r'(<([A-Za-z][A-Za-z0-9]*)\b(?=[^>]*\bdata-i18n=["\']' + re.escape(key) + r'["\'])[^>]*>).*?(</\2>)',
        re.S
    )
    return pattern.sub(lambda m: m.group(1) + html.escape(value) + m.group(3), document, count=1)


def _language_alternates(fa_url: str, en_url: str) -> str:
    alternates = [
        ("fa-AF", fa_url),
        ("fa", fa_url),
        ("en", en_url),
        ("x-default", fa_url),
    ]
    return "\n".join(
        '  <link rel="alternate" hreflang="' + language + '" href="' + url + '" />'
        for language, url in alternates
    )


def set_metadata(document: str, key: str, locale: str = "fa") -> str:
    folder, _section, _nav, english_title, english_description = PAGES[key]
    is_fa = locale == "fa"
    fa_page = PERSIAN_SEO[key]
    title = fa_page["title"] if is_fa else english_title
    description = fa_page["description"] if is_fa else english_description
    keywords = ", ".join(fa_page["keywords"] if is_fa else ENGLISH_KEYWORDS[key])
    language_code = "fa-AF" if is_fa else "en"
    direction = "rtl" if is_fa else "ltr"
    folder_path = folder + "/" if folder else ""
    fa_url = BASE_URL + folder_path
    en_url = BASE_URL + "en/" + folder_path
    canonical = fa_url if is_fa else en_url

    document = re.sub(r"<title>.*?</title>", "<title>" + html.escape(title) + "</title>", document, count=1, flags=re.S)
    document = _set_meta_content(document, "name", "description", description)
    document = _set_meta_content(document, "name", "keywords", keywords)
    document = _set_meta_content(document, "property", "og:title", title)
    document = _set_meta_content(document, "property", "og:description", description)
    document = _set_meta_content(document, "property", "og:url", canonical)
    document = _set_meta_content(document, "property", "og:locale", "fa_AF" if is_fa else "en_US")
    document = _set_meta_content(document, "property", "og:locale:alternate", "en_US" if is_fa else "fa_AF")
    image_alt = (
        "نمای شهر کابل و کوه‌های هندوکش؛ پلتفرم داده‌های باز و پژوهشی افغانستان"
        if is_fa else
        "Kabul skyline and Hindu Kush mountains — Afghanistan open research data platform"
    )
    document = _set_meta_content(document, "property", "og:image:alt", image_alt)
    document = _set_meta_content(document, "name", "twitter:title", title)
    document = _set_meta_content(document, "name", "twitter:description", description)
    document = _set_meta_content(document, "name", "twitter:image:alt", image_alt)
    document = _set_meta_content(document, "name", "robots", "index, follow, max-image-preview:large")

    document = re.sub(r'(<link rel="canonical" href=")[^"]*(")', r'\g<1>' + canonical + r'\2', document, count=1)
    document = re.sub(r'\s*<link rel="alternate" hreflang="[^"]+" href="[^"]+"\s*/?>', "", document, flags=re.I)
    alternates = _language_alternates(fa_url, en_url)
    canonical_match = re.search(r'<link rel="canonical" href="[^"]+"\s*/?>', document, re.I)
    if canonical_match:
        document = document[:canonical_match.end()] + "\n" + alternates + document[canonical_match.end():]

    document = re.sub(
        r'(<html\b[^>]*?\blang=")[^"]*(")',
        lambda m: m.group(1) + language_code + m.group(2),
        document, count=1, flags=re.I
    )
    document = re.sub(
        r'(<html\b[^>]*?\bdir=")[^"]*(")',
        lambda m: m.group(1) + direction + m.group(2),
        document, count=1, flags=re.I
    )

    # Make the first visible hero content genuinely Persian/Dari in the source HTML,
    # rather than depending only on client-side language switching.
    if is_fa and key == "overview":
        hero_translation = {
            "home_eyebrow": "افغانستان · داده‌های پژوهشی · تحلیل بازتولیدپذیر",
            "hero_badge": "کشف داده‌های افغانستان · ابزارهای پژوهش دوزبانه",
            "hero_title": "پلتفرم پژوهش و داده‌های افغانستان",
            "hero_desc": fa_page["intro"],
            "hero_meta": "پایگاه داده نسخهٔ ۵٫۰٫۰ · رابط دری و انگلیسی",
            "cta_catalogue": "مرور مجموعه‌داده‌ها",
        }
        for phrase_key, phrase_value in hero_translation.items():
            document = _replace_i18n_text(document, phrase_key, phrase_value)

    # Keep one accurate, language-specific structured-data block on every dashboard page.
    jsonld_match = re.search(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', document, re.S)
    if key != "overview" and jsonld_match:
        document = document[:jsonld_match.start()] + document[jsonld_match.end():]
        jsonld_match = None
    if key == "overview" and jsonld_match:
        try:
            structured = json.loads(jsonld_match.group(1))
        except json.JSONDecodeError as error:
            raise RuntimeError("The dashboard Dataset JSON-LD is invalid.") from error
        structured["name"] = title
        structured["alternateName"] = [
            "پلتفرم پژوهش و داده‌های افغانستان",
            "Afghanistan Research Data Platform",
            "پایگاه داده‌های باز افغانستان",
        ]
        structured["description"] = description
        structured["url"] = canonical
        structured["inLanguage"] = language_code
        structured["dateModified"] = dt.date.today().isoformat()
        structured["keywords"] = fa_page["keywords"] if is_fa else ENGLISH_KEYWORDS[key]
        structured["mainEntityOfPage"] = canonical
    else:
        if jsonld_match:
            document = document[:jsonld_match.start()] + document[jsonld_match.end():]
        structured = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": title,
            "description": description,
            "url": canonical,
            "inLanguage": language_code,
            "dateModified": dt.date.today().isoformat(),
            "isPartOf": {
                "@id": BASE_URL + "#website"
            },
            "about": {
                "@type": "Country",
                "name": "Afghanistan"
            }
        }
        jsonld_match = None

    structured_script = '<script type="application/ld+json">\n' + json.dumps(
        structured, ensure_ascii=False, indent=2
    ) + '\n</script>'
    if jsonld_match and key == "overview":
        document = document[:jsonld_match.start()] + structured_script + document[jsonld_match.end():]
    else:
        document = document.replace("</head>", structured_script + "\\n</head>", 1)

    if key == "overview":
        website_schema = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "@id": BASE_URL + "#website",
            "url": BASE_URL,
            "name": "Afghanistan Research Data Platform",
            "alternateName": [
                "Awesome Afghanistan Datasets",
                "داده‌های باز افغانستان",
                "پایگاه داده‌های باز افغانستان"
            ],
            "description": (
                "A bilingual open research data platform for Afghanistan, with documented datasets, "
                "statistics, geospatial resources and public data tools."
            ),
            "inLanguage": ["fa-AF", "en"],
            "publisher": {
                "@type": "Person",
                "name": "Syed Hadi Mosavi",
                "url": "https://github.com/sadat113"
            }
        }
        website_script = '<script type="application/ld+json">\\n' + json.dumps(
            website_schema, ensure_ascii=False, indent=2
        ) + '\\n</script>'
        document = document.replace("</head>", website_script + "\\n</head>", 1)

    if '<base href="' not in document:
        viewport = re.search(r'<meta name="viewport"[^>]*>', document)
        if not viewport:
            raise RuntimeError("Viewport meta tag missing.")
        document = document[:viewport.end()] + '\n  <base href="' + BASE_HREF + '" />' + document[viewport.end():]
    if key not in {"overview", "geo"}:
        document = re.sub(
            r'\s*<link rel="preload" href="data/dashboard_data\.json" as="fetch" crossorigin />\s*',
            "\n", document, count=1
        )
    document = re.sub(
        r"<body\b([^>]*)>",
        lambda m: "<body" + re.sub(r'\sdata-page="[^"]*"', "", m.group(1)) + ' data-page="' + key + '">',
        document, count=1
    )
    if not is_fa:
        # The base URL stays at the repository root so shared assets and data load once;
        # internal dashboard links are explicitly routed into /en/.
        for route in ("geography/", "economy/", "climate/", "culture/", "catalogue/", "sql/", "developers/"):
            document = re.sub(r'href="' + re.escape(route) + r'"', 'href="en/' + route + '"', document)
        document = document.replace('href="./"', 'href="en/"')
    return document


def build_multilingual_sitemap() -> None:
    sitemap_path = DOCS / "sitemap.xml"
    if not sitemap_path.is_file():
        raise FileNotFoundError("docs/sitemap.xml is required to add multilingual alternates.")
    sitemap_ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml_ns = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", sitemap_ns)
    ET.register_namespace("xhtml", xhtml_ns)
    tree = ET.parse(sitemap_path)
    root = tree.getroot()
    if root.tag != "{" + sitemap_ns + "}urlset":
        raise RuntimeError("The sitemap root element is not a sitemap urlset.")

    def get_loc(entry: ET.Element) -> str:
        loc = entry.find("{" + sitemap_ns + "}loc")
        return (loc.text or "").strip() if loc is not None else ""

    by_url = {get_loc(entry): entry for entry in root.findall("{" + sitemap_ns + "}url")}
    today = dt.date.today().isoformat()
    for key, (folder, _section, _nav, _title, _description) in PAGES.items():
        relative = folder + "/" if folder else ""
        fa_url = BASE_URL + relative
        en_url = BASE_URL + "en/" + relative
        fa_entry = by_url.get(fa_url)
        if fa_entry is None:
            fa_entry = ET.SubElement(root, "{" + sitemap_ns + "}url")
            ET.SubElement(fa_entry, "{" + sitemap_ns + "}loc").text = fa_url
            by_url[fa_url] = fa_entry
        en_entry = by_url.get(en_url)
        if en_entry is None:
            en_entry = copy.deepcopy(fa_entry)
            for child in list(en_entry):
                if child.tag == "{" + sitemap_ns + "}loc" or child.tag == "{" + xhtml_ns + "}link":
                    en_entry.remove(child)
            loc = ET.Element("{" + sitemap_ns + "}loc")
            loc.text = en_url
            en_entry.insert(0, loc)
            root.append(en_entry)
            by_url[en_url] = en_entry

        for entry in (fa_entry, en_entry):
            for child in list(entry):
                if child.tag == "{" + xhtml_ns + "}link":
                    entry.remove(child)
            lastmod = entry.find("{" + sitemap_ns + "}lastmod")
            if lastmod is None:
                lastmod = ET.SubElement(entry, "{" + sitemap_ns + "}lastmod")
            lastmod.text = today
            for language, href in (("fa-AF", fa_url), ("fa", fa_url), ("en", en_url), ("x-default", fa_url)):
                ET.SubElement(entry, "{" + xhtml_ns + "}link", {
                    "rel": "alternate", "hreflang": language, "href": href
                })

    ET.indent(tree, space="  ")
    tree.write(sitemap_path, encoding="utf-8", xml_declaration=True)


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
        for locale in ("fa", "en"):
            heading = page_heading(key, locale)
            body = summary + "\n" + content_section + "\n" + footer if key == "overview" else heading + "\n" + content_section + "\n" + footer
            document = prefix + "\n" + body + "\n" + suffix
            document = convert_navigation(document, key, locale)
            document = set_metadata(document, key, locale)
            if locale == "fa":
                target = DOCS / folder / "index.html" if folder else DOCS / "index.html"
            else:
                target = DOCS / "en" / folder / "index.html" if folder else DOCS / "en" / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(document, encoding="utf-8", newline="\n")
            print(f"Built {target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)")

    build_multilingual_sitemap()
    print("Built 8 Persian/Dari pages and 8 English pages, with reciprocal hreflang metadata and sitemap alternates.")


if __name__ == "__main__":
    main()

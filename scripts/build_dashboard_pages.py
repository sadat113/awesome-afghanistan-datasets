#!/usr/bin/env python3
"""Build a lossless multi-page GitHub Pages frontend from the preserved dashboard shell."""
# Homepage SEO titles, descriptions and keywords must describe Afghanistan datasets and verified data domains.
from __future__ import annotations
import re
import json
import copy
import datetime as dt
import csv
import html
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
TEMPLATE = ROOT / "templates" / "dashboard-shell.html"
BASE_HREF = "/awesome-afghanistan-datasets/"
BASE_URL = "https://sadat113.github.io/awesome-afghanistan-datasets/"

PAGES = {
    "overview": ("", "overview", "overview", "Awesome Afghanistan Datasets | Afghanistan Database & Dataset Catalogue",
                 "Afghanistan database and dataset catalogue for provincial statistics, population, economy, geography, GIS, climate, earthquakes, health, education, agriculture, history, culture, and Dari and Pashto language data."),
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
    "overview": ["Afghanistan database","Afghanistan datasets","Afghanistan dataset catalogue","Afghanistan open data","Afghanistan statistics datasets","Afghanistan provincial data","Afghanistan population data","Afghanistan economy datasets","Afghanistan geospatial data","Afghanistan GIS datasets","Afghanistan climate data","Afghanistan earthquake datasets","Afghanistan health datasets","Afghanistan education datasets","Afghanistan agriculture datasets","Afghanistan environment datasets","Afghanistan natural resources datasets","Afghanistan history datasets","Afghanistan culture datasets","Afghanistan cultural heritage data","Afghanistan literature datasets","Afghanistan tourism datasets","Afghanistan sports datasets","Dari language datasets Afghanistan","Pashto language datasets Afghanistan","Dari NLP datasets Afghanistan"],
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
        "title": "Awesome Afghanistan Datasets | دیتابیس و دیتاست‌های افغانستان | کاتالوگ داده‌های باز",
        "description": "دیتابیس و کاتالوگ دیتاست‌های افغانستان؛ شامل آمار ولایتی، جمعیت، اقتصاد، جغرافیا و GIS، اقلیم، زمین‌لرزه، صحت، آموزش، زراعت، تاریخ، میراث فرهنگی، ادبیات، گردشگری، ورزش و داده‌های زبان دری و پشتو.",
        "heading": "Awesome Afghanistan Datasets",
        "intro": "دیتابیس و کاتالوگ دیتاست‌های افغانستان را برای یافتن آمار ولایتی، جمعیت، اقتصاد، جغرافیا و GIS، اقلیم، زمین‌لرزه، صحت، آموزش، زراعت، تاریخ، میراث فرهنگی، ادبیات، گردشگری، ورزش و منابع زبان‌های دری و پشتو بررسی کنید. منبع، وضعیت دسترسی و مجوز هر رکورد جداگانه مشخص شده است.",
        "keywords": [
          "دیتابیس افغانستان",
          "پایگاه داده افغانستان",
          "دیتاست افغانستان",
          "دیتاست‌های افغانستان",
          "کاتالوگ دیتاست‌های افغانستان",
          "مجموعه‌داده‌های افغانستان",
          "داده‌های باز افغانستان",
          "داده‌های آماری افغانستان",
          "دیتاست آمار ولایات افغانستان",
          "داده‌های جمعیت افغانستان",
          "داده‌های اقتصاد افغانستان",
          "دیتاست جغرافیایی افغانستان",
          "دیتاست GIS افغانستان",
          "داده‌های اقلیمی افغانستان",
          "دیتاست زمین‌لرزه افغانستان",
          "دیتاست صحت افغانستان",
          "دیتاست آموزش افغانستان",
          "دیتاست زراعت افغانستان",
          "دیتاست محیط زیست افغانستان",
          "دیتاست منابع طبیعی افغانستان",
          "دیتاست تاریخ افغانستان",
          "دیتاست فرهنگ افغانستان",
          "داده‌های میراث فرهنگی افغانستان",
          "دیتاست ادبیات افغانستان",
          "داده‌های گردشگری افغانستان",
          "داده‌های ورزش افغانستان",
          "دیتاست زبان دری افغانستان",
          "دیتاست زبان پشتو افغانستان",
          "داده‌های پردازش زبان طبیعی دری"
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

    if key == "overview" and not is_fa:
        document = _replace_i18n_text(document, "hero_title", "Awesome Afghanistan Datasets")

    if key == "culture":
        document = localize_culture_controls(document, is_fa)

    # Make the first visible hero content genuinely Persian/Dari in the source HTML,
    # rather than depending only on client-side language switching.
    if is_fa and key == "overview":
        hero_translation = {
            "home_eyebrow": "افغانستان · دیتاست‌ها و پایگاه داده · پژوهش",
            "hero_badge": "کاتالوگ دیتاست‌های افغانستان · جست‌وجوی دوزبانه",
            "hero_title": "Awesome Afghanistan Datasets",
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
            "دیتابیس افغانستان",
            "کاتالوگ دیتاست‌های افغانستان",
            "Afghanistan Database",
            "Afghanistan Dataset Catalogue",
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
        document = document.replace("</head>", structured_script + "\n</head>", 1)

    if key == "overview":
        website_schema = {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "@id": BASE_URL + "#website",
            "url": BASE_URL,
            "name": "Awesome Afghanistan Datasets",
            "alternateName": [
                "Afghanistan Database",
                "Afghanistan Dataset Catalogue",
                "دیتابیس افغانستان",
                "کاتالوگ دیتاست‌های افغانستان"
            ],
            "description": (
                "Bilingual Afghanistan database and dataset catalogue for provincial statistics, population, "
                "economy, geography, GIS, climate, earthquakes, health, education, agriculture, history, "
                "cultural heritage, literature, tourism, sports, and Dari and Pashto language data."
            ),
            "keywords": ENGLISH_KEYWORDS["overview"] + PERSIAN_SEO["overview"]["keywords"],
            "inLanguage": ["fa-AF", "en"],
            "publisher": {
                "@type": "Person",
                "name": "Syed Hadi Mosavi",
                "url": "https://github.com/sadat113"
            }
        }
        website_script = '<script type="application/ld+json">\n' + json.dumps(
            website_schema, ensure_ascii=False, indent=2
        ) + '\n</script>'
        document = document.replace("</head>", website_script + "\n</head>", 1)
        catalog_schema = build_data_catalog_schema()
        catalog_script = '<script type="application/ld+json">\n' + json.dumps(
            catalog_schema, ensure_ascii=False, indent=2
        ) + '\n</script>'
        software_schema = {
            "@context": "https://schema.org",
            "@type": "SoftwareSourceCode",
            "name": "Awesome Afghanistan Datasets — source code",
            "codeRepository": "https://github.com/sadat113/awesome-afghanistan-datasets",
            "license": "https://opensource.org/licenses/MIT",
            "description": "MIT applies to the project's source code and API schema only. Underlying datasets retain their own source-specific licences and reuse terms."
        }
        software_script = '<script type="application/ld+json">\n' + json.dumps(
            software_schema, ensure_ascii=False, indent=2
        ) + '\n</script>'
        document = document.replace("</head>", catalog_script + "\n" + software_script + "\n</head>", 1)

    if key == "culture":
        culture_dataset_schema = build_culture_dataset_schema(locale)
        culture_breadcrumb = build_breadcrumb_schema(
            canonical,
            title,
            [
                (BASE_URL + ("en/" if not is_fa else ""), "Home" if not is_fa else "خانه"),
                (canonical, "Culture & Heritage" if not is_fa else "فرهنگ و میراث")
            ]
        )
        for extra_schema in (culture_dataset_schema, culture_breadcrumb):
            extra_script = '<script type="application/ld+json">\n' + json.dumps(
                extra_schema, ensure_ascii=False, indent=2
            ) + '\n</script>'
            document = document.replace("</head>", extra_script + "\n</head>", 1)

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



def _read_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _catalogue_context():
    datasets = _read_json(ROOT / "catalogue" / "datasets.json")
    translations = _read_json(DOCS / "data" / "dataset_translations.json").get("datasets", {})
    with (ROOT / "catalogue" / "licenses.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        licences = {row["license_id"]: row for row in csv.DictReader(handle)}
    with (ROOT / "catalogue" / "files.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        files = {row["relative_path"]: row for row in csv.DictReader(handle)}
    return datasets, translations, licences, files


def _dataset_slug(dataset_id: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", dataset_id.lower()).strip("-")


def _dataset_paths(record: dict, file_index: dict) -> list[str]:
    candidates = []
    for field in ("processed_file_paths", "raw_file_paths"):
        value = record.get(field) or ""
        candidates.extend(part.strip() for part in str(value).split(";") if part.strip())
    output = []
    for relative in candidates:
        if relative in file_index and (ROOT / relative).is_file() and relative not in output:
            output.append(relative)
    return output


def _eligible_dataset_records():
    datasets, translations, licences, files = _catalogue_context()
    eligible = []
    for record in datasets:
        licence_id = str(record.get("license_id") or "")
        licence = licences.get(licence_id) or {}
        try:
            redistributable = int(record.get("redistribution_allowed") or 0) == 1
        except (TypeError, ValueError):
            redistributable = False
        if not redistributable or licence.get("license_status") != "open_redistributable":
            continue
        if not (licence.get("license_url") or "").startswith("https://"):
            continue
        paths = _dataset_paths(record, files)
        if not paths:
            continue
        eligible.append((record, licence, paths, translations.get(record.get("dataset_id"), {})))
    return eligible


def _distribution_objects(paths: list[str], file_index: dict) -> list[dict]:
    formats = {
        ".csv": "text/csv", ".geojson": "application/geo+json",
        ".json": "application/json", ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".zip": "application/zip", ".txt": "text/plain", ".parquet": "application/vnd.apache.parquet",
    }
    distributions = []
    for relative in paths:
        extension = Path(relative).suffix.lower()
        distributions.append({
            "@type": "DataDownload",
            "name": Path(relative).name,
            "encodingFormat": formats.get(extension, "application/octet-stream"),
            "contentUrl": "https://raw.githubusercontent.com/sadat113/awesome-afghanistan-datasets/main/" + relative
        })
    return distributions


def _make_dataset_schema(record: dict, licence: dict, paths: list[str], page_url: str,
                         locale: str, translated: dict | None = None) -> dict:
    translated = translated or {}
    is_fa = locale == "fa"
    name = translated.get("title_fa") if is_fa else None
    description = translated.get("description_fa") if is_fa else None
    name = name or record.get("title") or record.get("dataset_id")
    description = description or record.get("description") or (
        "Afghanistan research dataset with source metadata and verified local distribution files."
    )
    keywords = [
        "Afghanistan", "Afghanistan open data", str(record.get("category") or ""),
        str(record.get("subcategory") or ""), str(record.get("section_name") or "")
    ]
    keywords = list(dict.fromkeys(item for item in keywords if item))
    publisher = str(record.get("publisher") or "Source publisher")
    schema = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": name,
        "description": description,
        "url": page_url,
        "license": licence["license_url"],
        "creator": {"@type": "Organization", "name": publisher},
        "publisher": {"@type": "Organization", "name": publisher},
        "keywords": keywords,
        "spatialCoverage": "Afghanistan",
        "distribution": _distribution_objects(paths, _catalogue_context()[3]),
        "isAccessibleForFree": True,
        "inLanguage": "fa-AF" if is_fa else "en",
        "version": "5.0.0"
    }
    if record.get("temporal_coverage_start"):
        start = str(record["temporal_coverage_start"])
        end = str(record.get("temporal_coverage_end") or start)
        schema["temporalCoverage"] = start + "/" + end
    return schema


def build_breadcrumb_schema(page_url: str, page_name: str, crumbs: list[tuple[str, str]]) -> dict:
    elements = []
    for position, (url, name) in enumerate(crumbs, start=1):
        elements.append({
            "@type": "ListItem",
            "position": position,
            "name": name,
            "item": url
        })
    elements.append({
        "@type": "ListItem",
        "position": len(elements) + 1,
        "name": page_name,
        "item": page_url
    })
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": elements
    }


_FA_DATASET_OVERRIDES = {
    "AFG05-KG-015": {
        "title_fa": "استخراج‌های ویکی‌داده درباره افغانستان: افراد، نویسندگان و مکان‌ها",
        "description_fa": "مجموعه‌ای از برش‌های داده‌ای استخراج‌شده از ویکی‌داده درباره افراد مرتبط با افغانستان، نویسندگان، شاعران و مکان‌های فرهنگی. این رکورد یک مجموعهٔ ثابت و نهایی نیست؛ روش و تاریخ هر استخراج باید جداگانه ثبت شود."
    }
}


def _safe_external_url(value: str | None) -> str:
    value = str(value or "").strip()
    if value.startswith("https://") or value.startswith("http://"):
        return html.escape(value, quote=True)
    return ""


def render_dataset_page(record: dict, licence: dict, paths: list[str], translated: dict,
                        locale: str, canonical: str, alternate_fa: str | None = None,
                        alternate_en: str | None = None) -> str:
    is_fa = locale == "fa"
    translated = {**translated, **_FA_DATASET_OVERRIDES.get(record.get("dataset_id"), {})}
    name = (translated.get("title_fa") if is_fa else None) or record.get("title") or record["dataset_id"]
    description = (translated.get("description_fa") if is_fa else None) or record.get("description") or name
    title = (name + " | دیتاست افغانستان") if is_fa else (name + " | Afghanistan Dataset")
    meta_description = re.sub(r"\s+", " ", str(description)).strip()
    if len(meta_description) > 280:
        meta_description = meta_description[:277].rsplit(" ", 1)[0] + "..."
    lang_code = "fa-AF" if is_fa else "en"
    locale_code = "fa_AF" if is_fa else "en_US"
    home_url = BASE_URL if is_fa else BASE_URL + "en/"
    catalogue_url = BASE_URL + ("catalogue/" if is_fa else "en/catalogue/")
    cultural_url = BASE_URL + ("culture/" if is_fa else "en/culture/")
    licence_name = licence.get("license_name") or record.get("license_id")
    distributions = _distribution_objects(paths, _catalogue_context()[3])
    dataset_schema = _make_dataset_schema(record, licence, paths, canonical, locale, translated)
    breadcrumb = build_breadcrumb_schema(
        canonical, name,
        [(home_url, "خانه" if is_fa else "Home"),
         (catalogue_url, "کاتالوگ دیتاست‌ها" if is_fa else "Dataset catalogue")]
    )
    alternates = []
    if alternate_fa and alternate_en:
        alternates = [
            '<link rel="alternate" hreflang="fa-AF" href="' + html.escape(alternate_fa, quote=True) + '" />',
            '<link rel="alternate" hreflang="fa" href="' + html.escape(alternate_fa, quote=True) + '" />',
            '<link rel="alternate" hreflang="en" href="' + html.escape(alternate_en, quote=True) + '" />',
            '<link rel="alternate" hreflang="x-default" href="' + html.escape(alternate_en, quote=True) + '" />'
        ]
    distribution_links = "".join(
        '<li><a href="' + html.escape(item["contentUrl"], quote=True) + '">' +
        html.escape(item["name"]) + " (" + html.escape(item["encodingFormat"]) + ")</a></li>"
        for item in distributions
    )
    source_url = _safe_external_url(record.get("source_url"))
    source_link = (
        '<a href="' + source_url + '" rel="noopener noreferrer"> ' +
        ("مشاهدهٔ ناشر اصلی" if is_fa else "Visit source publisher") + "</a>"
    ) if source_url else ""
    licence_url = _safe_external_url(licence.get("license_url"))
    code_note = (
        "مجوز MIT مخزن فقط به کد پروژه مربوط است؛ مجوز این داده طبق فرادادهٔ منبع جداگانه مشخص شده است."
        if is_fa else
        "The repository's MIT licence applies to project code only; this dataset uses the source-specific licence shown above."
    )
    direction_label = "rtl" if is_fa else "ltr"
    back_label = "بازگشت به فرهنگ و میراث" if is_fa else "Back to culture and heritage"
    schema_blocks = [dataset_schema, breadcrumb]
    schema_html = "".join(
        '<script type="application/ld+json">\n' +
        json.dumps(item, ensure_ascii=False, indent=2) +
        '\n</script>\n' for item in schema_blocks
    )
    return f"""<!doctype html>
<html lang="{lang_code}" dir="{direction_label}">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(meta_description, quote=True)}" />
<meta name="author" content="Syed Hadi Mosavi" />
<meta name="robots" content="index, follow, max-image-preview:large" />
<link rel="canonical" href="{html.escape(canonical, quote=True)}" />
{chr(10).join(alternates)}
<meta property="og:type" content="article" />
<meta property="og:title" content="{html.escape(title, quote=True)}" />
<meta property="og:description" content="{html.escape(meta_description, quote=True)}" />
<meta property="og:url" content="{html.escape(canonical, quote=True)}" />
<meta property="og:locale" content="{locale_code}" />
<meta name="twitter:card" content="summary" />
<meta name="twitter:title" content="{html.escape(title, quote=True)}" />
<meta name="twitter:description" content="{html.escape(meta_description, quote=True)}" />
{schema_html}
<style>
:root{{color-scheme:dark;font-family:Inter,Vazirmatn,system-ui,sans-serif;background:#080b12;color:#e5e7eb}}
*{{box-sizing:border-box}}body{{margin:0;line-height:1.75}}header,main,footer{{width:min(980px,calc(100% - 32px));margin:auto}}
header{{padding:22px 0;border-bottom:1px solid #293242}}nav{{display:flex;gap:18px;flex-wrap:wrap}}a{{color:#6ee7b7;text-decoration:none}}a:hover{{text-decoration:underline}}
main{{padding:42px 0}}article,section{{background:#111827;border:1px solid #293242;border-radius:16px;padding:22px;margin:18px 0}}
h1{{font-size:clamp(1.6rem,4vw,2.4rem);line-height:1.3;color:#fff}}h2{{font-size:1.15rem;color:#f3d46b}}p,li{{color:#d1d5db}}footer{{padding:24px 0;color:#9ca3af;border-top:1px solid #293242}}
code{{overflow-wrap:anywhere}}[dir=rtl]{{font-family:Vazirmatn,Inter,system-ui,sans-serif}}
</style>
</head>
<body>
<header><nav aria-label="Primary">
<a href="{html.escape(home_url, quote=True)}">{'خانه' if is_fa else 'Home'}</a>
<a href="{html.escape(catalogue_url, quote=True)}">{'کاتالوگ دیتاست‌ها' if is_fa else 'Dataset catalogue'}</a>
<a href="{html.escape(cultural_url, quote=True)}">{'فرهنگ و میراث' if is_fa else 'Culture & heritage'}</a>
<a href="https://github.com/sadat113/awesome-afghanistan-datasets">GitHub</a>
</nav></header>
<main><article>
<p>{'دیتاست افغانستان · نسخهٔ ۵٫۰٫۰' if is_fa else 'AFGHANISTAN DATASET · VERSION 5.0.0'}</p>
<h1>{html.escape(name)}</h1>
<p>{html.escape(meta_description)}</p>
<p><strong>{'ناشر / فراهم‌کننده:' if is_fa else 'Publisher / provider:'}</strong> {html.escape(str(record.get("publisher") or "—"))}</p>
<p><strong>{'شناسهٔ دیتاست:' if is_fa else 'Dataset ID:'}</strong> <code>{html.escape(str(record.get("dataset_id") or ""))}</code></p>
<p><strong>{'مجوز داده:' if is_fa else 'Dataset licence:'}</strong>
<a href="{licence_url}">{html.escape(str(licence_name))}</a></p>
<p>{html.escape(code_note)}</p>
</article>
<section><h2>{'فایل‌های توزیع' if is_fa else 'Available distributions'}</h2>
<p>{'فقط فایل‌هایی فهرست شده‌اند که در مخزن موجود و در کاتالوگ فایل‌ها ثبت شده‌اند.' if is_fa else 'Only files present in the repository and registered in the file catalogue are listed.'}</p>
<ul>{distribution_links}</ul>
</section>
<section><h2>{'منبع و مستندات' if is_fa else 'Source and documentation'}</h2>
<p>{source_link}</p>
<p>{html.escape(str(record.get("limitations") or ""))}</p>
</section>
<p><a href="{html.escape(cultural_url, quote=True)}">{back_label}</a></p>
</main>
<footer>Awesome Afghanistan Datasets v5.0.0 · Syed Hadi Mosavi · {html.escape(str(licence_name))}</footer>
</body></html>
"""


def build_dataset_pages() -> list[tuple[str, str]]:
    eligible = _eligible_dataset_records()
    for record, licence, paths, translated in eligible:
        slug = _dataset_slug(str(record.get("dataset_id") or "dataset"))
        en_url = BASE_URL + "en/datasets/" + slug + "/"
        fa_title = translated.get("title_fa") or _FA_DATASET_OVERRIDES.get(record.get("dataset_id"), {}).get("title_fa")
        fa_url = BASE_URL + "datasets/" + slug + "/" if fa_title else None
        en_path = DOCS / "en" / "datasets" / slug / "index.html"
        en_path.parent.mkdir(parents=True, exist_ok=True)
        en_path.write_text(
            render_dataset_page(record, licence, paths, translated, "en", en_url, fa_url, en_url),
            encoding="utf-8", newline="\n"
        )
        if fa_url:
            fa_url = BASE_URL + "datasets/" + slug + "/"
            fa_path = DOCS / "datasets" / slug / "index.html"
            fa_path.parent.mkdir(parents=True, exist_ok=True)
            fa_path.write_text(
                render_dataset_page(record, licence, paths, translated, "fa", fa_url, fa_url, en_url),
                encoding="utf-8", newline="\n"
            )
    print(f"Built {len(eligible)} individual Dataset pages with verified licence and distribution metadata.")
    return []


def build_data_catalog_schema() -> dict:
    records = _eligible_dataset_records()
    by_id = {record.get("dataset_id"): (record, licence, paths, translated)
             for record, licence, paths, translated in records}
    featured_ids = [
        "AFG05-KG-015", "AFG05-SPT-001", "AFG-05-BROWN-IMPACT-DB",
        "AFG-01-GEOBOUNDARIES-ADM1", "AFG-01-GEOBOUNDARIES-ADM2"
    ]
    featured = []
    for dataset_id in featured_ids:
        if dataset_id not in by_id:
            continue
        record, licence, paths, translated = by_id[dataset_id]
        slug = _dataset_slug(dataset_id)
        use_fa = bool(translated.get("title_fa") or _FA_DATASET_OVERRIDES.get(dataset_id, {}).get("title_fa"))
        page_url = BASE_URL + ("" if use_fa else "en/") + "datasets/" + slug + "/"
        featured.append({
            "@type": "Dataset",
            "name": (translated.get("title_fa") or _FA_DATASET_OVERRIDES.get(dataset_id, {}).get("title_fa"))
                    if use_fa else record.get("title"),
            "description": (translated.get("description_fa") or _FA_DATASET_OVERRIDES.get(dataset_id, {}).get("description_fa"))
                           if use_fa else record.get("description"),
            "url": page_url,
            "license": licence.get("license_url"),
            "creator": {"@type": "Organization", "name": record.get("publisher") or "Source publisher"},
            "distribution": _distribution_objects(paths, _catalogue_context()[3])
        })
    return {
        "@context": "https://schema.org",
        "@type": "DataCatalog",
        "name": "Awesome Afghanistan Datasets",
        "url": BASE_URL,
        "description": "Version 5.0.0 Afghanistan dataset catalogue with 191 documented records across geography, education, health, humanitarian, agriculture, environment, climate, natural resources, language, culture, history, literature, media, sports, tourism and economy. The MIT licence covers project code and API schema only; each underlying dataset retains its own source-specific licence and access conditions.",
        "keywords": ENGLISH_KEYWORDS["overview"] + PERSIAN_SEO["overview"]["keywords"],
        "version": "5.0.0",
        "creator": {"@type": "Person", "name": "Syed Hadi Mosavi", "url": "https://github.com/sadat113"},
        "dataset": featured
    }


def build_culture_dataset_schema(locale: str) -> dict:
    lookup = {record.get("dataset_id"): (record, licence, paths, translated)
              for record, licence, paths, translated in _eligible_dataset_records()}
    selected = lookup.get("AFG05-KG-015")
    if not selected:
        raise RuntimeError("The cultural Wikidata extract is missing an approved licence or local distribution.")
    record, licence, paths, translated = selected
    translated = {**translated, **_FA_DATASET_OVERRIDES.get(record.get("dataset_id"), {})}
    page_url = BASE_URL + ("culture/" if locale == "fa" else "en/culture/")
    return _make_dataset_schema(record, licence, paths, page_url, locale, translated)


def _safe_link(url: str, label: str) -> str:
    safe = _safe_external_url(url)
    return ('<a href="' + safe + '" rel="noopener noreferrer">' + html.escape(label) + "</a>") if safe else ""


def _render_figure_card(item: dict, locale: str) -> str:
    fa = locale == "fa"
    name = (item.get("name_fa") if fa else item.get("name_en")) or item.get("name_en") or item.get("name_fa") or ""
    role = item.get("role_fa") if fa else item.get("role_en")
    summary = item.get("summary_fa") if fa else item.get("summary_en")
    place = item.get("place_fa") if fa else item.get("place_en")
    link = _safe_link(item.get("source_url") or item.get("wikidata_uri") or "", "منبع" if fa else "Source")
    return (
        '<li><strong>' + html.escape(str(name)) + "</strong>" +
        ((" · " + html.escape(str(item.get("years") or ""))) if item.get("years") else "") +
        (("<p>" + html.escape(str(role)) + "</p>") if role else "") +
        (("<p>" + html.escape(str(place)) + "</p>") if place else "") +
        (("<p>" + html.escape(str(summary)) + "</p>") if summary else "") +
        ((" " + link) if link else "") + "</li>"
    )


def build_culture_static_markup(locale: str) -> str:
    data = _read_json(DOCS / "data" / "culture_data.json")
    lexicon = _read_json(DOCS / "data" / "dari_iranian_persian_lexicon.json")
    bios_index = _read_json(DOCS / "api" / "v1" / "afghan_bios_index.json")
    fa = locale == "fa"
    label = lambda en, fa_text: fa_text if fa else en
    heritage = data.get("heritage") or []
    timeline = data.get("timeline") or []
    figures = data.get("figures") or []
    notables = data.get("notables") or []
    nlp = data.get("nlp") or []
    lex_entries = lexicon.get("entries") or []

    people = "".join(_render_figure_card(item, locale) for item in figures)
    notable_items = "".join(
        "<li><strong>" + html.escape(str((x.get("name_fa") if fa else x.get("name")) or "")) +
        "</strong> · " + html.escape(str(x.get("occupation_or_sport") or x.get("role_category") or "")) +
        ((" · " + html.escape(str(x.get("birthplace") or ""))) if x.get("birthplace") else "") + "</li>"
        for x in notables[:16]
    )
    heritage_items = "".join(
        "<li><strong>" + html.escape(str((x.get("name_fa") if fa else x.get("name")) or "")) +
        "</strong> · " + html.escape(str(x.get("unesco_status") or "")) +
        ((" · " + html.escape(str(x.get("province_en") or ""))) if x.get("province_en") else "") +
        (("<p>" + html.escape(str((x.get("description_fa") if fa else x.get("description_en")) or "")) + "</p>")
         if (x.get("description_fa") if fa else x.get("description_en")) else "") + "</li>"
        for x in heritage
    )
    timeline_items = "".join(
        "<li><strong>" + html.escape(str((x.get("era_name_fa") if fa else x.get("era_name_en")) or "")) +
        "</strong> · " + html.escape(str(x.get("year_start"))) + "–" +
        html.escape(str(x.get("year_end"))) +
        ((" · " + html.escape(str(x.get("capital_or_center") or ""))) if x.get("capital_or_center") else "") +
        "<p>" + html.escape(str((x.get("significance_fa") if fa else x.get("significance_en")) or "")) + "</p>" +
        ((" " + _safe_link(x.get("reference_url"), label("Historical reference", "منبع تاریخی"))) if x.get("reference_url") else "") +
        "</li>"
        for x in timeline
    )

    brown_path = ROOT / "data" / "processed" / "culture" / "brown_impact_afghanistan_publications.csv"
    if not brown_path.is_file():
        raise FileNotFoundError("The verified 1,715-row Brown University CSV is missing.")
    with brown_path.open("r", encoding="utf-8-sig", newline="") as handle:
        brown_rows = list(csv.DictReader(handle))
    brown_count = len(brown_rows)
    brown_preview = "".join(
        "<tr><td>" + html.escape(str(row.get("title") or "")) +
        "</td><td>" + html.escape(str(row.get("author") or "")) +
        "</td><td>" + html.escape(str(row.get("date_of_pub") or "")) +
        "</td></tr>"
        for row in brown_rows[:12]
    )
    brown_download = "https://raw.githubusercontent.com/sadat113/awesome-afghanistan-datasets/main/data/processed/culture/brown_impact_afghanistan_publications.csv"
    brown_html = (
        "<section><h3>" + label("Brown University — Impact Afghanistan", "دانشگاه براون — پروژه Impact Afghanistan") +
        " (" + f"{brown_count:,}" + ")</h3><p>" +
        label("The repository contains the complete catalogue CSV. The table below is a short HTML preview; it is not the full 1,715-row table.",
              "فایل CSV کامل در مخزن موجود است. جدول زیر پیش‌نمایش کوتاه HTML است و جایگزین همهٔ " + f"{brown_count:,}" + " رکورد نیست.") +
        "</p><p><a href=\"" + brown_download + "\">" + label("Download the verified CSV", "دریافت فایل CSV ثبت‌شده") +
        "</a> · " + _safe_link("https://impactafghanistan.brown.edu/database", label("Brown University source", "منبع دانشگاه براون")) +
        "</p><table><thead><tr><th>" + label("Title", "عنوان") + "</th><th>" +
        label("Author", "نویسنده") + "</th><th>" + label("Date", "تاریخ") +
        "</th></tr></thead><tbody>" + brown_preview + "</tbody></table></section>"
    )

    bios_count = int(bios_index.get("count") or 0)
    bios_url = _safe_external_url(bios_index.get("official_url"))
    bios_html = (
        "<section><h3>" + label("Afghan Biographies — reference only", "افغان بایوگرافیز — فقط ارجاع به منبع اصلی") +
        "</h3><p>" +
        label("No biographical rows are redistributed by this repository. The current public index contains " +
              str(bios_count) + " local records; consult the publisher directly.",
              "هیچ رکورد زندگی‌نامه‌ای از این منبع در مخزن بازنشر نمی‌شود. نمایهٔ عمومی فعلی " +
              str(bios_count) + " رکورد محلی دارد؛ برای مشاهدهٔ معلومات به ناشر اصلی مراجعه کنید.") +
        "</p><p><a href=\"" + bios_url + "\" rel=\"noopener noreferrer\">" +
        label("Visit the official Afghan Biographies directory", "ورود به فهرست رسمی Afghan Biographies") +
        "</a></p></section>"
    )

    nlp_items = "".join(
        "<li><strong>" + html.escape(str(x.get("title_or_lemma") or "")) +
        "</strong> · " + html.escape(str(x.get("language") or "")) +
        "<p>" + html.escape(str(x.get("dialect_provenance") or "")) + "</p>" +
        ((" " + _safe_link(x.get("source_url"), label("Source", "منبع"))) if x.get("source_url") else "") +
        "</li>"
        for x in nlp[:12]
    )
    lexicon_items = "".join(
        "<li><strong>" + html.escape(str(x.get("dari_term") or "")) +
        "</strong> — " + html.escape(str(x.get("iranian_persian_equivalent") or "")) +
        "<p>" + html.escape(str(x.get("meaning_fa") or x.get("meaning_en") or "")) + "</p></li>"
        for x in lex_entries[:12]
    )
    rights_note = lexicon.get("rights_note_fa" if fa else "rights_note_en", "")
    lexicon_csv = "https://raw.githubusercontent.com/sadat113/awesome-afghanistan-datasets/main/data/processed/languages/dari_iranian_persian_lexicon.csv"
    asjp_items = lexicon.get("candidate_inventories") or []
    asjp_count = int(asjp_items[0].get("record_count") or 0) if asjp_items else 0
    return f"""
<div data-ssr-culture="true">
<section><h3>{label("People, poets and scholars", "چهره‌ها، شاعران و دانشمندان")}</h3>
<p>{label(str(len(figures)) + " curated bilingual biographical profiles are available in the culture feed; the broader notables register contains " + str(len(notables)) + " records. These are separate collections and are not added together.",
          "در خوراک فرهنگی " + str(len(figures)) + " نمایهٔ دوزبانهٔ گزیده وجود دارد؛ فهرست گسترده‌تر چهره‌ها " + str(len(notables)) + " رکورد دارد. این دو مجموعه جدا هستند و شمارشان با هم جمع زده نمی‌شود.")}</p>
<ul>{people}</ul>
<h4>{label("Additional notable people (sample)", "نمونه‌ای از دیگر چهره‌های ثبت‌شده")}</h4>
<ul>{notable_items}</ul></section>
<section><h3>{label("UNESCO and Afghanistan's cultural heritage", "یونسکو و میراث فرهنگی افغانستان")}</h3>
<p>{label(str(len(heritage)) + " heritage records are included. UNESCO World Heritage, Tentative List entries and national monuments are labelled separately.",
          str(len(heritage)) + " رکورد میراث فرهنگی درج شده است. آثار ثبت‌شده در میراث جهانی یونسکو، فهرست موقت و آثار ملی از هم تفکیک شده‌اند.")}</p>
<ul>{heritage_items}</ul></section>
<section><h3>{label("Five-thousand-year historical timeline", "گاه‌شمار تاریخی پنج‌هزارساله")}</h3>
<p>{label("The timeline contains " + str(len(timeline)) + " dated or period-based entries. BCE years are negative in the source data.",
          "این گاه‌شمار " + str(len(timeline)) + " دوره یا رویداد تاریخی دارد. سال‌های پیش از میلاد در دادهٔ اصلی با عدد منفی ثبت شده‌اند.")}</p>
<ol>{timeline_items}</ol></section>
{brown_html}
{bios_html}
<section><h3>{label("Dari, Pashto and Persian NLP resources", "منابع پردازش زبان طبیعی دری، پشتو و فارسی")}</h3>
<p>{label(str(len(nlp)) + " NLP records are included in the currently published culture feed. The separate Dari–Iranian Persian lexicon contains " + str(len(lex_entries)) + " main entries; " + str(asjp_count) + " ASJP candidates are maintained separately and are not counted among those entries.",
          "در خوراک فرهنگی منتشرشده " + str(len(nlp)) + " رکورد NLP وجود دارد. واژه‌نامهٔ جداگانهٔ دری–فارسی ایران " + str(len(lex_entries)) + " مدخل اصلی دارد؛ " + str(asjp_count) + " نامزد ASJP جدا نگهداری می‌شوند و جزو آن مدخل‌ها نیستند.")}</p>
<h4>{label("NLP source sample and dialect provenance", "نمونهٔ منابع NLP و خاستگاه گویشی")}</h4><ul>{nlp_items}</ul>
<h4>{label("Dari–Iranian Persian lexicon sample", "نمونهٔ واژه‌نامهٔ دری–فارسی ایران")}</h4><ul>{lexicon_items}</ul>
<p><a href="{BASE_URL}dari-lexicon.html">{label("Open the lexicon explorer", "گشودن واژه‌نامه")}</a> ·
<a href="{lexicon_csv}">{label("Download the CSV", "دریافت CSV")}</a></p>
<p>{html.escape(str(rights_note))}</p></section>
</div>
"""


def localize_culture_controls(document: str, is_fa: bool) -> str:
    replacements = {
        "Civilization · Heritage · Literature · NLP":
            "تمدن · میراث · ادبیات · زبان" if is_fa else "Civilization · Heritage · Literature · NLP",
        "Afghanistan Cultural Heritage, 5,000-Year History &amp; Languages":
            "فرهنگ و میراث افغانستان؛ تاریخ پنج‌هزارساله و زبان‌ها" if is_fa else "Afghanistan Cultural Heritage, 5,000-Year History &amp; Languages",
        "People &amp; Biographies":
            "چهره‌ها و زندگی‌نامه‌ها" if is_fa else "People &amp; Biographies",
        "UNESCO &amp; Heritage":
            "یونسکو و میراث فرهنگی" if is_fa else "UNESCO &amp; Heritage",
        "5,000-Year Timeline":
            "گاه‌شمار پنج‌هزارساله" if is_fa else "5,000-Year Timeline",
        "Brown Univ. (1,715)":
            "پژوهش‌های دانشگاه براون (۱٬۷۱۵)" if is_fa else "Brown University Publications (1,715)",
        "Afghan Bios (200)":
            "افغان بایوگرافیز (ارجاع به منبع اصلی)" if is_fa else "Afghan Biographies (Reference only)",
        "Dari/Pashto NLP":
            "پردازش زبان دری و پشتو" if is_fa else "Dari/Pashto NLP",
        "Search people, landmarks, eras, papers...":
            "جست‌وجوی افراد، مکان‌های تاریخی، دوره‌ها و پژوهش‌ها..." if is_fa else "Search people, landmarks, eras, papers..."
    }
    for old, new in replacements.items():
        document = document.replace(old, new)
    return document


def inject_footer_navigation(document: str, locale: str) -> str:
    en = locale == "en"
    hrefs = {
        "home": "en/" if en else "./",
        "culture": "en/culture/" if en else "culture/",
        "catalogue": "en/catalogue/" if en else "catalogue/",
        "lexicon": "dari-lexicon.html"
    }
    labels = (
        ("Home", "Culture, history & heritage", "Dataset catalogue", "Dari lexicon")
        if en else
        ("خانه", "فرهنگ، تاریخ و میراث", "کاتالوگ دیتاست‌ها", "واژه‌نامهٔ دری")
    )
    links = " · ".join(
        '<a href="' + hrefs[key] + '">' + html.escape(label) + "</a>"
        for key, label in zip(("home", "culture", "catalogue", "lexicon"), labels)
    )
    nav = '<nav aria-label="Related pages" class="w-full text-center pt-2">' + links + "</nav>"
    if "</footer>" not in document:
        raise RuntimeError("Shared footer is missing from generated page.")
    return document.replace("</footer>", nav + "\n</footer>", 1)


def build_multilingual_sitemap() -> None:
    sitemap_ns = "http://www.sitemaps.org/schemas/sitemap/0.9"
    xhtml_ns = "http://www.w3.org/1999/xhtml"
    ET.register_namespace("", sitemap_ns)
    ET.register_namespace("xhtml", xhtml_ns)
    root = ET.Element("{" + sitemap_ns + "}urlset")
    today = dt.date.today().isoformat()
    canonical_by_url = {}
    for page in sorted(DOCS.rglob("*.html")):
        try:
            source = page.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        match = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', source, re.I)
        if not match:
            continue
        canonical = html.unescape(match.group(1).strip())
        if not canonical.startswith(BASE_URL):
            continue
        canonical_by_url[canonical] = page

    pairs = {}
    for key, (folder, _section, _nav, _title, _description) in PAGES.items():
        relative = folder + "/" if folder else ""
        fa_url = BASE_URL + relative
        en_url = BASE_URL + "en/" + relative
        if fa_url in canonical_by_url and en_url in canonical_by_url:
            pairs[fa_url] = {"fa-AF": fa_url, "fa": fa_url, "en": en_url, "x-default": fa_url}
            pairs[en_url] = pairs[fa_url]
    fa_datasets = DOCS / "datasets"
    en_datasets = DOCS / "en" / "datasets"
    if fa_datasets.is_dir() and en_datasets.is_dir():
        for fa_page in fa_datasets.glob("*/index.html"):
            slug = fa_page.parent.name
            en_page = en_datasets / slug / "index.html"
            if not en_page.is_file():
                continue
            fa_url = BASE_URL + "datasets/" + slug + "/"
            en_url = BASE_URL + "en/datasets/" + slug + "/"
            if fa_url in canonical_by_url and en_url in canonical_by_url:
                pairs[fa_url] = {"fa-AF": fa_url, "fa": fa_url, "en": en_url, "x-default": en_url}
                pairs[en_url] = pairs[fa_url]

    for canonical, page in sorted(canonical_by_url.items()):
        node = ET.SubElement(root, "{" + sitemap_ns + "}url")
        ET.SubElement(node, "{" + sitemap_ns + "}loc").text = canonical
        ET.SubElement(node, "{" + sitemap_ns + "}lastmod").text = today
        alternatives = pairs.get(canonical)
        if alternatives:
            for language, href in alternatives.items():
                ET.SubElement(node, "{" + xhtml_ns + "}link", {
                    "rel": "alternate", "hreflang": language, "href": href
                })
    sitemap_path = DOCS / "sitemap.xml"
    ET.indent(root, space="  ")
    ET.ElementTree(root).write(sitemap_path, encoding="utf-8", xml_declaration=True)
    (DOCS / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\nSitemap: " + BASE_URL + "sitemap.xml\n",
        encoding="utf-8", newline="\n"
    )
    print(f"Generated sitemap.xml with {len(canonical_by_url)} canonical HTML URLs and the production robots.txt.")



def render_github_traffic_panel(locale: str) -> str:
    is_fa = locale == "fa"
    labels = {
        "title": "آمار بازدید مخزن GitHub" if is_fa else "GitHub repository traffic",
        "toggle_title": "آمار بازدید" if is_fa else "Traffic statistics",
        "toggle_subtitle": "آمار سایت و مخزن گیت‌هاب" if is_fa else "Website and GitHub repository",
        "subtitle": "آمار رسمی مخزن در ۱۴ روز اخیر؛ جدا از بازدید صفحات وب‌سایت." if is_fa else "Official repository metrics for the last 14 days; separate from GitHub Pages visits.",
        "views": "بازدید مخزن" if is_fa else "Repository views",
        "visitors": "بازدیدکنندگان یکتا" if is_fa else "Unique visitors",
        "clones": "کلون‌ها" if is_fa else "Clones",
        "cloners": "کلون‌کنندگان یکتا" if is_fa else "Unique cloners",
        "window": "۱۴ روز اخیر" if is_fa else "Last 14 days",
        "chart": "روند روزانه بازدید مخزن" if is_fa else "Daily repository views",
        "pending": "برای نمایش آمار، Secret با نام REPO_TRAFFIC_TOKEN در تنظیمات Actions مخزن ثبت و گردش‌کار Repository Traffic Metrics اجرا شود." if is_fa else "To display metrics, add the REPO_TRAFFIC_TOKEN Actions secret in this repository, then run the Repository Traffic Metrics workflow.",
        "source": "مشاهده آمار رسمی در GitHub" if is_fa else "View official GitHub traffic",
        "updated": "آخرین به‌روزرسانی" if is_fa else "Last updated",
        "site_title": "آمار بازدید وب‌سایت GitHub Pages" if is_fa else "GitHub Pages website traffic",
        "site_subtitle": "بازدید کل صفحه‌های سایت؛ جدا از آمار مخزن GitHub." if is_fa else "Views across the published website; separate from GitHub repository traffic.",
        "site_all_time": "مجموع بازدید سایت" if is_fa else "All-time site views",
        "site_month": "بازدید در یک ماه اخیر" if is_fa else "Views in the past month",
        "site_pending": "کد عمومی GoatCounter را در docs/data/site_analytics.json وارد کنید و گزینهٔ Allow adding visitor counts on your website را فعال نمایید." if is_fa else "Add your public GoatCounter site code to docs/data/site_analytics.json and enable public visitor counters in GoatCounter settings.",
        "site_note": "شمارش از زمان فعال‌سازی آغاز می‌شود؛ بازدیدهای پیشین قابل بازیابی نیستند. آمار ممکن است تا ۴ ساعت تأخیر داشته باشد." if is_fa else "Tracking starts after setup; earlier visits cannot be recovered. Counts may be delayed by up to 4 hours.",
    }
    return f"""
<details id="traffic-details" class="traffic-details">
  <summary class="traffic-summary" aria-controls="github-traffic-panel">
    <span class="traffic-label">{labels["toggle_title"]}<span class="traffic-subtitle">{labels["toggle_subtitle"]}</span></span>
    <span class="traffic-arrow" aria-hidden="true">⌄</span>
  </summary>
  <div class="traffic-content">
<section id="github-traffic-panel" class="space-y-4" aria-labelledby="github-traffic-title">
  <div class="flex flex-wrap items-start justify-between gap-3">
    <div>
      <h2 id="github-traffic-title" class="font-display text-lg md:text-xl font-bold text-white">{labels["title"]}</h2>
      <p class="text-xs text-slate-400 mt-1">{labels["subtitle"]}</p>
    </div>
    <span class="text-[11px] text-slate-400 rounded-full border border-white/10 px-3 py-1">{labels["window"]}</span>
  </div>
  <div class="grid grid-cols-2 xl:grid-cols-4 gap-3">
    <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
      <span class="text-xs text-slate-400">{labels["views"]}</span>
      <strong id="github-traffic-views" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      <small class="text-[11px] text-slate-500">{labels["window"]}</small>
    </article>
    <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
      <span class="text-xs text-slate-400">{labels["visitors"]}</span>
      <strong id="github-traffic-visitors" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      <small class="text-[11px] text-slate-500">{labels["window"]}</small>
    </article>
    <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
      <span class="text-xs text-slate-400">{labels["clones"]}</span>
      <strong id="github-traffic-clones" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      <small class="text-[11px] text-slate-500">{labels["window"]}</small>
    </article>
    <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
      <span class="text-xs text-slate-400">{labels["cloners"]}</span>
      <strong id="github-traffic-cloners" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      <small class="text-[11px] text-slate-500">{labels["window"]}</small>
    </article>
  </div>
  <div class="rounded-xl border border-white/10 bg-black/20 p-3">
    <div class="flex flex-wrap items-center justify-between gap-2 mb-2">
      <h3 class="text-xs font-semibold text-slate-300">{labels["chart"]}</h3>
      <span id="github-traffic-updated" class="text-[10px] text-slate-500">{labels["updated"]}: —</span>
    </div>
    <div id="github-traffic-chart" role="img" aria-label="{labels["chart"]}" class="w-full" style="height:92px;display:grid;grid-template-columns:repeat(14,minmax(0,1fr));align-items:end;gap:5px">
      <div class="text-center text-xs text-slate-500" style="grid-column:1 / -1">{labels["pending"]}</div>
    </div>
  </div>
  <div class="flex flex-wrap items-center justify-between gap-2">
    <p id="github-traffic-status" class="text-xs text-slate-400" role="status" aria-live="polite">{labels["pending"]}</p>
    <a href="https://github.com/sadat113/awesome-afghanistan-datasets/graphs/traffic" target="_blank" rel="noopener noreferrer" class="text-xs font-semibold text-emerald-400 hover:text-white">{labels["source"]} ↗</a>
  </div>
  <div id="site-traffic-panel" class="border-t border-white/10 pt-4 space-y-3" aria-labelledby="site-traffic-title">
    <div>
      <h3 id="site-traffic-title" class="font-display text-base font-bold text-white">{labels["site_title"]}</h3>
      <p class="text-xs text-slate-400 mt-1">{labels["site_subtitle"]}</p>
    </div>
    <div class="grid grid-cols-2 gap-3">
      <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
        <span class="text-xs text-slate-400">{labels["site_all_time"]}</span>
        <strong id="site-traffic-total" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      </article>
      <article class="rounded-xl border border-white/10 bg-white/[0.03] p-3">
        <span class="text-xs text-slate-400">{labels["site_month"]}</span>
        <strong id="site-traffic-month" class="block text-2xl md:text-3xl font-bold text-white tabular-nums mt-1">—</strong>
      </article>
    </div>
    <p id="site-traffic-status" class="text-xs text-slate-400" role="status" aria-live="polite">{labels["site_pending"]}</p>
    <p class="text-[11px] text-slate-500">{labels["site_note"]}</p>
  </div>
</section>
  </div>
</details>
"""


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
            body = (
                render_github_traffic_panel(locale) + "\n" + summary + "\n" + content_section + "\n" + footer
                if key == "overview"
                else heading + "\n" + content_section + "\n" + footer
            )
            document = prefix + "\n" + body + "\n" + suffix
            document = convert_navigation(document, key, locale)
            document = set_metadata(document, key, locale)
            document = inject_footer_navigation(document, locale)
            if key == "culture":
                static_culture = build_culture_static_markup(locale)
                container = '<div id="culture-rich-view" class="space-y-4"></div>'
                if container not in document:
                    raise RuntimeError("Culture page is missing its pre-render target.")
                document = document.replace(
                    container,
                    '<div id="culture-rich-view" class="space-y-4">' + static_culture + '</div>',
                    1
                )
            if locale == "fa":
                target = DOCS / folder / "index.html" if folder else DOCS / "index.html"
            else:
                target = DOCS / "en" / folder / "index.html" if folder else DOCS / "en" / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(document, encoding="utf-8", newline="\n")
            print(f"Built {target.relative_to(ROOT)} ({target.stat().st_size:,} bytes)")

    build_dataset_pages()
    build_multilingual_sitemap()
    print("Built bilingual dashboard pages, culture HTML pre-rendering, Dataset detail pages, JSON-LD and sitemap.")


if __name__ == "__main__":
    main()

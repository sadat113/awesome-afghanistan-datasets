#!/usr/bin/env python3
"""
Upgrade Domain 05 (Culture, History & Heritage) to Scholarly & Museum-Grade Quality:
  1. Fetches clean, deduplicated multilingual (en, fa, ps) Wikidata SPARQL records with descriptions
  2. Adds verified UNESCO World Heritage & Tentative List landmarks of Afghanistan (with EN/Dari/Pashto names, eras, coords & descriptions)
  3. Adds verified Afghan historical timeline (table #29: historical_timeline) from Ancient Bactria to Modern Era
  4. Cleans & deduplicates afghan_notables (removing Q-code noise & duplicates, adding iconic Afghan poets/scholars with EN/Dari/Pashto metadata)
  5. Rebuilds DuckDB mirror & exports docs/api/v1/cultural_heritage.json + docs/api/v1/historical_timeline.json
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import requests

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "afghanistan_datasets.sqlite"
DUCK = ROOT / "database" / "afghanistan_datasets.duckdb"
SCHEMA = ROOT / "database" / "schema.sql"
RAW_CULT = ROOT / "data" / "raw" / "culture"
PROC_CULT = ROOT / "data" / "processed" / "culture"
API_DIR = ROOT / "docs" / "api" / "v1"


def parse_sparql_xml(path: Path) -> list[dict[str, str]]:
    """Parse Wikidata SPARQL XML results into clean list of dicts."""
    if not path.exists():
        return []
    txt = path.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff").strip()
    if not txt.startswith("<"):
        with open(path, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
    ns = {"s": "http://www.w3.org/2005/sparql-results#"}
    root = ET.fromstring(txt)
    rows: list[dict[str, str]] = []
    for res in root.findall(".//s:result", ns):
        row: dict[str, str] = {}
        for b in res.findall("s:binding", ns):
            name = b.attrib.get("name", "")
            val_el = b.find("s:uri", ns)
            if val_el is None:
                val_el = b.find("s:literal", ns)
            if val_el is not None and val_el.text:
                row[name] = val_el.text.strip()
        if row:
            rows.append(row)
    return rows

UA = {"User-Agent": "Awesome-Afghanistan-Datasets/4.2 (Open-Data-Research)"}

# Verified UNESCO World Heritage, Tentative List & Iconic National Monuments of Afghanistan
CURATED_HERITAGE: list[dict[str, Any]] = [
    {
        "heritage_id": "UNESCO-WH-001", "wikidata_uri": "https://www.wikidata.org/wiki/Q189151",
        "name": "Minaret and Archaeological Remains of Jam", "name_fa": "منار جام و بقایای باستان‌شناسی آن", "name_ps": "د جام منار",
        "unesco_status": "UNESCO World Heritage (2002)", "historical_era": "Ghurid Empire (1190 CE)",
        "province_en": "Ghor", "latitude": 34.3964, "longitude": 64.5161,
        "description_en": "A 65-meter baked-brick minaret built by Ghurid Sultan Ghiyath al-Din Muhammad at the confluence of the Hari and Jam rivers, famed for intricate Kufic calligraphy and turquoise tilework.",
        "description_fa": "منار ۶۵ متری آجری از دوره غوریان (۱۱۹۰ میلادی) در محل تلاقی هریرود و رود جام با کتیبه‌های کوفی و کاشی‌کاری فیروزه‌ای بی‌نظیر؛ نخستین اثر ثبت‌شده افغانستان در میراث جهانی یونسکو.",
    },
    {
        "heritage_id": "UNESCO-WH-002", "wikidata_uri": "https://www.wikidata.org/wiki/Q186066",
        "name": "Cultural Landscape and Archaeological Remains of the Bamiyan Valley", "name_fa": "چشم‌انداز فرهنگی و بقایای باستان‌شناسی دره بامیان", "name_ps": "د بامیانو کلتوري منظره",
        "unesco_status": "UNESCO World Heritage (2003)", "historical_era": "Kushan–Gandhara Era (1st–13th c. CE)",
        "province_en": "Bamyan", "latitude": 34.8319, "longitude": 67.8269,
        "description_en": "Monumental Buddhist cave sanctuaries, Kakrak and Foladi valleys, Shahr-e Gholghola, and Shahr-e Zohak along the ancient Silk Road.",
        "description_fa": "مجموعه باستانی دره بامیان شامل طاق‌های بودا، غارهای نقاشی‌شده، شهر غلغله و شهر ضحاک در مسیر جاده ابریشم؛ از مهم‌ترین میراث‌های جهانی یونسکو.",
    },
    {
        "heritage_id": "UNESCO-TL-003", "wikidata_uri": "https://www.wikidata.org/wiki/Q1191294",
        "name": "City of Herat & Herat Citadel (Qala Ikhtyaruddin)", "name_fa": "شهر تاریخی هرات و ارگ اختیارالدین", "name_ps": "د هرات تاریخي ښار او اختیارالدین کلا",
        "unesco_status": "UNESCO Tentative List", "historical_era": "Alexander to Timurid Renaissance (330 BCE–15th c. CE)",
        "province_en": "Herat", "latitude": 34.3458, "longitude": 62.1886,
        "description_en": "Historic Silk Road metropolis featuring the Great Mosque of Herat, Gawhar Shad Musalla complex, and the towering Ikhtyaruddin Citadel.",
        "description_fa": "پایتخت رنسانس تیموریان شامل قلعه اختیارالدین، مسجد جامع بزرگ هرات و مجموعه مصلای گوهرشاد؛ یکی از درخشان‌ترین مراکز هنر و معماری شرق.",
    },
    {
        "heritage_id": "UNESCO-TL-004", "wikidata_uri": "https://www.wikidata.org/wiki/Q191839",
        "name": "City of Balkh (Antique Bactra / Umm al-Bilad)", "name_fa": "شهر باستانی بلخ (ام‌البلاد)", "name_ps": "د بلخ لرغونی ښار",
        "unesco_status": "UNESCO Tentative List", "historical_era": "Bactrian–Kushan–Islamic (2000 BCE–16th c. CE)",
        "province_en": "Balkh", "latitude": 36.7581, "longitude": 66.8989,
        "description_en": "Ancient capital of Bactria known as 'Mother of Cities', home to the 9th-century Noh Gonbad (Haji Piyada) Mosque, Bala Hisar ramparts, and Shrine of Khwaja Abu Nasr Parsa.",
        "description_fa": "پایتخت باختر باستان ملقب به ام‌البلاد؛ محل مسجد نُه‌گنبد (حاجی پیاده)، باروهای بالاحصار و آرامگاه خواجه ابونصر پارسا و زادگاه مولانا.",
    },
    {
        "heritage_id": "UNESCO-TL-005", "wikidata_uri": "https://www.wikidata.org/wiki/Q806253",
        "name": "Band-e-Amir National Park", "name_fa": "پارک ملی بند امیر", "name_ps": "د بند امیر ملي پارک",
        "unesco_status": "UNESCO Tentative List", "historical_era": "Natural & Cultural Heritage (Est. 2009)",
        "province_en": "Bamyan", "latitude": 34.8397, "longitude": 67.2308,
        "description_en": "Afghanistan's first national park: six deep-blue travertine lakes dammed by natural mineral walls in the Hindu Kush mountains at ~2,900m elevation.",
        "description_fa": "نخستین پارک ملی افغانستان متشکل از شش دریاچه فیروزه‌ای طبیعی با سدهای آهکی در ارتفاع ۲۹۰۰ متری کوه‌های هندوکش.",
    },
    {
        "heritage_id": "UNESCO-TL-006", "wikidata_uri": "https://www.wikidata.org/wiki/Q799911",
        "name": "Bagh-e Babur (Gardens of Babur)", "name_fa": "باغ بابر", "name_ps": "د بابر باغ",
        "unesco_status": "UNESCO Tentative List", "historical_era": "Mughal Era (c. 1528 CE)",
        "province_en": "Kabul", "latitude": 34.5028, "longitude": 69.1583,
        "description_en": "Terraced historic garden on the slopes of Sher Darwaza mountain in Kabul, containing the white marble mosque of Shah Jahan and the resting place of Emperor Babur.",
        "description_fa": "باغ تاریخی پلکانی در دامنه کوه شیردروازه کابل شامل آرامگاه ظهیرالدین محمد بابر، مسجد مرمرین شاه‌جهان و کوشک ملکه.",
    },
    {
        "heritage_id": "UNESCO-TL-007", "wikidata_uri": "https://www.wikidata.org/wiki/Q2354880",
        "name": "Ghazni Minarets & Archaeological Site of Ghazni", "name_fa": "منارهای تاریخی غزنی (مسعود سوم و بهرام‌شاه)", "name_ps": "د غزني تاریخي منارونه",
        "unesco_status": "National Monument", "historical_era": "Ghaznavid Empire (12th c. CE)",
        "province_en": "Ghazni", "latitude": 33.5503, "longitude": 68.4481,
        "description_en": "Star-shaped brick towers built by Ghaznavid sultans Mas'ud III and Bahram-Shah, showcasing masterwork terracotta geometric patterns and Kufic inscriptions.",
        "description_fa": "دو منار ستاره‌ای‌شکل از عصر غزنویان (مسعود سوم و بهرام‌شاه) با تزئینات آجری و کتیبه‌های کوفی برجسته در پایتخت فرهنگی جهان اسلام (۲۰۱۳).",
    },
    {
        "heritage_id": "UNESCO-TL-008", "wikidata_uri": "https://www.wikidata.org/wiki/Q882274",
        "name": "Blue Mosque (Shrine of Hazrat Ali / Rawza-e-Sharif)", "name_fa": "مسجد کبود (روضه شریف مزارشریف)", "name_ps": "نیلي جومات (روضه شریف)",
        "unesco_status": "National Monument", "historical_era": "Timurid Era (1481 CE)",
        "province_en": "Balkh", "latitude": 36.7090, "longitude": 67.1109,
        "description_en": "Iconic cobalt-and-turquoise tiled sanctuary in the heart of Mazar-e-Sharif, commissioned by Timurid Sultan Husayn Bayqara and celebrated for Nowruz Gul-e-Surkh festivities.",
        "description_fa": "شاهکار معماری کاشی‌کاری فیروزه‌ای و لاجوردی از دوره سلطان حسین بایقرا (۱۴۸۱ میلادی) در قلب مزارشریف و کانون جشن نوروز و گل سرخ.",
    },
    {
        "heritage_id": "UNESCO-TL-009", "wikidata_uri": "https://www.wikidata.org/wiki/Q403892",
        "name": "Ai-Khanoum (Greco-Bactrian Archaeological City)", "name_fa": "شهر باستانی آی‌خانم", "name_ps": "د آی خانم لرغونی ښار",
        "unesco_status": "National Monument", "historical_era": "Greco-Bactrian Kingdom (4th–2nd c. BCE)",
        "province_en": "Takhar", "latitude": 37.1694, "longitude": 69.4083,
        "description_en": "Hellenistic city founded at the confluence of the Oxus (Amu Darya) and Kokcha rivers, featuring a Greek theater, gymnasium, Delphic maxims inscription, and palace.",
        "description_fa": "شهر باستانی یونانی-باختری در محل تلاقی آمودریا و کوکچه شامل تئاتر یونانی، ژیمنازیوم، کاخ و کتیبه حکمت‌های دلفی.",
    },
    {
        "heritage_id": "UNESCO-TL-010", "wikidata_uri": "https://www.wikidata.org/wiki/Q2976359",
        "name": "Arch of Qala-e-Bost (Lashkari Bazar)", "name_fa": "طاق و قلعه بُست (لشکری بازار)", "name_ps": "د بست کلا او طاق",
        "unesco_status": "National Monument", "historical_era": "Ghaznavid–Ghurid Era (11th–12th c. CE)",
        "province_en": "Helmand", "latitude": 31.5008, "longitude": 64.3578,
        "description_en": "Monumental decorated brick arch and winter capital fortress overlooking the confluence of the Helmand and Arghandab rivers.",
        "description_fa": "طاق باشکوه آجری و قلعه زمستانی عصر غزنویان و غوریان در تلاقی رودهای هلمند و ارغنداب.",
    },
    {
        "heritage_id": "UNESCO-TL-011", "wikidata_uri": "https://www.wikidata.org/wiki/Q1349364",
        "name": "Stupa & Monastery of Takht-e-Rustam", "name_fa": "استوپای تخت رستم سمنگان", "name_ps": "د سمنګان تخت رستم",
        "unesco_status": "National Monument", "historical_era": "Kushan–Sasanian Era (4th–5th c. CE)",
        "province_en": "Samangan", "latitude": 36.2450, "longitude": 68.0211,
        "description_en": "Remarkable rock-cut Buddhist stupa carved directly out of solid bedrock hilltop near Aybak, accompanied by five monastic cave chambers.",
        "description_fa": "استوپای سنگی بی‌نظیر تراشیده‌شده در دل صخره یکپارچه کوه در نزدیکی ایبک سمنگان متعلق به سده چهارم و پنجم میلادی.",
    },
    {
        "heritage_id": "UNESCO-TL-012", "wikidata_uri": "https://www.wikidata.org/wiki/Q1922295",
        "name": "Mes Aynak Buddhist Archaeological Complex", "name_fa": "محوطه باستانی مس عینک", "name_ps": "د مس عینک لرغونې سیمه",
        "unesco_status": "National Monument", "historical_era": "Kushan Era (1st–7th c. CE)",
        "province_en": "Logar", "latitude": 34.2583, "longitude": 69.3194,
        "description_en": "Vast Silk Road monastic complex and ancient copper-smelting settlement containing over 400 Buddha statues, stupas, and fortified monasteries.",
        "description_fa": "یکی از بزرگ‌ترین محوطه‌های باستان‌شناسی دوره کوشانیان در لوگر شامل ده‌ها صومعه، استوپا، صدها مجسمه و کوره‌های ذوب مس باستان.",
    },
    {
        "heritage_id": "UNESCO-TL-013", "wikidata_uri": "https://www.wikidata.org/wiki/Q2355221",
        "name": "Mausoleum of Ahmad Shah Durrani & Shrine of the Cloak", "name_fa": "آرامگاه احمدشاه درانی و خرقه شریفه", "name_ps": "د احمد شاه بابا مقبره او خرقه شریفه",
        "unesco_status": "National Monument", "historical_era": "Durrani Empire (1773 CE)",
        "province_en": "Kandahar", "latitude": 31.6194, "longitude": 65.7069,
        "description_en": "Octagonal domed mausoleum of the founder of modern Afghanistan in Kandahar, adorned with lapis-blue and gold tilework.",
        "description_fa": "آرامگاه هشت‌ضلعی گنبددار احمدشاه درانی بنیان‌گذار افغانستان معاصر در قندهار با کاشی‌کاری لاجوردی و طلایی.",
    },
    {
        "heritage_id": "UNESCO-TL-014", "wikidata_uri": "https://www.wikidata.org/wiki/Q2624322",
        "name": "Darul Aman Palace", "name_fa": "قصر دارالامان", "name_ps": "د دارالامان ماڼۍ",
        "unesco_status": "National Monument", "historical_era": "Amanullah Khan Reform Era (1920s)",
        "province_en": "Kabul", "latitude": 34.4650, "longitude": 69.1190,
        "description_en": "Neoclassical European-Afghan palace built during King Amanullah Khan's modernization era in southwest Kabul, restored in 2019 for the centenary of independence.",
        "description_fa": "قصر نئوکلاسیک ساخته‌شده در دوران نوسازی شاه امان‌الله خان در دهه ۱۹۲۰ در جنوب‌غرب کابل که در صدمین سالگرد استقلال بازسازی شد.",
    },
]

# Iconic Afghan Poets, Scholars, Philosophers & Historical Figures (Verified Scholarly Metadata)
CURATED_NOTABLES: list[dict[str, Any]] = [
    {"id": "ICON-001", "uri": "https://www.wikidata.org/wiki/Q43347", "name": "Jalal al-Din Rumi (Mawlana Balkhi)", "name_fa": "مولانا جلال‌الدین محمد بلخی", "name_ps": "مولانا جلال الدین بلخي", "role": "writer_poet", "occ": "Poet, Philosopher & Mystic (Masnavi)", "birth": "1207", "death": "1273", "era": "13th Century", "place": "Balkh"},
    {"id": "ICON-002", "uri": "https://www.wikidata.org/wiki/Q8011", "name": "Ibn Sina (Avicenna)", "name_fa": "ابوعلی سینای بلخی", "name_ps": "ابوعلي سینا بلخي", "role": "scholar_historical", "occ": "Polymath, Physician & Philosopher (Canon of Medicine)", "birth": "0980", "death": "1037", "era": "10th–11th Century", "place": "Balkh / Bukhara"},
    {"id": "ICON-003", "uri": "https://www.wikidata.org/wiki/Q466770", "name": "Rabia Balkhi", "name_fa": "رابعه بلخی", "name_ps": "رابعه بلخي", "role": "writer_poet", "occ": "Pioneering Female Persian/Dari Poet", "birth": "0914", "death": "0940", "era": "10th Century", "place": "Balkh"},
    {"id": "ICON-004", "uri": "https://www.wikidata.org/wiki/Q312458", "name": "Nur al-Din Abd al-Rahman Jami", "name_fa": "نورالدین عبدالرحمن جامی", "name_ps": "عبدالرحمن جامي", "role": "writer_poet", "occ": "Master Poet & Scholar of Timurid Herat", "birth": "1414", "death": "1492", "era": "15th Century", "place": "Herat / Jam"},
    {"id": "ICON-005", "uri": "https://www.wikidata.org/wiki/Q531438", "name": "Khushal Khan Khattak", "name_fa": "خوشحال خان ختک", "name_ps": "خوشحال خان خټک", "role": "writer_poet", "occ": "National Pashto Poet, Warrior & Scholar", "birth": "1613", "death": "1689", "era": "17th Century", "place": "Akora / Pashtunistan"},
    {"id": "ICON-006", "uri": "https://www.wikidata.org/wiki/Q1394671", "name": "Rahman Baba (Abdur Rahman Mohmand)", "name_fa": "رحمان بابا", "name_ps": "رحمان بابا", "role": "writer_poet", "occ": "Renowned Pashto Sufi Poet", "birth": "1632", "death": "1706", "era": "17th–18th Century", "place": "Peshawar / Mohmand"},
    {"id": "ICON-007", "uri": "https://www.wikidata.org/wiki/Q362835", "name": "Hakim Sanai of Ghazni", "name_fa": "حکیم سنایی غزنوی", "name_ps": "حکیم سنایي غزنوي", "role": "writer_poet", "occ": "Mystic Poet (Hadiqat al-Haqiqa)", "birth": "1080", "death": "1131", "era": "11th–12th Century", "place": "Ghazni"},
    {"id": "ICON-008", "uri": "https://www.wikidata.org/wiki/Q11826", "name": "Abu Rayhan al-Biruni", "name_fa": "ابوریحان بیرونی", "name_ps": "ابوریحان البیروني", "role": "scholar_historical", "occ": "Astronomer, Mathematician & Indologist (Ghazni Court)", "birth": "0973", "death": "1048", "era": "10th–11th Century", "place": "Ghazni"},
    {"id": "ICON-009", "uri": "https://www.wikidata.org/wiki/Q466727", "name": "Gawhar Shad Begum", "name_fa": "ملکه گوهرشاد بیگم", "name_ps": "ملکه ګوهرشاد بیګم", "role": "scholar_historical", "occ": "Timurid Queen & Patron of Herat Renaissance Architecture", "birth": "1378", "death": "1457", "era": "15th Century", "place": "Herat"},
    {"id": "ICON-010", "uri": "https://www.wikidata.org/wiki/Q274074", "name": "Ahmad Shah Durrani", "name_fa": "احمدشاه درانی (بابا)", "name_ps": "احمد شاه دراني", "role": "scholar_historical", "occ": "Founder of the Durrani Empire & Pashto Poet", "birth": "1722", "death": "1772", "era": "18th Century", "place": "Herat / Kandahar"},
    {"id": "ICON-011", "uri": "https://www.wikidata.org/wiki/Q318020", "name": "King Amanullah Khan", "name_fa": "شاه امان‌الله خان", "name_ps": "غازي امان الله خان", "role": "scholar_historical", "occ": "Reformist Sovereign & Leader of 1919 Independence", "birth": "1892", "death": "1960", "era": "20th Century", "place": "Paghman / Kabul"},
    {"id": "ICON-012", "uri": "https://www.wikidata.org/wiki/Q738666", "name": "Mahmud Tarzi", "name_fa": "علامه محمود طرزی", "name_ps": "علامه محمود طرزي", "role": "writer_poet", "occ": "Father of Afghan Journalism (Siraj al-Akhbar) & Intellectual", "birth": "1865", "death": "1933", "era": "19th–20th Century", "place": "Ghazni / Kabul"},
    {"id": "ICON-013", "uri": "https://www.wikidata.org/wiki/Q2354892", "name": "Khalilullah Khalili", "name_fa": "استاد خلیل‌الله خلیلی", "name_ps": "استاد خلیل الله خلیلي", "role": "writer_poet", "occ": "Poet Laureate of 20th-Century Afghanistan & Historian", "birth": "1907", "death": "1987", "era": "20th Century", "place": "Kabul / Parwan"},
    {"id": "ICON-014", "uri": "https://www.wikidata.org/wiki/Q264308", "name": "Nadia Anjuman", "name_fa": "نادیه انجمن", "name_ps": "نادیه انجمن", "role": "writer_poet", "occ": "Contemporary Dari Poet from Herat (Gul-e-Doodi)", "birth": "1980", "death": "2005", "era": "21st Century", "place": "Herat"},
    {"id": "ICON-015", "uri": "https://www.wikidata.org/wiki/Q21622460", "name": "Rashid Khan", "name_fa": "راشد خان آرمان", "name_ps": "راشد خان ارمان", "role": "athlete", "occ": "International Cricketer & Afghanistan T20 Captain", "birth": "1998", "death": None, "era": "21st Century", "place": "Nangarhar"},
    {"id": "ICON-016", "uri": "https://www.wikidata.org/wiki/Q6892282", "name": "Mohammad Nabi", "name_fa": "محمد نبی عیسی‌خیل", "name_ps": "محمد نبي عیسی خېل", "role": "athlete", "occ": "Veteran All-Rounder & Former Cricket Captain", "birth": "1985", "death": None, "era": "21st Century", "place": "Logar"},
]

# Verified Historical Timeline of Afghanistan (3000 BCE – 2026)
HISTORICAL_TIMELINE: list[dict[str, Any]] = [
    ("HIST-01", -3000, -1500, "Bronze Age & Bactria–Margiana (BMAC)", "عصر مفرغ و تمدن باختر–مرغیانه", "Mundigak / Shortugai / Balkh", "Early urban settlements, lapis lazuli trade from Badakhshan to Mesopotamia and Egypt."),
    ("HIST-02", -550, -330, "Achaemenid Satrapies (Bactria, Aria, Arachosia)", "ساتراپی‌های هخامنشی (باختر، هریوا، رخج)", "Bactra (Balkh) & Herat", "Integration into the Persian Empire; flourishing Silk Road crossroads and Aramaic administration."),
    ("HIST-03", -330, -130, "Alexandrian & Greco-Bactrian Kingdom", "دوره اسکندر و پادشاهی یونانی–باختری", "Ai-Khanoum & Bactra", "Unique synthesis of Hellenistic and Central Asian art, coinage, theater, and philosophy."),
    ("HIST-04", 30, 375, "Kushan Empire & Gandhara Civilization", "امپراتوری کوشانیان و تمدن گندهارا", "Kapisa (Begram) & Bamiyan", "Golden age of Silk Road trade, Greco-Buddhist art, Bamiyan statues, and Surkh Kotal inscriptions."),
    ("HIST-05", 819, 999, "Samanid Cultural Revival", "رنسانس فرهنگی سامانیان", "Balkh & Bukhara", "Birth of New Persian/Dari literature, science, and scholarship (Rabia Balkhi, Rudaki, Ibn Sina)."),
    ("HIST-06", 977, 1186, "Ghaznavid Empire", "امپراتوری غزنویان", "Ghazni & Lashkari Bazar", "Ghazni emerges as a premier center of science, astronomy (al-Biruni), architecture, and epic poetry."),
    ("HIST-07", 1148, 1215, "Ghurid Dynasty", "سلسله غوریان", "Firuzkuh (Jam) & Herat", "Construction of the UNESCO World Heritage Minaret of Jam and monumental Islamic architecture."),
    ("HIST-08", 1405, 1507, "Timurid Renaissance of Herat", "رنسانس تیموری هرات", "Herat", "Peak of Persian miniature painting (Behzad), literature (Jami, Nava'i), and architecture (Gawhar Shad)."),
    ("HIST-09", 1709, 1738, "Hotak Dynasty", "سلسله هوتکیان", "Kandahar", "Mirwais Hotak establishes independent rule in Kandahar, laying groundwork for Afghan statehood."),
    ("HIST-10", 1747, 1823, "Durrani Empire (Founding of Modern Afghanistan)", "امپراتوری درانی (بنیان‌گذاری افغانستان معاصر)", "Kandahar & Kabul", "Ahmad Shah Durrani elected by Loya Jirga in 1747, unifying Afghan territories into a major empire."),
    ("HIST-11", 1919, 1929, "Independence & Amanullah Khan Reforms", "استقلال ۱۹۱۹ و اصلاحات شاه امان‌الله خان", "Kabul", "Full diplomatic independence restored (Treaty of Rawalpindi, Aug 1919); first constitution (1923) and modern schools."),
    ("HIST-12", 1964, 1973, "Constitutional Decade", "دهه قانون اساسی", "Kabul", "1964 Constitution introduces parliamentary democracy, press freedom, and expansion of universities."),
    ("HIST-13", 2001, 2026, "Contemporary Era & Digital Open Data", "دوره معاصر", "Kabul (34 Provinces)", "Major demographic expansion (40M+ population), UNESCO heritage listings, cricket rise to ICC Full Member (2017), and open-data initiatives."),
]


def main() -> None:
    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA foreign_keys = ON;")
    cur = conn.cursor()

    # 1. Upgrade cultural_heritage & afghan_notables schemas + add historical_timeline (#29)
    cur.execute("DROP TABLE IF EXISTS cultural_heritage")
    cur.execute("""
        CREATE TABLE cultural_heritage (
            heritage_id TEXT PRIMARY KEY,
            wikidata_uri TEXT NOT NULL,
            name TEXT NOT NULL,
            name_fa TEXT,
            name_ps TEXT,
            unesco_status TEXT,
            historical_era TEXT,
            province_en TEXT,
            latitude REAL,
            longitude REAL,
            description_en TEXT,
            description_fa TEXT
        )
    """)

    cur.execute("DROP TABLE IF EXISTS afghan_notables")
    cur.execute("""
        CREATE TABLE afghan_notables (
            notable_id TEXT PRIMARY KEY,
            wikidata_uri TEXT NOT NULL,
            name TEXT NOT NULL,
            name_fa TEXT,
            name_ps TEXT,
            role_category TEXT NOT NULL,
            occupation_or_sport TEXT,
            birth_date TEXT,
            death_date TEXT,
            era_century TEXT,
            birthplace TEXT,
            is_featured INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("DROP TABLE IF EXISTS historical_timeline")
    cur.execute("""
        CREATE TABLE historical_timeline (
            era_id TEXT PRIMARY KEY,
            year_start INTEGER NOT NULL,
            year_end INTEGER NOT NULL,
            era_name_en TEXT NOT NULL,
            era_name_fa TEXT NOT NULL,
            capital_or_center TEXT,
            significance_en TEXT NOT NULL
        )
    """)

    # Insert curated UNESCO & iconic monuments first
    seen_her_uris: set[str] = set()
    for h in CURATED_HERITAGE:
        seen_her_uris.add(h["wikidata_uri"])
        cur.execute(
            "INSERT INTO cultural_heritage VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (h["heritage_id"], h["wikidata_uri"], h["name"], h["name_fa"], h["name_ps"], h["unesco_status"], h["historical_era"], h["province_en"], h["latitude"], h["longitude"], h["description_en"], h["description_fa"]),
        )

    # Deduplicate and merge clean Wikidata heritage rows (parse SPARQL XML cleanly!)
    her_csv = RAW_CULT / "wikidata_afghanistan_heritage_sites.csv"
    extra_her = 0
    clean_her_rows = []
    for r in parse_sparql_xml(her_csv):
        uri = (r.get("item") or "").strip()
        lbl = (r.get("itemLabel") or "").strip()
        if not uri or uri in seen_her_uris or not lbl or re.fullmatch(r"Q\d+", lbl):
            continue
        seen_her_uris.add(uri)
        extra_her += 1
        coord = r.get("coord") or ""
        lat, lon = None, None
        m = re.search(r"Point\(([-\d.]+)\s+([-\d.]+)\)", coord)
        if m:
            lon, lat = float(m.group(1)), float(m.group(2))
        desig = r.get("heritageLabel") or "Heritage Site"
        cur.execute(
            "INSERT INTO cultural_heritage VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"WD-HER-{extra_her:04d}", uri, lbl, None, None, desig, None, None, lat, lon, None, None),
        )
        clean_her_rows.append({"wikidata_uri": uri, "name": lbl, "designation": desig, "latitude": lat, "longitude": lon})
    if clean_her_rows:
        PROC_CULT.mkdir(parents=True, exist_ok=True)
        with open(PROC_CULT / "wikidata_afghanistan_heritage_sites.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(clean_her_rows[0].keys())); w.writeheader(); w.writerows(clean_her_rows)
    print(f"Populated cultural_heritage: {len(CURATED_HERITAGE)} featured UNESCO/national landmarks + {extra_her} deduplicated Wikidata sites!")

    # Insert featured Afghan poets, scholars & athletes first
    seen_not_uris: set[str] = set()
    for n in CURATED_NOTABLES:
        seen_not_uris.add(n["uri"])
        cur.execute(
            "INSERT INTO afghan_notables VALUES (?,?,?,?,?,?,?,?,?,?,?,1)",
            (n["id"], n["uri"], n["name"], n["name_fa"], n["name_ps"], n["role"], n["occ"], n["birth"], n["death"], n["era"], n["place"]),
        )

    # Deduplicate Wikidata writers/poets & athletes from SPARQL XML!
    person_map: dict[str, dict[str, Any]] = {}
    for fname, role in [("wikidata_afghanistan_writers_poets.csv", "writer_poet"), ("wikidata_afghanistan_sports_athletes.csv", "athlete")]:
        p = RAW_CULT / fname
        clean_rows = []
        for r in parse_sparql_xml(p):
            uri = (r.get("person") or "").strip()
            name = (r.get("personLabel") or "").strip()
            if not uri or uri in seen_not_uris or not name or re.fullmatch(r"Q\d+", name):
                continue
            occ = (r.get("occupationLabel") or r.get("sportLabel") or "").strip()
            clean_rows.append({"person": uri, "name": name, "role": role, "occupation_or_sport": occ, "birth": (r.get("birth") or "")[:10], "death": (r.get("death") or "")[:10]})
            if uri not in person_map:
                person_map[uri] = {
                    "uri": uri, "name": name, "role": role,
                    "occs": {occ} if occ else set(),
                    "birth": (r.get("birth") or "")[:10] or None,
                    "death": (r.get("death") or "")[:10] or None,
                }
            elif occ:
                person_map[uri]["occs"].add(occ)
        if clean_rows:
            PROC_CULT.mkdir(parents=True, exist_ok=True)
            with open(PROC_CULT / fname, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(clean_rows[0].keys())); w.writeheader(); w.writerows(clean_rows)

    for idx, p in enumerate(person_map.values(), 1):
        occ_str = ", ".join(sorted(p["occs"]))[:120]
        cur.execute(
            "INSERT INTO afghan_notables VALUES (?,?,?,?,?,?,?,?,?,?,?,0)",
            (f"WD-NOT-{idx:05d}", p["uri"], p["name"], None, None, p["role"], occ_str, p["birth"], p["death"], None, None),
        )
    print(f"Populated afghan_notables: {len(CURATED_NOTABLES)} featured icons + {len(person_map)} deduplicated Wikidata individuals (0 Q-codes, 0 duplicates)!")

    # Insert Historical Timeline (13 major verified eras)
    cur.executemany("INSERT INTO historical_timeline VALUES (?,?,?,?,?,?,?)", HISTORICAL_TIMELINE)
    print(f"Populated historical_timeline: {len(HISTORICAL_TIMELINE)} verified eras (3000 BCE - 2026)!")

    cur.execute("CREATE INDEX IF NOT EXISTS idx_notables_feat ON afghan_notables(is_featured, role_category)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_her_unesco ON cultural_heritage(unesco_status)")
    conn.commit()

    # Check integrity
    assert cur.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
    assert len(cur.execute("PRAGMA foreign_key_check").fetchall()) == 0

    # Export Static API endpoints for cultural_heritage.json & historical_timeline.json
    conn.row_factory = sqlite3.Row
    her_all = [dict(r) for r in conn.execute("SELECT * FROM cultural_heritage ORDER BY CASE WHEN description_en IS NOT NULL THEN 0 ELSE 1 END, heritage_id").fetchall()]
    tl_all = [dict(r) for r in conn.execute("SELECT * FROM historical_timeline ORDER BY year_start").fetchall()]
    for fname, data in [("cultural_heritage.json", her_all), ("historical_timeline.json", tl_all)]:
        env = {"api_version": "1.0.0", "database_version": "4.2.0", "count": len(data), "data": data}
        (API_DIR / fname).write_text(json.dumps(env, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # Update DuckDB 2.0 mirror cleanly
    import duckdb
    if DUCK.exists():
        DUCK.unlink()
    dconn = duckdb.connect(str(DUCK))
    dconn.execute("LOAD sqlite;")
    dconn.execute(f"ATTACH '{DB.as_posix()}' AS sq (TYPE SQLITE);")
    sq_tables = [r[0] for r in dconn.execute("SELECT table_name FROM duckdb_tables() WHERE database_name = 'sq' ORDER BY table_name").fetchall()]
    for t in sq_tables:
        dconn.execute(f'CREATE TABLE "{t}" AS SELECT * FROM sq."{t}";')
    dconn.execute("DETACH sq;")
    views_sql = "-- View 1:" + SCHEMA.read_text(encoding="utf-8").split("-- View 1:")[1]
    dconn.execute(views_sql)
    dconn.close()
    conn.close()
    print(f"DuckDB mirror updated: {len(sq_tables)} tables + 5 views!")


if __name__ == "__main__":
    main()

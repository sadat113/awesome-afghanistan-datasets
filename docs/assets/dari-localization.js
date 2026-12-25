(() => {
  'use strict';

  const root = document.documentElement;
  const phrases = {
    "People & Biographies": "چهره‌ها و زندگی‌نامه‌ها",
    "Search people, landmarks, eras, papers...": "جست‌وجوی چهره‌ها، مکان‌ها، دوره‌ها و مقاله‌ها",
    "Afghanistan Research Data Platform | Awesome Afghanistan Datasets": "پلتفرم پژوهش و داده افغانستان | مجموعه‌داده‌های افغانستان",
    "Afghanistan Research Data Platform": "پلتفرم پژوهش و داده افغانستان",
    "Afghanistan Research Data": "پژوهش و داده افغانستان",
    "Platform v5.0.0": "نسخهٔ پلتفرم ۵٫۰٫۰",
    "Interdisciplinary Research Hub": "مرکز پژوهش میان‌رشته‌ای",
    "36 Tables + 6 SQL Views": "۳۶ جدول + ۶ نمای SQL",
    "SQLite + DuckDB 2.0 · 0 FK Errors": "SQLite + DuckDB ۲٫۰ · بدون خطای کلید خارجی",
    "191 Datasets · 64,839 Obs": "۱۹۱ مجموعه‌داده · ۶۴٬۸۳۹ مشاهده",
    "Releases": "نسخه‌های منتشرشده",
    "Research Hub": "مرکز پژوهش",
    "AFGHANISTAN · RESEARCH DATA · REPRODUCIBLE ANALYSIS": "افغانستان · داده‌های پژوهشی · تحلیل بازتولیدپذیر",
    "ISO3: AFG · Bilingual data discovery and research tools": "کد کشور: AFG · ابزارهای دوزبانهٔ کشف داده و پژوهش",
    "Overview": "نمای کلی",
    "34-Prov Map": "نقشهٔ ۳۴ ولایت",
    "Macro": "اقتصاد کلان",
    "Climate": "اقلیم",
    "Culture & NLP": "فرهنگ و پردازش زبان",
    "Catalogue": "فهرست",
    "SQL": "SQL",
    "API & SDK": "API و SDK",
    "Discover documented datasets, inspect national and provincial indicators, and work with reproducible data through SQL and a public static JSON API. Catalogue records, locally bundled files and external references are labelled separately.": "مجموعه‌داده‌های مستند را بیابید، شاخص‌های ملی و ولایتی را بررسی کنید و با SQL و رابط عمومی JSON تحلیل بازتولیدپذیر انجام دهید. رکوردهای فهرست، فایل‌های موجود در مخزن و ارجاع‌های بیرونی به‌صورت جداگانه مشخص شده‌اند.",
    "Database schema 5.0.0 · English / فارسی interface": "ساختار پایگاه داده ۵٫۰٫۰ · رابط دری / انگلیسی",
    "Explore catalogue": "مرور فهرست داده‌ها",
    "Provincial data": "داده‌های ولایتی",
    "Data quality & methods": "کیفیت داده و روش‌شناسی",
    "Counts describe this repository snapshot. A catalogue record is not necessarily a locally downloadable file; observation rows include modelled, reported, estimated, projected and actual series.": "این اعداد وضعیت همین نسخهٔ مخزن را نشان می‌دهند. ثبت یک مورد در فهرست لزوماً به معنی موجود بودن فایل قابل دریافت در مخزن نیست؛ ردیف‌های مشاهده شامل داده‌های مدل‌سازی‌شده، گزارش‌شده، برآوردی، پیش‌بینی‌شده و واقعی‌اند.",
    "RESEARCH TRANSPARENCY": "شفافیت پژوهش",
    "Data coverage, verification & provenance": "پوشش داده، اعتبارسنجی و پیشینهٔ منبع",
    "Review what is actually bundled, how catalogue records are classified, and what each observation status means before using the data in research.": "پیش از استفادهٔ پژوهشی، فایل‌های واقعاً موجود، شیوهٔ دسته‌بندی رکوردها و معنای هر وضعیت مشاهده را بررسی کنید.",
    "API manifest snapshot (UTC)": "زمان ثبت نمایهٔ API (UTC)",
    "Loading…": "در حال بارگذاری…",
    "File availability": "دسترسی به فایل‌ها",
    "Catalogue verification labels": "برچسب‌های اعتبارسنجی فهرست",
    "Observation status": "وضعیت مشاهدات",
    "A reproducible research path": "مراحل پژوهش بازتولیدپذیر",
    "Discover a record, assess its source and reuse conditions, then analyse the appropriate data version.": "نخست رکورد را بیابید، منبع و شرایط استفادهٔ دوباره را بسنجید و سپس نسخهٔ مناسب داده را تحلیل کنید.",
    "Discover datasets": "یافتن مجموعه‌داده‌ها",
    "Assess research fit": "سنجش تناسب پژوهشی",
    "Analyse reproducibly": "تحلیل بازتولیدپذیر",
    "Always cite the original publisher and check each record’s methodology, licence and limitations.": "همیشه به ناشر اصلی ارجاع دهید و روش‌شناسی، جواز استفاده و محدودیت‌های هر رکورد را بررسی کنید.",
    "Verification labels are project-level discovery metadata, not universal scientific certification. File-availability counts can overlap: a record may contain both raw and processed assets. Community-mapped facilities do not establish current operation, capacity or service quality.": "برچسب‌های اعتبارسنجی، فرادادهٔ داخلی پروژه برای شناسایی داده‌اند و گواهی علمی همگانی به‌شمار نمی‌روند. شمار فایل‌ها ممکن است هم‌پوشانی داشته باشد؛ یک رکورد می‌تواند هم فایل خام و هم فایل پردازش‌شده داشته باشد. ثبت مراکز روی نقشه، فعالیت کنونی، ظرفیت یا کیفیت خدمات آن‌ها را ثابت نمی‌کند.",
    "Catalogue distribution across six domains": "پراکندگی فهرست داده‌ها در شش حوزه",
    "Catalogue entries versus locally bundled raw/processed files; raw and processed counts may overlap.": "مقایسهٔ رکوردهای فهرست با فایل‌های خام و پردازش‌شدهٔ موجود در مخزن؛ شمار این دو نوع فایل ممکن است هم‌پوشانی داشته باشد.",
    "Six catalogue domains represented": "هر شش حوزه در فهرست داده‌ها پوشش داده شده‌اند",
    "Raw-file and processed-file series overlap when a record contains both asset types.": "هرگاه یک رکورد هر دو نوع فایل خام و پردازش‌شده را داشته باشد، شمار این دو گروه هم‌پوشانی می‌کند.",
    "Observation status distribution": "پراکندگی وضعیت مشاهدات",
    "Modelled, reported, estimated, projected and actual statuses are kept separate.": "وضعیت‌های مدل‌سازی‌شده، گزارش‌شده، برآوردی، پیش‌بینی‌شده و واقعی جداگانه نگهداری می‌شوند.",
    "34-Province Subnational Intelligence Matrix (": "جدول هوشمندی زیرملی ۳۴ ولایت (",
    "Spatially joined community-mapped facilities, airports, seismic history and capital-point climate comparisons across 34 provinces": "مراکز ثبت‌شده روی نقشه، میدان‌های هوایی، پیشینهٔ زمین‌لرزه‌ها و مقایسهٔ اقلیم در مرکزهای ۳۴ ولایت با داده‌های مکانی پیوند داده شده‌اند.",
    "Open Interactive Map →": "گشودن نقشهٔ تعاملی ←",
    "34-Province Interactive Intelligence Map": "نقشهٔ تعاملی داده‌های ۳۴ ولایت",
    "Click any province to inspect full Dari/Pashto profile, facilities, seismic risk & climate warming": "برای دیدن نمایهٔ دری و پشتوی هر ولایت، مراکز، خطر زمین‌لرزه و گرمایش اقلیمی، روی ولایت مورد نظر کلیک کنید.",
    "Base: Dark Matter": "نقشهٔ پایه: زمینهٔ تاریک",
    "Base: Satellite Imagery": "نقشهٔ پایه: تصویر ماهواره‌ای",
    "Base: OpenStreetMap": "نقشهٔ پایه: نقشهٔ باز",
    "Base: Pure Vector Dark (Zero-Tile)": "نقشهٔ برداری تاریک (بدون کاشی)",
    "Color: Schools & Universities": "رنگ‌بندی: مکاتب و دانشگاه‌ها",
    "Color: Health Facilities": "رنگ‌بندی: مراکز صحی",
    "Color: Earthquakes (1900-2026)": "رنگ‌بندی: زمین‌لرزه‌ها (۱۹۰۰–۲۰۲۶)",
    "Color: Temperature change (1981–2025) (°C)": "رنگ‌بندی: تغییر دما (۱۹۸۱–۲۰۲۵) (°C)",
    "Fly to Province...": "رفتن به ولایت...",
    "Earthquakes M≥5.5": "زمین‌لرزه‌های با بزرگی M≥۵٫۵",
    "UNESCO & Heritage": "یونسکو و میراث فرهنگی",
    "81 Airports": "۸۱ میدان هوایی",
    "641 Health Facilities": "۶۴۱ مرکز صحی",
    "Reset View": "بازنشانی نمای نقشه",
    "Province Profile": "نمایهٔ ولایت",
    "Temperature comparison (NASA POWER)": "مقایسهٔ دما (NASA POWER)",
    "1981–1995 Mean:": "میانگین ۱۹۸۱–۱۹۹۵:",
    "2011–2025 Mean:": "میانگین ۲۰۱۱–۲۰۲۵:",
    "Temperature delta:": "تفاوت دما:",
    "Computed via pure-Python Point-in-Polygon spatial join against geoBoundaries ADM1 polygons.": "این محاسبه با پیوند مکانی نقطه‌درچندضلعی در Python و در برابر چندضلعی‌های سطح اول اداری geoBoundaries انجام شده است.",
    "Latest published Afghan Afghani (AFN) exchange-rate snapshot": "آخرین نمایهٔ منتشرشدهٔ نرخ افغانی افغانستان (AFN)",
    "Published snapshot only; not a live trading quote. Source date and retrieval time are shown below.": "این نرخ فقط نمایهٔ منتشرشده است و نرخ زندهٔ معامله نیست. تاریخ منبع و زمان دریافت در پایین آمده است.",
    "JSON source ↗": "منبع JSON ↗",
    "UN DESA World Population Prospects 2024 (1950–2100)": "چشم‌انداز جمعیت جهان ۲۰۲۴ سازمان ملل (۱۹۵۰–۲۱۰۰)",
    "Emerald solid = Historical Estimates (1950–2023) · Crimson dashed = Medium Projections (2024–2100)": "خط پیوستهٔ سبز = برآوردهای تاریخی (۱۹۵۰–۲۰۲۳) · خط‌چین سرخ = پیش‌بینی میانه (۲۰۲۴–۲۱۰۰)",
    "IMF World Economic Outlook (WEO) Explorer": "کاوشگر چشم‌انداز اقتصاد جهانی صندوق بین‌المللی پول (WEO)",
    "NASA POWER point reanalysis at 34 provincial-capital locations (1981–2025)": "بازتحلیل نقطه‌ای NASA POWER در محل مرکزهای ۳۴ ولایت (۱۹۸۱–۲۰۲۵)",
    "Annual modelled point values at provincial-capital locations; these are not province-wide spatial averages.": "این‌ها مقادیر سالانهٔ مدل‌سازی‌شده در محل مرکز ولایت‌ها هستند و میانگین مکانی سراسر ولایت را نشان نمی‌دهند.",
    "Temperature (°C)": "دما (°C)",
    "Precipitation (mm/day)": "بارندگی (میلی‌متر در روز)",
    "WFP Market Food Prices (Annual Average, AFN)": "قیمت سالانهٔ مواد خوراکی در بازارها بر اساس داده‌های WFP (AFN)",
    "Aggregated from 46,209 real World Food Programme market price records": "تجمیع‌شده از ۴۶٬۲۰۹ رکورد واقعی قیمت بازار برنامهٔ جهانی غذا",
    "Civilization · Heritage · Literature · NLP": "تمدن · میراث · ادبیات · پردازش زبان",
    "Afghanistan Cultural Heritage, 5,000-Year History & Languages": "میراث فرهنگی، تاریخ پنج‌هزارساله و زبان‌های افغانستان",
    "5,000-Year Timeline": "گاه‌شمار پنج‌هزارساله",
    "Poets & Athletes": "شاعران و ورزشکاران",
    "Brown Univ. (1,715)": "دانشگاه براون (۱٬۷۱۵)",
    "Afghan Bios (200)": "زندگی‌نامه‌های افغانستان (۲۰۰)",
    "Dari/Pashto NLP": "پردازش زبان دری و پشتو",
    "All 6 Domains": "همهٔ شش حوزه",
    "AFG-01 Geography & Hazards": "AFG-01 جغرافیا و مخاطرات",
    "AFG-02 Health & Education": "AFG-02 صحت و آموزش",
    "AFG-03 Agriculture & Climate": "AFG-03 زراعت و اقلیم",
    "AFG-04 Languages & AI": "AFG-04 زبان‌ها و هوش مصنوعی",
    "AFG-05 Culture & Sports": "AFG-05 فرهنگ و ورزش",
    "AFG-06 Economy & Demographics": "AFG-06 اقتصاد و جمعیت",
    "Bundled raw only": "فقط فایل خام موجود در مخزن",
    "In-Browser SQLite v5.0.0 Playground (WebAssembly)": "محیط آزمایش SQLite نسخهٔ ۵٫۰٫۰ در مرورگر (WebAssembly)",
    "Query all 36 user tables & 6 SQL views directly in your browser — zero server required": "همهٔ ۳۶ جدول و ۶ نمای SQL را مستقیم در مرورگر جست‌وجو کنید؛ به سرور نیاز نیست.",
    "Load SQLite v5.0.0 DB": "بارگذاری پایگاه دادهٔ SQLite نسخهٔ ۵٫۰٫۰",
    'Click "Load SQLite v5.0.0 DB" to initialize the WebAssembly SQLite engine.': "برای راه‌اندازی موتور SQLite در WebAssembly، روی «بارگذاری پایگاه دادهٔ SQLite نسخهٔ ۵٫۰٫۰» کلیک کنید.",
    "34-Province Profile View": "نمایهٔ ۳۴ ولایت",
    "Fastest Warming Provinces": "ولایت‌های دارای سریع‌ترین گرمایش",
    "Seismic Risk by Province": "خطر زمین‌لرزه به تفکیک ولایت",
    "Afghan Poets & Writers": "شاعران و نویسندگان افغانستان",
    "Run SQL Query": "اجرای پرس‌وجوی SQL",
    "Export CSV": "گرفتن خروجی CSV",
    "Public Static REST JSON API (v1)": "رابط عمومی و ایستای REST JSON (نسخهٔ ۱)",
    "Public, read-only JSON files hosted on GitHub Pages; no API key is required. Dataset licences still apply to the underlying records.": "فایل‌های JSON عمومی و فقط‌خواندنی روی GitHub Pages میزبانی می‌شوند و به کلید API نیاز ندارند. جوازهای منبع اصلی همچنان بر رکوردهای داده حاکم‌اند.",
    "OpenAPI 3.1": "مشخصات OpenAPI ۳٫۱",
    "Published API response preview": "پیش‌نمایش پاسخ منتشرشدهٔ API",
    "Select an endpoint": "یک نقطهٔ پایانی را انتخاب کنید",
    "Python SDK & CLI (afgdata)": "بستهٔ Python SDK و ابزار خط فرمان (afgdata)",
    "JavaScript / React / Flutter": "JavaScript / React / Flutter",
    "Enterprise FastAPI + Docker": "راه‌اندازی سازمانی با FastAPI و Docker",
    "Awesome Afghanistan Datasets v5.0.0 · Engineered by": "مجموعه‌داده‌های افغانستان نسخهٔ ۵٫۰٫۰ · طراحی و توسعه توسط",
    "MIT applies to project code and API schema; underlying datasets retain source-specific licences.": "جواز MIT برای کد پروژه و طرح API است؛ مجموعه‌داده‌های اصلی جوازهای ویژهٔ ناشران خود را دارند.",
    "Dataset ID": "شناسهٔ مجموعه‌داده",
    "Domain": "حوزه",
    "Title": "عنوان",
    "Publisher": "ناشر / سازمان",
    "License": "جواز استفاده",
    "Status": "وضعیت",
    "Link": "پیوند",
    "Raw + DB": "خام + پایگاه داده",
    "Processed": "پردازش‌شده",
    "Catalogue only": "فقط رکورد فهرست",
    "Source ↗": "منبع ↗",
    "Details": "جزئیات",
    "Sort results": "مرتب‌سازی نتیجه‌ها",
    "Original order": "ترتیب اصلی",
    "Most records first": "بیشترین رکورد در آغاز",
    "Fewest records first": "کمترین رکورد در آغاز",
    "Name A–Z": "نام از الف تا ی",
    "File availability": "دسترسی به فایل",
    "All entries": "همهٔ موارد",
    "Raw files bundled": "فایل‌های خام موجود در مخزن",
    "Processed files": "فایل‌های پردازش‌شده",
    "Next →": "بعدی ←",
    "← Previous": "→ قبلی",
    "Back to top": "بازگشت به بالا",
    "Dataset profile · پروفایل دیتاست": "نمایهٔ مجموعه‌داده",
    "Dataset details": "جزئیات مجموعه‌داده",
    "Close": "بستن",
    "A transparent record of the dataset, its origin, reuse terms and local availability.": "نمایی مستند از مجموعه‌داده، منبع، شرایط استفادهٔ دوباره و دسترسی محلی آن.",
    "Open original source ↗": "گشودن منبع اصلی ↗",
    "Copy dataset ID": "کپی شناسهٔ مجموعه‌داده",
    "Copy ID": "کپی شناسه",
    "Copied": "کپی شد",
    "Important: a catalogue entry does not automatically mean the original source file is bundled or freely redistributable. Check the source licence before reuse.": "نکته: ثبت در فهرست به معنی موجود بودن فایل منبع در مخزن یا مجاز بودن بازنشر آن نیست. پیش از استفاده، جواز منبع را بررسی کنید.",
    "Raw + database bundled": "فایل خام و پایگاه داده در مخزن موجود است",
    "Processed payload available": "دادهٔ پردازش‌شده موجود است",
    "Catalogue reference only": "فقط ارجاع فهرست",
    "Verification grade": "درجهٔ اعتبارسنجی",
    "Availability": "دسترسی",
    "Map 📍": "نقشه 📍",
    "World Heritage": "میراث جهانی",
    "Tentative": "در فهرست پیشنهادی",
    "Monument": "یادمان تاریخی",
    "Historical Site": "مکان تاریخی",
    "Additional Deduplicated Wikidata Heritage Sites": "مکان‌های میراثی دیگر از Wikidata پس از حذف موارد تکراری",
    "Site Name": "نام مکان",
    "Designation": "رده‌بندی",
    "Read Historical Reference ↗": "خواندن منبع تاریخی ↗",
    "Official Reference:": "منبع رسمی:",
    "Visit Brown University Portal ↗": "دیدن درگاه دانشگاه براون ↗",
    "Reference-Only · REVIEW-REQUIRED": "فقط برای ارجاع · نیازمند بررسی",
    "Official Reference": "منبع رسمی",
    "Afghan Biographies (afghan-bios.info)": "زندگی‌نامه‌های افغانستان (afghan-bios.info)",
    "Visit Official Portal ↗": "دیدن درگاه رسمی ↗",
    "Name": "نام",
    "Category": "دسته‌بندی",
    "Occupation / Sport": "پیشه / ورزش",
    "Birth": "زادروز",
    "Type": "نوع",
    "Lang": "زبان",
    "Title / Lemma": "عنوان / مدخل",
    "Dialect Provenance": "پیشینهٔ گویشی",
    "Year": "سال",
    "Capital": "مرکز",
    "Province": "ولایت",
    "Search": "جست‌وجو",
    "Search datasets…": "جست‌وجوی مجموعه‌داده‌ها…",
    "No results found": "نتیجه‌ای پیدا نشد",
    "Test": "آزمایش",
    "rows": "ردیف",
    "records": "رکورد",
    "SQL Error": "خطای SQL",
    "Read-only SELECT / WITH queries only.": "فقط پرس‌وجوهای SELECT و WITH برای خواندن مجازند.",
    "0 rows returned.": "هیچ ردیفی بازگردانده نشد.",
    "0 rows": "۰ ردیف",
    "No year-indexed observations are available for this dataset.": "برای این مجموعه‌داده، مشاهده‌ای با سال مشخص موجود نیست.",
    "No normalized indicator rows are linked to this dataset.": "هیچ ردیف شاخص نرمال‌شده‌ای به این مجموعه‌داده پیوند نشده است.",
    "No dedicated entity table is explicitly linked to this dataset in the current database.": "در پایگاه دادهٔ کنونی، جدول تخصصیِ پیوندشده با این مجموعه‌داده ثبت نشده است.",
    "No normalized observation sample is available. See the upstream source and files section for access options.": "نمونهٔ مشاهدهٔ نرمال‌شده موجود نیست. برای راه‌های دسترسی، منبع اصلی و بخش فایل‌ها را ببینید.",
    "Dataset profile unavailable": "نمایهٔ مجموعه‌داده در دسترس نیست",
    "Building dataset profile": "در حال ساخت نمایهٔ مجموعه‌داده",
    "Return to catalogue": "بازگشت به فهرست داده‌ها",
    "Dashboard": "داشبورد",
    "Home": "خانه",
    "Dataset intelligence": "هوشمندی مجموعه‌داده",
    "Copy": "کپی",
    "Sample CSV": "نمونهٔ CSV",
    "Sample JSON": "نمونهٔ JSON",
    "Coverage & structure": "پوشش و ساختار",
    "Recorded quality assessment": "ارزیابی کیفیت ثبت‌شده",
    "Origin & retrieval history": "منبع و پیشینهٔ دریافت",
    "Licence & available files": "جواز استفاده و فایل‌های موجود",
    "Where observations are recorded": "محل ثبت مشاهدات",
    "Machine-learning suitability": "مناسب‌بودن برای یادگیری ماشین",
    "Linked source records": "رکوردهای منبع پیوندشده",
    "Sample normalized observations": "نمونهٔ مشاهدات نرمال‌شده",
    "Transparent preview": "پیش‌نمایش شفاف",
    "Provenance": "پیشینهٔ منبع",
    "Reuse & access": "استفادهٔ دوباره و دسترسی",
    "AI & ML readiness": "آمادگی هوش مصنوعی و یادگیری ماشین",
    "Province": "ولایت",
    "Hospitals": "شفاخانه‌ها",
    "Schools": "مکاتب",
    "Airports": "میدان‌های هوایی",
    "Earthquakes": "زمین‌لرزه‌ها",
    "Max Mag": "بیشینهٔ بزرگی",
    "Temperature Δ (1981–2025)": "تفاوت دما (۱۹۸۱–۲۰۲۵)",
    "45y Warming": "گرمایش در ۴۵ سال",
    "Unit:": "واحد:",
    "Wikidata Source ↗": "منبع Wikidata ↗",
    "Source date:": "تاریخ منبع:",
    "Retrieved:": "زمان دریافت:",
    "Loading catalogue…": "در حال بارگذاری فهرست داده‌ها…",
    "Loading discipline map…": "در حال بارگذاری دسته‌بندی رشته‌ها…",
    "Loading source register…": "در حال بارگذاری فهرست منابع…",
    "Catalogue": "فهرست داده‌ها",
    "Catalogue only": "فقط ارجاع فهرست",
    "Raw + DB": "خام + پایگاه داده",
    "Test": "آزمایش",
    "Monument": "یادمان تاریخی",
    "Historical Site": "مکان تاریخی",
    "Tentative": "در فهرست پیشنهادی",
    "World Heritage": "میراث جهانی",
    "Additional Deduplicated Wikidata Heritage Sites": "مکان‌های میراثی دیگر از Wikidata پس از حذف موارد تکراری",
    "Site Name": "نام مکان",
    "Designation": "رده‌بندی",
    "Read Historical Reference ↗": "خواندن منبع تاریخی ↗",
    "Official Reference:": "منبع رسمی:",
    "Visit Brown University Portal ↗": "دیدن درگاه دانشگاه براون ↗",
    "Reference-Only · REVIEW-REQUIRED": "فقط برای ارجاع · نیازمند بررسی",
    "Official Reference": "منبع رسمی",
    "Afghan Biographies (afghan-bios.info)": "زندگی‌نامه‌های افغانستان (afghan-bios.info)",
    "Visit Official Portal ↗": "دیدن درگاه رسمی ↗",
    "Occupation / Sport": "پیشه / ورزش",
    "Title / Lemma": "عنوان / مدخل",
    "Dialect Provenance": "پیشینهٔ گویشی",
    "Map 📍": "نقشه 📍",
    "Map": "نقشه",
    "Source ↗": "منبع ↗",
    "Open": "گشودن"
  };

  const originals = new WeakMap();
  const lastRendered = new WeakMap();
  const attrOriginals = new WeakMap();
  const attrLastRendered = new WeakMap();
  const attrs = ['placeholder', 'title', 'aria-label', 'alt'];

  function faDigits(value) {
    return String(value).replace(/\d/g, d => '۰۱۲۳۴۵۶۷۸۹'[Number(d)]);
  }

  function translate(source) {
    const clean = source.trim().replace(/\s+/g, ' ');
    let result = phrases[clean] || null;
    let match;
    if (!result && (match = clean.match(/^Additional Deduplicated Wikidata Heritage Sites \(([\d,]+)\)$/))) {
      result = 'مکان‌های میراثی دیگر از Wikidata پس از حذف موارد تکراری (' + faDigits(match[1]) + ')';
    }
    if (!result && (match = clean.match(/^(\d+) rows returned\.?$/))) {
      result = faDigits(match[1]) + ' ردیف بازگردانده شد';
    }
    if (!result && (match = clean.match(/^(\d+) \/ (\d+) datasets$/))) {
      result = faDigits(match[1]) + ' از ' + faDigits(match[2]) + ' مجموعه‌داده';
    }
    if (!result && (match = clean.match(/^(\d+) rows$/))) result = faDigits(match[1]) + ' ردیف';
    if (!result && (match = clean.match(/^Fetching (.+)\.\.\.$/))) result = 'در حال دریافت ' + match[1] + '…';
    if (!result && (match = clean.match(/^SQL Error:\s*(.*)$/))) result = 'خطای SQL: ' + match[1];
    if (!result && (match = clean.match(/^Failed to load SQLite DB:\s*(.*)$/))) result = 'بارگذاری پایگاه دادهٔ SQLite ناموفق بود: ' + match[1];
    if (!result && /^Loading afghanistan_datasets\.sqlite/.test(clean)) result = 'در حال بارگذاری پایگاه دادهٔ afghanistan_datasets.sqlite در محیط WebAssembly مرورگر…';
    if (!result && (match = clean.match(/^Connected! SQLite v(.+?) is live in your browser\.$/))) result = 'اتصال برقرار شد! SQLite نسخهٔ ' + match[1] + ' اکنون در مرورگر شما فعال است.';
    if (!result && (match = clean.match(/^(\d+) datasets$/))) result = faDigits(match[1]) + ' مجموعه‌داده';
    if (!result && (match = clean.match(/^(\d+) records$/))) result = faDigits(match[1]) + ' رکورد';
    if (!result) return null;
    const leading = source.match(/^\s*/)?.[0] || '';
    const trailing = source.match(/\s*$/)?.[0] || '';
    return leading + result + trailing;
  }

  function shouldSkip(node) {
    const parent = node.parentElement;
    if (!parent) return true;
    return !!parent.closest('script,style,code,pre,kbd,samp,textarea,svg,[data-i18n],.font-mono,[contenteditable="true"]');
  }

  function processText(node, isDari) {
    if (shouldSkip(node) || !node.nodeValue.trim()) return;
    const current = node.nodeValue;
    let original = originals.get(node);
    if (original === undefined || current !== lastRendered.get(node)) {
      original = current;
      originals.set(node, original);
    }
    const translated = isDari ? translate(original) : null;
    const next = translated || original;
    if (current !== next) {
      lastRendered.set(node, next);
      node.nodeValue = next;
    } else {
      lastRendered.set(node, current);
    }
  }

  function processAttribute(el, attr, isDari) {
    if (!attrs.includes(attr) || !el.hasAttribute(attr)) return;
    let originalMap = attrOriginals.get(el);
    if (!originalMap) {
      originalMap = {};
      attrOriginals.set(el, originalMap);
    }
    let renderedMap = attrLastRendered.get(el);
    if (!renderedMap) {
      renderedMap = {};
      attrLastRendered.set(el, renderedMap);
    }
    const current = el.getAttribute(attr);
    let original = originalMap[attr];
    if (original === undefined || current !== renderedMap[attr]) {
      original = current;
      originalMap[attr] = original;
    }
    const next = isDari ? (translate(original) || original) : original;
    if (current !== next) el.setAttribute(attr, next);
    renderedMap[attr] = next;
  }

  function setDocumentTitle() {
    const isDari = root.lang === 'fa' || root.lang === 'fa-AF' || root.lang === 'prs';
    document.title = isDari
      ? 'پلتفرم پژوهش و داده افغانستان | مجموعه‌داده‌های افغانستان'
      : 'Afghanistan Research Data Platform | Awesome Afghanistan Datasets';
  }

  function apply(rootNode = document) {
    const isDari = root.lang === 'fa' || root.lang === 'fa-AF' || root.lang === 'prs';
    if (rootNode.nodeType === Node.TEXT_NODE) {
      processText(rootNode, isDari);
      return;
    }
    const walker = document.createTreeWalker(rootNode, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) processText(node, isDari);
    const selector = '[placeholder], [title], [aria-label], [alt]';
    if (rootNode.nodeType === Node.ELEMENT_NODE && rootNode.matches(selector)) {
      attrs.forEach(attr => processAttribute(rootNode, attr, isDari));
    }
    if (rootNode.querySelectorAll) {
      rootNode.querySelectorAll(selector).forEach(el => attrs.forEach(attr => processAttribute(el, attr, isDari)));
    }
  }

  // Batch inserted DOM nodes into one animation-frame pass and skip nested roots.
  const pendingNodes = new Set();
  let flushScheduled = false;
  const scheduleFrame = window.requestAnimationFrame
    ? callback => window.requestAnimationFrame(callback)
    : callback => window.setTimeout(callback, 16);

  function queueAddedNode(node) {
    if (node && (node.nodeType === Node.ELEMENT_NODE || node.nodeType === Node.TEXT_NODE)) {
      pendingNodes.add(node);
    }
    if (flushScheduled || pendingNodes.size === 0) return;
    flushScheduled = true;
    scheduleFrame(() => {
      const candidates = [...pendingNodes];
      pendingNodes.clear();
      flushScheduled = false;
      const roots = candidates.filter(candidate => !candidates.some(other =>
        other !== candidate && other.nodeType === Node.ELEMENT_NODE && other.contains(candidate)
      ));
      roots.forEach(rootNode => {
        if (rootNode.isConnected) apply(rootNode);
      });
      setDocumentTitle();
    });
  }

  const observer = new MutationObserver(records => {
    const isDari = root.lang === 'fa' || root.lang === 'fa-AF' || root.lang === 'prs';
    for (const record of records) {
      if (record.type === 'characterData') {
        processText(record.target, isDari);
      } else if (record.type === 'childList') {
        record.addedNodes.forEach(queueAddedNode);
      } else if (record.type === 'attributes') {
        processAttribute(record.target, record.attributeName, isDari);
      }
    }
  });
  function start() {
    apply(document);
    setDocumentTitle();
    observer.observe(document.documentElement, {
      subtree: true,
      childList: true,
      characterData: true,
      attributes: true,
      attributeFilter: attrs.concat(['lang'])
    });
    ['lang-toggle', 'lang-toggle-mob'].forEach(id => {
      const button = document.getElementById(id);
      if (button) button.addEventListener('click', () => {
        apply(document);
        setDocumentTitle();
      });
    });
    // The main dashboard may finish before DOMContentLoaded; translate only its changed regions.
    window.addEventListener('afg:data-ready', () => {
      ['kpi-grid', 'integrity-availability', 'integrity-verification', 'integrity-observations'].forEach(id => {
        const node = document.getElementById(id);
        if (node) apply(node);
      });
      setDocumentTitle();
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, { once: true });
  else start();
})();
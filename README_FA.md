# پایگاه داده جامع افغانستان (Awesome Afghanistan Datasets — نسخه ۵.۰.۰)

نسخه **۵.۰.۰** پروژه **Awesome Afghanistan Datasets** یک پایگاه داده رابطه‌ای و تحلیلی نرمال‌سازی‌شده و استاندارد (**SQLite** و **DuckDB 2.0**) از داده‌های باز و قانونی افغانستان (`ISO3: AFG`) برای پژوهش‌های علمی، علم داده، GIS و مهندسی هوش مصنوعی است.

## آمار واقعی و راستی‌آزمایی‌شده نسخه ۵.۰.۰

| شاخص | مقدار تاییدشده |
|---|---|
| جداول کاربری (SQLite و DuckDB 2.0 بدون نشت `sqlite_sequence`) | **۳۶ جدول** |
| ویوهای تحلیلی SQL | **۶ ویو** |
| دیتاست‌های ثبت‌شده (`provenance`: ۱۹۱/۱۹۱، `data_quality_checks`: ۱۹۱/۱۹۱) | **۱۹۱ دیتاست** |
| مشاهدات آماری تایپ‌شده (`۰` گروه کلید تکراری در `is_derived = 0`) | **۶۴٬۸۳۹ مشاهده** (`۶۴٬۸۲۹` اولیه + `۱۰` مشتق‌شده) |
| زلزله‌های تاریخی USGS (۱۹۰۰–۲۰۲۶، `M >= 4.0`) | **۱۰٬۳۹۳ رویداد** |
| مکان‌های جغرافیایی GeoNames | **۴۷٬۰۵۰ رکورد** |
| مراکز درمانی و آموزشی HOTOSM | **۴٬۰۹۷ مرکز** (`۶۴۱` درمانی + `۳٬۴۵۶` آموزشی) |
| فرودگاه‌های افغانستان (OurAirports) | **۸۱ فرودگاه** |
| مقالات و پژوهش‌های Brown University Impact Afghanistan | **۱٬۷۱۵ رکورد** |
| اسناد و واژگان NLP دری/فارسی و پشتو | **۱٬۰۳۶ سند** |
| تطبیق OCHA COD-AB v04 با geoBoundaries | **۳۴ ولایت** + **۴۵۷ ولسوالی** (`۳۹۸` پلیگون) |

## دستاوردهای کلیدی نسخه ۵.۰.۰ (رفع کامل موارد P0 و P1)

۱. **انطباق حقوقی (`AFG-05-AFGHAN-BIOS-INDEX`)**:
   - به دلیل `redistribution_allowed = 0` و `license_id = 'REVIEW-REQUIRED'` به حالت **ارجاعی (Reference-Only)** تبدیل شد. فایل CSV و ردیف‌های بازتوزیع‌شده از SQLite، DuckDB، API و داشبورد حذف شدند و صرفاً ارجاع رسمی به درگاه اصلی باقی ماند.

۲. **حذف کامل نشت `sqlite_sequence` از DuckDB 2.0**:
   - آینه‌سازی DuckDB بازسازی و پاک‌سازی شد تا دقیقاً **۳۶ جدول کاربری + ۶ ویو** بدون جدول سیستمی `sqlite_sequence` داشته باشد.

۳. **تکمیل منشأ داده، ارزیابی کیفیت و حذف تکرارها**:
   - تکمیل `provenance` برای ۱۶۸ دیتاست باقی‌مانده (**۱۹۱ از ۱۹۱**).
   - تکمیل `data_quality_checks` برای ۵ دیتاست باقی‌مانده (**۱۹۱ از ۱۹۱**).
   - رفع تمامی **۴۵ گروه کلید تکراری** در مشاهدات اولیه (`is_derived = 0`):
     - `۳۵` گروه `WHO-MDG_0000000007` با تفکیک `wealth_quintile` از API رسمی WHO GHO (`۲۴۳/۲۴۳` تطبیق کامل).
     - `۱` رکورد تبدیل‌شده دلاری در `AFG-06-P2-WB-PUBLIC-FINANCE` با پرچم `is_derived = 1`.
     - `۹` رکورد اسنپ‌شات گرد‌شده در `AFG-06-WDI-001` با پرچم `is_derived = 1`.

۴. **پارس OCHA COD-AB v04 و Crosswalk مکانی با Shapely 2.2.0**:
   - پارس کامل `data/raw/geography/afg_admin_boundaries.xlsx` (تایید نسخه v04 با **۴۵۷ ولسوالی** و `valid_from = 2026-06-23`).
   - تولید ۶ فایل CSV استاندارد و Crosswalk در `data/processed/geography/ocha_*.csv`.
   - اصلاح خطای املایی بالادستی `Ghanzi` به `Ghazni` (همراه با نام‌های دری «غزنی» و پشتو «غزني») در جداول نرمال‌شده و افزودن مساحت رسمی `area_sqkm` برای هر ۳۴ ولایت.

۵. **اصلاح نام ویو تحلیلی و اتوماسیون ماهانه**:
   - تغییر نام `v_provincial_commercial_index` به `v_experimental_infrastructure_coverage` برای شفافیت علمی (شاخص آزمایشی پوشش زیرساخت، نه شاخص تجاری/سرمایه‌گذاری).
   - تکمیل `.github/workflows/monthly_refresh.yml` شامل دانلود، بازسازی، Crosswalk، راستی‌آزمایی، تست‌ها و به‌روزرسانی هش‌های `SHA-256`.

## راستی‌آزمایی خودکار

```bash
python scripts/validate.py
python scripts/deduplicate.py
python -m unittest discover -s tests -v
python scripts/verify_checksums.py
```

برای جزئیات فنی بیشتر، گزارش‌های `reports/` (از جمله `reports/ocha_codab_crosswalk_report.md`) و `CITATION.cff` را مطالعه کنید.

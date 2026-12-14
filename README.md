# Find My — سامانه اشیای گمشده دانشگاه

دانشجو می‌تواند گم‌شدن یا یافتن وسیله را گزارش کند، آگهی‌های فعال را جست‌وجو کند، ایمیل گزارش‌دهنده را ببیند و بازگشت وسیله خودش را ثبت کند. کارکنان می‌توانند آگهی‌های فعال و بازگردانده‌شده را بررسی کنند، بازگشت وسیله را ثبت کنند یا آگهی را از دید همه پنهان کنند.

[English setup and testing guide](docs/Find-My-Guide-EN.docx) · [راهنمای فارسی قابل چاپ](docs/Find-My-Guide.docx) · [گزارش و پوشش آزمون‌ها](code/TEST_REPORT.md) · [پرس‌وجوهای آماده](docs/browse.sql) · [قرارداد API](backend/API.md)

## شروع سریع در ویندوز

دستورها را در **PowerShell** از ریشه پروژه، یعنی پوشه حاوی `start.cmd` و `backend`، اجرا کنید. اگر پروژه قبلاً روی سیستم راه‌اندازی شده است، از این دستورها استفاده کنید. هر خط مستقل است.

```powershell
.\start.cmd
```

[سامانه را باز کنید](http://127.0.0.1:5057/). پنجره سرور را باز بگذارید. برای توقف، در همان پنجره `Ctrl+C` بزنید. در یک پنجره دیگر از ریشه پروژه می‌توانید تست‌ها را اجرا کنید یا فایل پیش‌فرض را در حالت فقط‌خواندنی ببینید.

```powershell
.\backend\.venv\Scripts\python.exe -m pytest -m workflow -v
.\backend\.venv\Scripts\python.exe -m pytest -v
.\open-db.cmd
```

## نصب اولیه

برای برنامه و pytest فقط Python نسخه ۳٫۱۰ یا بالاتر با pip و venv لازم است. نسخه آزمایش‌شده روی ویندوز Python 3.13 است. SQLite همراه پایتون است. Node.js نسخه ۲۰ یا بالاتر برای تست‌های جاوااسکریپت و Chrome و Playwright برای آزمون مرورگر لازم‌اند.

۱. اگر مخزن را ندارید، آن را دریافت کنید. در صورت داشتن پوشه پروژه، این مرحله را رد کنید.

```powershell
git clone https://github.com/isetareh/Find-My.git
cd Find-My
```

از نسخه‌ای استفاده کنید که فایل‌های `pytest.ini` و `backend/tests/test_workflows.py` را دارد.

۲. در ریشه پروژه محیط پایتون را بسازید و وابستگی‌ها را نصب کنید. اگر دستور `python` شناخته نشد، در دو خط اول از `py -3` استفاده کنید.

```powershell
python --version
python -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

۳. **برای اجرای محلی آزمایشی** جدول‌ها و دو کاربر نمونه را بسازید.

```powershell
cd backend
.\.venv\Scripts\python.exe -m flask --app run seed-demo
cd ..
```

| حساب | نقش | کاربرد |
|---|---|---|
| `student@demo.test` | `STUDENT` | ثبت، جست‌وجو و پیگیری آگهی |
| `admin@demo.test` | `STAFF` | مدیریت، بازگرداندن و حذف منطقی |

رمز تصادفی هر حساب فقط هنگام ساخت آن در ترمینال چاپ می‌شود. آن را ذخیره کنید. اجرای دوباره حساب موجود را تغییر نمی‌دهد. اگر رمز در دسترس نیست، با دستور زیر حساب دیگری با ایمیل جدید بسازید. رمز قبلی از روی هش قابل مشاهده نیست.

**برای ساخت حساب دستی**، به جای ساخت حساب نمونه یا برای یک کاربر اضافی، دستورهای زیر را اجرا کنید. نام، ایمیل، نقش و رمز حداقل ۱۰ کاراکتری را وارد کنید. دستور اول جدول‌های لازم را می‌سازد و داده‌ها را پاک نمی‌کند.

```powershell
cd backend
.\.venv\Scripts\python.exe -m flask --app run init-db
.\.venv\Scripts\python.exe -m flask --app run create-user
cd ..
```

۴. با `.\start.cmd` سرور را اجرا کنید. [بررسی سلامت سرور](http://127.0.0.1:5057/api/health) باید مقدار `ok` برگرداند. فایل HTML را مستقیماً باز نکنید. فرم‌ها به نشست Flask و CSRF وابسته‌اند.

### نمونه اجرای دستی

با حساب دانشجو وارد شوید، «آگهی جدید» را بزنید و نوع گزارش، عنوان، توضیحات، دسته، محل و تاریخ شمسی را تکمیل کنید. پس از ثبت، عنوان را جست‌وجو کنید. از بخش «آگهی‌های من» بازگشت را ثبت کنید. با حساب کارکنان وارد شوید و در فیلتر «بازگردانده‌شده» همان آگهی را پیدا کنید. برای تمرین حذف، از یک آگهی آزمایشی استفاده کنید. رابط برنامه بازیابی حذف را ارائه نمی‌کند.

## اجرای pytest

برای آزمون‌های پایتون، نصب وابستگی‌های پایتون کافی است. نیازی به اجرای سرور، ساخت حساب نمونه، Chrome یا فایل دیتابیس اصلی ندارید. تنظیمات [pytest.ini](pytest.ini) مسیر import و پوشه تست‌ها را تعیین می‌کند.

```powershell
# From the repository root
$python = ".\backend\.venv\Scripts\python.exe"
& $python -m pytest --version
& $python -m pytest --collect-only -q
& $python -m pytest -m workflow -v
& $python -m pytest -v
```

اگر ترجیح می‌دهید مستقیماً `pytest` بزنید، محیط را در همان PowerShell فعال کنید. اگر اجرای اسکریپت فعال‌سازی مجاز نیست، از روش بالا استفاده کنید.

```powershell
.\backend\.venv\Scripts\Activate.ps1
pytest -m workflow -v
pytest -q
deactivate
```

### پنج سناریوی جامع

[فایل تست](backend/tests/test_workflows.py) درخواست‌ها را با کلاینت آزمایشی Flask، نشست‌های مستقل، CSRF فعال و فایل SQLite موقت اجرا می‌کند. تست‌ها برای بررسی نتیجه نهایی از اتصال فقط‌خواندنی جداگانه هم استفاده می‌کنند.

| نام تست | چه چیزی را می‌سنجد؟ |
|---|---|
| `test_lost_item_from_submission_to_return` | ثبت، جست‌وجو، حریم خصوصی، رد تغییر توسط غیرمالک، بازگشت توسط مالک و وضعیت نهایی |
| `test_staff_moderation_survives_restart` | بازگرداندن، حذف منطقی، درخواست تکراری و بازخوانی رکوردها در نمونه تازه برنامه |
| `test_sessions_and_role_permissions_are_independent` | جدایی نشست‌ها، مجوز نقش‌ها، CSRF و خروج یک کاربر بدون اثر روی دیگری |
| `test_invalid_submissions_leave_no_rows_then_valid_jalali_date_saves` | رد تاریخ آینده، اسفند نامعتبر و ورودی ناقص، سپس ذخیره صحیح روز کبیسه |
| `test_search_respects_visibility_and_literal_wildcards` | جست‌وجوی فارسی و انگلیسی، فاصله، نویسه‌های درصد و زیرخط، و قواعد نمایش |

### انتخاب تست و رفع شکست

دستورهای این بخش را بعد از تعریف متغیر `$python` در همان پنجره اجرا کنید.

```powershell
& $python -m pytest -v backend/tests/test_workflows.py
& $python -m pytest -v backend/tests/test_workflows.py::test_staff_moderation_survives_restart
& $python -m pytest -k "jalali or search" -v
& $python -m pytest -x -vv --tb=short
& $python -m pytest --lf -v
& $python -m pytest -q --junitxml="$env:TEMP\find-my-results.xml"
```

- `-v` نام و نتیجه هر تست و `-q` خلاصه را نشان می‌دهد. `-x` پس از اولین شکست توقف می‌کند و `--lf` موارد ناموفق اجرای قبل را تکرار می‌کند.
- `PASSED` یعنی قبول، `FAILED` یعنی اختلاف با انتظار و `ERROR` یعنی اختلال در آماده‌سازی یا اجرای تست. هنگام شکست آخرین خطای گزارش و مسیر فایل را بخوانید.
- در این نسخه، اجرای `-m workflow` باید **۵ تست موفق و ۶۷ تست انتخاب‌نشده** و اجرای کامل pytest باید **۷۲ تست موفق** نشان دهد. `deselected` نتیجه انتخاب زیرمجموعه است. برای بررسی کد خروج بلافاصله `$LASTEXITCODE` را بزنید. صفر یعنی موفقیت.
- تست‌های پایتون شامل ۲۶ تست واحد، ۳۹ تست API و یکپارچگی، ۲ تست هم‌زمانی و ۵ سناریوی جامع هستند. رکوردهای تست در دیتابیس اصلی دیده نمی‌شوند.

### آزمون‌های رابط کاربری

برای نصب اولیه وابستگی مرورگر در سیستم دارای Chrome و Node.js از ریشه پروژه اجرا کنید.

```powershell
cd backend
npm ci
cd ..
.\test.cmd
```

این دستور pytest، سپس ۱۴ تست جاوااسکریپت و یک سناریوی Chrome را اجرا می‌کند. اگر Playwright نصب نباشد، مرحله مرورگر با پیام `Browser check skipped` رد می‌شود. در اجرای کامل باید علاوه بر نتایج پایتون و جاوااسکریپت، پیام `PASS` مرورگر را هم ببینید. برای اجرای جداگانه از دو دستور زیر استفاده کنید.

```powershell
node --test code/userStoryTest/FunctionTest/listing.test.js
.\backend\.venv\Scripts\python.exe backend\check_browser.py
```

## محل ذخیره و مشاهده داده‌ها

فایل پیش‌فرض **`backend/instance/find_my.db`** است. آدرس مطلق فایل را در PowerShell پیدا کنید.

```powershell
(Resolve-Path .\backend\instance\find_my.db).Path
```

اگر `DATABASE_URL` را در محیط یا `backend/.env` تنظیم کرده‌اید، ممکن است فایل متفاوتی استفاده شود. برای دیدن مسیر واقعی SQLite بدون چاپ اطلاعات کاربران، دستور زیر را اجرا کنید.

```powershell
cd backend
.\.venv\Scripts\python.exe -c "from run import app; from app.extensions import db; ctx=app.app_context(); ctx.push(); print(db.engine.url.database); ctx.pop()"
cd ..
```

### مشاهده با DB Browser for SQLite

۱. [DB Browser for SQLite](https://sqlitebrowser.org/dl/) را نصب کنید. برای نصب استاندارد ویندوز و دیتابیس پیش‌فرض، از ریشه پروژه `.\open-db.cmd` را اجرا کنید. این میان‌بر از گزینه [فقط‌خواندنی](https://github.com/sqlitebrowser/sqlitebrowser/blob/v3.13.1/src/Application.cpp#L178-L179) استفاده می‌کند.

۲. برای مسیر سفارشی، برنامه **DB Browser for SQLite** را باز کنید. از **Open Database** فایل موجود را انتخاب کنید. **New Database** فایل خالی می‌سازد. برای مشاهده ترجیحاً از **Open Database Read Only** استفاده کنید.

۳. در **Browse Data**، از فهرست **Table** یکی از دو جدول را انتخاب کنید. برای بررسی ستون‌ها و کلیدها به **Database Structure** بروید.

| جدول | ستون‌های مهم |
|---|---|
| `users` | شناسه، نام، ایمیل دانشگاهی و نقش. ستون `password_hash` را در گزارش‌ها منتشر نکنید. |
| `listings` | عنوان، نوع، دسته، محل، تاریخ رویداد، زمان ثبت، وضعیت، پرچم حذف و شناسه ثبت‌کننده |

۴. برای دیدن آگهی همراه ایمیل ثبت‌کننده، در **Execute SQL** این دستورات را جای‌گذاری و با دکمه ▶ اجرا کنید. [چهار پرس‌وجوی آماده](docs/browse.sql) نیز در مخزن موجود است. هر بار یک دستور را انتخاب و اجرا کنید.

```sql
SELECT l.id, l.title, l.type, l.item_date, l.status, l.is_deleted,
       u.university_email
FROM listings AS l
JOIN users AS u ON u.id = l.reporter_id
ORDER BY l.created_at DESC, l.id DESC;
```

۵. بعد از ثبت آگهی در سایت، داده‌ها را Refresh کنید یا فایل را دوباره باز کنید. اگر فقط داده‌ها را می‌بینید نیازی به **Write Changes** نیست. تغییر مستقیم جدول‌ها اعتبارسنجی و مجوزهای برنامه را دور می‌زند.

| وضعیت | در برنامه چه کسی می‌بیند؟ |
|---|---|
| `ACTIVE` و `is_deleted = 0` | دانشجو و کارکنان |
| `RETURNED` و `is_deleted = 0` | فقط کارکنان |
| `is_deleted = 1` با هر وضعیتی | هیچ‌کس، اما رکورد همچنان در SQLite موجود است |

`LOST` و `FOUND` نوع گزارش‌اند. `item_date` تاریخ رویداد است که از شمسی به میلادی تبدیل می‌شود. برای نمونه، ۱۴۰۳/۱۲/۳۰ به صورت `2025-03-20` ذخیره می‌شود. `created_at` زمان ثبت را نگه می‌دارد.

## رفع اشکال

| مشکل | اقدام |
|---|---|
| `No module named pytest` | نصب وابستگی‌ها را با همان Python داخل `backend/.venv` تکرار کنید. |
| `no tests ran` | مسیر ریشه و حضور `pytest.ini` را بررسی کنید و `--collect-only -q` را بدون فیلتر اجرا کنید. |
| `no such table` | مسیر SQLite را کنترل کنید و سپس `init-db` را روی پایگاه موردنظر اجرا کنید. |
| `database is locked` | کار ویرایش باز در DB Browser را بررسی و پس از تعیین تکلیف تغییرات، اتصال را ببندید. سپس فایل را فقط‌خواندنی باز کنید. |
| پورت ۵۰۵۷ اشغال است | ابتدا صفحه سلامت را بررسی کنید. برای پورت دیگر از پوشه backend دستور `.\.venv\Scripts\python.exe -m flask --app run run --port 5058` را اجرا کنید. |
| بعد از راه‌اندازی مجدد از حساب خارج می‌شوید | کلید نشست پیش‌فرض تصادفی است. برای نشست پایدار `SECRET_KEY` تصادفی و ثابت در `backend/.env` تعیین کنید. |

## فونت‌های رابط کاربری

نسخه عمومی از [وزیرمتن](https://github.com/rastikerdar/vazirmatn) استفاده می‌کند. فایل‌های WOFF2 از بسته `@fontsource-variable/vazirmatn@5.3.1` همراه [مجوز SIL OFL 1.1](code/userStoryTest/Submit-Ad/vendor/vazirmatn/OFL.txt) در پروژه قرار دارند. مرورگر متن فارسی و لاتین را در وزن‌های معمولی، متوسط و ضخیم از خود برنامه دریافت می‌کند. به نصب فونت یا سرویس خارجی نیاز نیست.

**تنظیم اختیاری روی سیستم شخصی** برای استفاده از فونت‌هایی که مجوزشان را دارید، فایل‌های وب‌فونت را در `code/userStoryTest/Submit-Ad/fonts/` بگذارید. در کنار `style.css` فایل `local-fonts.css` بسازید و با `@font-face` خانواده‌های `IranYekan` و `FaNum` را با وزن‌های ۴۰۰، ۵۰۰ و ۷۰۰ تعریف کنید. این فایل‌ها فقط روی سیستم شما می‌مانند.

## ساختار و مستندات فنی

رابط فارسی HTML، CSS و JavaScript با تقویم شمسی از همان سرور Flask ارائه می‌شود. منطق احراز هویت، آگهی‌ها و مدیریت در بسته‌های `backend/app/auth`، `listings` و `staff` قرار دارد. Flask-SQLAlchemy داده را ذخیره می‌کند. Flask-Login و Flask-WTF مدیریت نشست و CSRF را انجام می‌دهند.

حساب‌ها از پیش تعریف می‌شوند. طبق SRS درخواست ناشناس پاسخ ۴۰۱ و کاربر بدون مجوز پاسخ ۴۰۳ می‌گیرد. طبق داستان‌های کاربری، بارگذاری تصویر و پیام‌رسان داخلی خارج از محدوده‌اند. تحویل وسیله و احراز مالکیت خارج از سامانه انجام می‌شود. فایل دیتابیس، رمزها و فایل محیطی را در Git ثبت نکنید.

- [نیازمندی‌ها](docs/SRS.md)، [داستان‌های کاربری](docs/userStory.md) و [مدل داده](docs/data-model.md)
- [معماری](docs/design/architecture.md)، [نمودار فعالیت](docs/ActivityDiagram.md) و [کلاس‌ها](docs/design/class-diagram.puml)
- [مدیریت آگهی](docs/features/manage_listings.feature)، [جزئیات آگهی](docs/features/view_item_details.feature) و [راهنمای بک‌اند](backend/README.md)

## Team Members

- [isetareh](https://github.com/isetareh)
- [yasinNik](https://github.com/yasinNik)
- [Alihn2005](https://github.com/Alihn2005)
- [Benyamin-mirzajavadi](https://github.com/Benyamin-mirzajavadi)
- [RealMorteza](https://github.com/RealMorteza)

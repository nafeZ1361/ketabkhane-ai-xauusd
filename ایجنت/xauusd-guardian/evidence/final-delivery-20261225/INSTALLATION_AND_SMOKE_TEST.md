# INSTALLATION_AND_SMOKE_TEST — Master Execution Mission

## نصب تمیز (محیط کاملاً تازه)
- محیط: venv نو روی Python 3.11.2 (`python3 -m venv /tmp/venv-fresh`)، سپس `pip install .` از ریشهٔ مخزن → **OK** (بدون هیچ وابستگی runtime؛ `dependencies=[]`).
- پس از نصب: `import xauusd_research` موفق؛ اسکریپت کنسول `xauusd-research` در PATH محیط نصب شد؛ `python -m xauusd_research.cli` و `python -m xauusd_research.ml_engine.runner` هر دو کار می‌کنند (قبل از اصلاح MF-10 اولی بی‌صدا هیچ کاری نمی‌کرد).

## Smoke های اجراشده (خروجی واقعی)
| دستور | نتیجه |
|---|---|
| `xauusd-research run --csv tests/fixtures/synthetic_500.csv --out … --strategy ma_5_20 --broker-profile config/broker_profile.json` | `OK`، costs=`PROVISIONAL_COST_SCENARIO`، ‏۱۸ معامله، exit 0؛ ‏`trades.csv/summary.json/manifest.json` ساخته شدند |
| همان بدون پروفایل | `OK`، `NO_TRADING_COSTS` |
| `python -m xauusd_research.ml_engine.runner --csv <fixture> --out … --config <plumbing cfg>` | `OK`، model_version ثابت ‏`55a3a021…`، هر سه JSON نوشته شد؛ اجرای دوم بایت‌به‌بایت یکسان و هش‌های manifest بازبینی‌شده OK |
| `python run_mvp.py run …` (بدون نصب) | `OK` (همان پایپ‌لاین) |
| `python quick_run.py` | پایان موفق، ۰ معامله روی فیكسچر ۵۰۰ کندلی (smoke است نه نتیجهٔ عملکرد) |
| UI: `python -m xauusd_research.ui --port 8899` + ‏`GET /health` | `{"status":"ok","service":"xauusd-research-ui"}`؛ ‏`/datasets` فهرست خالی (چون `data/` فقط `.gitkeep` دارد) — رفتار درست |
| خطای ورودی گمشده | پیام `schema error: input file not found`، exit 2 |
| هدر-فقط / بایت فاسد | `INVALID_DATA` / `schema error … UTF-8`، exit 2 |

## نیازهای خارجی (صریح)
- **هیچ سرویس/شبکه/کلیدی لازم نیست** (stdlib-only؛ فقط `pip install .` و برای تست `pytest==8.3.4` از PyPI).
- دادهٔ واقعی بازار در مخزن نیست و برای smoke لازم نیست؛ دادهٔ مصنوعی commited کافی است. اجرای روی دادهٔ واقعی نیازمند فایل محلی با provenance است که مالک باید فراهم کند (MF-16).
- Windows hosted runner / Python 3.11.9: pytest و quality gate موفق؛ smoke ویندوزی در CI پاس شد. محیط محلی Windows 10 Pro 19045 با `C:\Python311\python.exe` همچنان **NOT_RUN**؛ smoke لینوکسی Python 3.11.2 نیز پاس است. نصب‌پذیری ≠ مجوز معامله: کل درخت بدون اختیار اجراست.

## قابلیت استفادهٔ کاربر تازه
README مسیر کامل دارد: نیازمندی نسخه، نصب، اجرای بدون نصب (`run_mvp.py`)، UI، quality gate، ML-012، محدودیت‌ها. هر دستور README در این مأموریت دست‌کم یک بار اجرا شد (به‌جز دستورات ویندوزی PowerShell که معادل bash آن‌ها اجرا شد و مسیر دادهٔ غایب `sample_300k` که به فیكسچر اصلاح شد).

# config/ — فایل‌های پیکربندی و مصرف‌کننده‌های آن‌ها

| فایل | مصرف‌کننده | توضیح |
|---|---|---|
| `gates.yaml` | `validation/stats.py::gates_report`, `scripts/hash_gates.py`, `scripts/run_validation.py` | آستانه‌های گیت + پین `validation/gates.sha256` (`0f7d6e81…`) |
| `risk.yaml` | `src/xauusd_research/risk.py` از طریق `run_pipeline(..., risk_config=…)` / CLI `--risk-config` | سقف ضرر روزانه، سقف معاملات روز، سقف اسپرد (DEC-2026-040) |
| `broker_profile.json`, `broker_profile.example.json` | `costs.BrokerProfile.load` (`--broker-profile`) | پروفایل هزینهٔ مبنا |
| `broker_profile_s20/s30/s42.json` | `--broker-profile config/broker_profile_sNN.json` / انتخاب پروفایل UI | سناریوهای اسپرد ۲۰/۳۰/۴۲ (سند `docs/evidence/spread_sensitivity.md`) |
| `scenario_s1/s2/s3.json` | انتخاب پروفایل UI (`config/*.json` از طریق `ui/server.py::list_profiles`) | سناریوهای اسلیپیج/سواپ (s1: 0/0 مطابق ستون SPREAD داده) |
| `scenario_s2.json` | `--broker-profile` یا UI | سناریوی اسلیپیج/سواپ جایگزین |

قاعده: فایل جدید در این پوشه بدون مصرف‌کنندهٔ واقعی (کد یا تست) اضافه نشود؛
`tests/test_breakout_risk.py::TestRiskConfig::test_repo_config_is_loaded` اتصال `risk.yaml` را قفل می‌کند.

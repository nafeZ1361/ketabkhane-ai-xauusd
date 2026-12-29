# SUPERSEDED RUNS — invalid context (kept for honesty)

این چهار لاگ از اجرای اول `unittest` روی درخت‌های استخراج‌شده با `git archive` در
`/tmp/snaps/<ref>` هستند. آن مسیرها **مخزن git نیستند**، در حالی که
`tests/test_git_blob_hashes.py` و `tests/test_hash_gates.py` با
`subprocess.run(["git", ...], cwd=ROOT)` کار می‌کنند. بنابراین خطاهای pin/hash در آن‌ها
**مصنوعِ محیط** بودند، نه نقص کد.

اجرای معتبر (داخل worktree واقعی git) در پوشهٔ والد با پیشوند `WT_` ثبت شده است:
- `WT_PR44.log`, `WT_PR45.log`, `WT_PR46.log`, `WT_GUARDf5.log`, `WT_INTEG.log`

درس ثبت‌شده: هیچ نتیجهٔ تست بدون بررسی وابستگی تست به context (`.git`, `cwd`, env) معتبر نیست.

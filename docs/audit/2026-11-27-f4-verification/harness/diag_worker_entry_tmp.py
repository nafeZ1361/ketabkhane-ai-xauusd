
import pathlib
import traceback

TARGET = pathlib.Path(r"C:\GuardianF4\worker-trace.txt")
try:
    from guardian.firewall.worker import run_worker
    raise SystemExit(run_worker())
except SystemExit:
    raise
except BaseException:
    TARGET.write_text(traceback.format_exc(), encoding="utf-8")
    raise

"""Reproduce F5 total-storage-failure scenario on PR #40 kill_switch.py.

Run from the Guardian project root (the directory that contains src/):
    python f5_total_failure_repro.py
Expected (confirms finding): step 4 reports CLEAR while step 3 reports ACTIVE.
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, "src")
from guardian.firewall import kill_switch as ks  # noqa: E402

d = Path(tempfile.mkdtemp())
path = d / "kill-switch.json"
store = ks.KillSwitchStore(path)
a = store.activate()
store.recover(expected_generation=a.generation)
print("1 after recover   :", store.read().state, "| canonical:", ks._safe_read(path).state,
      "| marker:", ks._safe_read(store._marker_path).state)

real_replace, real_path_open = os.replace, Path.open


def fail_replace(*args, **kwargs):
    raise OSError("injected replace failure")


def fail_canonical_open(self, *args, **kwargs):
    mode = args[0] if args else kwargs.get("mode", "r")
    if self == path and "w" in mode:
        raise OSError("injected open failure")
    return real_path_open(self, *args, **kwargs)


os.replace, Path.open = fail_replace, fail_canonical_open
try:
    store.activate()
    print("2 activate unexpectedly succeeded")
except ks.KillSwitchError as exc:
    print("2 activate raised :", exc)
finally:
    os.replace, Path.open = real_replace, real_path_open

print("3 same store read :", store.read().state, "(latched)")
fresh = ks.KillSwitchStore(path)
print("4 fresh store read:", fresh.read().state, "| is_active:", fresh.is_active())
print("   canonical:", ks._safe_read(path).state, "| marker:", ks._safe_read(fresh._marker_path).state)

import subprocess
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import quality  # noqa: E402


class CoverageScopeRegression(unittest.TestCase):
    """ERR-0005: the coverage gate once measured only top-level modules."""

    def test_gate_covers_sub_packages(self):
        names = {p.relative_to(ROOT / "src" / "xauusd_research").as_posix() for p in quality.source_files()}
        for expected in ("ui/server.py", "ml_engine/feedback_loop.py", "indicators/catalog.py"):
            self.assertIn(expected, names)


class CoverageThreadTracingRegression(unittest.TestCase):
    """The stdlib tracer must see source lines executed in worker threads."""

    def test_threaded_project_lines_are_recorded(self):
        filename = str(ROOT / "src" / "xauusd_research" / "ui" / "server.py")
        namespace = {}
        source = "def worker():\\n    marker = 1\\n    return marker\\n"
        exec(compile(source, filename, "exec"), namespace)
        key = quality._key(filename)
        quality.HITS.pop(key, None)
        previous = threading.gettrace()
        threading.settrace(quality._tracer)
        try:
            worker = threading.Thread(target=namespace["worker"])
            worker.start()
            worker.join(timeout=5)
        finally:
            threading.settrace(previous)
        self.assertFalse(worker.is_alive())
        self.assertIn(2, quality.HITS.get(key, set()))


class RunFullPlatformRegression(unittest.TestCase):
    """ERR-0008: scripts/run_full.py crashed with AttributeError off Windows."""

    @unittest.skipIf(sys.platform == "win32", "guard only applies off Windows")
    def test_exits_cleanly_off_windows(self):
        proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "run_full.py")],
                              capture_output=True, text=True, timeout=60)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Windows", proc.stderr)
        self.assertNotIn("AttributeError", proc.stderr)


if __name__ == "__main__":
    unittest.main()

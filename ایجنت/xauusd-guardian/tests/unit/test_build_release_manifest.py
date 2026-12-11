from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_SOURCE = Path(__file__).resolve().parents[2] / "scripts" / "build_release_manifest.py"


class ReleaseManifestTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name)
        self.guardian = self.repo / "ایجنت" / "xauusd-guardian"
        scripts = self.guardian / "scripts"
        scripts.mkdir(parents=True)
        shutil.copy2(SCRIPT_SOURCE, scripts / "build_release_manifest.py")
        (self.guardian / "README.md").write_text("guardian fixture\n", encoding="utf-8")
        (self.guardian / "src.txt").write_bytes(b"abc\x00def")
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.invalid"], cwd=self.repo, check=True)
        subprocess.run(["git", "config", "user.name", "Manifest Test"], cwd=self.repo, check=True)
        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.repo, check=True)
        self.script = scripts / "build_release_manifest.py"
        self.output = self.guardian / ".work/guardian-completion/release-manifest.json"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        # Exercise the non-UTF-8 Windows console failure mode on every platform.
        env["PYTHONIOENCODING"] = "ascii"
        return subprocess.run(
            [sys.executable, str(self.script), *args], cwd=self.repo,
            text=True, capture_output=True, env=env,
        )

    def test_build_is_byte_reproducible_and_check_passes(self) -> None:
        first = self.run_script()
        self.assertEqual(first.returncode, 0, first.stderr)
        first_bytes = self.output.read_bytes()
        second = self.run_script()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.output.read_bytes(), first_bytes)
        check = self.run_script("--check")
        self.assertEqual(check.returncode, 0, check.stderr)
        payload = json.loads(first_bytes)
        self.assertEqual(payload["tracked_file_count"], 3)
        self.assertEqual(payload["hash_algorithm"], "sha256")

    def test_check_detects_tracked_file_change(self) -> None:
        self.assertEqual(self.run_script().returncode, 0)
        (self.guardian / "src.txt").write_bytes(b"changed")
        subprocess.run(["git", "add", "."], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-qm", "tracked change"], cwd=self.repo, check=True)
        check = self.run_script("--check")
        self.assertEqual(check.returncode, 1)

    def test_check_detects_manifest_tampering(self) -> None:
        self.assertEqual(self.run_script().returncode, 0)
        self.output.write_bytes(b"{}\n")
        check = self.run_script("--check")
        self.assertEqual(check.returncode, 1)

    def test_missing_manifest_is_blocked(self) -> None:
        check = self.run_script("--check")
        self.assertEqual(check.returncode, 2)


if __name__ == "__main__":
    unittest.main()

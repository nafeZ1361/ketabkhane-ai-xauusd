import hashlib
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.hash_gates import main


class HashGateTests(unittest.TestCase):
    def _root(self, tmp):
        root = Path(tmp)
        (root / "config").mkdir()
        (root / "validation").mkdir()
        (root / "docs").mkdir()
        (root / "config" / "gates.yaml").write_text("canonical: true\n", encoding="utf-8")
        (root / "validation" / "gates.yaml").write_text("deprecated: true\n", encoding="utf-8")
        (root / "docs" / "DECISION_LOG.md").write_text(
            "## DEC-TEST — authorized test\n", encoding="utf-8"
        )
        return root

    def test_write_requires_an_exact_decision_heading(self):
        with TemporaryDirectory() as tmp:
            root = self._root(tmp)
            self.assertNotEqual(main(["--write"], root=root), 0)
            self.assertFalse((root / "validation" / "gates.sha256").exists())
            self.assertNotEqual(main(["--write", "--dec", "DEC-MISSING"], root=root), 0)
            self.assertFalse((root / "validation" / "gates.sha256").exists())

    def test_write_hashes_canonical_config(self):
        with TemporaryDirectory() as tmp:
            root = self._root(tmp)
            self.assertEqual(main(["--write", "--dec", "DEC-TEST"], root=root), 0)
            expected = hashlib.sha256((root / "config" / "gates.yaml").read_bytes()).hexdigest()
            self.assertEqual((root / "validation" / "gates.sha256").read_text(encoding="utf-8").strip(), expected)

    def test_read_only_check_does_not_rewrite_a_mismatch(self):
        with TemporaryDirectory() as tmp:
            root = self._root(tmp)
            sidecar = root / "validation" / "gates.sha256"
            sidecar.write_text("old-pin\n", encoding="utf-8")
            self.assertNotEqual(main([], root=root), 0)
            self.assertEqual(sidecar.read_text(encoding="utf-8"), "old-pin\n")

    def test_integrity_gate_cli_runs_from_repository_root(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "scripts/check_integrity.py"], cwd=root,
            capture_output=True, text=True, check=False,
        )
        self.assertNotIn("ModuleNotFoundError", result.stderr)
        self.assertIn("LEDGER_PASS", result.stdout)
        self.assertIn(result.returncode, (0, 1))


if __name__ == "__main__":
    unittest.main()

import json
import tempfile
import unittest
from pathlib import Path

from validation.ledger import LedgerIntegrityError, append, verify


class LedgerIntegrityTests(unittest.TestCase):
    def _path(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Path(directory.name) / "ledger.jsonl"

    def test_valid_chain_verifies_with_count_and_tail_anchor(self):
        path = self._path()
        first = append({"experiment": "synthetic-a", "seed": 7}, path)
        second = append({"experiment": "synthetic-b", "seed": 8}, path)

        self.assertEqual(verify(path, expected_count=2, expected_tail_hash=second["record_hash"]), 2)
        self.assertEqual(second["prev_hash"], first["record_hash"])

    def test_payload_tampering_is_rejected(self):
        path = self._path()
        append({"experiment": "synthetic", "seed": 7}, path)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["seed"] = 99
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")

        with self.assertRaisesRegex(LedgerIntegrityError, "record hash mismatch"):
            verify(path)

    def test_tail_deletion_is_rejected_by_count_anchor(self):
        path = self._path()
        append({"experiment": "synthetic-a"}, path)
        append({"experiment": "synthetic-b"}, path)
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text(lines[0] + "\n", encoding="utf-8")

        with self.assertRaisesRegex(LedgerIntegrityError, "record count mismatch"):
            verify(path, expected_count=2)

    def test_append_refuses_a_corrupt_chain(self):
        path = self._path()
        append({"experiment": "synthetic"}, path)
        row = json.loads(path.read_text(encoding="utf-8"))
        row["prev_hash"] = "f" * 64
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")

        with self.assertRaisesRegex(LedgerIntegrityError, "previous hash mismatch"):
            append({"experiment": "must-not-append"}, path)

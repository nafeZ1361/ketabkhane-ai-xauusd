import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory

from validation.ledger import LedgerIntegrityError, append, count, verify


class LedgerIntegrityTests(unittest.TestCase):
    def test_verified_append_and_count(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            first = append({"value": 1}, path)
            second = append({"value": 2}, path)
            self.assertEqual(second["prev_hash"], first["record_hash"])
            self.assertEqual(verify(path)["status"], "PASS")
            self.assertEqual(count(path), 2)

    def test_tampering_is_detected(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            append({"value": 1}, path)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            rows[0]["value"] = 999
            path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
            with self.assertRaises(LedgerIntegrityError):
                verify(path)

    def test_append_refuses_a_tampered_chain(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            append({"value": 1}, path)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            rows[0]["value"] = 999
            path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
            with self.assertRaises(LedgerIntegrityError):
                append({"value": 2}, path)
            self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 1)

    def test_non_finite_values_are_strict_json_null(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            row = append({"metric": float("inf")}, path)
            self.assertIsNone(row["metric"])
            self.assertNotIn("Infinity", path.read_text(encoding="utf-8"))
            self.assertEqual(verify(path)["status"], "PASS")

    def test_concurrent_appends_preserve_the_hash_chain(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(lambda i: append({"value": i}, path), range(40)))
            self.assertEqual(verify(path)["records"], 40)

    def test_committed_historical_ledger_is_unchanged_and_valid(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "evidence" / "a4_ledger.jsonl"
        self.assertEqual(verify(path)["records"], 30)


if __name__ == "__main__":
    unittest.main()

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_error_ledger as cel  # noqa: E402


def base(i, **kw):
    rec = dict(id=f"ERR-T{i:03d}", date="2026-12-24", component="tests/test_error_ledger.py",
               symptom="s", root_cause="r", status="OPEN", regression_test=None, fix_ref=None,
               open_reason="pending decision")
    rec.update(kw)
    return rec


class ErrorLedgerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.path = self.dir / "errors.jsonl"

    def write_chain(self, records):
        for r in records:
            cel.append(r, self.path)

    def test_repository_ledger_is_valid(self):
        self.assertEqual(cel.check(), [])

    def test_clean_chain_passes(self):
        self.write_chain([base(1)])
        self.assertEqual(cel.check(self.path, root=ROOT), [])

    def test_tampered_content_is_detected(self):
        self.write_chain([base(1), base(2)])
        rows = [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines()]
        rows[0]["symptom"] = "edited after the fact"
        self.path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        problems = cel.check(self.path, root=ROOT)
        self.assertTrue(any("record_hash does not match" in p for p in problems))

    def test_fixed_without_existing_regression_test_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "regression_test"):
            cel.append(base(3, status="FIXED", open_reason=None, regression_test="tests/nope.py", fix_ref="abc"),
                       self.path)

    def test_open_without_reason_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "open_reason"):
            cel.append(base(4, open_reason=None), self.path)

    def test_duplicate_id_is_rejected(self):
        self.write_chain([base(5)])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            cel.append(base(5), self.path)

    def test_unknown_status_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown status"):
            cel.append(base(6, status="MAYBE"), self.path)


if __name__ == "__main__":
    unittest.main()

"""Negative tests for the hash-pin control (ERR-0011, ERR-0012, ERR-0013).

Each test copies the governed files into a temporary tree, breaks one thing on purpose and
asserts that scripts/check_hash_pins.py reports it. The real repository must pass the
registered known state, and nothing may pass silently when a pin or canonical file changes.
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_hash_pins as chp  # noqa: E402
import hash_gates as hg  # noqa: E402

GOVERNED = [
    "validation/PIN_MANIFEST.json",
    "validation/gates.yaml",
    "validation/gates.sha256",
    "config/gates.yaml",
    "validation/prereg/gap_sensitivity.md",
    "validation/prereg/gap_sensitivity.sha256",
    "docs/errors.jsonl",
    "docs/DECISION_LOG.md",
    "scripts/hash_gates.py",
]


class HashPinTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for rel in GOVERNED:
            dst = self.root / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / rel, dst)

    def _problems(self):
        problems, _ = chp.check(self.root)
        return problems

    def test_real_repository_matches_registered_known_state(self):
        problems, notes = chp.check(ROOT)
        self.assertEqual(problems, [])
        self.assertEqual(len(notes), 3)

    def test_canonical_edit_is_detected(self):
        p = self.root / "config/gates.yaml"
        p.write_bytes(p.read_bytes() + b"# edited\n")
        self.assertTrue(any("canonical changed since registration" in x for x in self._problems()))

    def test_crlf_rewrite_of_prereg_is_detected(self):
        p = self.root / "validation/prereg/gap_sensitivity.md"
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        problems = self._problems()
        self.assertTrue(any("CR bytes" in x for x in problems))
        self.assertTrue(any("PREREG-GAP-SENSITIVITY" in x and "changed" in x for x in problems))

    def test_pin_change_in_blocked_entry_is_detected(self):
        p = self.root / "validation/prereg/gap_sensitivity.sha256"
        p.write_text("1" * 64 + "\n", encoding="utf-8")
        self.assertTrue(any("pin changed since registration" in x for x in self._problems()))

    def test_missing_pin_file_is_detected(self):
        (self.root / "validation/gates.sha256").unlink()
        self.assertTrue(any("pin file missing" in x for x in self._problems()))

    def test_deleted_expected_file_is_detected(self):
        (self.root / "config/gates.yaml").unlink()
        problems = self._problems()
        self.assertTrue(any("expected file missing: config/gates.yaml" in x for x in problems))

    def test_verified_entry_with_wrong_pin_fails_and_names_crlf_cause(self):
        manifest_path = self.root / "validation/PIN_MANIFEST.json"
        m = json.loads(manifest_path.read_text(encoding="utf-8"))
        m["entries"] = [{"id": "T", "canonical": "validation/prereg/gap_sensitivity.md",
                         "pin_file": "validation/prereg/gap_sensitivity.sha256", "status": "VERIFIED"}]
        m["expected_files"] = []
        manifest_path.write_text(json.dumps(m), encoding="utf-8")
        # sidecar holds the CRLF digest, exactly the ERR-0012 pattern
        crlf_digest = chp.sha256_bytes(chp.crlf_of((self.root / "validation/prereg/gap_sensitivity.md").read_bytes()))
        (self.root / "validation/prereg/gap_sensitivity.sha256").write_text(crlf_digest + "\n", encoding="utf-8")
        problems = self._problems()
        self.assertTrue(any("CRLF rendering" in x for x in problems), problems)

    def test_blocked_entry_must_reference_open_error(self):
        ledger = self.root / "docs/errors.jsonl"
        rows = [json.loads(x) for x in ledger.read_text(encoding="utf-8").splitlines() if x.strip()]
        for r in rows:
            if r["id"] == "ERR-0012":
                r["status"] = "FIXED"
        ledger.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        self.assertTrue(any("ERR-0012 is not OPEN" in x for x in self._problems()))

    def test_unchanged_known_state_passes_with_mismatch_reported(self):
        problems, notes = chp.check(self.root)
        self.assertEqual(problems, [])
        self.assertEqual(sum("matches=NO" in n for n in notes), 2)

    def test_gitattributes_forces_lf_for_hashed_paths(self):
        text = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("validation/**    text eol=lf", text)
        self.assertIn("config/gates.yaml text eol=lf", text)

    def test_no_pin_entry_is_not_reported_as_a_match(self):
        _, notes = chp.check(self.root)
        canon = [n for n in notes if n.startswith("GATES-CANONICAL-CONFIG")][0]
        self.assertIn("matches=n/a(no-pin)", canon)
        self.assertEqual(sum("matches=yes" in n for n in notes), 0)

    def test_malformed_ledger_is_reported_not_raised(self):
        (self.root / "docs/errors.jsonl").write_text("{bad json\n", encoding="utf-8")
        problems, _ = chp.check(self.root)
        self.assertTrue(any("cannot parse docs/errors.jsonl" in x for x in problems), problems)

    def test_malformed_manifest_is_reported_not_raised(self):
        (self.root / "validation/PIN_MANIFEST.json").write_text("{bad json\n", encoding="utf-8")
        problems, _ = chp.check(self.root)
        self.assertTrue(any("cannot parse validation/PIN_MANIFEST.json" in x for x in problems), problems)



class HashGatesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.log = Path(tmp.name) / "DECISION_LOG.md"
        self.log.write_text("## DEC-2026-031 — something\n", encoding="utf-8")

    def test_write_refused_without_decision_reference(self):
        self.assertEqual(hg.main(["--write"]), 1)

    def test_decision_reference_must_exist_in_log(self):
        self.assertTrue(hg.decision_exists("DEC-2026-031", self.log))
        self.assertFalse(hg.decision_exists("DEC-2026-999", self.log))
        self.assertFalse(hg.decision_exists("not-a-ref", self.log))

    def test_default_run_writes_nothing(self):
        before = (ROOT / "validation/gates.sha256").read_bytes()
        self.assertEqual(hg.main([]), 0)
        self.assertEqual((ROOT / "validation/gates.sha256").read_bytes(), before)

    def test_canonical_is_config_gates_yaml(self):
        self.assertEqual(hg.CANONICAL, ROOT / "config" / "gates.yaml")

    def test_decision_mention_without_heading_does_not_authorize(self):
        mention = self.log.parent / "MENTION.md"
        mention.write_text("background only: see DEC-2026-031 for context\n", encoding="utf-8")
        self.assertFalse(hg.decision_exists("DEC-2026-031", mention))

    def test_default_run_warns_when_pin_differs(self):
        import contextlib
        import io
        pin = self.log.parent / "gates.sha256"
        pin.write_text("0" * 64 + "\n", encoding="utf-8")
        old = hg.PIN
        hg.PIN = pin
        self.addCleanup(setattr, hg, "PIN", old)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(hg.main([]), 0)
        self.assertIn("WARNING", out.getvalue())
        self.assertEqual(pin.read_text(encoding="utf-8"), "0" * 64 + "\n")



if __name__ == "__main__":
    unittest.main()

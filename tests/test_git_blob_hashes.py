"""Reproduce pinned-artifact hashes straight from Git blobs (Mission 3, O1/O2 support).

These tests prove the forensic claims behind ERR-0011/ERR-0012 from the committed bytes
themselves, instead of trusting working-tree files:

* config/gates.yaml (HEAD blob) hashes to the ``observed_canonical_sha256`` registered for
  ``GATES-CANONICAL-CONFIG`` in validation/PIN_MANIFEST.json;
* validation/prereg/gap_sensitivity.md (HEAD blob) hashes (LF) to the registered observed
  canonical digest, while its sidecar currently equals the CRLF rendering — the documented
  BLOCKED known state. This is a tripwire: when the owner re-pins the sidecar under a new
  DEC (draft O2), this test must be updated to LF equality in the same PR;
* validation/gates.sha256 equals the CRLF rendering of validation/gates.yaml at d9d7914
  (skipped on shallow clones where that commit object is absent).

Nothing here writes or rewrites any pin (AGENTS.md rule 9).
"""

import hashlib
import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D9D7914 = "d9d79140a3dbcec0bf7592ad25b04a3c6c9ed74d"
GIT = shutil.which("git")


def blob_at(rev_path: str) -> bytes | None:
    if GIT is None:
        return None
    r = subprocess.run([GIT, "show", rev_path], cwd=ROOT, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crlf_of(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def manifest_entry(entry_id: str) -> dict:
    m = json.loads((ROOT / "validation" / "PIN_MANIFEST.json").read_text(encoding="utf-8"))
    return next(e for e in m["entries"] if e["id"] == entry_id)


def pin_token(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8").split()[0]


@unittest.skipUnless(GIT, "git binary unavailable")
class GitBlobHashTests(unittest.TestCase):
    def test_canonical_gates_blob_matches_registered_observed_digest(self):
        blob = blob_at("HEAD:config/gates.yaml")
        self.assertIsNotNone(blob, "config/gates.yaml not readable from Git HEAD")
        entry = manifest_entry("GATES-CANONICAL-CONFIG")
        self.assertEqual(sha256(blob), entry["observed_canonical_sha256"])

    def test_prereg_blob_lf_digest_matches_registered_observed_digest(self):
        blob = blob_at("HEAD:validation/prereg/gap_sensitivity.md")
        self.assertIsNotNone(blob, "prereg file not readable from Git HEAD")
        entry = manifest_entry("PREREG-GAP-SENSITIVITY")
        self.assertEqual(sha256(blob), entry["observed_canonical_sha256"])

    def test_prereg_sidecar_is_crlf_rendering_of_blob_known_blocked_state(self):
        # Tripwire for ERR-0012: the sidecar as committed equals sha256(CRLF(blob)).
        # After owner DEC O2 re-pins it to the LF digest, update this test to LF equality.
        blob = blob_at("HEAD:validation/prereg/gap_sensitivity.md")
        self.assertIsNotNone(blob, "prereg file not readable from Git HEAD")
        self.assertEqual(pin_token("validation/prereg/gap_sensitivity.sha256"), sha256(crlf_of(blob)))

    def test_gates_pin_is_crlf_rendering_of_d9d7914_blob(self):
        # Tripwire for ERR-0011 origin; unavailable on shallow clones.
        blob = blob_at(f"{D9D7914}:validation/gates.yaml")
        if blob is None:
            self.skipTest("commit d9d7914 not present (shallow clone?)")
        self.assertEqual(pin_token("validation/gates.sha256"), sha256(crlf_of(blob)))


if __name__ == "__main__":
    unittest.main()

"""Verify pinned research hashes against committed Git blob bytes."""
import hashlib
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D9D7914 = "d9d79140a3dbcec0bf7592ad25b04a3c6c9ed74d"
LEGACY_GATES_PIN = "26413711fe144ca3d93a7a1fe58153d8d99a331b5135c253b009ca05ca59a264"
CANONICAL_GATES_SHA = "4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761"
PREREG_LF_SHA = "68b25651bf5786dd904c069f94e397ff60eb506049147d7dc5b45a5e543543bd"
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


def pin_token(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8").split()[0]


@unittest.skipUnless(GIT, "git binary unavailable")
class GitBlobHashTests(unittest.TestCase):
    def test_canonical_gates_pin_matches_config_git_blob(self):
        blob = blob_at("HEAD:config/gates.yaml")
        self.assertIsNotNone(blob, "config/gates.yaml not readable from Git HEAD")
        digest = sha256(blob)
        self.assertEqual(digest, CANONICAL_GATES_SHA)
        self.assertEqual(pin_token("validation/gates.sha256"), digest)

    def test_prereg_sidecar_matches_lf_committed_blob_without_content_change(self):
        blob = blob_at("HEAD:validation/prereg/gap_sensitivity.md")
        self.assertIsNotNone(blob, "prereg file not readable from Git HEAD")
        digest = sha256(blob)
        self.assertEqual(digest, PREREG_LF_SHA)
        self.assertEqual(pin_token("validation/prereg/gap_sensitivity.sha256"), digest)

    def test_legacy_crlf_gate_pin_is_preserved_as_historical_provenance(self):
        blob = blob_at(f"{D9D7914}:validation/gates.yaml")
        if blob is None:
            self.skipTest("commit d9d7914 not present (shallow clone?)")
        self.assertEqual(sha256(crlf_of(blob)), LEGACY_GATES_PIN)


if __name__ == "__main__":
    unittest.main()

"""Static guards for the hash-pinned CI test-runner requirements file.

Regression context (2026-12-14): CI leg `test (3.10)` failed because pytest 9.2.0
requires exceptiongroup/tomli on Python < 3.11 (and exceptiongroup requires
typing-extensions on < 3.13); hash-checking mode rejects any unpinned transitive
dependency. These tests keep the pin file complete for both matrix legs.
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQ = ROOT / "requirements-ci.txt"
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _logical_lines():
    out, buf = [], ""
    for raw in REQ.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.endswith("\\"):
            buf += line[:-1].strip() + " "
            continue
        buf += line.strip()
        out.append(buf.strip())
        buf = ""
    return out


def _pins():
    pins = {}
    for line in _logical_lines():
        req, _, rest = line.partition("--hash=")
        name_ver, _, marker = req.partition(";")
        m = re.match(r"^\s*([A-Za-z0-9_.-]+)==([A-Za-z0-9_.+-]+)\s*$", name_ver)
        if not m:
            raise AssertionError(f"unparseable requirement line: {line!r}")
        hashes = re.findall(r"sha256:([0-9a-f]+)", "--hash=" + rest)
        pins[m.group(1).lower()] = (m.group(2), marker.strip(), hashes)
    return pins


class TestCiRequirements(unittest.TestCase):
    def test_every_pin_is_exact_and_hash_pinned(self):
        pins = _pins()
        self.assertGreaterEqual(len(pins), 6)
        for name, (version, _marker, hashes) in pins.items():
            self.assertRegex(version, r"^\d", f"{name} must be pinned with ==")
            self.assertTrue(hashes, f"{name} has no --hash")
            for h in hashes:
                self.assertRegex(h, HEX64, f"{name} hash is not sha256 hex")

    def test_pytest_and_direct_deps_match_expected_versions(self):
        pins = _pins()
        self.assertEqual(pins["pytest"][0], "9.2.0")
        for dep in ("pluggy", "iniconfig", "packaging", "pygments"):
            self.assertIn(dep, pins)
        self.assertEqual(pins["colorama"][0], "0.4.6")

    def test_python_310_only_transitives_are_pinned_with_marker(self):
        # pytest>=9 requires these only on Python < 3.11; CI matrix runs 3.10.
        pins = _pins()
        for dep in ("exceptiongroup", "tomli", "typing-extensions"):
            self.assertIn(dep, pins, f"{dep} missing: hash mode would fail on py3.10")
            marker = pins[dep][1]
            self.assertIn("python_version", marker)
            self.assertIn("<", marker)
            self.assertIn("3.11", marker)


if __name__ == "__main__":
    unittest.main()

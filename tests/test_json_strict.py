import json
import unittest

from xauusd_research.report import dumps_strict, json_safe


def strict_loads(text):
    # parse_constant rejects Infinity/-Infinity/NaN like a strict parser would
    def reject(name):
        raise ValueError(f"non-standard JSON constant: {name}")
    return json.loads(text, parse_constant=reject)


class JsonStrictTests(unittest.TestCase):
    def test_infinity_becomes_null(self):
        out = strict_loads(dumps_strict({"profit_factor": float("inf"), "x": [float("nan"), 1.5]}))
        self.assertIsNone(out["profit_factor"])
        self.assertEqual(out["x"], [None, 1.5])

    def test_finite_values_unchanged(self):
        self.assertEqual(json_safe({"a": 1.25, "b": "s", "c": None}), {"a": 1.25, "b": "s", "c": None})


if __name__ == "__main__":
    unittest.main()

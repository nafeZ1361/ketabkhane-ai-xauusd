"""ML-012 regression tests.

The ML-012 runner attempt recorded in the PR43 execution plan failed with
a configuration-key error, a string/numeric comparison issue, and missing
final JSON/manifest. These tests pin the three defects plus the runner's
fail-closed contract (empty/insufficient/single-class data, purge at split
boundaries, overwrite refusal, byte-identical reproducibility, and
execution_authority NONE).
"""

import hashlib
import json
import tempfile
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

from xauusd_research.ml_engine.runner import (
    RunnerError,
    load_config_file,
    load_model,
    predict_model,
    run_experiment,
    run_experiment_file,
    validate_config,
    validate_prediction,
)
from xauusd_research.schema import Candle, load_candles

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "synthetic_500.csv"
SMALL_CFG = {"max_holding_bars": 20, "pt_points": 100.0, "sl_points": 80.0,
             "min_train_events": 30, "min_val_events": 10, "min_test_events": 10}


def rising_candles(n=120):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    return [Candle(start + timedelta(minutes=i), 100.0 + i, 101.0 + i, 99.0 + i, 100.0 + i)
            for i in range(n)]


class ConfigStrictnessTests(unittest.TestCase):
    def test_unknown_key_rejected_and_named(self):
        # The classic ML-012 config-key defect: a misspelled key must fail
        # immediately, naming the key — never a silent default or KeyError.
        with self.assertRaises(RunnerError) as ctx:
            validate_config({"trein_fraction": 0.6})
        self.assertIn("trein_fraction", str(ctx.exception))

    def test_string_number_rejected(self):
        # The string/numeric defect: "0.1" must not reach a comparison.
        with self.assertRaises(RunnerError):
            validate_config({"learning_rate": "0.1"})

    def test_bool_rejected(self):
        with self.assertRaises(RunnerError):
            validate_config({"epochs": True})

    def test_nan_rejected(self):
        with self.assertRaises(RunnerError):
            validate_config({"learning_rate": float("nan")})

    def test_float_for_int_key_rejected(self):
        with self.assertRaises(RunnerError):
            validate_config({"epochs": 300.5})

    def test_fractions_must_sum_to_one(self):
        with self.assertRaises(RunnerError):
            validate_config({"train_fraction": 0.5, "val_fraction": 0.2, "test_fraction": 0.2})

    def test_string_number_in_config_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cfg.json"
            p.write_text(json.dumps({"learning_rate": "0.1"}), encoding="utf-8")
            with self.assertRaises(RunnerError):
                load_config_file(p)

    def test_defaults_are_valid(self):
        cfg = validate_config({})
        self.assertEqual(cfg["seed"], 42)
        self.assertAlmostEqual(cfg["train_fraction"] + cfg["val_fraction"] + cfg["test_fraction"], 1.0)


class RunnerFailClosedTests(unittest.TestCase):

    def test_falsey_non_mapping_config_rejected_instead_of_defaulted(self):
        for bad in ([], "", 0, False):
            with self.subTest(value=bad):
                with self.assertRaises(RunnerError):
                    run_experiment(rising_candles(30), bad)

    def test_empty_candles_rejected(self):
        with self.assertRaises(RunnerError):
            run_experiment([], SMALL_CFG)

    def test_insufficient_events_rejected(self):
        with self.assertRaises(RunnerError):
            run_experiment(rising_candles(30), SMALL_CFG)

    def test_single_class_rejected(self):
        # Monotonically rising prices: every triple-barrier label is 1, so
        # honest evaluation is impossible and must fail closed.
        cfg = {**SMALL_CFG, "max_holding_bars": 10, "min_train_events": 5,
               "min_val_events": 3, "min_test_events": 3}
        with self.assertRaises(RunnerError):
            run_experiment(rising_candles(300), cfg)

    def test_invalid_prediction_rejected(self):
        for bad in (float("nan"), float("inf"), 1.5, -0.1, "0.5", True, None):
            with self.assertRaises(RunnerError, msg=repr(bad)):
                validate_prediction(bad)
        self.assertEqual(validate_prediction(0.25), 0.25)


class RunnerEndToEndTests(unittest.TestCase):
    def test_full_run_writes_verifiable_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run1"
            outcome = run_experiment_file(FIXTURE, out, SMALL_CFG)
            result = outcome["result"]
            self.assertEqual(result["execution_authority"], "NONE")
            self.assertEqual(outcome["model"]["execution_authority"], "NONE")

            manifest = json.loads(outcome["manifest_path"].read_text(encoding="utf-8"))
            for entry in manifest["outputs"].values():
                digest = hashlib.sha256((out / entry["path"]).read_bytes()).hexdigest()
                self.assertEqual(digest, entry["sha256"], entry["path"])
            self.assertEqual(manifest["input"]["sha256"], result["dataset"]["sha256"])

            text = outcome["result_path"].read_text(encoding="utf-8")
            self.assertNotIn("NaN", text)
            self.assertNotIn("Infinity", text)
            json.loads(text)  # strict-parses

            # Purge invariant: no train label window may reach into the val
            # period, and no val window into the test period.
            splits = result["splits"]
            self.assertLessEqual(splits["train"]["last_exit_index"], splits["val"]["first_index"])
            self.assertLessEqual(splits["val"]["last_exit_index"], splits["test"]["first_index"])
            for name in ("train", "val", "test"):
                m = result["metrics"][name]
                self.assertGreater(m["positives"] if "positives" in m else 0, -1)
                self.assertTrue(0 < m["positives"] < m["n"], name)  # both classes present

    def test_rerun_is_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = run_experiment_file(FIXTURE, Path(tmp) / "a", SMALL_CFG)
            b = run_experiment_file(FIXTURE, Path(tmp) / "b", SMALL_CFG)
            for key in ("result_path", "model_path", "manifest_path"):
                self.assertEqual(Path(a[key]).read_bytes(), Path(b[key]).read_bytes(), key)
            self.assertEqual(a["result"]["model_version"], b["result"]["model_version"])

    def test_existing_empty_output_directory_is_published(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            out.mkdir()
            outcome = run_experiment_file(FIXTURE, out, SMALL_CFG)
            self.assertTrue(outcome["manifest_path"].is_file())
            self.assertEqual(len(list(out.iterdir())), 3)

    def test_existing_publication_lock_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            lock = Path(tmp) / ".run.ml012-publication.lock"
            lock.write_text("owned by another process", encoding="utf-8")
            with self.assertRaisesRegex(RunnerError, "another ML-012 publication"):
                run_experiment_file(FIXTURE, out, SMALL_CFG)
            self.assertEqual(lock.read_text(encoding="utf-8"), "owned by another process")
            self.assertFalse(out.exists())

    def test_failed_publication_restores_preexisting_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            out.mkdir()
            with mock.patch("xauusd_research.ml_engine.runner.os.rename",
                            side_effect=OSError("injected directory publication failure")):
                with self.assertRaisesRegex(OSError, "injected directory publication failure"):
                    run_experiment_file(FIXTURE, out, SMALL_CFG)
            self.assertTrue(out.is_dir())
            self.assertEqual(list(out.iterdir()), [])
            self.assertFalse((Path(tmp) / ".run.ml012-publication.lock").exists())

    def test_overwrite_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            run_experiment_file(FIXTURE, out, SMALL_CFG)
            with self.assertRaises(RunnerError):
                run_experiment_file(FIXTURE, out, SMALL_CFG)


    def test_saved_model_loads_and_predicts_raw_feature_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            outcome = run_experiment_file(FIXTURE, Path(tmp) / "run", SMALL_CFG)
            loaded = load_model(outcome["model_path"])
            rows = [[0.1, 0.02, 0.3, 1.2], [-0.2, -0.01, -0.1, 0.8]]
            self.assertEqual(predict_model(loaded, rows), predict_model(outcome["model_path"], rows))
            self.assertEqual(len(predict_model(loaded, rows)), 2)

    def test_load_model_checks_externally_pinned_file_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(run_experiment_file(FIXTURE, Path(tmp) / "run", SMALL_CFG)["model_path"])
            digest = hashlib.sha256(model_path.read_bytes()).hexdigest()
            loaded = load_model(model_path, expected_sha256=digest)
            self.assertEqual(loaded["execution_authority"], "NONE")
            with self.assertRaisesRegex(RunnerError, "does not match expected_sha256"):
                load_model(model_path, expected_sha256="0" * 64)

    def test_load_model_rejects_malformed_external_sha256(self):
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(run_experiment_file(FIXTURE, Path(tmp) / "run", SMALL_CFG)["model_path"])
            for bad in ("not-a-hash", "A" * 64, 123, True):
                with self.subTest(expected_sha256=bad), self.assertRaisesRegex(
                    RunnerError, "lowercase SHA-256 hex digest"
                ):
                    load_model(model_path, expected_sha256=bad)

    def test_model_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            outcome = run_experiment_file(FIXTURE, Path(tmp) / "run", SMALL_CFG)
            model_path = Path(outcome["model_path"])
            payload = json.loads(model_path.read_text(encoding="utf-8"))
            payload["weights"][0] += 1.0
            model_path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(RunnerError, "content hash"):
                load_model(model_path)

    def test_inference_rejects_bad_feature_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = run_experiment_file(FIXTURE, Path(tmp) / "run", SMALL_CFG)["model"]
            for rows in ([[1.0]], [[1.0, 2.0, 3.0, float("nan")]], [[1.0, 2.0, 3.0, True]]):
                with self.subTest(rows=rows), self.assertRaises(RunnerError):
                    predict_model(model, rows)

    def test_publication_failure_leaves_no_partial_output_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            with mock.patch("xauusd_research.ml_engine.runner.os.rename",
                            side_effect=OSError("injected directory publication failure")):
                with self.assertRaisesRegex(OSError, "injected directory publication failure"):
                    run_experiment_file(FIXTURE, out, SMALL_CFG)
            self.assertFalse(out.exists())
            self.assertFalse((Path(tmp) / ".run.ml012-publication.lock").exists())

    def test_existing_nonempty_output_directory_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            out.mkdir()
            sentinel = out / "keep.txt"
            sentinel.write_text("owner data", encoding="utf-8")
            with self.assertRaises(RunnerError):
                run_experiment_file(FIXTURE, out, SMALL_CFG)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "owner data")

    def test_fixture_loads_and_validates(self):
        candles = load_candles(FIXTURE)
        self.assertEqual(len(candles), 500)


if __name__ == "__main__":
    unittest.main()

import json
import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock
from http.client import HTTPConnection

from xauusd_research.ui import server as srv
from xauusd_research.ui.server import create_server, build_quality_payload
from tests.test_ui_runs import _TempRoot  # reuse the temp dataset/config fixture


def raw(server, method, path, body=None, headers=None, host=None):
    h, port = server.server_address[:2]
    conn = HTTPConnection(h, port, timeout=10)
    hdrs = dict(headers or {})
    if host is not None:
        hdrs["Host"] = host
    payload = json.dumps(body).encode("utf-8") if body is not None else None
    conn.request(method, path, body=payload, headers=hdrs)
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    return resp.status, data


class UiHardeningTests(unittest.TestCase):
    def setUp(self):
        self.tmp = _TempRoot()
        self.addCleanup(self.tmp.tmp.cleanup)
        self.server = create_server(root=self.tmp.root, port=0)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.shutdown)

    def test_foreign_host_header_rejected(self):
        status, _ = raw(self.server, "GET", "/health", host="evil.example:8765")
        self.assertEqual(status, 403)

    def test_localhost_host_header_accepted(self):
        status, _ = raw(self.server, "GET", "/health", host="localhost:8765")
        self.assertEqual(status, 200)

    def test_post_requires_json_content_type(self):
        status, data = raw(self.server, "POST", "/runs", body={"dataset": "sample.csv"},
                           headers={"Content-Type": "text/plain"})
        self.assertEqual(status, 415)
        self.assertEqual(json.loads(data)["error"]["code"], "BAD_CONTENT_TYPE")

    def test_quality_rejects_malformed_audit_json_with_structured_error(self):
        audit_dir = self.tmp.root / "docs" / "evidence"
        audit_dir.mkdir(parents=True)
        (audit_dir / "data_audit.json").write_text("{not-json", encoding="utf-8")
        status, data = raw(self.server, "GET", "/quality")
        self.assertEqual(status, 503)
        self.assertEqual(json.loads(data)["error"]["code"], "AUDIT_INVALID")

    def test_quality_rejects_non_object_audit_json_with_structured_error(self):
        audit_dir = self.tmp.root / "docs" / "evidence"
        audit_dir.mkdir(parents=True)
        (audit_dir / "data_audit.json").write_text("[]", encoding="utf-8")
        status, data = raw(self.server, "GET", "/quality")
        self.assertEqual(status, 503)
        self.assertEqual(json.loads(data)["error"]["code"], "AUDIT_INVALID")

    def test_active_run_limit(self):
        original = srv.MAX_ACTIVE_RUNS
        srv.MAX_ACTIVE_RUNS = 0
        self.addCleanup(setattr, srv, "MAX_ACTIVE_RUNS", original)
        status, data = raw(self.server, "POST", "/runs",
                           body={"dataset": "sample.csv", "strategy": "ma_5_20"},
                           headers={"Content-Type": "application/json"})
        self.assertEqual(status, 429)

    def test_post_rejects_foreign_host(self):
        status, data = raw(self.server, "POST", "/runs", body={"dataset":"sample.csv","strategy":"ma_5_20"},
                           headers={"Content-Type":"application/json"}, host="evil.example:8000")
        self.assertEqual(status, 403)
        self.assertEqual(json.loads(data)["error"]["code"], "BAD_HOST")

    def test_post_rejects_non_object_json(self):
        status, data = raw(self.server, "POST", "/runs", body=["not", "an", "object"],
                           headers={"Content-Type":"application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(data)["error"]["code"], "BAD_BODY")

    def test_post_rejects_oversized_body(self):
        status, data = raw(self.server, "POST", "/runs", body={"padding":"x" * (srv.MAX_BODY_BYTES + 1)},
                           headers={"Content-Type":"application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(data)["error"]["code"], "BAD_BODY")

    def test_post_unknown_route_returns_not_found(self):
        status, data = raw(self.server, "POST", "/unknown", body={},
                           headers={"Content-Type":"application/json"})
        self.assertEqual(status, 404)
        self.assertEqual(json.loads(data)["error"]["code"], "NOT_FOUND")

    def test_put_delete_and_patch_are_rejected(self):
        for method in ("PUT", "DELETE", "PATCH"):
            with self.subTest(method=method):
                status, data = raw(self.server, method, "/health")
                self.assertEqual(status, 405)
                self.assertEqual(json.loads(data)["error"]["code"], "METHOD_NOT_ALLOWED")



class UiTypeStrictnessTests(unittest.TestCase):
    """Master Mission: non-string/non-integer JSON types must yield a clean
    400, never an unhandled AttributeError or silent int() truncation."""

    def setUp(self):
        self.tmp = _TempRoot()
        self.addCleanup(self.tmp.tmp.cleanup)
        self.server = create_server(root=self.tmp.root, port=0)
        self.addCleanup(self.server.server_close)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.server.shutdown)

    def post(self, body):
        return raw(self.server, "POST", "/runs", body=body,
                   headers={"Content-Type": "application/json"})

    def test_non_string_profile_rejected_400(self):
        status, _ = self.post({"dataset": "sample.csv", "strategy": "ma_5_20", "profile": 123})
        self.assertEqual(status, 400)

    def test_float_trend_window_rejected_400(self):
        status, _ = self.post({"dataset": "sample.csv", "strategy": "ma_5_20", "trend_window": 5.7})
        self.assertEqual(status, 400)

    def test_string_trend_window_rejected_400(self):
        status, _ = self.post({"dataset": "sample.csv", "strategy": "ma_5_20", "trend_window": "500"})
        self.assertEqual(status, 400)

    def test_bool_trend_window_rejected_400(self):
        status, _ = self.post({"dataset": "sample.csv", "strategy": "ma_5_20", "trend_window": True})
        self.assertEqual(status, 400)


class UiHelperCoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dataset_and_profile_listing_helpers(self):
        self.assertEqual(srv.list_datasets(self.root), [])
        self.assertEqual([p["id"] for p in srv.list_profiles(self.root)], ["none"])

        data = self.root / "data"
        data.mkdir()
        (data / "b.TSV").write_text("x", encoding="utf-8")
        (data / "a.csv").write_text("xx", encoding="utf-8")
        (data / "ignored.json").write_text("{}", encoding="utf-8")
        (data / "folder.tsv").mkdir()
        self.assertEqual(
            srv.list_datasets(self.root),
            [{"name": "a.csv", "bytes": 2}, {"name": "b.TSV", "bytes": 1}],
        )

        config = self.root / "config"
        config.mkdir()
        (config / "z.json").write_text("{}", encoding="utf-8")
        (config / "a.json").write_text("{}", encoding="utf-8")
        self.assertEqual(
            [p["id"] for p in srv.list_profiles(self.root)],
            ["none", "config/a.json", "config/z.json"],
        )

    def test_dataset_resolution_validates_name_existence_and_parent(self):
        data = self.root / "data"
        data.mkdir()
        sample = data / "sample.csv"
        sample.write_text("fixture", encoding="utf-8")
        self.assertEqual(srv.resolve_dataset(self.root, "sample.csv"), sample.resolve())

        for bad in ("", "../secret.csv", "bad name.csv", "nested/file.csv"):
            with self.subTest(name=bad), self.assertRaises(srv.ApiError) as caught:
                srv.resolve_dataset(self.root, bad)
            self.assertEqual(caught.exception.status, 400)
            self.assertEqual(caught.exception.code, "BAD_DATASET")

        with self.assertRaises(srv.ApiError) as caught:
            srv.resolve_dataset(self.root, "missing.csv")
        self.assertEqual(caught.exception.status, 404)
        self.assertEqual(caught.exception.code, "DATASET_NOT_FOUND")

    def test_dataset_resolution_rejects_resolved_path_escape(self):
        data = self.root / "data"
        data.mkdir()
        outside = self.root.parent / "escape.csv"
        original_resolve = Path.resolve

        def resolve_with_escape(path, *args, **kwargs):
            if path.name == "escape.csv":
                return outside
            return original_resolve(path, *args, **kwargs)

        with mock.patch.object(Path, "resolve", new=resolve_with_escape):
            with self.assertRaises(srv.ApiError) as caught:
                srv.resolve_dataset(self.root, "escape.csv")
        self.assertEqual(caught.exception.code, "BAD_DATASET")

    def test_trend_window_integer_bounds_are_enforced(self):
        data = self.root / "data"
        data.mkdir()
        (data / "sample.csv").write_text("fixture", encoding="utf-8")
        for value in (1, 100001):
            with self.subTest(trend_window=value), self.assertRaises(srv.ApiError) as caught:
                srv.start_run(self.root, {
                    "dataset": "sample.csv",
                    "strategy": "ma_5_20",
                    "trend_window": value,
                })
            self.assertEqual(caught.exception.code, "BAD_TREND")
            self.assertEqual(caught.exception.status, 400)

    def test_start_run_prunes_oldest_finished_run(self):
        data = self.root / "data"
        data.mkdir()
        (data / "sample.csv").write_text("fixture", encoding="utf-8")
        runs = {
            "oldest": {"status": "COMPLETED"},
            "newer": {"status": "FAILED"},
        }
        with (
            mock.patch.object(srv, "RUNS", runs),
            mock.patch.object(srv, "MAX_RETAINED_RUNS", 1),
            mock.patch.object(srv.threading, "Thread") as thread_class,
        ):
            state = srv.start_run(self.root, {
                "dataset": "sample.csv",
                "strategy": "ma_5_20",
            })
        self.assertNotIn("oldest", runs)
        self.assertIn("newer", runs)
        self.assertIn(state["run_id"], runs)
        thread_class.return_value.start.assert_called_once()

    def test_profile_resolution_defaults_and_rejects_invalid_paths(self):
        config = self.root / "config"
        config.mkdir()
        profile = config / "scenario.json"
        profile.write_text("{}", encoding="utf-8")

        for empty in (None, "", "none"):
            self.assertIsNone(srv.resolve_profile(self.root, empty))
        self.assertEqual(srv.resolve_profile(self.root, "config/scenario.json"), str(profile.resolve()))

        invalid = (123, "scenario.json", "config/../outside.json", "config/missing.json", "config/file.txt")
        for value in invalid:
            with self.subTest(profile=value), self.assertRaises(srv.ApiError) as caught:
                srv.resolve_profile(self.root, value)
            self.assertEqual(caught.exception.status, 400)
            self.assertEqual(caught.exception.code, "BAD_PROFILE")

    def test_health_time_and_file_hash_helpers(self):
        payload = srv.health_payload(self.root)
        self.assertEqual(payload["status"], "ok")
        self.assertFalse(payload["checks"]["data_audit_present"])
        self.assertTrue(payload["time_utc"].endswith("+00:00"))
        self.assertIsNone(srv._iso(None))
        self.assertIsNone(srv._iso(""))
        self.assertEqual(srv._iso("2026-12-25 12:30:00"), "2026-12-25T12:30:00")

        target = self.root / "payload.bin"
        target.write_bytes(b"abc")
        self.assertEqual(
            srv.sha256_file(target),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_execute_run_records_pipeline_failure(self):
        run_id = "ui-failure-case"
        dataset = self.root / "sample.csv"
        dataset.write_text("fixture", encoding="utf-8")
        with srv.RUNS_LOCK:
            srv.RUNS[run_id] = {"status": "QUEUED"}
        self.addCleanup(lambda: srv.RUNS.pop(run_id, None))
        with mock.patch.object(srv, "run_pipeline", return_value=(1, {"issues": ["bad schema"]})):
            srv._execute_run(self.root, run_id, dataset, "ma_5_20", None, None)
        self.assertEqual(srv.RUNS[run_id]["status"], "FAILED")
        self.assertEqual(srv.RUNS[run_id]["error"]["code"], "INVALID_DATA")
        self.assertIn("finished_at", srv.RUNS[run_id])

    def test_execute_run_records_unexpected_exception(self):
        run_id = "ui-exception-case"
        dataset = self.root / "sample.csv"
        dataset.write_text("fixture", encoding="utf-8")
        with srv.RUNS_LOCK:
            srv.RUNS[run_id] = {"status": "QUEUED"}
        self.addCleanup(lambda: srv.RUNS.pop(run_id, None))
        with mock.patch.object(srv, "run_pipeline", side_effect=RuntimeError("injected")):
            srv._execute_run(self.root, run_id, dataset, "ma_5_20", None, None)
        self.assertEqual(srv.RUNS[run_id]["status"], "FAILED")
        self.assertEqual(srv.RUNS[run_id]["error"]["code"], "RuntimeError")
        self.assertEqual(srv.RUNS[run_id]["error"]["message"], "injected")

    def test_dataset_resolution_rejects_non_string_and_unsupported_suffix(self):
        data = self.root / "data"
        data.mkdir()
        (data / "secret.json").write_text("{}", encoding="utf-8")
        for value in (None, 42, "secret.json"):
            with self.subTest(value=value), self.assertRaises(srv.ApiError) as caught:
                srv.resolve_dataset(self.root, value)
            self.assertEqual(caught.exception.code, "BAD_DATASET")

    def test_create_server_rejects_non_loopback_bind(self):
        with self.assertRaisesRegex(ValueError, "127.0.0.1"):
            srv.create_server(root=self.root, host="0.0.0.0", port=0)

    def test_start_run_rejects_non_mapping_body(self):
        with self.assertRaises(srv.ApiError) as caught:
            srv.start_run(self.root, [])
        self.assertEqual(caught.exception.status, 400)
        self.assertEqual(caught.exception.code, "BAD_BODY")

    def test_start_run_rolls_back_state_when_worker_start_fails(self):
        data = self.root / "data"
        data.mkdir()
        (data / "sample.csv").write_text("fixture", encoding="utf-8")
        before = set(srv.RUNS)
        with mock.patch.object(srv.threading, "Thread") as thread_class:
            thread_class.return_value.start.side_effect = RuntimeError("thread unavailable")
            with self.assertRaises(srv.ApiError) as caught:
                srv.start_run(self.root, {"dataset": "sample.csv", "strategy": "ma_5_20"})
        self.assertEqual(caught.exception.status, 503)
        self.assertEqual(caught.exception.code, "RUN_START_FAILED")
        self.assertEqual(set(srv.RUNS), before)

    def test_render_page_escapes_untrusted_dataset_and_profile_names(self):
        # Mock discovery so the malicious names are portable across Windows
        # and POSIX filesystems (Windows forbids angle brackets in filenames).
        with (
            mock.patch.object(
                srv, "list_datasets",
                return_value=[{"name": "<img src=x onerror=alert(1)>.csv"}],
            ),
            mock.patch.object(
                srv, "list_profiles",
                return_value=[{"id": "config/<script>.json", "label": "<script>"}],
            ),
        ):
            page = srv.render_page(self.root)
        self.assertIn(
            '<option value="&lt;img src=x onerror=alert(1)&gt;.csv">'
            '&lt;img src=x onerror=alert(1)&gt;.csv</option>',
            page,
        )
        self.assertIn(
            '<option value="config/&lt;script&gt;.json">&lt;script&gt;</option>',
            page,
        )
        self.assertNotIn('<option value="config/<script>.json">', page)
        # The static application script is expected; only untrusted option
        # values and labels must be HTML-escaped.

if __name__ == "__main__":
    unittest.main()


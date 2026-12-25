import json
import threading
import unittest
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


if __name__ == "__main__":
    unittest.main()

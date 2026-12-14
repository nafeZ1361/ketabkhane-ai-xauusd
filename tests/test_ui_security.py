"""Security hardening tests for the local UI server (A2.4 partial).

Covers: Host allow-list, Origin/Sec-Fetch-Site checks on POST, Content-Type
enforcement, HTML escaping of option labels, bounded run table + eviction.
"""

import json
import shutil
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory

from xauusd_research.ui import server as ui_server
from xauusd_research.ui.server import create_server

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "synthetic_500.csv"


def raw_call(server, method, path, body=None, headers=None):
    host, port = server.server_address[:2]
    conn = HTTPConnection(host, port, timeout=10)
    conn.request(method, path, body=body, headers=headers or {})
    response = conn.getresponse()
    raw = response.read().decode("utf-8")
    conn.close()
    try:
        return response.status, json.loads(raw)
    except json.JSONDecodeError:
        return response.status, raw


class UiSecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "data").mkdir()
        (self.root / "config").mkdir()
        shutil.copyfile(FIXTURE, self.root / "data" / "sample.csv")
        self.server = create_server(root=self.root, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def test_foreign_host_header_is_rejected(self):
        # HTTPConnection always adds Host; add explicit hostile Host via header override
        host, port = self.server.server_address[:2]
        conn = HTTPConnection(host, port, timeout=5)
        conn.putrequest("GET", "/health", skip_host=True)
        conn.putheader("Host", "evil.example.com")
        conn.endheaders()
        response = conn.getresponse()
        body = json.loads(response.read().decode("utf-8"))
        conn.close()
        self.assertEqual(response.status, 403)
        self.assertEqual(body["error"]["code"], "FORBIDDEN_HOST")

    def test_cross_origin_post_is_rejected(self):
        payload = json.dumps({"dataset": "sample.csv", "strategy": "ma_5_20", "profile": "none"}).encode()
        status, body = raw_call(self.server, "POST", "/runs", body=payload, headers={
            "Content-Type": "application/json", "Origin": "https://evil.example.com"})
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "FORBIDDEN_ORIGIN")

    def test_cross_site_fetch_metadata_is_rejected(self):
        payload = json.dumps({"dataset": "sample.csv", "strategy": "ma_5_20", "profile": "none"}).encode()
        status, body = raw_call(self.server, "POST", "/runs", body=payload, headers={
            "Content-Type": "application/json", "Sec-Fetch-Site": "cross-site"})
        self.assertEqual(status, 403)
        self.assertEqual(body["error"]["code"], "FORBIDDEN_ORIGIN")

    def test_same_origin_post_is_accepted(self):
        host, port = self.server.server_address[:2]
        payload = json.dumps({"dataset": "sample.csv", "strategy": "ma_5_20", "profile": "none"}).encode()
        status, body = raw_call(self.server, "POST", "/runs", body=payload, headers={
            "Content-Type": "application/json",
            "Origin": f"http://127.0.0.1:{port}",
            "Sec-Fetch-Site": "same-origin"})
        self.assertEqual(status, 202, body)

    def test_content_type_is_enforced(self):
        payload = json.dumps({"dataset": "sample.csv", "strategy": "ma_5_20", "profile": "none"}).encode()
        status, body = raw_call(self.server, "POST", "/runs", body=payload, headers={
            "Content-Type": "text/plain"})
        self.assertEqual(status, 415)
        self.assertEqual(body["error"]["code"], "UNSUPPORTED_MEDIA_TYPE")

    def test_option_labels_are_html_escaped(self):
        (self.root / "data" / "x&y.csv").write_text("x", encoding="utf-8")
        status, html = raw_call(self.server, "GET", "/")
        self.assertEqual(status, 200)
        self.assertNotIn('value="x&y.csv"', html)
        self.assertIn('value="x&amp;y.csv"', html)


class RunTableBoundsTests(unittest.TestCase):
    def test_oldest_finished_runs_are_evicted_and_running_kept(self):
        with ui_server.RUNS_LOCK:
            saved = dict(ui_server.RUNS)
            ui_server.RUNS.clear()
            try:
                for i in range(ui_server.MAX_RUNS + 2):
                    ui_server.RUNS[f"r{i}"] = {"run_id": f"r{i}", "status": "COMPLETED"}
                ui_server.RUNS["running"] = {"run_id": "running", "status": "RUNNING"}
                ui_server.RUNS["queued"] = {"run_id": "queued", "status": "QUEUED"}
                evicted = ui_server._evict_old_runs_locked()
            finally:
                saved_now = dict(ui_server.RUNS)
                ui_server.RUNS.clear()
                ui_server.RUNS.update(saved)
        self.assertEqual(len(evicted), 4)  # 204 entries -> keep MAX_RUNS=200, never evict RUNNING/QUEUED
        self.assertEqual(evicted, ["r0", "r1", "r2", "r3"])
        self.assertIn("running", saved_now)
        self.assertIn("queued", saved_now)

    def test_concurrency_limit_is_exposed(self):
        self.assertGreaterEqual(ui_server.MAX_CONCURRENT_RUNS, 1)
        self.assertLessEqual(ui_server.MAX_CONCURRENT_RUNS, 16)


if __name__ == "__main__":
    unittest.main()

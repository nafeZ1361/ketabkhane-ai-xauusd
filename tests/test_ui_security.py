import json
import shutil
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from xauusd_research.ui.server import ApiError, create_server, render_page, start_run

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "synthetic_500.csv"


def make_root(tmp):
    root = Path(tmp)
    (root / "data").mkdir()
    (root / "config").mkdir()
    shutil.copyfile(FIXTURE, root / "data" / "sample.csv")
    shutil.copyfile(ROOT / "config" / "scenario_s1.json", root / "config" / "scenario_s1.json")
    return root


def valid_body(**overrides):
    body = {"dataset": "sample.csv", "strategy": "ma_5_20", "profile": "none"}
    body.update(overrides)
    return body


class UiSecurityUnitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = make_root(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_dataset_names_are_html_escaped(self):
        name = 'bad"><img src=x onerror=alert(1)>.csv'
        (self.root / "data" / name).write_text("not used", encoding="utf-8")
        page = render_page(self.root)
        self.assertNotIn("<img", page)
        self.assertIn("&lt;img", page)

    def test_fractional_trend_window_is_rejected(self):
        with patch("xauusd_research.ui.server.RUNS", {}), patch("xauusd_research.ui.server.threading.Thread") as thread:
            with self.assertRaises(ApiError) as caught:
                start_run(self.root, valid_body(trend_window=2.5))
            self.assertEqual(caught.exception.code, "BAD_TREND")
            thread.assert_not_called()

    def test_active_run_limit_is_enforced(self):
        with patch("xauusd_research.ui.server.RUNS", {}), patch("xauusd_research.ui.server.threading.Thread") as thread:
            start_run(self.root, valid_body())
            start_run(self.root, valid_body())
            with self.assertRaises(ApiError) as caught:
                start_run(self.root, valid_body())
            self.assertEqual(caught.exception.status, 429)
            self.assertEqual(caught.exception.code, "TOO_MANY_RUNS")


class UiSecurityHttpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = make_root(self.tmp.name)
        self.server = create_server(root=self.root, port=0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.tmp.cleanup()

    def _request(self, method, path, body=None, headers=None):
        connection = HTTPConnection(*self.server.server_address[:2], timeout=5)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        raw = response.read()
        status = response.status
        connection.close()
        return status, raw

    def test_untrusted_host_is_rejected(self):
        status, _ = self._request("GET", "/health", headers={"Host": "evil.example"})
        self.assertEqual(status, 403)

    def test_post_requires_json_content_type(self):
        body = json.dumps(valid_body()).encode("utf-8")
        status, _ = self._request(
            "POST", "/runs", body=body, headers={"Content-Type": "text/plain"}
        )
        self.assertEqual(status, 415)


if __name__ == "__main__":
    unittest.main()

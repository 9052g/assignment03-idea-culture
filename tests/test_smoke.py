"""Smoke-test the repository's local HTTP app without Ollama or API keys."""
import io
import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import URLError

import server


class QuietHandler(server.Handler):
    def log_message(self, *_args):
        pass


class AppSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.addClassCleanup(cls.httpd.server_close)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.thread.join, 5)
        cls.addClassCleanup(cls.httpd.shutdown)

    def request(self, method, url, payload=None):
        conn = HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=5)
        self.addCleanup(conn.close)
        if payload is None:
            conn.request(method, url)
        else:
            conn.request(method, url, json.dumps(payload),
                         {"Content-Type": "application/json"})
        response = conn.getresponse()
        return response.status, response.getheader("Content-Type"), response.read()

    def test_homepage_is_served(self):
        status, content_type, body = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertTrue(content_type.startswith("text/html"))
        self.assertIn("念头培养皿", body.decode("utf-8"))

    def test_invalid_input_is_rejected_without_calling_model(self):
        with patch.object(server.urllib.request, "urlopen") as model:
            status, _, body = self.request("POST", "/api/idea", {"words": ["rain"]})
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body))
        model.assert_not_called()

    def test_model_result_reaches_the_client(self):
        expected = {"name": "Liquid Geometry",
                    "idea": "Droplets redraw the boundaries of a space."}
        reply = {"message": {"content": json.dumps(expected)}}
        with patch.object(server.urllib.request, "urlopen",
                          return_value=io.BytesIO(json.dumps(reply).encode())) as model:
            status, content_type, body = self.request(
                "POST", "/api/idea", {"words": ["rain", "topology"], "language": "en"}
            )
        self.assertEqual(status, 200)
        self.assertTrue(content_type.startswith("application/json"))
        self.assertEqual(json.loads(body), expected)
        model.assert_called_once()

    def test_model_unavailable_returns_retryable_error(self):
        with patch.object(server.urllib.request, "urlopen",
                          side_effect=URLError("model is offline")):
            status, _, body = self.request(
                "POST", "/api/idea", {"words": ["rain", "topology"]}
            )
        self.assertEqual(status, 503)
        self.assertIn("error", json.loads(body))

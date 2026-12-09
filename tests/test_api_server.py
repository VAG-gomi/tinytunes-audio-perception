import json
import math
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import wave
from pathlib import Path

from api_server import build_server

ROOT = Path(__file__).resolve().parents[1]


class ApiServerTests(unittest.TestCase):
    @staticmethod
    def make_fixture(directory: str) -> Path:
        path = Path(directory) / "fixture.wav"
        sample_rate = 16_000
        frames = bytearray()
        for index in range(sample_rate):
            value = int(0.3 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
            frames.extend(value.to_bytes(2, byteorder="little", signed=True))
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(frames)
        return path

    def setUp(self):
        self.server = build_server("127.0.0.1", 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def request(self, method: str, path: str, payload=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(self.base_url + path, data=body, method=method)
        if body is not None:
            request.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(request) as response:
            return response.status, json.loads(response.read())

    def test_health_and_capabilities(self):
        status, health = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertTrue(health["ok"])
        _, capabilities = self.request("GET", "/v1/capabilities")
        self.assertIn("POST /v1/analyze", capabilities["endpoints"])

    def test_analyze_endpoint_returns_signal_data(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            status, payload = self.request("POST", "/v1/analyze", {"audio_path": str(fixture), "max_seconds": 1})
            self.assertEqual(status, 200)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["result"]["schema_version"], "tinytunes.audio-perception/v1")

    def test_invalid_request_returns_client_error(self):
        request = urllib.request.Request(self.base_url + "/v1/analyze", data=b"{}", method="POST")
        request.add_header("Content-Type", "application/json")
        with self.assertRaises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(request)
        self.assertEqual(raised.exception.code, 400)


if __name__ == "__main__":
    unittest.main()

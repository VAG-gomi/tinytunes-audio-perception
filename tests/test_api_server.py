import json
import math
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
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
            self.assertEqual(payload["result"]["schema_version"], "tinytunes.audio-perception/v2")

    def test_capabilities_list_options_with_defaults(self):
        _, capabilities = self.request("GET", "/v1/capabilities")
        options = capabilities["options"]
        self.assertTrue(options["naming"]["default"])
        self.assertTrue(options["stereo"]["default"])
        self.assertTrue(options["fingerprint"]["default"])
        self.assertTrue(options["evidence"]["default"])
        self.assertFalse(options["ml_export"]["default"])
        self.assertIn("instrument_evidence",
                      options["evidence"]["result_fields"])
        self.assertIn("available", options["evidence"])
        self.assertIn("GET /v1/analyze", capabilities["endpoints"])

    def test_default_analyze_is_cli_parity_full(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            status, payload = self.request(
                "POST", "/v1/analyze", {"audio_path": str(fixture)})
            self.assertEqual(status, 200)
            result = payload["result"]
            for field in ("naming", "stereo", "fingerprint"):
                self.assertIn(field, result)
            # Evidence measured, or honest bound — never silent.
            self.assertTrue(
                "instrument_evidence" in result
                or "voice_presence" in result
                or "evidence" in result
                or result.get("evidence_bound"), result.keys())
            self.assertNotIn("ml_export", result)
            # Naming joined into sections story + confidence, as CLI.
            for section in result["sections"]:
                self.assertNotIn("naming not run", section["story"])
            if "confidence" in result["naming"]:
                self.assertEqual(result["confidence"]["naming"],
                                 result["naming"]["confidence"])

    def test_options_can_turn_ministries_off(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            _, payload = self.request("POST", "/v1/analyze", {
                "audio_path": str(fixture),
                "options": {"naming": False, "stereo": False,
                            "fingerprint": False, "evidence": False},
            })
            result = payload["result"]
            for field in ("naming", "stereo", "fingerprint"):
                self.assertNotIn(field, result)
            # Top-level flag form works too.
            _, payload = self.request("POST", "/v1/analyze", {
                "audio_path": str(fixture), "naming": False,
                "stereo": False, "fingerprint": False, "evidence": False,
            })
            self.assertNotIn("naming", payload["result"])

    def test_unknown_option_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            request = urllib.request.Request(
                self.base_url + "/v1/analyze",
                data=json.dumps({"audio_path": str(fixture),
                                 "options": {"lyrics": True}}).encode(),
                method="POST")
            request.add_header("Content-Type", "application/json")
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(request)
            self.assertEqual(raised.exception.code, 400)

    def test_ml_export_with_prefix_and_temp_default(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            prefix = str(Path(directory) / "out")
            _, payload = self.request("POST", "/v1/analyze", {
                "audio_path": str(fixture), "ml_export_prefix": prefix})
            ml = payload["result"]["ml_export"]
            self.assertTrue(ml["ml_file"].endswith("out-ml.ttml"))
            self.assertEqual(ml["file_bytes"],
                             Path(ml["ml_file"]).stat().st_size)
            self.assertGreater(ml["file_bytes"], 100)
            # ml_export true without prefix: temp-dir file, named.
            _, payload = self.request("POST", "/v1/analyze", {
                "audio_path": str(fixture),
                "options": {"ml_export": True, "naming": False,
                            "stereo": False, "fingerprint": False,
                            "evidence": False}})
            ml = payload["result"]["ml_export"]
            self.assertTrue(Path(ml["ml_file"]).is_file())
            self.assertTrue(ml["ml_file"].endswith("-ml.ttml"))

    def test_get_analyze_accepts_option_flags(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            query = urllib.parse.urlencode({
                "audio_path": str(fixture), "naming": "false",
                "stereo": "false", "fingerprint": "false",
                "evidence": "false"})
            status, payload = self.request("GET", f"/v1/analyze?{query}")
            self.assertEqual(status, 200)
            self.assertNotIn("naming", payload["result"])
            bad = urllib.parse.urlencode({
                "audio_path": str(fixture), "naming": "maybe"})
            request = urllib.request.Request(
                self.base_url + f"/v1/analyze?{bad}", method="GET")
            with self.assertRaises(urllib.error.HTTPError) as raised:
                urllib.request.urlopen(request)
            self.assertEqual(raised.exception.code, 400)

    def test_invalid_request_returns_client_error(self):
        request = urllib.request.Request(self.base_url + "/v1/analyze", data=b"{}", method="POST")
        request.add_header("Content-Type", "application/json")
        with self.assertRaises(urllib.error.HTTPError) as raised:
            urllib.request.urlopen(request)
        self.assertEqual(raised.exception.code, 400)


if __name__ == "__main__":
    unittest.main()

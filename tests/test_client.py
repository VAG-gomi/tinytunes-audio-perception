import json
import math
import tempfile
import threading
import unittest
import wave
from pathlib import Path

from api_server import build_server
from client import (
    ANALYZE_AUDIO_TOOL_SCHEMA,
    AudioPerceptionClient,
    AudioPerceptionHTTPError,
)


class ClientTests(unittest.TestCase):
    @staticmethod
    def make_fixture(directory: str) -> Path:
        path = Path(directory) / "fixture.wav"
        sample_rate = 16_000
        frames = bytearray()
        for index in range(sample_rate):
            value = int(0.25 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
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
        self.client = AudioPerceptionClient(
            f"http://127.0.0.1:{self.server.server_port}",
            # Default-full parity (naming+stereo+fingerprint+evidence)
            # takes seconds even on a 1 s fixture; 5 s timed out.
            timeout=60,
            retries=1,
            backoff_seconds=0,
        )

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_health_capabilities_and_analysis(self):
        self.assertTrue(self.client.health()["ok"])
        self.assertIn("POST /v1/analyze", self.client.capabilities()["endpoints"])
        with tempfile.TemporaryDirectory() as directory:
            analysis = self.client.analyze_file(self.make_fixture(directory), max_seconds=1)
            self.assertEqual(analysis.schema_version, "tinytunes.audio-perception/v2")
            self.assertGreater(len(analysis.timeline), 0)
            self.assertIn("Signal observations", analysis.agent_context())

    def test_agent_tool_dispatch_and_schema(self):
        self.assertEqual(ANALYZE_AUDIO_TOOL_SCHEMA["function"]["name"], "analyze_audio")
        with tempfile.TemporaryDirectory() as directory:
            result = self.client.dispatch_tool_call(
                "analyze_audio",
                {"audio_path": str(self.make_fixture(directory)), "max_seconds": 1},
            )
            self.assertEqual(result["schema_version"], "tinytunes.audio-perception/v2")

    def test_options_and_ml_export_pass_through(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            # Defaults are CLI parity: naming present.
            analysis = self.client.analyze(fixture, max_seconds=1)
            self.assertIn("name", analysis.naming)
            self.assertTrue(
                analysis.instrument_evidence is not None
                or analysis.voice_presence is not None
                or analysis.data.get("evidence_bound"))
            # Explicit off switches reach the server.
            lean = self.client.analyze(
                fixture, max_seconds=1, naming=False, stereo=False,
                fingerprint=False, evidence=False)
            self.assertEqual(lean.naming, {})
            self.assertNotIn("stereo", lean.data)
            # options dict + ml prefix.
            prefix = str(Path(directory) / "client-out")
            exported = self.client.analyze(
                fixture, max_seconds=1,
                options={"naming": False, "stereo": False,
                         "fingerprint": False, "evidence": False},
                ml_export_prefix=prefix)
            self.assertTrue(
                exported.ml_export["ml_file"].endswith("client-out-ml.ttml"))
            self.assertTrue(Path(exported.ml_export["ml_file"]).is_file())
            # Tool dispatch carries options too.
            result = self.client.dispatch_tool_call("analyze_audio", {
                "audio_path": str(fixture), "max_seconds": 1,
                "options": {"naming": False, "stereo": False,
                            "fingerprint": False, "evidence": False}})
            self.assertNotIn("naming", result)

    def test_tool_schema_lists_options(self):
        properties = ANALYZE_AUDIO_TOOL_SCHEMA["function"]["parameters"]["properties"]
        self.assertIn("options", properties)
        self.assertIn("ml_export_prefix", properties)
        self.assertEqual(
            set(properties["options"]["properties"]),
            {"naming", "stereo", "fingerprint", "evidence", "ml_export"})

    def test_invalid_options_fail_before_network(self):
        with self.assertRaises(ValueError):
            self.client.analyze("/tmp/example.wav", options={"lyrics": True})
        with self.assertRaises(ValueError):
            self.client.analyze("/tmp/example.wav", naming="yes")
        with self.assertRaises(ValueError):
            self.client.analyze("/tmp/example.wav", ml_export_prefix="  ")

    def test_http_error_is_structured(self):
        with self.assertRaises(AudioPerceptionHTTPError) as raised:
            self.client.analyze("/does/not/exist.wav", max_seconds=1)
        self.assertEqual(raised.exception.status, 422)

    def test_invalid_local_arguments_fail_before_network(self):
        with self.assertRaises(ValueError):
            self.client.analyze("", max_seconds=1)
        with self.assertRaises(ValueError):
            self.client.analyze("/tmp/example.wav", max_seconds=0)

    def test_max_seconds_above_old_300_cap_reaches_server(self):
        # The 300-second cap is removed: 301 must pass local validation and
        # reach the server, which then reports the missing file (422).
        with self.assertRaises(AudioPerceptionHTTPError) as raised:
            self.client.analyze("/does/not/exist.wav", max_seconds=301)
        self.assertEqual(raised.exception.status, 422)


if __name__ == "__main__":
    unittest.main()

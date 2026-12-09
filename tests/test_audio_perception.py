import json
import math
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "audio_perception.py"


class AudioPerceptionTests(unittest.TestCase):
    def make_fixture(self, directory: str) -> Path:
        path = Path(directory) / "fixture.wav"
        sample_rate = 16_000
        duration = 1.0
        frames = bytearray()
        for index in range(int(sample_rate * duration)):
            value = int(0.35 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
            frames.extend(value.to_bytes(2, byteorder="little", signed=True))
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(frames)
        return path

    def test_cli_returns_signal_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            result = subprocess.run(
                ["python3", str(SCRIPT), str(fixture), "--max-seconds", "1"],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertEqual(payload["schema_version"], "tinytunes.audio-perception/v1")
            self.assertGreater(payload["source"]["duration_sec"], 0)
            self.assertGreater(len(payload["timeline"]), 0)

    def test_stdio_returns_machine_readable_success(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            request = json.dumps({"tool": "analyze_audio", "audio_path": str(fixture), "max_seconds": 1})
            result = subprocess.run(
                ["python3", str(SCRIPT), "--stdio"],
                input=request + "\n",
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["result"]["schema_version"], "tinytunes.audio-perception/v1")


if __name__ == "__main__":
    unittest.main()

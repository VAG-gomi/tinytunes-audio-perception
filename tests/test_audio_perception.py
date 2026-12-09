import json
import math
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audio_perception import FREQUENCIES, GOERTZEL_COEFFICIENTS, SAMPLE_RATE, _band_balance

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

    def make_long_fixture(self, directory: str, duration: float = 301.0) -> Path:
        # 400 Hz at 16 kHz repeats exactly every 40 samples, so a long
        # fixture can be built by repeating one cycle instead of computing
        # a sine per sample.
        path = Path(directory) / "long_fixture.wav"
        sample_rate = 16_000
        cycle = bytearray()
        for index in range(40):
            value = int(0.35 * 32767 * math.sin(2 * math.pi * 400 * index / sample_rate))
            cycle.extend(value.to_bytes(2, byteorder="little", signed=True))
        total_samples = int(sample_rate * duration)
        frames = bytes(cycle) * (total_samples // 40)
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(frames)
        return path

    def test_full_file_beyond_old_300s_cap_and_max_seconds_still_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_long_fixture(directory)
            # No --max-seconds: the whole 301 s file must be analysed.
            result = subprocess.run(
                ["python3", str(SCRIPT), str(fixture)],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertGreater(payload["source"]["duration_sec"], 300)
            self.assertGreater(payload["source"]["probed_duration_sec"], 300)
            self.assertGreater(len(payload["timeline"]), 1200)
            self.assertGreater(payload["timeline"][-1]["end_sec"], 300)
            # --max-seconds still limits an analysis when asked.
            limited = subprocess.run(
                ["python3", str(SCRIPT), str(fixture), "--max-seconds", "1"],
                check=True,
                capture_output=True,
                text=True,
            )
            limited_payload = json.loads(limited.stdout)
            self.assertLessEqual(limited_payload["source"]["duration_sec"], 1.01)
            self.assertEqual(len(limited_payload["timeline"]), 4)

    def test_band_balance_fuses_rms_sum_exactly(self):
        # Ideas 1+2: the fused sum of squares must match a separate
        # sum() pass to ~1e-12 relative — NOT bit-identical, because
        # CPython's sum() uses compensated summation while the fused
        # loop adds naively (measured diff ~5e-13 on a sum of ~245).
        # That is far below the 0.01 dB rounding of rms_db.
        # The precomputed coefficients must match the formula exactly.
        samples = [0.35 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE) for i in range(4000)]
        bands, sum_sq = _band_balance(samples)
        separate = sum(sample * sample for sample in samples)
        self.assertAlmostEqual(sum_sq, separate, delta=1e-9)
        self.assertLess(abs(sum_sq - separate) / separate, 1e-12)
        self.assertAlmostEqual(bands["bass"] + bands["mid"] + bands["treble"], 1.0, places=4)
        self.assertEqual(len(GOERTZEL_COEFFICIENTS), len(FREQUENCIES))
        for frequency, coefficient in zip(FREQUENCIES, GOERTZEL_COEFFICIENTS):
            self.assertEqual(coefficient, 2.0 * math.cos(2.0 * math.pi * frequency / SAMPLE_RATE))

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

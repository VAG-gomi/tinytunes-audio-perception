import json
import math
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audio_perception import SAMPLE_RATE, _BandFilters, _biquad_coefficients, _build_sections, _refine_onset_time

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

    def test_band_filters_measure_real_band_energy(self):
        # Annual exam 2026-12-09: the old Goertzel bands reported a
        # 100 Hz tone as mid. The filter bands must put each pure tone
        # in its own band (> 0.8), after the filters have settled.
        # The fused sum of squares must match a separate sum() pass
        # to ~1e-12 relative — NOT bit-identical, because CPython's
        # sum() uses compensated summation while the filter loop adds
        # naively (measured diff ~5e-13 on a sum of ~245), far below
        # the 0.01 dB rounding of rms_db.
        for frequency, band in [(100, "bass"), (200, "bass"), (440, "mid"), (880, "mid"), (3000, "treble")]:
            filters = _BandFilters()
            bands = None
            for window in range(8):
                samples = [
                    0.35 * math.sin(2 * math.pi * frequency * (window * 4000 + i) / SAMPLE_RATE)
                    for i in range(4000)
                ]
                bands, sum_sq, sub_rms = filters.process_window(samples)
            self.assertGreater(bands[band], 0.8, f"{frequency} Hz should be {band}: {bands}")
            self.assertAlmostEqual(bands["bass"] + bands["mid"] + bands["treble"], 1.0, places=4)
        filters = _BandFilters()
        samples = [0.35 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE) for i in range(4000)]
        _, sum_sq, sub_rms = filters.process_window(samples)
        separate = sum(sample * sample for sample in samples)
        self.assertAlmostEqual(sum_sq, separate, delta=1e-9)
        self.assertLess(abs(sum_sq - separate) / separate, 1e-12)
        # Sub-window RMS values: 8 slices, each about the tone's RMS.
        self.assertEqual(len(sub_rms), 8)
        for value in sub_rms:
            self.assertAlmostEqual(value, 0.35 / math.sqrt(2), delta=0.01)
        # Silence: no energy, all bands zero, not a division error.
        filters = _BandFilters()
        bands, sum_sq, sub_rms = filters.process_window([0.0] * 4000)
        self.assertEqual(bands, {"bass": 0.0, "mid": 0.0, "treble": 0.0})
        self.assertEqual(sum_sq, 0.0)
        self.assertEqual(sub_rms, (0.0,) * 8)
        # Coefficients match the RBJ biquad formula they implement.
        w0 = 2.0 * math.pi * 250 / SAMPLE_RATE
        alpha = math.sin(w0) / (2.0 * 0.541196100146)
        b0, _, _, _, _ = _biquad_coefficients("lowpass", 250, 0.541196100146)
        self.assertAlmostEqual(b0, ((1.0 - math.cos(w0)) / 2.0) / (1.0 + alpha), places=12)

    def test_sections_mark_sustained_level_changes(self):
        # Annual exam 2026-12-09: quartile sections called a
        # quiet-then-loud file one "steady" section. A sustained
        # level change must cut a new section; silence and a steady
        # tone must stay one section each.
        self.assertEqual(
            _build_sections([-23.01] * 8 + [-10.97] * 8),
            [(0, 8, "quiet"), (8, 16, "peak")],
        )
        self.assertEqual(_build_sections([-140.0] * 8), [(0, 8, "quiet")])
        self.assertEqual(_build_sections([-12.13] * 8), [(0, 8, "steady")])
        self.assertEqual(_build_sections([]), [])
        # A brief 1 s loud burst inside quiet audio is not a section:
        # one section only. Its label is "steady", not "quiet", because
        # the burst lifts the section mean to -20.6 dB, within 12 dB
        # of the -11 dB peak — the label follows the section mean.
        self.assertEqual(
            _build_sections([-23.0] * 8 + [-11.0] * 4 + [-23.0] * 8),
            [(0, 20, "steady")],
        )

    def test_onset_time_is_refined_inside_its_window(self):
        # Annual exam 2026-12-09: a beat's time was only known to the
        # nearest 0.25 s window, so 90 BPM read as 80. The refined
        # time is the first 31.25 ms slice reaching half the peak.
        sub = (0.0, 0.0, 0.1, 0.8, 0.8, 0.8, 0.8, 0.8)
        self.assertAlmostEqual(_refine_onset_time(2.0, sub), 2.0 + 3 * 0.03125, places=5)
        self.assertEqual(_refine_onset_time(2.0, (0.0,) * 8), 2.0)
        self.assertEqual(_refine_onset_time(2.0, (0.5,) * 8), 2.0)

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

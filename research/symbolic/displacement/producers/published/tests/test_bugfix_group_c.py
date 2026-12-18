"""Group C bug-hunt regressions (2026-12-14): G4 seam tail,
B7 empty/tiny honesty, B9 story text, G5 unified -140 dB
silence floor + quiet-tone band/naming consistency, B12
naming performance (features unchanged, bound documented).
Rust parity for the same items lives in the Rust unit tests
(lib/step6/dec_wav_flac) plus the CLI refusal test here."""
import json
import math
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from audio_perception import analyze_audio
from ministries.naming import (name_from_features, naming_audio_file,
                               naming_features, naming_timeline)
from ministries.picture import PICTURE_DB_FLOOR
from ministries.structure import _self_check, join_naming_story

ROOT = Path(__file__).resolve().parent.parent
SR = 44100


def _tone(freq, dur=2.0, amp=0.5, sr=SR):
    return [amp * math.sin(2 * math.pi * freq * i / sr)
            for i in range(int(dur * sr))]


def _wav16(path, samples, sr=SR):
    data = struct.pack(
        f"<{len(samples)}h",
        *[max(-32768, min(32767, int(v * 32767))) for v in samples])
    hdr = (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt "
           + struct.pack("<IHHIIHH", 16, 1, 1, sr, sr * 2, 2, 16)
           + b"data" + struct.pack("<I", len(data)))
    path.write_bytes(hdr + data)


def _analyse(directory, name, samples):
    path = Path(directory) / f"{name}.wav"
    _wav16(path, samples)
    return path, analyze_audio(str(path))


class SeamTailTest(unittest.TestCase):
    def test_seam_tail_duration_timeline_sections_story_agree(self):  # G4
        # 2.125 s: the 0.125 s tail used to vanish from the
        # timeline/sections while duration/story kept it.
        with tempfile.TemporaryDirectory() as d:
            path, result = _analyse(
                d, "seam", _tone(440, dur=2.0) + _tone(440, dur=0.125))
            naming = naming_audio_file(str(path))
            join_naming_story(result["sections"], naming)
        self.assertEqual(result["source"]["duration_sec"], 2.125)
        self.assertEqual(result["timeline"][-1]["end_sec"], 2.125)
        self.assertEqual(result["sections"][-1]["end_sec"], 2.125)
        self.assertEqual(result["arc"][-1]["end_sec"], 2.125)
        self.assertEqual(naming["timeline"]["segments"][-1]["end_sec"],
                         2.125)
        self.assertTrue(result["self_check"]["passed"],
                        result["self_check"])

    def test_self_check_catches_dropped_tail(self):  # G4
        frames = [{"start_sec": i * 0.25, "end_sec": (i + 1) * 0.25,
                   "rms_db": -20.0,
                   "bands": {"bass": 0.4, "mid": 0.5, "treble": 0.1},
                   "onset": False} for i in range(8)]
        sections = [{"start_sec": 0.0, "end_sec": 2.0, "label": "steady"}]
        arc = [{"start_sec": 0.0, "end_sec": 2.0, "label": "steady"}]
        freqs = [50.0 * (160.0 ** (i / 63.0)) for i in range(64)]
        rows = [[-20.0] * 64 for _ in range(8)]
        # Duration 2.125 but timeline/sections end at 2.0: fail.
        result = _self_check(frames, 2.125, [], sections, arc,
                             freqs, rows)
        self.assertFalse(result["passed"])
        failed = [c["name"] for c in result["checks"] if not c["passed"]]
        self.assertIn("timeline_complete", failed)
        self.assertIn("sections_cover_timeline", failed)


class EmptyTinyTest(unittest.TestCase):
    def test_empty_explicit_too_short_no_invented_level(self):  # B7/G5
        with tempfile.TemporaryDirectory() as d:
            path, result = _analyse(d, "empty", [])
            naming = naming_audio_file(str(path))
        self.assertTrue(result["summary"]["too_short"])
        self.assertIsNone(result["summary"]["average_rms_db"])
        self.assertIsNone(result["summary"]["peak_rms_db"])
        self.assertFalse(result["self_check"]["passed"])
        self.assertIn("too_short",
                      [u["topic"] for u in result["unknowns"]])
        self.assertIn("silence", naming["name"])

    def test_one_sample_and_tiny_too_short_not_noise(self):  # B7
        with tempfile.TemporaryDirectory() as d:
            for name, samples in [("one", [0.5]),
                                  ("tiny", _tone(440, dur=0.01))]:
                path, result = _analyse(d, name, samples)
                naming = naming_audio_file(str(path))
                self.assertTrue(result["summary"]["too_short"], name)
                self.assertFalse(result["self_check"]["passed"], name)
                self.assertNotEqual(
                    result["summary"]["average_rms_db"], -120.0, name)
                self.assertIn("too short", naming["name"], name)
                self.assertNotIn("noise", naming["name"], name)
                self.assertTrue(naming["timeline"]["too_short"], name)


class StoryTextTest(unittest.TestCase):
    def test_02s_naming_ran_but_timeline_too_short(self):  # B9
        with tempfile.TemporaryDirectory() as d:
            path, result = _analyse(d, "tone02", _tone(440, dur=0.2))
            naming = naming_audio_file(str(path))
            join_naming_story(result["sections"], naming)
        self.assertIn("pitched source", naming["name"])
        self.assertEqual(naming["timeline"]["segments"], [])
        self.assertTrue(naming["timeline"]["too_short"])
        story = result["sections"][0]["story"]
        self.assertIn("naming ran", story)
        self.assertIn("too short", story)
        self.assertNotIn("naming not run", story)

    def test_not_run_still_says_not_run(self):  # B9
        sections = [{"start_sec": 0.0, "end_sec": 2.0,
                     "label": "steady", "naming_story": [],
                     "story": ""}]
        join_naming_story(sections, None)
        self.assertIn("naming not run", sections[0]["story"])


class SilenceFloorTest(unittest.TestCase):
    def test_picture_floor_unified_minus140(self):  # G5
        self.assertEqual(PICTURE_DB_FLOOR, -140.0)
        with tempfile.TemporaryDirectory() as d:
            _path, result = _analyse(d, "silence", [0.0] * SR * 2)
        self.assertEqual(result["summary"]["average_rms_db"], -140.0)
        self.assertEqual(result["timeline"][0]["rms_db"], -140.0)
        self.assertEqual(result["timeline"][0]["slice_rms_db"],
                         [-140.0] * 8)
        self.assertEqual(result["picture"]["windows_db"][0],
                         [-140.0] * 64)

    def test_quiet_tone_bands_and_naming_agree(self):  # G5
        # RMS -61 dB, peak -58 dB: bands read 0.0 (RMS gate),
        # so naming must not claim tonal either.
        amp = 10 ** (-61 / 20) * math.sqrt(2)
        samples = _tone(440, amp=amp)
        named = name_from_features(naming_features(samples))
        self.assertIn("silence", named["name"])
        with tempfile.TemporaryDirectory() as d:
            _path, result = _analyse(d, "quiet", samples)
        self.assertEqual(result["timeline"][0]["bands"],
                         {"bass": 0.0, "mid": 0.0, "treble": 0.0})

    def test_sparse_loud_peaks_still_named(self):  # G5 bound
        samples = [0.0] * SR * 2
        samples[SR // 2] = 0.9
        samples[SR + SR // 2] = 0.9
        named = name_from_features(naming_features(samples))
        self.assertIn("sparse events", named["name"])


class NamingPerformanceTest(unittest.TestCase):
    def test_features_unchanged_by_b12_optimisation(self):  # B12
        # Exact rounded features for a 3 s 440 Hz tone,
        # captured before the B12 optimisation (pitch FFT
        # 16384 -> 8192, table/C-speed reductions): the
        # optimisation must not move the measurement.
        f = naming_features(_tone(440, dur=3.0))
        self.assertEqual(f["bands"],
                         {"bass": 0.0, "mid": 1.0, "treble": 0.0})
        self.assertEqual(f["centroid_hz"], 440)
        self.assertEqual(f["partial_frac"], 0.999)
        self.assertEqual(f["pitch_median_hz"], 441)
        self.assertEqual(f["pitch_confidence"], 0.977)
        self.assertEqual(f["rms_db"], -9.03)
        self.assertEqual(f["duration_sec"], 3.0)

    def test_timeline_too_short_fields(self):  # B9/B12 path
        timeline = naming_timeline(_tone(440, dur=0.2))
        self.assertTrue(timeline["too_short"])
        self.assertEqual(timeline["min_segment_sec"], 1.0)


class RustCliRefusalTest(unittest.TestCase):
    """Rust main CLI refusal (B3 parity) + melody pitch-null
    and seam tail through the built binary, when present."""

    BIN = ROOT / "rust/tinytunes-core/target/debug/tinytunes-core"

    def _run(self, *argv):
        return subprocess.run([str(self.BIN), *argv],
                              capture_output=True, text=True)

    @unittest.skipUnless(BIN.is_file(), "rust binary not built")
    def test_missing_and_missing_args_refusal(self):
        for argv in [("/nonexistent/nope.f32",),
                     ("naming", "/nonexistent/nope.f32"),
                     ("naming",), ("decode",), ("split", "only-one")]:
            proc = self._run(*argv)
            self.assertEqual(proc.returncode, 1, argv)
            self.assertNotIn("panic", proc.stderr.lower(), argv)
            payload = json.loads(proc.stdout)
            self.assertFalse(payload["ok"], argv)
            self.assertTrue(payload["refusal"], argv)
            self.assertTrue(payload["error"], argv)

    @unittest.skipUnless(BIN.is_file(), "rust binary not built")
    def test_silence_pitch_null_and_seam_tail(self):
        with tempfile.TemporaryDirectory() as d:
            silence = Path(d) / "silence.f32"
            silence.write_bytes(struct.pack("<64000f", *([0.0] * 64000)))
            proc = self._run(str(silence))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertTrue(all(p is None
                                for p in result["melody"]["pitch_hz"]))
            self.assertIsNone(result["melody"]["median_pitch_hz"])
            self.assertTrue(all(s == "none"
                                for s in result["melody"]["source"]))
            # Seam tail: 2.125 s at 16 kHz ends together.
            seam = Path(d) / "seam.f32"
            samples = [0.5 * math.sin(2 * math.pi * 440 * i / 16000)
                       for i in range(34000)]
            seam.write_bytes(struct.pack(f"<{len(samples)}f", *samples))
            proc = self._run(str(seam))
            result = json.loads(proc.stdout)
            self.assertEqual(result["duration_sec"], 2.125)
            self.assertEqual(
                result["structure"]["sections"][-1]["end_sec"], 2.125)
            self.assertTrue(result["structure"]["self_check"]["passed"],
                            result["structure"]["self_check"])


if __name__ == "__main__":
    unittest.main()

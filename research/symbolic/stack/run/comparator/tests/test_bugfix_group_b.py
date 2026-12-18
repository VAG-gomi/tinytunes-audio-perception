"""Group B bug-hunt regressions (2026-12-14): B1-B6, B8, B10,
B11, G6, G8. Naming silence/DC/antiphase + audibility gate,
melody pitch-null, crash -> honest structured refusal,
float sanitise/clamp with discards named."""
import json
import math
import statistics
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ministries.decoder import SanitizeStats, sanitize_samples
from ministries.melody import MelodyFramer
from ministries.mp3 import hdr_valid, scan_mp3
from ministries.naming import (name_from_features, naming_audio_file,
                               naming_features)

ROOT = Path(__file__).resolve().parent.parent
SR = 44100


def _tone(freq, dur=2.0, amp=0.5, sr=SR):
    return [amp * math.sin(2 * math.pi * freq * i / sr)
            for i in range(int(dur * sr))]


def _wav16(path, chan, sr=SR):
    inter = []
    for i in range(len(chan[0])):
        for c in chan:
            inter.append(max(-32768, min(32767, int(c[i] * 32767))))
    data = struct.pack(f"<{len(inter)}h", *inter)
    hdr = (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt "
           + struct.pack("<IHHIIHH", 16, 1, len(chan), sr,
                         sr * 2 * len(chan), 2 * len(chan), 16)
           + b"data" + struct.pack("<I", len(data)))
    path.write_bytes(hdr + data)


def _float_wav(path, vals, sr=SR):
    data = struct.pack(f"<{len(vals)}f", *vals)
    hdr = (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt "
           + struct.pack("<IHHIIHH", 16, 3, 1, sr, sr * 4, 4, 32)
           + b"data" + struct.pack("<I", len(data)))
    path.write_bytes(hdr + data)


def _melody(samples16k):
    framer = MelodyFramer()
    for s in range(0, len(samples16k), 4000):
        framer.push_window(samples16k[s:s + 4000])
    return framer.finish()


class NamingGateTest(unittest.TestCase):
    def test_silence_named_silence_not_noise(self):  # B4
        named = name_from_features(naming_features([0.0] * SR * 2))
        self.assertIn("silence", named["name"])
        self.assertNotIn("noise", named["name"])

    def test_dc_named_dc_not_noise(self):  # B4
        named = name_from_features(naming_features([0.5] * SR * 2))
        self.assertIn("DC offset", named["name"])

    def test_19khz_ultrasonic_not_ensemble(self):  # B5
        named = name_from_features(naming_features(_tone(19000)))
        self.assertIn("ultrasonic", named["name"])

    def test_minus80db_below_gate_not_pad(self):  # B5
        named = name_from_features(
            naming_features(_tone(440, amp=10 ** (-80 / 20))))
        self.assertIn("silence", named["name"])
        self.assertNotIn("pad", named["name"])

    def test_audible_tone_still_pitched(self):
        named = name_from_features(naming_features(_tone(440)))
        self.assertIn("pitched source", named["name"])

    def test_nonfinite_samples_do_not_crash_naming(self):  # B2
        samples = [float("nan"), float("inf"), 1e30] + _tone(440)
        named = name_from_features(naming_features(samples))
        self.assertIn("pitched source", named["name"])

    def test_antiphase_named_unknown(self):  # B4/G8
        with tempfile.TemporaryDirectory() as d:
            left = _tone(440)
            p = Path(d) / "anti.wav"
            _wav16(p, [left, [-v for v in left]])
            named = naming_audio_file(str(p))
        self.assertIn("antiphase", named["name"])
        self.assertIn("UNKNOWN", named["name"])
        self.assertIn("stereo_cancellation", named)
        for win in named["timeline"]["windows"]:
            self.assertIn("antiphase", win["name"])


class MelodyPitchNullTest(unittest.TestCase):
    def _assert_no_pitch(self, samples):
        pitch, source, _c = _melody(samples)
        self.assertTrue(pitch)
        self.assertTrue(all(p is None for p in pitch))
        self.assertTrue(all(s == "none" for s in source))
        voiced = [p for p in pitch if p is not None]
        median = statistics.median(voiced) if voiced else None
        self.assertIsNone(median)

    def test_silence_pitch_null(self):  # B6/G6
        self._assert_no_pitch([0.0] * 16000 * 4)

    def test_dc_pitch_null(self):  # B6
        self._assert_no_pitch([0.5] * 16000 * 4)

    def test_clicks_pitch_null(self):  # B6
        clicks = [0.0] * 16000 * 4
        for k in range(8):
            clicks[int(k * 0.5 * 16000)] = 0.9
        self._assert_no_pitch(clicks)

    def test_impulse_pitch_null(self):  # B10
        imp = [0.0] * 16000 * 4
        imp[16000] = 0.9
        self._assert_no_pitch(imp)

    def test_tone_still_voiced(self):
        pitch, source, _c = _melody(_tone(440, dur=4.0, sr=16000))
        voiced = [p for p in pitch if p is not None]
        self.assertEqual(len(voiced), len(pitch))
        self.assertAlmostEqual(statistics.median(voiced), 440.0,
                               delta=5.0)
        self.assertNotIn("none", source)


class SanitizeTest(unittest.TestCase):
    def test_sanitize_counts_and_clamps(self):  # B2/B8
        stats = SanitizeStats()
        out = sanitize_samples(
            [float("nan"), float("inf"), float("-inf"),
             1e30, -1e30, 0.5, 2.0], stats)
        self.assertEqual(out, [0.0, 0.0, 0.0, 4.0, -4.0, 0.5, 2.0])
        entry = stats.discard()
        self.assertEqual(entry["kind"], "sample-sanitisation")
        self.assertEqual(entry["nonfinite_replaced"], 3)
        self.assertEqual(entry["extreme_clamped"], 2)

    def test_clean_samples_untouched_no_discard(self):
        stats = SanitizeStats()
        samples = [0.1, -0.2, 1.5]
        self.assertIs(sanitize_samples(samples, stats), samples)
        self.assertIsNone(stats.discard())

    def test_float_wav_nan_inf_extreme_analysed(self):  # B2/B8
        from audio_perception import analyze_audio
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "nan.wav"
            _float_wav(p, [float("nan"), float("inf"), 1e30]
                       + _tone(440))
            result = analyze_audio(str(p))
        self.assertLess(abs(result["summary"]["average_rms_db"]), 20)
        kinds = [x["kind"] for x in result["source"]["discards"]]
        self.assertIn("sample-sanitisation", kinds)

    def test_antiphase_core_report_surfaces_bound(self):  # G8
        from audio_perception import analyze_audio
        with tempfile.TemporaryDirectory() as d:
            left = _tone(440)
            p = Path(d) / "anti.wav"
            _wav16(p, [left, [-v for v in left]])
            result = analyze_audio(str(p))
        kinds = [x["kind"] for x in result["source"]["discards"]]
        self.assertIn("stereo-cancellation", kinds)
        self.assertIsNone(result["melody"]["median_pitch_hz"])
        self.assertTrue(all(v is None
                            for v in result["melody"]["pitch_hz"]))


class RefusalTest(unittest.TestCase):
    def test_hdr_valid_short_input(self):  # B1
        self.assertFalse(hdr_valid(b""))
        self.assertFalse(hdr_valid(b"\xff"))
        self.assertFalse(hdr_valid(b"\xff\xfb\x90"))

    def test_scan_mp3_empty_file(self):  # B1
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "empty.mp3"
            p.write_bytes(b"")
            self.assertIsNone(scan_mp3(p))

    def _cli(self, *argv):
        return subprocess.run(
            [sys.executable, str(ROOT / "audio_perception.py"), *argv],
            capture_output=True, text=True, cwd=ROOT)

    def test_cli_empty_fake_missing_refusal(self):  # B1/B3
        with tempfile.TemporaryDirectory() as d:
            empty = Path(d) / "empty.mp3"
            empty.write_bytes(b"")
            fake = Path(d) / "fake.mp3"
            fake.write_bytes(b"not audio at all" * 10)
            for target in (empty, fake, Path(d) / "missing.wav"):
                proc = self._cli(str(target))
                self.assertNotEqual(proc.returncode, 0, target)
                self.assertNotIn("Traceback", proc.stderr)
                payload = json.loads(proc.stdout)
                self.assertFalse(payload["ok"])
                self.assertTrue(payload["refusal"])
                self.assertTrue(payload["error"])

    def test_spec_decoder_truncated_refusal(self):  # B11
        with tempfile.TemporaryDirectory() as d:
            trunc = Path(d) / "trunc.ttml"
            trunc.write_bytes(b"\x40\x00\x00")
            bad_json = Path(d) / "bad.ttml"
            payload = b"not json!!"
            bad_json.write_bytes(struct.pack("<Q", len(payload))
                                 + payload)
            for target in (trunc, bad_json, Path(d) / "missing.ttml"):
                proc = subprocess.run(
                    [sys.executable,
                     str(ROOT / "research/tools/ml_spec_decoder.py"),
                     str(target), str(Path(d) / "out.wav")],
                    capture_output=True, text=True, cwd=ROOT)
                self.assertNotEqual(proc.returncode, 0, target)
                self.assertNotIn("Traceback", proc.stderr)
                refusal = json.loads(proc.stdout)
                self.assertFalse(refusal["ok"])
                self.assertTrue(refusal["refusal"])


if __name__ == "__main__":
    unittest.main()

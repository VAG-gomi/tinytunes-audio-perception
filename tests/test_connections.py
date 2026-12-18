import json
import math
import random
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from ministries.connections import build_connections, parse_connections, validate_connections
from ministries.picture import _picture_coefficients, _picture_frequencies, _picture_row

SR = 16000


def tone(freq, seconds=2.0, amp=0.4, harmonics=()):
    return [amp * math.sin(2 * math.pi * freq * i / SR) +
            sum(a * math.sin(2 * math.pi * f * i / SR) for f, a in harmonics)
            for i in range(int(seconds * SR))]


def rows(samples):
    coeffs = _picture_coefficients(_picture_frequencies())
    return [_picture_row(samples[i:i + 4000], coeffs)
            for i in range(0, len(samples), 4000)]


def build(samples, fields="all", stereo=None):
    return build_connections(samples, rows(samples), fields, stereo=stereo,
                             picture_duration=len(samples) / SR)


class ConnectionsTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_connections("all"), parse_connections(True))
        self.assertEqual(parse_connections("phase,formant"), ["formant", "phase"])
        self.assertEqual(parse_connections(["phase", "formant"]), ["formant", "phase"])
        with self.assertRaises(ValueError):
            parse_connections("nope")

    def test_all_fields_tone(self):
        samples = tone(440, harmonics=[(880, 0.2)])
        stereo = ([0.5 * math.sin(2 * math.pi * 440 * i / 44100) for i in range(88200)],
                  [0.0] * 88200)
        result = build(samples, stereo=stereo)
        validate_connections(result)
        self.assertAlmostEqual(result["formant_track"]["peaks_hz"][0][0], 440, delta=45)
        self.assertEqual(result["independence"]["clusters"][0], 1)
        self.assertAlmostEqual(result["lattice_track"]["f0_hz"][0][0], 440, delta=10)
        self.assertGreater(result["split_spectra"]["holding_fraction"][0], 0.5)
        self.assertTrue(any(v is not None for v in result["picture_phase"]["coherence"][0]))
        self.assertEqual(result["stereo_fine"]["balance"][0], -1.0)
        self.assertLess(len(json.dumps(result)) / 2, 20000)

    def test_silence_unknown_never_zero(self):
        result = build([0.0] * SR)
        for key in ("formant_track", "independence", "lattice_track", "split_spectra"):
            self.assertEqual(result[key]["coverage"], 0.0, key)
            self.assertTrue(result[key]["unknown_spans"], key)
        self.assertIsNone(result["split_spectra"]["holding_db"][0][0])
        self.assertIsNone(result["independence"]["clusters"][0])

    def test_two_independent_trains(self):
        samples = [0.3 * math.sin(2 * math.pi * 300 * i / SR) +
                   0.3 * math.sin(2 * math.pi * 977 * i / SR)
                   for i in range(2 * SR)]
        result = build(samples, "independence,lattice")
        self.assertGreaterEqual(result["independence"]["clusters"][0], 2)
        self.assertIsNotNone(result["lattice_track"]["f0_hz"][0][1])

    def test_clicks_hitting_and_noise_phase(self):
        samples = [0.0] * (2 * SR)
        for start in range(0, len(samples), 4000):
            samples[start] = 0.9
        result = build(samples, "split")
        self.assertLess(result["split_spectra"]["holding_fraction"][1], 0.9)
        rng = random.Random(7)
        noise = [rng.uniform(-0.3, 0.3) for _ in range(2 * SR)]
        phase = build(noise, "phase")["picture_phase"]
        vals = [v for row in phase["coherence"] for v in row if v is not None]
        self.assertLess(sum(vals) / len(vals), 0.8)

    def test_stereo_mono_and_centred(self):
        samples = tone(440, 1.0)
        mono = build(samples, "stereo")["stereo_fine"]
        self.assertEqual(mono["coverage"], 0.0)
        self.assertEqual(mono["unknown_spans"][0]["reason"], "mono")
        chan = [0.4 * math.sin(2 * math.pi * 440 * i / 44100) for i in range(44100)]
        centred = build(samples, "stereo", stereo=(chan, chan))["stereo_fine"]
        self.assertAlmostEqual(centred["balance"][0], 0.0, delta=0.01)
        self.assertAlmostEqual(centred["correlation"][0], 1.0, delta=0.01)

    def test_tail_and_duration_mismatch(self):
        samples = tone(440, 1.13)
        result = build(samples, "formant")
        self.assertEqual(result["formant_track"]["unknown_spans"][-1]["reason"], "tail")
        bad = build_connections(samples, rows(samples), "formant", picture_duration=3.0)
        self.assertEqual(bad["formant_track"]["error"], "duration_mismatch")
        self.assertEqual(bad["formant_track"]["frames"], 0)

    def test_validator_rejects_unmerged_spans(self):
        result = build([0.0] * SR, "formant")
        result["formant_track"]["unknown_spans"] = [
            {"start_sec": 0.0, "end_sec": 0.05, "reason": "silence"},
            {"start_sec": 0.05, "end_sec": 0.1, "reason": "silence"}]
        with self.assertRaises(ValueError):
            validate_connections(result)

    def test_cli_off_byte_identical_and_on_additive(self):
        samples = tone(440, 1.0)
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "tone.wav"
            data = b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767))
                            for v in samples)
            wav.write_bytes(b"RIFF" + struct.pack("<I", 36 + len(data)) +
                            b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, SR,
                                                      SR * 2, 2, 16) +
                            b"data" + struct.pack("<I", len(data)) + data)
            root = Path(__file__).resolve().parents[1]
            off = subprocess.run([sys.executable, "audio_perception.py", str(wav)],
                                 cwd=root, capture_output=True, text=True, check=True).stdout
            on = subprocess.run([sys.executable, "audio_perception.py", str(wav),
                                 "--connections"],
                                cwd=root, capture_output=True, text=True, check=True).stdout
            off_obj, on_obj = json.loads(off), json.loads(on)
            self.assertNotIn("connections", off_obj)
            self.assertIn("connections", on_obj)
            del on_obj["connections"]
            self.assertEqual(off_obj, on_obj)


if __name__ == "__main__":
    unittest.main()

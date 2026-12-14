"""Evidence channels: family ranking + voice presence.

Fixtures are deterministic syntheses (truth by construction),
1 s each; full calibration lives in
research/tools/evidence_calibration.py with bars/results in
docs/evidence-channels.md. Identity/words must stay UNKNOWN
and proof_state tuned-on-known in every result.
"""
import math
import random
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ministries.evidence import (evidence_audio_file,
                                 evidence_samples,
                                 instrument_evidence,
                                 voice_presence)

SR = 44100


def harmonic(f0, amps, dur=1.0, vibrato_cents=0.0, env=None,
             breath=0.0, seed=1):
    rng = random.Random(seed)
    out, phase = [], 0.0
    for i in range(int(SR * dur)):
        t = i / SR
        f = f0 * 2 ** ((vibrato_cents / 1200)
                       * math.sin(2 * math.pi * 5 * t))
        phase += 2 * math.pi * f / SR
        v = sum(a * math.sin(k * phase)
                for k, a in enumerate(amps, 1) if a)
        gain = min(1.0, t / 0.02, (dur - t) / 0.02)
        if env:
            gain *= env(t)
        out.append(0.3 * gain * v
                   + (rng.uniform(-breath, breath) if breath else 0.0))
    return out


def voice_like():
    amps = []
    for k in range(1, 16):
        f = k * 150
        a = 0.15 / k
        a += 0.9 * math.exp(-((f - 730) / 180) ** 2)
        a += 0.6 * math.exp(-((f - 1090) / 220) ** 2)
        amps.append(a / 0.15)
    return harmonic(150, amps, vibrato_cents=35, breath=0.012,
                    env=lambda t: 0.65 + 0.35 * math.sin(
                        2 * math.pi * 2.5 * t) ** 2)


def fixtures():
    rng = random.Random(7)
    clicks = [0.0] * SR
    for start in range(0, SR, SR // 4):
        for j in range(2000):
            if start + j < SR:
                clicks[start + j] += (0.7 * math.exp(-j / 200)
                                      * math.sin(2 * math.pi * 180 * j / SR))
    pad = [0.12 * (math.sin(2 * math.pi * 261 * i / SR)
                   + math.sin(2 * math.pi * 329 * i / SR)
                   + math.sin(2 * math.pi * 392 * i / SR)
                   + math.sin(2 * math.pi * 523 * i / SR))
           for i in range(SR)]
    return {
        "sine": harmonic(330, [1.0]),
        "clarinet": harmonic(220, [1, 0.02, 0.35, 0.01, 0.12, 0, 0.05]),
        "brass": harmonic(220, [1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]),
        "saw": harmonic(220, [1 / k for k in range(1, 13)]),
        "clicks": clicks,
        "noise": [rng.uniform(-0.3, 0.3) for _ in range(SR)],
        "pad": pad,
        "bass": harmonic(55, [1, 0.5, 0.25, 0.1]),
        "voice": voice_like(),
        "silence": [0.0] * SR,
    }


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = fixtures()
        cls.results = {name: evidence_samples(s)
                       for name, s in cls.samples.items()}

    def top(self, name):
        return self.results[name]["instrument_evidence"]["top_family"]

    def voice(self, name):
        return self.results[name]["voice_presence"]

    def test_family_top1(self):
        expected = {
            "sine": "pure-tone/flute-like",
            "clarinet": "reed-like odd-harmonic",
            "brass": "brass-like bright harmonic",
            "saw": "string-like saw harmonic",
            "clicks": "percussive",
            "noise": "noise",
            "pad": "pad/bed",
            "bass": "bass-heavy",
        }
        for name, family in expected.items():
            with self.subTest(name=name):
                self.assertEqual(self.top(name), family)

    def test_ranked_scores_and_honesty_fields(self):
        for name, result in self.results.items():
            with self.subTest(name=name):
                inst = result["instrument_evidence"]
                families = inst["families"]
                self.assertEqual(len(families), 8)
                scores = [f["score"] for f in families]
                self.assertEqual(scores, sorted(scores, reverse=True))
                self.assertTrue(all(0.0 <= s <= 1.0 for s in scores))
                self.assertTrue(all(f["evidence"] for f in families))
                self.assertEqual(inst["identity"], "UNKNOWN")
                self.assertEqual(inst["proof_state"], "tuned-on-known")
                self.assertTrue(inst["mixture_blend_warning"])
                vox = result["voice_presence"]
                self.assertTrue(0.0 <= vox["presence_score"] <= 1.0)
                self.assertIn(vox["label"],
                              ("present", "absent", "unknown"))
                self.assertEqual(vox["thresholds"]["present_at_least"],
                                 0.55)
                self.assertEqual(vox["thresholds"]["absent_at_most"],
                                 0.35)
                self.assertEqual(vox["identity"], "UNKNOWN")
                self.assertEqual(vox["words"], "UNKNOWN")
                self.assertEqual(vox["proof_state"], "tuned-on-known")
                self.assertTrue(vox["evidence"])
                self.assertTrue(vox["contested_evidence"])

    def test_voice_present_and_absent(self):
        self.assertEqual(self.voice("voice")["label"], "present")
        for name in ("sine", "noise", "silence", "clicks", "pad",
                     "bass", "saw"):
            with self.subTest(name=name):
                self.assertEqual(self.voice(name)["label"], "absent")

    def test_silence_names_no_family(self):
        inst = self.results["silence"]["instrument_evidence"]
        self.assertIsNone(inst["top_family"])
        self.assertEqual(inst["top_score"], 0.0)
        self.assertEqual(self.voice("silence")["presence_score"], 0.0)

    def test_pad_is_flagged_mixture_blend(self):
        inst = self.results["pad"]["instrument_evidence"]
        self.assertTrue(inst["blend_fingerprint"])
        self.assertTrue(inst["mixture_suspected"])

    def test_individual_apis(self):
        inst = instrument_evidence(self.samples["sine"])
        self.assertEqual(inst["top_family"], "pure-tone/flute-like")
        vox = voice_presence(self.samples["sine"])
        self.assertEqual(vox["label"], "absent")

    def test_melody_contested_evidence(self):
        melody = {"pitch_hz": [330.0] * 20,
                  "contested": [True] * 10 + [False] * 10,
                  "median_pitch_hz": 330.0}
        result = evidence_samples(self.samples["sine"], melody=melody)
        self.assertTrue(
            result["instrument_evidence"]["mixture_suspected"])
        self.assertTrue(any(
            "contested" in e
            for e in result["voice_presence"]["contested_evidence"]))

    def test_evidence_audio_file(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "sine.wav"
            with wave.open(str(path), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(b"".join(
                    struct.pack("<h", int(max(-1, min(1, s)) * 32767))
                    for s in self.samples["sine"]))
            result = evidence_audio_file(path, max_seconds=1.0)
            self.assertEqual(
                result["instrument_evidence"]["top_family"],
                "pure-tone/flute-like")
            self.assertEqual(result["voice_presence"]["label"],
                             "absent")
            self.assertAlmostEqual(result["duration_sec"], 1.0,
                                   places=2)
            with self.assertRaises(FileNotFoundError):
                evidence_audio_file(Path(td) / "missing.wav")


if __name__ == "__main__":
    unittest.main()

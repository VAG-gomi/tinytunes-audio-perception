"""Glitch group A regressions (bug/glitch hunt 2026-12-14).

G1 refractory fast tempo, G2 first-window false peak section,
G3 aliasing 12 kHz named voice-like, G7 onset blindness at
file start. Bar: click sweep 60-300 BPM onset count approx
clicks and tempo within 2 BPM or honest null; Kun 91
unchanged (subdivision guard fixture below — no Kun file
needed, the mechanism is the tight-support gate).
"""
import math
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audio_perception import analyze_audio
from ministries.naming import name_from_features, naming_features, naming_timeline
from ministries.rhythm import (
    ONSET_FAST_MIN_GAP_SEC, ONSET_ULTRA_MIN_GAP_SEC,
    _detect_onsets, _select_beats)
from ministries.structure import _build_arc, _build_sections, _self_check


def click_stream(bpm, duration=20.0):
    """Slice-RMS stream: one loud slice per click from t=0."""
    n = int(duration / 0.03125)
    rms = [0.001] * n
    clicks = 0
    t = 0.0
    while t < duration - 0.01:
        i = int(round(t / 0.03125))
        rms[i] = 0.5
        rms[i + 1] = 0.1
        clicks += 1
        t += 60.0 / bpm
    sub = [tuple(rms[i:i + 8]) for i in range(0, n, 8)]
    starts = [i * 0.25 for i in range(len(sub))]
    return sub, starts, clicks


def select(sub, starts, duration=20.0):
    primary, _ = _detect_onsets(sub, starts)
    fast, _ = _detect_onsets(sub, starts, min_gap_sec=ONSET_FAST_MIN_GAP_SEC)
    ultra, _ = _detect_onsets(sub, starts, min_gap_sec=ONSET_ULTRA_MIN_GAP_SEC)
    return _select_beats(primary, duration, fast, ultra)


def write_wav(path, samples, sr=44100):
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(sr)
        out.writeframes(b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32767))
            for v in samples))
    return path


class GlitchGroupATests(unittest.TestCase):
    def test_g1_click_sweep_count_and_tempo_60_to_300(self):
        # Hunt evidence: 180 BPM 15 onsets/30 clicks, 240 20/40,
        # 300 tempo 148 (half-rate). Selected grid must count
        # approx the clicks at every rate, tempo within 2.
        for bpm in (60, 90, 120, 150, 180, 210, 240, 270, 300):
            sub, starts, clicks = click_stream(bpm)
            beats, tempo, _window = select(sub, starts)
            self.assertLessEqual(abs(len(beats) - clicks), 1,
                                 f"{bpm} BPM: {len(beats)} onsets "
                                 f"for {clicks} clicks")
            self.assertTrue(tempo is None or abs(tempo - bpm) <= 2,
                            f"{bpm} BPM -> tempo {tempo}")
            self.assertIsNotNone(tempo, f"{bpm} BPM tempo null")

    def test_g1_subdivisions_do_not_double_slow_song(self):
        # Kun mechanism without the Kun file: a 91 BPM primary
        # grid whose fast grid adds subdivisions in only half
        # the bars (support < 0.75, cf. Kun fast support 0.54).
        # The primary grid and 91 BPM must stand.
        primary = [i * 60.0 / 91.0 for i in range(61)]  # 40 s
        fast = []
        for i, beat in enumerate(primary):
            fast.append(beat)
            if i % 2 == 0 and i + 1 < len(primary):
                fast.append(beat + 30.0 / 91.0)
        beats, tempo, _window = _select_beats(
            primary, 40.0, fast, fast)
        self.assertEqual(beats, primary)
        self.assertEqual(tempo, 91)

    def test_g7_file_start_onset(self):
        starts = [i * 0.25 for i in range(40)]
        # Constant loud tone from slice 0: one onset at t=0,
        # not zero (hunt seam offsets 0/100) and not many.
        sub = [tuple([0.35] * 8)] * 40
        beats, windows = _detect_onsets(sub, starts)
        self.assertEqual(beats, [0.0])
        self.assertEqual(windows, {0})
        # Click at t=0 then silence: counted exactly once.
        sub = [tuple([0.5] + [0.0] * 7)] + [tuple([0.0] * 8)] * 39
        beats, _ = _detect_onsets(sub, starts)
        self.assertEqual(beats, [0.0])
        # Quiet start is not claimed (bound stated in rhythm.py).
        sub = [tuple([0.001] * 8)] * 40
        beats, _ = _detect_onsets(sub, starts)
        self.assertEqual(beats, [])

    def test_g7_seam_offsets_end_to_end(self):
        sr = 44100
        with tempfile.TemporaryDirectory() as directory:
            for offset in (0, 100):
                samples = [0.0] * offset + [
                    0.5 * math.sin(2 * math.pi * 440 * i / sr)
                    for i in range(sr * 3)]
                path = write_wav(Path(directory) / f"seam{offset}.wav",
                                 samples, sr)
                result = analyze_audio(str(path))
                self.assertGreaterEqual(
                    result["summary"]["onset_count"], 1,
                    f"offset {offset}: {result['beats_sec']}")
                self.assertEqual(result["beats_sec"][0], 0.0)

    def test_g2_first_window_false_peak_section(self):
        # Constant 12 kHz in the core: first window -57 dB
        # (warm-up transient), rest -105 dB. One quiet section,
        # no 0-0.25 s "peak".
        self.assertEqual(_build_sections([-56.94] + [-104.87] * 39),
                         [(0, 40, "quiet")])
        # Sparse clicks: first click window at peak, rest near
        # silence with later clicks. No first peak section.
        energies = [-140.0] * 40
        for i in (0, 4, 8, 12):
            energies[i] = -20.92
        sections = _build_sections(energies)
        self.assertEqual(len(sections), 1)
        self.assertNotEqual(sections[0][2], "peak")
        # Sustained levels still section: 2 s quiet -> 2 s peak,
        # and a 2 s loud intro is a real first section.
        self.assertEqual(
            _build_sections([-23.01] * 8 + [-10.97] * 8),
            [(0, 8, "quiet"), (8, 16, "peak")])
        self.assertEqual(
            _build_sections([-10.0] * 8 + [-30.0] * 32),
            [(0, 8, "peak"), (8, 40, "quiet")])

    def test_g2_g3_constant_12khz_end_to_end(self):
        sr = 44100
        samples = [0.5 * math.sin(2 * math.pi * 12000 * i / sr)
                   for i in range(sr * 10)]
        with tempfile.TemporaryDirectory() as directory:
            path = write_wav(Path(directory) / "tone12k.wav",
                             samples, sr)
            result = analyze_audio(str(path))
        self.assertEqual(
            [(s["start_sec"], s["end_sec"], s["label"])
             for s in result["sections"]],
            [(0.0, 10.0, "quiet")])
        self.assertTrue(result["self_check"]["passed"],
                        result["self_check"])

    def test_g3_12khz_not_voice_like(self):
        sr = 44100
        samples = [0.5 * math.sin(2 * math.pi * 12000 * i / sr)
                   for i in range(sr * 3)]
        features = naming_features(samples)
        self.assertEqual(features["centroid_hz"], 12000)
        self.assertGreaterEqual(features["above_core_share"], 0.5)
        named = name_from_features(features)
        self.assertNotIn("voice-like", named["name"])
        self.assertEqual(
            named["name"],
            "high-frequency tonal sound above core bound")
        self.assertIn("core_bound", named)
        self.assertIn("8000", named["core_bound"])
        self.assertIn("alias", named["evidence"])
        # Timeline windows surface the same bound.
        timeline = naming_timeline(samples, window_sec=3.0)
        self.assertIn("core_bound", timeline["windows"][0])
        # A real voice-range tone is untouched by the gate.
        tone = [0.5 * math.sin(2 * math.pi * 220 * i / sr)
                for i in range(sr * 3)]
        named_tone = name_from_features(naming_features(tone))
        self.assertIn("voice-like", named_tone["name"])
        self.assertNotIn("core_bound", named_tone)

    def test_g1_arc_and_self_check_count_beats_not_flags(self):
        # Above 240 BPM two beats share a 0.25 s window: arc
        # counts beats, self-check compares flagged windows.
        frames = [{
            "start_sec": i * 0.25, "end_sec": (i + 1) * 0.25,
            "rms_db": -20.0,
            "bands": {"bass": 0.4, "mid": 0.5, "treble": 0.1},
            "onset": i == 0,
        } for i in range(8)]
        beats = [0.05, 0.20]  # both in window 0
        arc = _build_arc(frames, [(0, 8, "steady")], beats)
        self.assertEqual(arc[0]["onset_count"], 2)
        sections = [{"start_sec": 0.0, "end_sec": 2.0,
                     "label": "steady"}]
        freqs = [50.0 * (160.0 ** (i / 63.0)) for i in range(64)]
        rows = [[-20.0] * 64 for _ in range(8)]
        check = _self_check(frames, 2.0, beats, sections, arc,
                            freqs, rows)
        self.assertTrue(check["passed"], check)


if __name__ == "__main__":
    unittest.main()

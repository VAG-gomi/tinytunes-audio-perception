"""Scored route-competition naming (corpus-blind fix v2).

Feature-dict unit tests for the A5 parity spec: mixed floor,
tie priority + near-tie confidence cap, high-frequency labels
hard-gated only (with the sparse-duty exception), and
contested-evidence confidence caps. Synthetic feature dicts
only — calibrated-on-fixtures, never blind proof.
"""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ministries.naming import name_from_features, route_scores  # noqa: E402


def base_features(**overrides):
    f = {
        "peak_db": -3.0, "rms_db": -16.0, "duration_sec": 5.0,
        "crest": 4.0, "dc_share": 0.0, "dc_offset": 0.0,
        "ultrasonic_share": 0.0, "above_core_share": 0.0,
        "centroid_hz": 900, "partial_frac": 0.5,
        "residual_frac": 0.5, "flatness": 0.2,
        "pitch_median_hz": None, "pitch_confidence": 0.0,
        "pitch_presence": 0.0, "pitch_bin_share": 0.0,
        "onset_rate_per_sec": 0.0, "env_cv": 0.3,
        "quiet_fraction": 0.0, "active_quiet_fraction": 0.0,
        "relative_quiet_fraction": 0.0, "onset_regularity": 0.0,
        "syllabic_share": 0.0, "hf_tonal_share": 0.0,
        "vt_pitch": 0.0, "vt_formant": 0.0, "vt_movement": 0.0,
        "bands": {"bass": 0.1, "mid": 0.8, "treble": 0.1},
    }
    f.update(overrides)
    return f


class NamingRouteTest(unittest.TestCase):
    def test_mixed_floor_and_fixed_confidence(self):
        named = name_from_features(base_features(
            partial_frac=0.5, residual_frac=0.1, flatness=0.0,
            bands={"bass": 0.0, "mid": 0.0, "treble": 0.0}))
        self.assertEqual(named["name"], "mixed sound, texture only")
        self.assertEqual(named["confidence"]["confidence"], 0.50)
        self.assertIn("below mixed floor", named["evidence"])

    def test_voice_tie_priority_and_near_tie_cap(self):
        # Low pitch: voice and voice_range score identically;
        # fixed priority picks voice-like, margin 0 caps
        # confidence at 0.60, evidence names both routes.
        named = name_from_features(base_features(
            pitch_median_hz=150, pitch_confidence=1.0,
            pitch_presence=1.0, pitch_bin_share=1.0,
            partial_frac=1.0, residual_frac=0.0, flatness=0.0,
            vt_pitch=1.0, vt_formant=1.0,
            bands={"bass": 0.0, "mid": 1.0, "treble": 0.0}))
        self.assertEqual(
            named["name"], "sustained pitched source, voice-like")
        self.assertEqual(named["confidence"]["confidence"], 0.60)
        self.assertIn("voice_range", named["evidence"])

    def test_high_frequency_label_hard_gated_only(self):
        named = name_from_features(base_features(
            above_core_share=0.9, centroid_hz=12000,
            partial_frac=0.95, residual_frac=0.05))
        self.assertEqual(
            named["name"],
            "high-frequency tonal sound above core bound")
        self.assertIn("core_bound", named)

    def test_sparse_duty_exception_beats_core_gate(self):
        # Isolated loud peaks in silence are sparse events
        # however broadband each peak is.
        named = name_from_features(base_features(
            above_core_share=0.9, centroid_hz=12000, crest=20.0,
            quiet_fraction=1.0, active_quiet_fraction=1.0,
            relative_quiet_fraction=1.0, onset_rate_per_sec=0.2,
            env_cv=2.0, flatness=0.0, partial_frac=0.85,
            residual_frac=0.15))
        self.assertEqual(named["name"], "sparse events in silence")

    def test_pad_onset_contested_cap(self):
        named = name_from_features(base_features(
            partial_frac=0.9, residual_frac=0.1, flatness=0.0,
            onset_rate_per_sec=3.0,
            bands={"bass": 0.0, "mid": 1.0, "treble": 0.0}))
        self.assertEqual(
            named["name"],
            "sustained tonal bed / pad, no single pitch")
        self.assertEqual(named["confidence"]["confidence"], 0.60)

    def test_voice_burst_rate_contested_cap(self):
        named = name_from_features(base_features(
            pitch_median_hz=500, pitch_confidence=1.0,
            pitch_presence=1.0, pitch_bin_share=1.0,
            partial_frac=1.0, residual_frac=0.0, flatness=0.0,
            onset_rate_per_sec=9.0, env_cv=1.8,
            vt_pitch=1.0, vt_formant=1.0,
            bands={"bass": 0.0, "mid": 1.0, "treble": 0.0}))
        self.assertEqual(
            named["name"],
            "sustained pitched source, voice-like range")
        self.assertEqual(named["confidence"]["confidence"], 0.60)

    def test_counter_evidence_cap_named_in_evidence(self):
        named = name_from_features(base_features(
            partial_frac=0.9, residual_frac=0.1, flatness=0.0,
            onset_rate_per_sec=3.0,
            bands={"bass": 0.0, "mid": 1.0, "treble": 0.0}))
        self.assertIn("counter-evidence cap: bed with frequent onsets",
                      named["evidence"])
        self.assertIn("counter-evidence", named["confidence"]["basis"])

    def test_sparse_regular_hit_train_cap(self):
        # Regular syllabic events: sparse winner capped (FIX2 N1).
        named = name_from_features(base_features(
            quiet_fraction=0.95, active_quiet_fraction=0.95,
            relative_quiet_fraction=0.95, onset_rate_per_sec=0.5,
            env_cv=3.0, flatness=0.0, partial_frac=0.85,
            residual_frac=0.15, onset_regularity=0.9,
            syllabic_share=0.6))
        self.assertEqual(named["name"], "sparse events in silence")
        self.assertEqual(named["confidence"]["confidence"], 0.62)
        self.assertIn("regular syllabic hit train", named["evidence"])

    def test_percussive_pitched_body_cap(self):
        # Pitched harmonic body without bass body called hits:
        # capped (FIX2 N2, chirp texture).
        named = name_from_features(base_features(
            pitch_median_hz=900, pitch_confidence=0.95,
            pitch_presence=1.0, partial_frac=0.9,
            residual_frac=0.1, flatness=0.05,
            onset_rate_per_sec=10.0, env_cv=1.2,
            syllabic_share=0.6, centroid_hz=300,
            bands={"bass": 0.0, "mid": 1.0, "treble": 0.0}))
        self.assertEqual(named["name"], "percussive / rhythmic hits")
        self.assertLessEqual(named["confidence"]["confidence"], 0.62)
        self.assertIn("pitched harmonic body", named["evidence"])

    def test_layered_bursty_call_cap(self):
        # L1 (FIX3, replaces C5): layered winner with bursty
        # pitched-call texture capped at 0.70.
        named = name_from_features(base_features(
            partial_frac=0.95, residual_frac=0.05, flatness=0.0,
            env_cv=1.0, quiet_fraction=0.3,
            active_quiet_fraction=0.3, pitch_presence=0.8,
            pitch_confidence=0.8, pitch_median_hz=300,
            onset_rate_per_sec=3.0,
            bands={"bass": 0.3, "mid": 0.65, "treble": 0.05}))
        self.assertEqual(named["name"],
                         "tonal layered sound with rhythmic layer")
        self.assertEqual(named["confidence"]["confidence"], 0.70)
        self.assertIn("bursty pitched-call texture as layered",
                      named["evidence"])

    def test_route_scores_bounded(self):
        rng = random.Random(20261215)
        for _ in range(200):
            f = base_features(
                partial_frac=rng.random(),
                residual_frac=rng.random(),
                flatness=rng.random(),
                pitch_median_hz=rng.choice(
                    [None, 60, 150, 440, 802, 2000]),
                pitch_confidence=rng.random(),
                pitch_presence=rng.random(),
                pitch_bin_share=rng.random(),
                onset_rate_per_sec=rng.uniform(0, 20),
                env_cv=rng.uniform(0, 4),
                quiet_fraction=rng.random(),
                active_quiet_fraction=rng.random(),
                relative_quiet_fraction=rng.random(),
                onset_regularity=rng.random(),
                syllabic_share=rng.random(),
                hf_tonal_share=rng.random(),
                vt_pitch=rng.random(), vt_formant=rng.random(),
                vt_movement=rng.random(),
                centroid_hz=rng.uniform(50, 12000),
                bands={"bass": rng.random(), "mid": rng.random(),
                       "treble": rng.random()})
            scores = route_scores(f)
            self.assertEqual(len(scores), 8)
            for route, score in scores.items():
                self.assertGreaterEqual(score, 0.0, route)
                self.assertLessEqual(score, 1.0, route)


if __name__ == "__main__":
    unittest.main()

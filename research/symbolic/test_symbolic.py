import unittest
from symbolic import infer, atoms, forbidden

def base(**kw):
    f = dict(pitch_presence=0, partial_frac=0, vt_formant=0, syllabic_share=0,
             onset_rate_per_sec=0, env_cv=0, quiet_fraction=0,
             active_quiet_fraction=0, flatness=0, residual_frac=0,
             vt_movement=0, pitch_movement_cents=0, onset_regularity=0,
             bed_level_db=-40, above_core_share=0, hf_tonal_share=0,
             bands={"bass": 0, "mid": 0, "treble": 0})
    f.update(kw); return f

class Laws(unittest.TestCase):
    def test_bark_layered_forbidden_voice_legal(self):
        f = base(pitch_presence=.9, partial_frac=.85, vt_formant=.6,
                 syllabic_share=.6, onset_rate_per_sec=2, env_cv=1.2,
                 quiet_fraction=.6, active_quiet_fraction=.5)
        r = infer(f)
        self.assertIn("layered", [x["story"] for x in r["forbidden"]])
        self.assertNotEqual(r["story"], "mixed")
    def test_motor_hum_voice_forbidden(self):
        f = base(pitch_presence=.9, partial_frac=.9, onset_rate_per_sec=2,
                 env_cv=.5, quiet_fraction=.1, onset_regularity=.9,
                 bands={"bass": .6, "mid": .3, "treble": .1})
        r = infer(f)
        forb = [x["story"] for x in r["forbidden"]]
        self.assertIn("voice", forb); self.assertIn("voice_range", forb)
        self.assertNotEqual(r["story"], "mixed")
    def test_padding_sparse_forbidden(self):
        f = base(onset_rate_per_sec=1, env_cv=1.5, quiet_fraction=.8,
                 active_quiet_fraction=.7, bed_level_db=-140)
        self.assertIn("sparse", forbidden(atoms(f)))
    def test_legal_sparse_kept_with_real_bed(self):
        f = base(onset_rate_per_sec=1, env_cv=1.5, quiet_fraction=.8,
                 active_quiet_fraction=.7, bed_level_db=-55)
        self.assertNotIn("sparse", forbidden(atoms(f)))
    def test_chirp_percussive_forbidden(self):
        f = base(pitch_presence=.95, partial_frac=.9, vt_movement=.6,
                 onset_rate_per_sec=3, env_cv=.7, quiet_fraction=.1)
        r = infer(f)
        self.assertIn("percussive", [x["story"] for x in r["forbidden"]])
        self.assertNotEqual(r["story"], "mixed")
    def test_layered_legal_with_independent_causes(self):
        f = base(pitch_presence=.9, partial_frac=.85, onset_rate_per_sec=2,
                 env_cv=.8, quiet_fraction=.1, onset_regularity=.8,
                 bands={"bass": .6, "mid": .3, "treble": .1})
        self.assertNotIn("layered", forbidden(atoms(f)))
    def test_no_identity_and_residue_bounds(self):
        r = infer(base())
        self.assertEqual(r["identity_claims"], 0)
        self.assertTrue(0 <= r["unknown_residue"] <= 1)

if __name__ == "__main__":
    unittest.main()

"""Unit tests: ministries, CFAR arithmetic, schema, invariances,
freeze discipline. Run: python3 -m pytest tests/ -q  (or unittest)."""
import json, os, sys, unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from cfar_ledger import analyze, DEFAULT_PARAMS, generator as G
from cfar_ledger.ledger import os_cfar_alpha, ca_cfar_alpha, cfar_alarms
from cfar_ledger.ministries import (slice_spectrogram,
                                    per_band_slice_energies, picture_rows,
                                    formant_track, nucleus_candidates, SR)

HERE = os.path.join(os.path.dirname(__file__), '..')


class TestMinistries(unittest.TestCase):
    def test_per_band_shape_and_power_domain(self):
        rng = np.random.default_rng(0)
        x = rng.standard_normal(SR * 2) * 0.1
        power, freqs = slice_spectrogram(x)
        bp = per_band_slice_energies(power, freqs)
        self.assertEqual(bp.shape, (64, 8))  # 31.25 ms slices
        self.assertTrue((bp >= 0).all())
        pic = picture_rows(power, freqs)
        self.assertEqual(pic.shape, (8, 64))  # 0.25 s x 64 log bins

    def test_formant_and_nucleus_on_voice(self):
        rng = np.random.default_rng(2)
        x, gt = G.scene_linguistics(rng, mismatch=False)
        power, freqs = slice_spectrogram(x)
        ft = formant_track(power, freqs)
        self.assertTrue((ft['f1'] > 0).all())
        bp = per_band_slice_energies(power, freqs)
        nuc, _ = nucleus_candidates(bp, prom_db=4.5)
        self.assertGreaterEqual(len(nuc), 2)


class TestCFAR(unittest.TestCase):
    def test_alpha_monotonic_in_pfa(self):
        self.assertGreater(os_cfar_alpha(32, 24, 1e-5),
                           os_cfar_alpha(32, 24, 1e-3))
        self.assertGreater(ca_cfar_alpha(32, 1e-5), ca_cfar_alpha(32, 1e-3))

    def test_empirical_pfa_on_exponential_noise(self):
        rng = np.random.default_rng(1)
        # exponential power cells, the CFAR design assumption
        bp = rng.exponential(1.0, size=(4000, 8))
        alarms, _, alpha = cfar_alarms(bp, dict(DEFAULT_PARAMS, pfa=1e-3))
        rate = alarms.mean()
        self.assertGreater(rate, 0.0002)
        self.assertLess(rate, 0.005)


class TestLedger(unittest.TestCase):
    def test_schema_and_energy_identity(self):
        rng = np.random.default_rng(3)
        x, gt = G.scene_mix(rng, 2)
        r = analyze(x)
        self.assertEqual(r['schema'], 'cfar-ledger-shadow/1')
        self.assertEqual(r['label_kind'], 'INFERRED')
        self.assertLess(r['energy_identity_error'], 0.05)
        for e in r['events']:
            self.assertLessEqual(sum(e['assignment'].values()), 1.0001)
        self.assertNotIn('texture', json.dumps(r).lower().replace(
            'no whole-clip texture', ''))

    def test_gain_invariance(self):
        rng = np.random.default_rng(4)
        x, gt = G.scene_mix(rng, 2)
        r1 = analyze(x)
        r2 = analyze(x * 4.0)
        r3 = analyze(x * 0.25)
        self.assertEqual(r1['count'], r2['count'])
        self.assertEqual(r1['count'], r3['count'])

    def test_silence_no_streams_no_events(self):
        r = analyze(np.random.default_rng(0).standard_normal(SR * 4) * 1e-4)
        self.assertEqual(r['count'], 0)
        self.assertEqual(len(r['events']), 0)

    def test_mono_cancellation_flagged(self):
        rng = np.random.default_rng(5)
        x, gt = G.scene_mix(rng, 1)
        r = analyze(np.stack([x, -x], axis=1))
        self.assertTrue(r['mono_cancellation'])
        self.assertLess(r['count_confidence'], 0.6)

    def test_shuffled_slices_flagged(self):
        rng = np.random.default_rng(6)
        x, gt = G.scene_mix(rng, 2)
        n = (len(x) // 500) * 500
        chunks = x[:n].reshape(-1, 500)
        xs = np.concatenate([chunks[rng.permutation(len(chunks))].ravel(),
                             x[n:]])
        r = analyze(xs)
        self.assertIn('slice_discontinuity_shuffled_or_edited',
                      r['unknown_reasons'])

    def test_single_harmonic_one_stream(self):
        rng = np.random.default_rng(7)
        x, gt = G.scene_special(rng, 'single_harmonic')
        self.assertEqual(analyze(x)['count'], 1)

    def test_octave_pair_two_or_unknown(self):
        rng = np.random.default_rng(8)
        x, gt = G.scene_special(rng, 'octave_pair')
        r = analyze(x)
        self.assertTrue(r['count'] == 2 or
                        'octave_pair_ambiguity' in r['unknown_reasons'])

    def test_crossing_distinct_vs_identical(self):
        rng = np.random.default_rng(9)
        xd, _ = G.scene_crossing(rng, 'distinct')
        xi, _ = G.scene_crossing(rng, 'identical')
        # at least the duplicate/unidentifiable machinery must not crash
        self.assertIn('crossing', analyze(xd))
        self.assertIn('crossing', analyze(xi))


class TestFreezeDiscipline(unittest.TestCase):
    def test_0b_refuses_overwrite_if_result_exists(self):
        # structural check only; does not run 0b
        src = open(os.path.join(HERE, 'run_stage.py')).read()
        self.assertIn('REFUSING', src)
        self.assertIn('seed derived from freeze hash', src)


if __name__ == '__main__':
    unittest.main()


class TestResidualPlane(unittest.TestCase):
    def test_resid_cells_and_shares_bounded(self):
        rng = np.random.default_rng(11)
        x, gt = G.scene_mix(rng, 3)
        r = analyze(x, params=dict(DEFAULT_PARAMS, resid_weight=6.0,
                                   overclaim_weight=3.0))
        harm = [c for c in r['candidate_pool'] if c['kind'] == 'harmonic']
        self.assertTrue(harm)
        for c in harm:
            self.assertEqual(len(c['existence_features']), 39)
            self.assertTrue(c['resid_cells'])
            self.assertGreaterEqual(c['resid_unique_frac'], 0.0)
            self.assertLessEqual(c['resid_unique_frac'], 1.0)
            self.assertGreaterEqual(c['resid_missing_frac'], 0.0)
            self.assertLessEqual(c['resid_missing_frac'], 1.0)
        self.assertGreaterEqual(
            r['posterior']['resid_explained_share_map'], 0.0)
        self.assertLessEqual(
            r['posterior']['resid_explained_share_map'], 1.0)
        self.assertGreaterEqual(
            r['posterior']['resid_overclaim_share_map'], 0.0)

    def test_silence_resid_total_zero(self):
        r = analyze(np.random.default_rng(0).standard_normal(SR * 4) * 1e-4)
        self.assertEqual(r['posterior']['resid_total'], 0.0)
        self.assertEqual(r['count'], 0)

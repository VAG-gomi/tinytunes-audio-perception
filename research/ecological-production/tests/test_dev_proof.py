import sys, pathlib, unittest
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import dev_proof as d
class T(unittest.TestCase):
    def test_features_finite(self):
        sr = d.SR; t = np.arange(sr) / sr
        for x in [np.sin(2*np.pi*440*t)*0.5, np.random.default_rng(1).normal(0,0.1,sr), np.zeros(sr)]:
            f, tau = d.production_feat(x)
            self.assertTrue(np.all(np.isfinite(f))); self.assertGreater(tau, 0)
            self.assertTrue(np.all(np.isfinite(d.baseline_feat(x))))
    def test_logreg_learns(self):
        rng = np.random.default_rng(2)
        X = np.vstack([rng.normal(-2,0.3,(20,3)), rng.normal(2,0.3,(20,3))])
        y = np.array(["a"]*20+["b"]*20)
        m = d.LogReg().fit(X, y, ["a","b"])
        self.assertGreater((np.array(["a","b"])[m.predict_proba(X).argmax(1)]==y).mean(), 0.95)
if __name__ == "__main__": unittest.main()

class T2(unittest.TestCase):
    def test_new_feats_finite(self):
        import dev_iter as it
        sr = d.SR; t = np.arange(sr) / sr
        for x in [np.sin(2*np.pi*220*t)*np.exp(-3*t), np.random.default_rng(3).normal(0,0.1,sr), np.zeros(sr)]:
            f, dims = it.new_feats(x)
            self.assertEqual(len(f), 37); self.assertTrue(np.all(np.isfinite(f)))

class T3(unittest.TestCase):
    def test_grouped_folds_no_uploader_split(self):
        import dev_enlarged as e
        recs = [{"uploader": f"u{i//3}", "cell": "c" + str(i % 2)}
                for i in range(60)]
        fold = e.grouped_folds(recs, 0)
        seen = {}
        for r, f in zip(recs, fold):
            self.assertEqual(seen.setdefault(r["uploader"], f), f)
    def test_enlarged_quotas(self):
        import select_enlarged_dev as s
        self.assertTrue(all(sum(q.values()) == 30 for q in s.DEVQ.values()))
        self.assertTrue(all(sum(q.values()) == 6 for q in s.RESQ.values()))
        self.assertTrue(all(sum(q.values()) in (30, 40)
                            for q in s.EXAMQ.values()))

#!/usr/bin/env python3
"""Synthetic edge-case equivalence: fast_verify vs frozen verify.
No real pool/draw material. Run: python3 test_fast_verify.py"""
import importlib.util
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
TM = HERE.parent.parent
sys.path.insert(0, str(HERE))
import fast_verify as fv


def loadmod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fv3 = loadmod("fv3", TM / "frozen_scripts/fingerprint_v3.py")
fp = loadmod("fp", TM / "frozen_scripts/fingerprint.py")
rng = np.random.default_rng(7)
SR = 16000
t = np.arange(6 * SR) / SR
base = (0.3 * np.sin(2 * np.pi * 220 * t) *
        (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)) +
        0.05 * rng.standard_normal(len(t)))
cases = {
    "identical": (base, base.copy()),
    "gain_polarity": (base, -0.25 * base),
    "crop": (base, base[SR:5 * SR]),
    "distinct": (base, 0.3 * np.sin(2 * np.pi * 331 * t) +
                 0.05 * rng.standard_normal(len(t))),
    "silence_vs_base": (np.zeros(3 * SR), base),
    "silence_vs_silence": (np.zeros(3 * SR), np.zeros(2 * SR)),
    "short_both": (base[:8000], base[:8000].copy()),
    "short_vs_long": (base[:8000], base),
    "one_second": (base[:SR], base[:SR].copy()),
    "periodic": (0.4 * np.sin(2 * np.pi * 110 * t),
                 0.4 * np.sin(2 * np.pi * 110 * t + 0.3)),
}
# Landmarks + IDF from the synthetic clips themselves.
lms = {}
for name, (x, y) in cases.items():
    lms[name] = (fp.landmarks(x, SR), fp.landmarks(y, SR))
corpus = [lm for pair in lms.values() for lm in pair]
idf, n = fv3.idf_table(corpus)
vocab = {tok: i for i, tok in enumerate(sorted(idf))}
weights = np.array([idf[tok] for tok in sorted(idf)])
unseen = np.log(n + 1)

failures = 0
for name, (x, y) in cases.items():
    lm_x, lm_y = lms[name]
    frozen = fv3.verify(x, y, lm_x, lm_y, idf, n)
    fa = fv.ClipFeatures.from_audio(
        x, fv.build_compact(lm_x, vocab, weights, unseen))
    fb = fv.ClipFeatures.from_audio(
        y, fv.build_compact(lm_y, vocab, weights, unseen))
    fast = fv.verify_fast(fa, fb)
    diffs = {f: abs(fast[f] - frozen[f]) for f in
             ("wave", "spec_centered", "envelope", "weighted",
              "coverage")}
    # Guard-flagged rows are recomputed with frozen verify before
    # disposition, so a flagged degenerate case is acceptable here
    # only if the verdict already agrees.
    ok = (fast["verdict"] == frozen["verdict"] and
          (max(diffs.values()) < 1e-9 or fast["guard"]))
    print(name, "OK" if ok else "FAIL", frozen["verdict"],
          fast["verdict"], "maxdiff", max(diffs.values()),
          "guard", fast["guard"], fast["guard_reasons"])
    failures += 0 if ok else 1
print("FAILURES", failures)
sys.exit(1 if failures else 0)

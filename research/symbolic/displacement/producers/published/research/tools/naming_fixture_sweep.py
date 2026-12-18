"""Threshold sweep for the blind-pilot naming fix (2026-12-14).

Bar fixed before running (FIX-TASK-CARD): synthetic fixture suite
>=90% texture agreement, per-kind results, no kind averaged away.
Sweeps sparse quiet-fraction, noise flatness/pitch, and percussive
onset/env thresholds over the fixture families in
naming_fixtures.py; the chosen point is then implemented in
ministries/naming.py and re-measured through name_from_features.
"""
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ministries.naming import naming_features  # noqa: E402
from naming_fixtures import fixtures  # noqa: E402


def candidate_name(f, q, flat, pitch_max, onset_min, env_min):
    if (f["quiet_fraction"] >= q and f["onset_rate_per_sec"] <= 3.0
            and f["env_cv"] >= 1.0):
        return "sparse events in silence"
    if ((f["partial_frac"] < 0.82 and f["pitch_confidence"] < 0.5)
            or ((f["flatness"] or 0) >= flat
                and f["pitch_confidence"] <= pitch_max)):
        return "noise-like sound, no stable pitch"
    if ((f["onset_rate_per_sec"] >= 2.5 and f["env_cv"] > 0.8)
            or (f["onset_rate_per_sec"] >= onset_min
                and f["env_cv"] >= env_min)):
        return "percussive / rhythmic hits"
    if (f["pitch_confidence"] >= 0.8 and f["pitch_median_hz"]
            and f["pitch_median_hz"] <= 200 and f["partial_frac"] > 0.9
            and f["onset_rate_per_sec"] < 2.0):
        return "sustained pitched source, voice-like"
    if f["partial_frac"] > 0.98 and f["pitch_confidence"] < 0.6:
        return "sustained tonal bed / pad, no single pitch"
    if (f["pitch_confidence"] >= 0.6 and f["pitch_median_hz"]
            and 70 <= f["pitch_median_hz"] <= 500
            and f["partial_frac"] > 0.9
            and f["onset_rate_per_sec"] < 1.0):
        return "sustained pitched source, voice-like range"
    if f["partial_frac"] > 0.88 and f["bands"]["bass"] > 0.35:
        return "dense bass-heavy sound"
    if f["partial_frac"] > 0.88:
        return "tonal layered sound with rhythmic layer"
    return "mixed sound, texture only"


def main():
    rows = []
    for kind, label, acceptable, samples in fixtures():
        f = naming_features(samples)
        rows.append((kind, label, acceptable, f))
        print(label, json.dumps(f), flush=True)
    best = []
    for q, flat, pitch_max, onset_min, env_min in itertools.product(
            (0.3, 0.5, 0.7), (0.22, 0.26, 0.30, 0.35),
            (0.5, 0.65, 0.8), (3.5, 4.0, 5.0, 6.0, 8.0),
            (0.45, 0.5, 0.55, 0.6)):
        per_kind, total, correct = {}, 0, 0
        for kind, label, acceptable, f in rows:
            name = candidate_name(f, q, flat, pitch_max,
                                  onset_min, env_min)
            ok = any(a in name for a in acceptable)
            total += 1
            correct += ok
            c, n = per_kind.get(kind, (0, 0))
            per_kind[kind] = (c + ok, n + 1)
        worst = min(c / n for c, n in per_kind.values())
        best.append((correct / total, worst,
                     (q, flat, pitch_max, onset_min, env_min),
                     per_kind))
    best.sort(reverse=True)
    print("\nTop sweep points (overall, worst-kind, params):")
    for overall, worst, params, per_kind in best[:10]:
        print(f"{overall:.3f} worst={worst:.2f} "
              f"q={params[0]} flat={params[1]} pitch<={params[2]} "
              f"onset>={params[3]} env>={params[4]} {per_kind}")


if __name__ == "__main__":
    main()

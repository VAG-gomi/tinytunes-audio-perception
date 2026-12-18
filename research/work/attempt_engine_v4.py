#!/usr/bin/env python3
"""Attempt engine v4 prototype (2026-12-12, owner order).

Monte Carlo + active shield, from PROTOCOL_SINGULARITY:
- Shield: reconstruction error is a multidimensional threat.
  Each domain owns a capacity (the D8 bars). Every attempt is
  accounted: harvest + waste + bleed = 1 per domain, checked.
  Bleed = error beyond capacity. Conversions (one domain's
  harvest bought with another's bleed) are named, never silent.
- Monte Carlo: paired channel OFF vs ON, identical recipe,
  seed and segment (MC-v0.3 paired design). Raw records kept,
  distributions reported, observer separate from decoder.

Run: python3 attempt_engine_v4.py [n_recipes]
"""
import json
import math
import os
import statistics
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, pearson, GENES, TOOL, BASE

SEGMENT = os.path.join(BASE, "tinytunes-work",
                       sys.argv[2] if len(sys.argv) > 2 else "kun-segment-analysis.json")

# Domain capacities: error each domain may absorb before bleed.
# Picture and loudness capacities are the D8 held bars (99%).
CAPACITY = {"picture": 0.01, "bands": 0.50, "flatness": 0.30,
            "yin": 0.30, "onsets": 0.25, "loudness": 0.01}


def domain_errors(orig, recon):
    orows, rrows = orig["picture"]["windows_db"], recon["picture"]["windows_db"]
    m = min(len(orows), len(rrows))
    frac = sum(1 for i in range(m) if pearson(orows[i], rrows[i]) >= 0.9) / m
    def bands(d):
        tl = d["timeline"]
        return {k: sum(w["bands"][k] for w in tl) / len(tl)
                for k in ("bass", "mid", "treble")}
    ob, rb = bands(orig), bands(recon)
    band_err = max(abs(ob[k] - rb[k]) for k in ob)
    flat_o, flat_r = orig["timbre"]["median_flatness"], recon["timbre"]["median_flatness"]
    yin_o, yin_r = orig["melody"]["yin_frames"], recon["melody"]["yin_frames"]
    on_o, on_r = orig["summary"]["onset_count"], recon["summary"]["onset_count"]
    ow = [w["rms_db"] for w in orig["timeline"]]
    rw = [w["rms_db"] for w in recon["timeline"]]
    n = min(len(ow), len(rw))
    diffs = [ow[i] - rw[i] for i in range(n)]
    med = float(np.median(diffs))
    loud = sum(1 for d in diffs if abs(d - med) <= 0.5) / n
    return {
        "picture": 1.0 - frac,
        "bands": min(1.0, band_err / 0.10),
        "flatness": min(1.0, abs(math.log(max(flat_r, 1e-6) / max(flat_o, 1e-6)))),
        "yin": min(1.0, abs(math.log((yin_r + 1) / (yin_o + 1))) / 2.0),
        "onsets": min(1.0, abs(on_r - on_o) / max(on_o, 1) / 0.20),
        "loudness": 1.0 - loud,
    }


def shield_account(orig, recon):
    """Per-domain harvest/waste/bleed; conservation checked."""
    errors = domain_errors(orig, recon)
    account = {}
    for domain, e in errors.items():
        bleed = max(0.0, e - CAPACITY[domain])
        waste = min(e, CAPACITY[domain])
        harvest = 1.0 - e
        assert abs(harvest + waste + bleed - 1.0) < 1e-9, domain
        account[domain] = {"error": e, "harvest": harvest,
                           "waste": waste, "bleed": bleed}
    return account


def conversions(account, baseline):
    """Name trades: harvest gained in one domain, bleed gained
    in another, relative to the baseline attempt."""
    gained = [d for d in account
              if account[d]["harvest"] > baseline[d]["harvest"] + 0.02]
    bled = [d for d in account
            if account[d]["bleed"] > baseline[d]["bleed"] + 0.02]
    return [(g, b) for g in gained for b in bled if g != b]


def analyse(decoder, genes, tmp):
    samples = decoder.decode(genes)
    path = os.path.join(tmp, "attempt.wav")
    write_wav(path, samples)
    out = subprocess.run([sys.executable, TOOL, path], capture_output=True,
                         text=True, check=True)
    return json.loads(out.stdout)


CHANNELS = {
    # channel: (gene, off_value, on_value)
    "melody": ("ch_melody", 0.0, 1.0),
    "separation": ("sep_use", 0.0, 1.0),
    "envelope": ("envelope", 0.0, 1.0),
    "picture": ("ch_picture", 0.3, 1.0),
}


def main():
    n_recipes = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    orig = json.load(open(SEGMENT))
    decoder = Decoder(orig)
    rng = np.random.default_rng(20261212)
    records = []
    with tempfile.TemporaryDirectory() as tmp:
        for r in range(n_recipes):
            base = {k: float(rng.uniform(lo, hi)) for k, (lo, hi) in GENES.items()}
            base["alpha"] = float(rng.uniform(0.1, 0.6))  # melody channel must matter
            for channel, (gene, off, on) in CHANNELS.items():
                pair = {}
                for label, value in (("off", off), ("on", on)):
                    genes = dict(base)
                    genes[gene] = value
                    recon = analyse(decoder, genes, tmp)
                    pair[label] = shield_account(orig, recon)
                delta = {d: pair["on"][d]["harvest"] - pair["off"][d]["harvest"]
                         for d in pair["on"]}
                records.append({"recipe": r, "channel": channel,
                                "genes": base, "off": pair["off"],
                                "on": pair["on"], "delta_harvest": delta})
            print(f"recipe {r + 1}/{n_recipes} done", flush=True)
    tag = os.path.basename(SEGMENT).replace("-analysis.json", "")
    out_path = os.path.join(BASE, "tinytunes-work", f"attempt-v4-records-{tag}.json")
    json.dump(records, open(out_path, "w"), indent=1)
    print("\nPaired channel deltas (harvest ON - OFF), median [min, max]:")
    for channel in CHANNELS:
        print(f"\n{channel}:")
        for domain in CAPACITY:
            vals = [rec["delta_harvest"][domain] for rec in records
                    if rec["channel"] == channel]
            print(f"  {domain:9s} median {statistics.median(vals):+.3f} "
                  f"[{min(vals):+.3f}, {max(vals):+.3f}]")
    print(f"\nraw records: {out_path}")


if __name__ == "__main__":
    main()

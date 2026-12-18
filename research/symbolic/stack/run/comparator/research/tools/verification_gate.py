#!/usr/bin/env python3
"""The verification gate, computed whole.

Compares an original analysis with a reconstruction analysis (both
from the current tool) against the D8 bars as RULED by the owner
2026-12-11 (TinyTunes-D8-gate-rulings-2026-12-11.md).

Bars:
  1. Loudness: per-window RMS within +-0.5 dB in >=99% of windows
     (after removing the decoder's global gain).
  2. Sections: identical boundaries and labels, final end allowed
     to differ by up to one window (0.25 s); arc changes within
     0.1 dB.
  3. Bands: average bass/mid/treble shares within 0.05 each.
  4. Picture: per-window row correlation >=0.9 in >=99% of rows
     (held, not lowered to fit the decoder).
  5. Onsets: count within 5% and >=95% of reconstruction beats
     within 0.25 s of an original beat; 0 against 0 passes.
  6. Tempo: same tempo, or the same unknown.
Naming (two-level) and the owner's ear (final bar) are not
computed here.

Usage: python3 verification_gate.py <original.json> <recon.json> <gain_db>
where gain_db is the decoder's global gain (negative), removed from
the reconstruction's loudness before comparing.
"""
import json
import math
import sys


def pearson(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db) if da > 0 and db > 0 else 0.0


def gate(orig_path, recon_path, gain_db):
    orig = json.load(open(orig_path))
    recon = json.load(open(recon_path))
    results = []

    # 1. Loudness per window.
    ow = [w["rms_db"] for w in orig["timeline"]]
    rw = [w["rms_db"] - gain_db for w in recon["timeline"]]
    n = min(len(ow), len(rw))
    within = sum(1 for i in range(n) if abs(ow[i] - rw[i]) <= 0.5)
    pct = 100.0 * within / n
    results.append(("Loudness", pct >= 99.0,
                    f"{within}/{n} windows within 0.5 dB ({pct:.1f}%, bar 99%)"))

    # 2. Sections identical (final end within one window, D8 ruling
    # 2026-12-11); arc changes within 0.1 dB.
    osec = [(s["start_sec"], s["end_sec"], s["label"]) for s in orig["sections"]]
    rsec = [(s["start_sec"], s["end_sec"], s["label"]) for s in recon["sections"]]
    same_sections = len(osec) == len(rsec) and all(
        o[0] == r[0] and o[2] == r[2]
        and (o[1] == r[1] or (i == len(osec) - 1 and abs(o[1] - r[1]) <= 0.25))
        for i, (o, r) in enumerate(zip(osec, rsec)))
    arc_ok = True
    arc_detail = "arc changes n/a"
    if len(orig["arc"]) == len(recon["arc"]):
        diffs = []
        for o, r in zip(orig["arc"], recon["arc"]):
            if o["change_db"] is not None and r["change_db"] is not None:
                diffs.append(abs(o["change_db"] - r["change_db"]))
        arc_ok = all(d <= 0.1 for d in diffs)
        arc_detail = f"max arc-change difference {max(diffs):.2f} dB (bar 0.1)" if diffs else "no arc changes"
    results.append(("Sections", same_sections and arc_ok,
                    f"{len(osec)} vs {len(rsec)} sections, boundaries "
                    f"{'identical' if same_sections else 'DIFFER'}; {arc_detail}"))

    # 3. Bands within 0.05 per share (mean over all windows, as recorded).
    def avg_bands(data):
        tl = data["timeline"]
        return {k: sum(w["bands"][k] for w in tl) / len(tl)
                for k in ("bass", "mid", "treble")}
    ob, rb = avg_bands(orig), avg_bands(recon)
    band_diffs = {k: abs(ob[k] - rb[k]) for k in ob}
    results.append(("Bands", all(d <= 0.05 for d in band_diffs.values()),
                    "original " + "/".join(f"{ob[k]:.3f}" for k in ("bass", "mid", "treble"))
                    + " vs reconstruction " + "/".join(f"{rb[k]:.3f}" for k in ("bass", "mid", "treble"))
                    + " (bar 0.05 per share)"))

    # 4. Picture rows correlation >= 0.9 in >=99% of rows.
    orows = orig["picture"]["windows_db"]
    rrows = recon["picture"]["windows_db"]
    m = min(len(orows), len(rrows))
    good = sum(1 for i in range(m) if pearson(orows[i], rrows[i]) >= 0.9)
    pct = 100.0 * good / m
    results.append(("Picture", pct >= 99.0,
                    f"{good}/{m} rows correlate >=0.9 ({pct:.1f}%, bar 99%)"))

    # 5. Onsets: count within 5%, >=95% of recon beats within 0.25 s.
    # 0 against 0 passes (D8 ruling 2026-12-11, same-unknown logic).
    obeats, rbeats = orig["beats_sec"], recon["beats_sec"]
    count_ok = abs(len(rbeats) - len(obeats)) <= 0.05 * len(obeats)
    matched = sum(1 for t in rbeats if any(abs(t - o) <= 0.25 for o in obeats))
    mpct = 100.0 * matched / len(rbeats) if rbeats else 100.0
    results.append(("Onsets", count_ok and mpct >= 95.0,
                    f"{len(obeats)} vs {len(rbeats)} onsets; {matched}/{len(rbeats)} "
                    f"beats within 0.25 s ({mpct:.1f}%, bars 5% and 95%)"))

    # 6. Tempo same or same unknown.
    ot = orig["summary"]["estimated_tempo_bpm"]
    rt = recon["summary"]["estimated_tempo_bpm"]
    results.append(("Tempo", ot == rt, f"original {ot} BPM, reconstruction {rt} BPM"))

    return results


if __name__ == "__main__":
    orig_path, recon_path, gain = sys.argv[1], sys.argv[2], float(sys.argv[3])
    results = gate(orig_path, recon_path, gain)
    passed = 0
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name:9s} {detail}")
        passed += ok
    print(f"MEASURABLE BARS: {passed}/{len(results)}")

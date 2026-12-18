"""Compare the tool's analysis of the original Kun with its analysis of
the SPREAD-DENSE05-decoder reconstruction (workspace experiment, NOT part of
the repo). Same method as compare_spread.py (the spread round-trip
comparison): summary, per-window loudness, bands, sections, arc,
onset matching, picture shape, unknowns — with the spread
reconstruction's own global normalisation gain removed.

The spread reconstruction was normalised by -3.79 dB globally, so
absolute loudness and picture levels are compared after removing
that gain.

Run: python3 compare_spread_dense05.py
"""

import json
import math
from collections import Counter

GAIN_DB = -4.55  # global normalisation of the spread-dense05 reconstruction

ORIG = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
RECON = "/home/hatch/workspace/your_files/kun-reconstruction-spread-dense05-tinytunes-analysis.json"


def mean(values):
    return sum(values) / len(values) if values else float("nan")


def pearson(xs, ys):
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else float("nan")


def main():
    o = json.load(open(ORIG))
    r = json.load(open(RECON))
    osum, rsum = o["summary"], r["summary"]
    print("== summary ==")
    print(f"duration: original {o['source']['duration_sec']} s, recon {r['source']['duration_sec']} s")
    print(f"average RMS: original {osum['average_rms_db']} dB, recon {rsum['average_rms_db']} dB "
          f"(recon minus gain {rsum['average_rms_db'] - GAIN_DB:.2f} dB; gap {rsum['average_rms_db'] - GAIN_DB - osum['average_rms_db']:+.2f} dB)")
    print(f"peak RMS: original {osum['peak_rms_db']} dB, recon {rsum['peak_rms_db']} dB "
          f"(recon minus gain {rsum['peak_rms_db'] - GAIN_DB:.2f} dB; gap {rsum['peak_rms_db'] - GAIN_DB - osum['peak_rms_db']:+.2f} dB)")
    print(f"dynamic range: original {osum['dynamic_range_db']} dB, recon {rsum['dynamic_range_db']} dB")
    print(f"tempo: original {osum['estimated_tempo_bpm']} BPM {osum['tempo_window_sec']}, "
          f"recon {rsum['estimated_tempo_bpm']} BPM {rsum['tempo_window_sec']}")
    print(f"onsets: original {osum['onset_count']}, recon {rsum['onset_count']}")

    odbs = [f["rms_db"] for f in o["timeline"]]
    rdbs = [f["rms_db"] for f in r["timeline"]]
    errs = [abs((rb - GAIN_DB) - ob) for ob, rb in zip(odbs, rdbs)]
    print(f"\n== loudness per window (gain removed) ==")
    print(f"mean |error| {mean(errs):.2f} dB, max |error| {max(errs):.2f} dB")
    print(f"windows within 0.5 dB: {sum(1 for e in errs if e <= 0.5)} of {len(errs)}")
    print(f"windows within 1.0 dB: {sum(1 for e in errs if e <= 1.0)} of {len(errs)}")

    def avg_bands(frames):
        return {k: round(mean([f["bands"][k] for f in frames]), 3) for k in ("bass", "mid", "treble")}
    print(f"\n== average bands ==")
    print(f"original {avg_bands(o['timeline'])}")
    print(f"recon    {avg_bands(r['timeline'])}")

    print(f"\n== sections ==")
    print("original:")
    for s in o["sections"]:
        print(f"  {s['label']:6s} {s['start_sec']:7.1f} - {s['end_sec']:7.1f}")
    print("recon:")
    for s in r["sections"]:
        print(f"  {s['label']:6s} {s['start_sec']:7.1f} - {s['end_sec']:7.1f}")

    print(f"\n== arc change_db (original vs recon) ==")
    for a, b in zip(o["arc"], r["arc"]):
        print(f"  part {a['index']} {a['label']:6s}: {a['change_db']} vs {b['change_db']}")

    obeats = o["beats_sec"]
    rbeats = r["beats_sec"]
    matched = 0
    for rb in rbeats:
        if any(abs(rb - ob) <= 0.25 for ob in obeats):
            matched += 1
    print(f"\n== onsets ==")
    print(f"recon beats within 0.25 s of an original beat: {matched} of {len(rbeats)}")
    ogaps = [round(b - a, 3) for a, b in zip(obeats, obeats[1:])]
    rgaps = [round(b - a, 3) for a, b in zip(rbeats, rbeats[1:])]
    print(f"original gaps: median {sorted(ogaps)[len(ogaps)//2]} s, near floor (<=0.45) {sum(1 for g in ogaps if g <= 0.45)} of {len(ogaps)}")
    if rgaps:
        print(f"recon gaps:    median {sorted(rgaps)[len(rgaps)//2]} s, near floor (<=0.45) {sum(1 for g in rgaps if g <= 0.45)} of {len(rgaps)}")
    else:
        print("recon gaps:    none (0 onsets)")

    opic = o["picture"]["windows_db"]
    rpic = r["picture"]["windows_db"]
    corrs, diffs = [], []
    for orow, rrow in zip(opic, rpic):
        corrs.append(pearson(orow, rrow))
        diffs.extend(abs((rb - GAIN_DB) - ob) for ob, rb in zip(orow, rrow))
    print(f"\n== picture shape (gain removed) ==")
    finite = [c for c in corrs if c == c]  # drop nan (flat silent rows)
    print(f"mean per-row Pearson correlation: {mean(finite):.3f} (over {len(finite)} non-flat rows)")
    print(f"rows with correlation >= 0.9: {sum(1 for c in corrs if c >= 0.9)} of {len(corrs)}")
    print(f"rows with correlation >= 0.8: {sum(1 for c in corrs if c >= 0.8)} of {len(corrs)}")
    print(f"mean |dB difference| per bin: {mean(diffs):.2f} dB, max {max(diffs):.2f} dB")

    print(f"\n== unknowns ==")
    print(f"original timeline Y: {len(o['unknowns_timeline'])}, recon timeline Y: {len(r['unknowns_timeline'])}")
    oc = Counter(k for e in o["unknowns_timeline"] for k in e["unknowns"])
    rc = Counter(k for e in r["unknowns_timeline"] for k in e["unknowns"])
    print(f"original kinds: {dict(oc)}")
    print(f"recon kinds:    {dict(rc)}")
    print(f"recon tempo unknown: {[u for u in r['unknowns'] if u['topic'] == 'tempo'][0]['what']}")
    print(f"recon fast_beats: {[u for u in r['unknowns'] if u['topic'] == 'fast_beats'][0]['evidence']}")


if __name__ == "__main__":
    main()

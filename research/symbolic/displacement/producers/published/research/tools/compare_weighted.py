"""Compare one weighted reconstruction against the original Kun analysis.

Usage: python3 compare_weighted.py <recon_analysis.json> <gain_db>
Prints the same measures as compare_reconstruction.py: loudness,
bands, sections, arc, onsets, picture shape, unknowns.
"""

import json
import math
import sys

ORIG = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"


def corr(a: list[float], b: list[float]) -> float:
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((x - mb) ** 2 for x in b)
    if va == 0.0 or vb == 0.0:
        return float("nan")
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def main(recon_path: str, gain_db: float) -> None:
    o = json.load(open(ORIG))
    r = json.load(open(recon_path))
    osum, rsum = o["summary"], r["summary"]
    print(f"== {recon_path} (gain {gain_db} dB) ==")
    print(f"duration: original {osum['average_rms_db']} / recon {rsum['average_rms_db']} "
          f"(recon minus gain {rsum['average_rms_db'] - gain_db:.2f}; gap {rsum['average_rms_db'] - gain_db - osum['average_rms_db']:+.2f} dB)")
    print(f"peak RMS: original {osum['peak_rms_db']}, recon {rsum['peak_rms_db']} "
          f"(recon minus gain {rsum['peak_rms_db'] - gain_db:.2f}; gap {rsum['peak_rms_db'] - gain_db - osum['peak_rms_db']:+.2f} dB)")
    print(f"dynamic range: original {osum['dynamic_range_db']}, recon {rsum['dynamic_range_db']}")
    print(f"tempo: original {osum['estimated_tempo_bpm']} BPM {osum['tempo_window_sec']}, "
          f"recon {rsum['estimated_tempo_bpm']} BPM {rsum['tempo_window_sec']}")
    print(f"onsets: original {osum['onset_count']}, recon {rsum['onset_count']}")

    oframes, rframes = o["timeline"], r["timeline"]
    errs = [abs((rf["rms_db"] - gain_db) - ofr["rms_db"]) for ofr, rf in zip(oframes, rframes)]
    print(f"loudness per window: mean |error| {sum(errs)/len(errs):.2f} dB, max {max(errs):.2f} dB, "
          f"within 0.5 dB: {sum(1 for e in errs if e <= 0.5)} of {len(errs)}")

    def avg_bands(frames):
        return {k: sum(f["bands"][k] for f in frames) / len(frames) for k in ("bass", "mid", "treble")}
    print(f"bands original { {k: round(v, 3) for k, v in avg_bands(oframes).items()} }")
    print(f"bands recon    { {k: round(v, 3) for k, v in avg_bands(rframes).items()} }")

    print("sections original:", [(s["label"], s["start_sec"], s["end_sec"]) for s in o["sections"]])
    print("sections recon:   ", [(s["label"], s["start_sec"], s["end_sec"]) for s in r["sections"]])

    oarc = {p["label"] + str(i): p.get("change_db") for i, p in enumerate(o["arc"])}
    rarc = {p["label"] + str(i): p.get("change_db") for i, p in enumerate(r["arc"])}
    print("arc change_db original vs recon:")
    for k in oarc:
        print(f"  {k}: {oarc[k]} vs {rarc[k]}")

    obeats, rbeats = o["beats_sec"], r["beats_sec"]
    near = sum(1 for b in rbeats if any(abs(b - ob) <= 0.25 for ob in obeats))
    print(f"recon beats within 0.25 s of an original beat: {near} of {len(rbeats)}")
    ogaps = [obeats[i+1] - obeats[i] for i in range(len(obeats) - 1)]
    rgaps = [rbeats[i+1] - rbeats[i] for i in range(len(rbeats) - 1)]
    print(f"original gaps: median {sorted(ogaps)[len(ogaps)//2]} s, near floor (<=0.45) {sum(1 for g in ogaps if g <= 0.45)} of {len(ogaps)}")
    if rgaps:
        print(f"recon gaps:    median {sorted(rgaps)[len(rgaps)//2]} s, near floor (<=0.45) {sum(1 for g in rgaps if g <= 0.45)} of {len(rgaps)}")

    ofreqs = o["picture"]["frequencies_hz"]
    orows, rrows = o["picture"]["windows_db"], r["picture"]["windows_db"]
    corrs = [corr(a, b) for a, b in zip(orows, rrows)]
    good = sum(1 for c in corrs if not math.isnan(c) and c >= 0.9)
    diffs = [abs((b - gain_db) - a) for a, b in zip([v for row in orows for v in row], [v for row in rrows for v in row])]
    print(f"picture: rows with correlation >= 0.9: {good} of {len(orows)}; "
          f"mean |dB diff| {sum(diffs)/len(diffs):.2f} dB, max {max(diffs):.2f} dB")

    print(f"unknowns: original timeline Y {len(o['unknowns_timeline'])}, recon Y {len(r['unknowns_timeline'])}")
    ok = {}
    for e in o["unknowns_timeline"]:
        for k in e["unknowns"]:
            ok[k] = ok.get(k, 0) + 1
    rk = {}
    for e in r["unknowns_timeline"]:
        for k in e["unknowns"]:
            rk[k] = rk.get(k, 0) + 1
    print(f"  original kinds {ok}, recon kinds {rk}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]))

"""Arc prototype — the parts told as a story, from data the tool already has.

The Arc is a post-processing of the timeline + sections: no new measurement,
no runtime cost. One part per section, each with what the tool measured
about it and how it changed from the part before. No musical names — the
labels (quiet/steady/peak) and all numbers are the tool's own.
"""
import json


def build_arc(data):
    frames = data["timeline"]
    parts = []
    for i, sec in enumerate(data["sections"]):
        seg = [f for f in frames if sec["start_sec"] <= f["start_sec"] < sec["end_sec"]]
        if not seg:
            seg = [f for f in frames if f["start_sec"] == sec["start_sec"]]
        mean_db = sum(f["rms_db"] for f in seg) / len(seg)
        peak_db = max(f["rms_db"] for f in seg)
        bands = {k: round(sum(f["bands"][k] for f in seg) / len(seg), 3)
                 for k in ("bass", "mid", "treble")}
        onsets = sum(1 for f in seg if f["onset"])
        dur = sec["end_sec"] - sec["start_sec"]
        part = {
            "index": i,
            "start_sec": sec["start_sec"],
            "end_sec": sec["end_sec"],
            "duration_sec": round(dur, 2),
            "label": sec["label"],
            "mean_rms_db": round(mean_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "bands": bands,
            "onset_count": onsets,
            "onsets_per_minute": round(onsets / (dur / 60.0), 1),
            "change_db": None,
            "bass_change": None,
        }
        if parts:
            prev = parts[-1]
            part["change_db"] = round(mean_db - prev["mean_rms_db"], 2)
            part["bass_change"] = round(bands["bass"] - prev["bands"]["bass"], 3)
        parts.append(part)
    return parts


def show(name, path):
    data = json.load(open(path))
    parts = build_arc(data)
    print(f"=== {name}: {len(parts)} parts ===")
    for p in parts:
        ch = f"{p['change_db']:+.1f} dB" if p["change_db"] is not None else "—"
        bc = f"{p['bass_change']:+.3f}" if p["bass_change"] is not None else "—"
        print(f"  {p['index']}: {p['start_sec']:6.1f}-{p['end_sec']:6.1f}s {p['label']:6s} "
              f"mean {p['mean_rms_db']:6.1f} dB peak {p['peak_rms_db']:6.1f} dB "
              f"bass {p['bands']['bass']:.2f} mid {p['bands']['mid']:.2f} "
              f"onsets {p['onset_count']:3d} ({p['onsets_per_minute']:5.1f}/min) "
              f"change {ch} bass {bc}")
    return parts


if __name__ == "__main__":
    kun = show("Kun Faya Kun", "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json")
    wor = show("Weight of Reason", "/home/hatch/workspace/your_files/weight-of-reason-tinytunes-analysis.json")
    # Checks against the deep-listening arc (2026-12-09).
    loudest = max(kun, key=lambda p: p["mean_rms_db"])
    print("Kun loudest part:", loudest["index"], f"({loudest['start_sec']}-{loudest['end_sec']}s) — deep listen said part 6 (344-453s)")
    dip = kun[4]
    print(f"Kun dip part 4: mean {dip['mean_rms_db']} dB, change {dip['change_db']} dB — deep listen said the dip at 339-344s")
    print(f"Kun bass part 3 -> part 4: {kun[2]['bands']['bass']} -> {kun[3]['bands']['bass']} (low end arrives in the body)")
    print("Weight of Reason parts:", [(p["label"], round(p["start_sec"], 1)) for p in wor])

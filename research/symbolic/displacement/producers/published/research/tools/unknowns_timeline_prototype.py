"""Unknowns timeline prototype — the owner's clue (2026-12-10).

The per-file Unknowns list only separates what the tool doesn't know.
The clue: name every unknown precisely, and report it per window —
a JSON stream parallel to the timeline, the way the timeline reports
loudness and bass every 0.25 s.

Per-window kinds (all from measurements the tool already has):
  silent: window at or below -60 dB, bands zeroed — content unknown there.
  tempo_unsupported: window outside the tempo window — the tempo number
      does not come from here (only discriminating when tempo is set).
  floor_gap: window holds a beat whose gap from the previous beat sits
      at the 0.40 s detector floor — a faster pulse may hide here.
  picture_edge: window whose picture peaks at the lowest or highest bin
      — energy at the picture's edge, content may extend beyond 50-8000 Hz.
Kinds that are true for every window (content, musical structure, stereo)
stay per-file: a per-window flag that never varies carries no information.
"""
import json
import math


def build_timeline(data):
    tl = data["timeline"]
    beats = data["beats_sec"]
    tempo_win = data["summary"].get("tempo_window_sec")
    pic = data["picture"]
    rows = pic["windows_db"]
    out = []
    # Beat gaps at the floor, attributed to the window holding the later beat.
    floor_windows = set()
    for i in range(1, len(beats)):
        if beats[i] - beats[i - 1] <= 0.41:
            floor_windows.add(min(int(beats[i] // 0.25), len(tl) - 1))
    for i, f in enumerate(tl):
        kinds = []
        if f["rms_db"] <= -60.0:
            kinds.append("silent")
        if tempo_win is not None and not (tempo_win[0] <= f["start_sec"] < tempo_win[1]):
            kinds.append("tempo_unsupported")
        if i in floor_windows:
            kinds.append("floor_gap")
        row = rows[i]
        peak_bin = row.index(max(row))
        if peak_bin == 0 or peak_bin == len(row) - 1:
            kinds.append("picture_edge")
        if kinds:
            out.append({"start_sec": f["start_sec"], "unknowns": kinds})
    return out, floor_windows


def show(name, path):
    data = json.load(open(path))
    timeline, floor_windows = build_timeline(data)
    tl = data["timeline"]
    print(f"=== {name}: {len(tl)} windows, {len(timeline)} carry an unknown ===")
    counts = {}
    for e in timeline:
        for k in e["unknowns"]:
            counts[k] = counts.get(k, 0) + 1
    print("  windows per kind:", counts)
    print("  windows with >= 1 unknown (Y):", len(timeline))
    print("  first 5 entries:", timeline[:5])
    print("  a floor_gap entry:", next((e for e in timeline if "floor_gap" in e["unknowns"]), None))
    print("  a silent entry:", next((e for e in timeline if "silent" in e["unknowns"]), None))
    print("  floor-gap windows:", len(floor_windows))


if __name__ == "__main__":
    show("Kun Faya Kun", "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json")
    show("Weight of Reason", "/home/hatch/workspace/your_files/weight-of-reason-tinytunes-analysis.json")

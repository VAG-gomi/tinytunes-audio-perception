"""Self-check prototype — the tool verifying its own output, before it is built in.

Each check is an invariant the correct output must satisfy, computed from
the output dict itself. Run on the saved Kun + Weight of Reason JSONs
(all must pass), then on deliberately broken copies (negative controls:
the old band defect, a nonzero silent window, a dropped timeline frame —
each must fail exactly the check that names it).
"""
import copy
import json


def check_output(d):
    tl = d["timeline"]
    dur = d["source"]["duration_sec"]
    checks = []

    def add(name, passed, detail):
        checks.append({"name": name, "passed": passed, "detail": detail})

    # 1. No band share may exceed all of the energy.
    mx = max(max(f["bands"].values()) for f in tl) if tl else 0.0
    mx_sum = max(sum(f["bands"].values()) for f in tl) if tl else 0.0
    add("bands_in_range",
        all(0.0 <= v <= 1.0 for f in tl for v in f["bands"].values()),
        f"max share {mx}, max sum {round(mx_sum, 4)}")

    # 2. Silent windows (at or below -60 dB) report 0/0/0.
    silent = [f for f in tl if f["rms_db"] <= -60.0]
    add("silent_windows_zero",
        all(f["bands"] == {"bass": 0.0, "mid": 0.0, "treble": 0.0} for f in silent),
        f"{len(silent)} silent windows")

    # 3. Timeline windows are contiguous from 0.0, tail under one window.
    ok = (not tl) or (tl[0]["start_sec"] == 0.0
                      and all(abs(tl[i]["start_sec"] - tl[i - 1]["end_sec"]) <= 0.001
                              for i in range(1, len(tl)))
                      and 0.0 <= dur - tl[-1]["end_sec"] < 0.25)
    add("timeline_complete", ok,
        f"{len(tl)} windows, last ends {tl[-1]['end_sec'] if tl else None}, duration {dur}")

    # 4. Beats lie inside the file, and onset flags match the beat list.
    beats = d["beats_sec"]
    flags = sum(1 for f in tl if f["onset"])
    add("onsets_in_range",
        all(0.0 <= b <= dur for b in beats) and flags == len(beats),
        f"{len(beats)} beats, {flags} onset flags")

    # 5. Sections cover the timeline contiguously, first to last frame.
    secs = d["sections"]
    ok = (not secs) or (secs[0]["start_sec"] == 0.0
                        and all(abs(secs[i]["start_sec"] - secs[i - 1]["end_sec"]) <= 0.001
                                for i in range(1, len(secs)))
                        and abs(secs[-1]["end_sec"] - tl[-1]["end_sec"]) <= 0.001)
    add("sections_cover_timeline", ok, f"{len(secs)} sections")

    # 6. The arc has one part per section, same times and labels.
    arc = d["arc"]
    add("arc_matches_sections",
        len(arc) == len(secs) and all(
            a["start_sec"] == s["start_sec"] and a["end_sec"] == s["end_sec"]
            and a["label"] == s["label"] for a, s in zip(arc, secs)),
        f"{len(arc)} arc parts, {len(secs)} sections")

    # 7. The picture has 64 frequencies, one row per window, dB in [-120, 0].
    pic = d["picture"]
    rows = pic["windows_db"]
    add("picture_shape",
        len(pic["frequencies_hz"]) == 64 and len(rows) == len(tl)
        and all(len(r) == 64 for r in rows)
        and all(-120.0 <= v <= 0.0 for r in rows for v in r),
        f"{len(pic['frequencies_hz'])} freqs, {len(rows)} rows")
    return checks


def show(name, data):
    print(f"=== {name} ===")
    for c in check_output(data):
        print(f"  {'PASS' if c['passed'] else 'FAIL'} {c['name']}: {c['detail']}")
    return all(c["passed"] for c in check_output(data))


if __name__ == "__main__":
    kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"))
    wor = json.load(open("/home/hatch/workspace/your_files/weight-of-reason-tinytunes-analysis.json"))
    print("Kun all pass:", show("Kun Faya Kun", kun))
    print("Weight of Reason all pass:", show("Weight of Reason", wor))

    print("=== Negative controls (must FAIL exactly the named check) ===")
    # The old defect: Kun's 470.0 s window (index 1880) reported bass 290.65.
    bad = copy.deepcopy(kun)
    bad["timeline"][1880]["bands"]["bass"] = 290.65
    show("Kun with bass 290.65 at 470.0s", bad)
    # A silent window reporting bands.
    bad2 = copy.deepcopy(kun)
    i = next(i for i, f in enumerate(bad2["timeline"]) if f["rms_db"] <= -60.0)
    bad2["timeline"][i]["bands"] = {"bass": 0.5, "mid": 0.5, "treble": 0.0}
    show("Kun with a nonzero silent window", bad2)
    # A dropped timeline frame.
    bad3 = copy.deepcopy(kun)
    del bad3["timeline"][100]
    show("Kun with timeline frame 100 deleted", bad3)

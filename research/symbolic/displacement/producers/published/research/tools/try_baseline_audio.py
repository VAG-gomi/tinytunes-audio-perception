"""What happens to the audio if the onset baseline is 1 slice / 0 slices (2026-12-10).

Owner order: "So 1s is what helped you to create current audio what
is you use the other 3 measurement of time to see how the audio comes."

The other 3 time measurements are the baselines from the earlier
experiment: 31.25 ms (1 slice), 1 ms (0 slices), 1 ns (0 slices).
The question is whether the reconstruction AUDIO changes when the
baseline changes.

The reconstruction is built by the spread-envelope decoder from the
analysis JSON: the picture, the window rms_db, and the slice_rms_db.
The onset baseline does not enter any of those fields — it only
changes which slices are FLAGGED as onsets and what tempo is
estimated. So the prediction is: the audio comes out identical, and
only the reported onsets/tempo change (and they change the same way
for the original and the reconstruction, since the reconstruction's
slice RMS is the original's).

This script tests that prediction with the tool's own code:
1. Re-run the tool on Kun with baseline = 1 slice and = 0 slices,
   and diff the picture, rms_db and slice_rms_db against the
   current (32-slice) analysis — they should be identical.
2. Run the onset detector on the reconstruction's slice stream with
   each baseline, and compare its onsets/tempo to the original's
   under the same baseline — the round-trip bars should behave the
   same way.

Run: python3 try_baseline_audio.py
"""

import json
import sys

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap

KUN_MP3 = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
RECON_JSON = "/home/hatch/workspace/your_files/kun-reconstruction-spread-envelope2-tinytunes-analysis.json"


def slice_stream(frames):
    return [tuple(10.0 ** (v / 20.0) for v in f["slice_rms_db"]) for f in frames]


def main():
    with open(KUN_JSON) as fh:
        control = json.load(fh)
    with open(RECON_JSON) as fh:
        recon = json.load(fh)
    recon_subs = slice_stream(recon["timeline"])
    recon_starts = [f["start_sec"] for f in recon["timeline"]]
    recon_duration = recon["timeline"][-1]["end_sec"]
    print(f"control (baseline 32 slices / 1 s): original {control['summary']['onset_count']} "
          f"onsets, tempo {control['summary']['estimated_tempo_bpm']}; "
          f"recon {recon['summary']['onset_count']} onsets, "
          f"tempo {recon['summary']['estimated_tempo_bpm']}")
    print()
    for label, baseline in [("31.25 ms (1 slice)", 1), ("1 ms / 1 ns (0 slices)", 0)]:
        ap.ONSET_SLICE_BASELINE = baseline
        result = ap.analyze_audio(KUN_MP3)
        # Do the synthesis inputs change?
        pic_same = result["picture"]["windows_db"] == control["picture"]["windows_db"]
        rms_same = [f["rms_db"] for f in result["timeline"]] == [f["rms_db"] for f in control["timeline"]]
        slice_same = [f["slice_rms_db"] for f in result["timeline"]] == [f["slice_rms_db"] for f in control["timeline"]]
        print(f"{label}:")
        print(f"  synthesis inputs unchanged? picture {pic_same}, rms_db {rms_same}, slice_rms_db {slice_same}")
        print(f"  original now: {result['summary']['onset_count']} onsets, "
              f"tempo {result['summary']['estimated_tempo_bpm']}")
        # The reconstruction's onsets/tempo under the same baseline.
        beats, _ = ap._detect_onsets(recon_subs, recon_starts)
        tempo, _ = ap._estimate_tempo(beats, recon_duration)
        orig_beats = result["beats_sec"]
        within = sum(1 for b in beats if any(abs(b - o) <= 0.25 for o in orig_beats))
        print(f"  recon now: {len(beats)} onsets, tempo {tempo}; "
              f"beats within 0.25 s of original: {within}/{len(beats) if beats else 0}")


if __name__ == "__main__":
    main()

"""Round-trip tool set for TinyTunes D1 (workspace, NOT part of the repo).

One command does a whole reconstruction round trip, so iterating on
a decoder is one step instead of four: synthesise the reconstruction
from the tool's own analysis, run the tool on it, compare it with the
original by the same method as the v4 / spread comparisons, make the
listening mp3, and print the verification gate bars (D8 proposals)
with PASS / FAIL. Every variant tried is appended to the results
table, so the whole line of tries stays visible in one place.

What the owner drives: he names the change (a new decoder script,
or a registered decoder), I run one command, and he gets the bars
and the mp3 back. He cannot run Python on his phone, so the tool
set runs here for him; the one-command shape is what makes the
"so many changes" fast.

Registered decoders (each takes <analysis.json> <out.wav>):
  v4        plain 64-sine decoder (reconstruct_from_experience.py)
  spread    spread decoder, 4 Hz FFT grid (spread_decoder_prototype.py)
  spread2   spread decoder, 2 Hz sub-sines (spread_decoder_dense.py)
  spread05  spread decoder, 0.5 Hz sub-sines (spread_decoder_dense05.py)
A new decoder is any script with the same <analysis.json> <out.wav>
interface; pass its path with --decoder.

Gate bars (D8 proposals, not yet owner-ruled):
  loudness  per-window loudness within 0.5 dB in >= 99% of windows
  sections  identical section boundaries/labels, arc within 0.1 dB
  bands     each band share within 0.05 of the original
  picture   rows with correlation >= 0.9 in >= 99% of rows
  onsets    count within 5%, and >= 95% of beats within 0.25 s
  tempo     same tempo, or the same unknown
  owner ear the owner listens and says it sounds the same (OPEN here;
            only the owner can fill it)

Usage:
  python3 round_trip.py --decoder spread --name my-variant
  python3 round_trip.py --decoder /path/to/new_decoder.py --name my-variant
  python3 round_trip.py --compare-only --recon-analysis <json> --name <label> --gain <dB>
      (record a reconstruction that already exists, without rebuilding)
  python3 round_trip.py --list
      (registered decoders and the results table)

Outputs (in workspace/your_files, named by the variant):
  kun-reconstruction-<name>.wav, .mp3, -tinytunes-analysis.json
  kun-reconstruction-<name>-comparison.txt (the full comparison)
The results table lives at workspace/your_files/TinyTunes-round-trip-results.md
(backed by workspace/tinytunes-work/round_trip_results.json).

The tool itself is untouched; these are workspace prototypes, numpy only.
"""

import argparse
import json
import math
import os
import re
import subprocess
import sys

HOME = os.path.expanduser("~")
WORK = os.path.join(HOME, "workspace", "tinytunes-work")
YOUR_FILES = os.path.join(HOME, "workspace", "your_files")
REPO = os.path.join(HOME, "workspace", "tinytunes-audio-perception")
ORIG_ANALYSIS = os.path.join(YOUR_FILES, "kun-faya-kun-tinytunes-analysis-full.json")
RESULTS_JSON = os.path.join(WORK, "round_trip_results.json")
RESULTS_MD = os.path.join(YOUR_FILES, "TinyTunes-round-trip-results.md")

DECODERS = {
    "v4": os.path.join(WORK, "reconstruct_from_experience.py"),
    "spread": os.path.join(WORK, "spread_decoder_prototype.py"),
    "spread2": os.path.join(WORK, "spread_decoder_dense.py"),
    "spread05": os.path.join(WORK, "spread_decoder_dense05.py"),
    "overlap": os.path.join(WORK, "overlap_add_decoder.py"),
    # D2 (2026-12-10): spread + slice-RMS envelope, the slice RMS read
    # from the tool's own slice_rms_db field (not the original audio).
    "spread-envelope": os.path.join(WORK, "spread_envelope_decoder.py"),
}

GAIN_RE = re.compile(r"normalised by [\d.]+ \((-?[\d.]+) dB\)")


def mean(values):
    return sum(values) / len(values) if values else float("nan")


def pearson(xs, ys):
    n = len(xs)
    mx, my = mean(xs), mean(ys)
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    if not den:
        return float("nan")
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def band_shares(analysis):
    tl = analysis["timeline"]
    return {k: mean([f["bands"][k] for f in tl]) for k in ("bass", "mid", "treble")}


def compare(orig, recon, gain_db):
    """The gate bars and the key numbers, from the two analyses."""
    osum, rsum = orig["summary"], recon["summary"]
    otl, rtl = orig["timeline"], recon["timeline"]
    n = len(otl)

    # loudness (gain removed)
    lerr = [abs((r["rms_db"] - gain_db) - o["rms_db"]) for o, r in zip(otl, rtl)]
    loud_within = sum(1 for e in lerr if e <= 0.5)
    loud_pct = 100.0 * loud_within / n

    # sections and arc
    osec = [(round(s["start_sec"], 1), round(s["end_sec"], 1), s["label"]) for s in orig["sections"]]
    rsec = [(round(s["start_sec"], 1), round(s["end_sec"], 1), s["label"]) for s in recon["sections"]]
    sections_same = osec == rsec
    arc_diffs = [abs((r["change_db"] or 0) - (o["change_db"] or 0))
                 for o, r in zip(orig["arc"], recon["arc"])
                 if o["change_db"] is not None and r["change_db"] is not None]
    arc_max = max(arc_diffs) if arc_diffs else 0.0

    # bands
    ob, rb = band_shares(orig), band_shares(recon)
    band_err = {k: rb[k] - ob[k] for k in ob}

    # onsets and beats
    obeats, rbeats = orig["beats_sec"], recon["beats_sec"]
    onset_count = len(rbeats)
    onset_pct = 100.0 * onset_count / len(obeats) if obeats else 0.0
    within = sum(1 for t in rbeats if min((abs(t - u) for u in obeats), default=1e9) <= 0.25)
    beat_pct = 100.0 * within / len(rbeats) if rbeats else 0.0

    # tempo
    otempo, rtempo = osum["estimated_tempo_bpm"], rsum["estimated_tempo_bpm"]

    # picture (gain removed)
    o_pic = orig["picture"]["windows_db"]
    r_pic = [[v - gain_db for v in row] for row in recon["picture"]["windows_db"]]
    corrs = [pearson(a, b) for a, b in zip(o_pic, r_pic)]
    finite = [c for c in corrs if c == c]
    pic_good = sum(1 for c in corrs if c == c and c >= 0.9)
    pic_pct = 100.0 * pic_good / len(o_pic)
    pic_mean_corr = mean(finite)
    diffs = [[b - a for a, b in zip(orow, rrow)] for orow, rrow in zip(o_pic, r_pic)]
    flat = [d for row in diffs for d in row]
    pic_mean_abs = mean([abs(d) for d in flat])
    # per-bin fluctuation std (std over windows, averaged over bins)
    import numpy as np
    d_arr = np.array(diffs)
    pic_std = float(d_arr.std(axis=0).mean())

    bars = {
        "loudness": loud_pct >= 99.0,
        "sections": sections_same and arc_max <= 0.1,
        "bands": all(abs(e) <= 0.05 for e in band_err.values()),
        "picture": pic_pct >= 99.0,
        "onsets": abs(onset_pct - 100.0) <= 5.0 and beat_pct >= 95.0,
        "tempo": (otempo == rtempo) or (otempo is None and rtempo is None),
    }
    bars["owner_ear"] = None  # only the owner can fill this

    return {
        "gain_db": gain_db,
        "loudness_within_pct": round(loud_pct, 1),
        "loudness_mean_abs_err_db": round(mean(lerr), 2),
        "sections_same": sections_same,
        "arc_max_diff_db": round(arc_max, 2),
        "bands_orig": {k: round(v, 3) for k, v in ob.items()},
        "bands_recon": {k: round(v, 3) for k, v in rb.items()},
        "band_err": {k: round(v, 3) for k, v in band_err.items()},
        "onset_count": onset_count,
        "onset_count_pct": round(onset_pct, 1),
        "beats_within_pct": round(beat_pct, 1),
        "tempo_orig": otempo,
        "tempo_recon": rtempo,
        "tempo_honest_unknown": rtempo is None,
        "picture_rows_ge_09_pct": round(pic_pct, 1),
        "picture_mean_corr": round(pic_mean_corr, 3),
        "picture_mean_abs_db": round(pic_mean_abs, 2),
        "picture_per_bin_std_db": round(pic_std, 2),
        "unknowns_timeline_orig": len(orig["unknowns_timeline"]),
        "unknowns_timeline_recon": len(recon["unknowns_timeline"]),
        "self_check_passed": recon["self_check"]["passed"],
        "bars": {k: ("PASS" if v is True else "FAIL" if v is False else "OPEN")
                 for k, v in bars.items()},
        "bars_passed": sum(1 for v in bars.values() if v is True),
    }


def full_comparison_text(orig, recon, gain_db, result, name):
    """The long-form comparison, in the same shape as the earlier reports."""
    lines = [f"== {name} round trip (gain {gain_db} dB removed) =="]
    lines.append(f"duration: original {orig['timeline'][-1]['end_sec']} s, "
                 f"recon {recon['timeline'][-1]['end_sec']} s")
    lines.append(f"average RMS: original {orig['summary']['average_rms_db']} dB, "
                 f"recon {recon['summary']['average_rms_db']} dB "
                 f"(minus gain {recon['summary']['average_rms_db'] - gain_db:.2f} dB)")
    lines.append(f"peak RMS: original {orig['summary']['peak_rms_db']} dB, "
                 f"recon {recon['summary']['peak_rms_db']} dB")
    lines.append(f"dynamic range: original {orig['summary']['dynamic_range_db']} dB, "
                 f"recon {recon['summary']['dynamic_range_db']} dB")
    lines.append(f"tempo: original {orig['summary']['estimated_tempo_bpm']} BPM, "
                 f"recon {recon['summary']['estimated_tempo_bpm']} BPM")
    lines.append(f"onsets: original {len(orig['beats_sec'])}, recon {len(recon['beats_sec'])}")
    lines.append("")
    lines.append("== gate bars (D8 proposals) ==")
    for k, v in result["bars"].items():
        lines.append(f"  {k}: {v}")
    lines.append(f"  passed: {result['bars_passed']} of 6 measurable bars "
                 f"(owner ear is OPEN)")
    lines.append("")
    lines.append("== numbers ==")
    lines.append(f"  loudness within 0.5 dB: {result['loudness_within_pct']}% "
                 f"(mean |err| {result['loudness_mean_abs_err_db']} dB)")
    lines.append(f"  sections identical: {result['sections_same']}; "
                 f"arc max diff {result['arc_max_diff_db']} dB")
    lines.append(f"  bands orig {result['bands_orig']}; recon {result['bands_recon']}; "
                 f"err {result['band_err']}")
    lines.append(f"  onsets {result['onset_count']} ({result['onset_count_pct']}% of original); "
                 f"beats within 0.25 s {result['beats_within_pct']}%")
    lines.append(f"  picture rows >= 0.9: {result['picture_rows_ge_09_pct']}%; "
                 f"mean corr {result['picture_mean_corr']}; "
                 f"mean |dB diff| {result['picture_mean_abs_db']} dB; "
                 f"per-bin std {result['picture_per_bin_std_db']} dB")
    lines.append(f"  unknowns timeline: original {result['unknowns_timeline_orig']}, "
                 f"recon {result['unknowns_timeline_recon']}")
    lines.append(f"  self-check: {'passed' if result['self_check_passed'] else 'FAILED'}")
    return "\n".join(lines) + "\n"


def load_results():
    if os.path.exists(RESULTS_JSON):
        with open(RESULTS_JSON) as fh:
            return json.load(fh)
    return {"variants": []}


def save_results(data):
    with open(RESULTS_JSON, "w") as fh:
        json.dump(data, fh, indent=2)
    # regenerate the Markdown table
    rows = []
    for v in data["variants"]:
        b = v["bars"]
        rows.append(
            f"| {v['name']} | {v['decoder']} | {v['bars_passed']}/6 | "
            f"{b['loudness']} | {b['sections']} | {b['bands']} | "
            f"{b['picture']} | {b['onsets']} | {b['tempo']} | "
            f"{v['picture_rows_ge_09_pct']}% | {v['picture_per_bin_std_db']} dB | "
            f"{v['bands_recon']['bass']:.3f}/{v['bands_recon']['mid']:.3f}/"
            f"{v['bands_recon']['treble']:.3f} | {v['onset_count']} | "
            f"{v['beats_within_pct']}% | {v['tempo_recon']} |"
        )
    md = (
        "# TinyTunes — round-trip results (D1)\n\n"
        "Every reconstruction variant tried, in one table. The gate bars are the D8\n"
        "proposals (not yet owner-ruled). `owner ear` is OPEN until the owner listens\n"
        "and says it sounds the same. Original Kun: bands 0.371/0.573/0.051, tempo 91,\n"
        "onsets 477, 7 sections. Generated by `workspace/tinytunes-work/round_trip.py`.\n\n"
        "| Variant | Decoder | Bars | Loudness | Sections | Bands | Picture | Onsets | Tempo | "
        "Picture ≥0.9 | Per-bin std | Bands (b/m/t) | Onsets | Beats ≤0.25s | Tempo |\n"
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        + "\n".join(rows) + "\n"
    )
    with open(RESULTS_MD, "w") as fh:
        fh.write(md)


def record(name, decoder, result, note=""):
    data = load_results()
    data["variants"] = [v for v in data["variants"] if v["name"] != name]
    entry = {"name": name, "decoder": decoder, "note": note}
    entry.update(result)
    data["variants"].append(entry)
    save_results(data)
    return entry


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(cmd)}")
    return r.stdout


def parse_gain(decoder_stdout, orig, recon):
    m = GAIN_RE.search(decoder_stdout or "")
    if m:
        gain = float(m.group(1))
        # cross-check against the average-RMS difference
        check = recon["summary"]["average_rms_db"] - orig["summary"]["average_rms_db"]
        if abs(gain - check) > 0.05:
            print(f"WARNING: printed gain {gain} dB disagrees with "
                  f"average-RMS difference {check:.2f} dB; using the printed gain")
        return gain
    # fall back to the average-RMS difference (exact to ~0.01 dB)
    return recon["summary"]["average_rms_db"] - orig["summary"]["average_rms_db"]


def main():
    ap = argparse.ArgumentParser(description="TinyTunes round-trip tool set (D1)")
    ap.add_argument("--decoder", help="registered decoder name, or a decoder script path")
    ap.add_argument("--name", help="variant label (used in file names and the table)")
    ap.add_argument("--compare-only", action="store_true",
                    help="only compare an existing recon analysis; do not rebuild")
    ap.add_argument("--recon-analysis", help="recon analysis JSON (for --compare-only)")
    ap.add_argument("--gain", type=float, help="global normalisation gain in dB (for --compare-only)")
    ap.add_argument("--note", default="", help="short note for the results table")
    ap.add_argument("--list", action="store_true", help="list decoders and results")
    args = ap.parse_args()

    if args.list:
        print("registered decoders:")
        for k, v in DECODERS.items():
            print(f"  {k}: {v}")
        data = load_results()
        print(f"\nresults table: {RESULTS_MD} ({len(data['variants'])} variants)")
        for v in data["variants"]:
            print(f"  {v['name']}: {v['bars_passed']}/6 bars, "
                  f"picture {v['picture_rows_ge_09_pct']}%, "
                  f"bands {v['bands_recon']['bass']:.3f}/{v['bands_recon']['mid']:.3f}/"
                  f"{v['bands_recon']['treble']:.3f}")
        return

    if not args.name:
        ap.error("--name is required")

    orig = json.load(open(ORIG_ANALYSIS))

    if args.compare_only:
        if not args.recon_analysis:
            ap.error("--compare-only needs --recon-analysis")
        recon = json.load(open(args.recon_analysis))
        gain = args.gain if args.gain is not None else (
            recon["summary"]["average_rms_db"] - orig["summary"]["average_rms_db"])
        result = compare(orig, recon, gain)
        entry = record(args.name, args.decoder or "existing", result, args.note)
        print(full_comparison_text(orig, recon, gain, result, args.name))
        print(f"recorded {args.name} in {RESULTS_MD}")
        return

    if not args.decoder:
        ap.error("--decoder is required (a registered name, or a script path)")
    decoder_path = DECODERS.get(args.decoder, args.decoder)
    if not os.path.exists(decoder_path):
        raise SystemExit(f"decoder not found: {decoder_path}")

    wav = os.path.join(YOUR_FILES, f"kun-reconstruction-{args.name}.wav")
    analysis = os.path.join(YOUR_FILES, f"kun-reconstruction-{args.name}-tinytunes-analysis.json")
    mp3 = os.path.join(YOUR_FILES, f"kun-reconstruction-{args.name}.mp3")
    comp_txt = os.path.join(YOUR_FILES, f"kun-reconstruction-{args.name}-comparison.txt")

    print(f"[1/4] synthesising with {args.decoder} ({decoder_path}) ...")
    decoder_out = run(["python3", decoder_path, ORIG_ANALYSIS, wav], cwd=WORK)
    print(decoder_out.strip())

    print("[2/4] running the tool on the reconstruction ...")
    tool_out = run(["python3", "audio_perception.py", wav], cwd=REPO)
    with open(analysis, "w") as fh:
        fh.write(tool_out)
    recon = json.loads(tool_out)

    gain = parse_gain(decoder_out, orig, recon)
    print(f"global normalisation gain: {gain} dB")

    print("[3/4] comparing with the original ...")
    result = compare(orig, recon, gain)
    text = full_comparison_text(orig, recon, gain, result, args.name)
    with open(comp_txt, "w") as fh:
        fh.write(text)

    print("[4/4] making the listening copy ...")
    run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-b:a", "96k", mp3])

    record(args.name, args.decoder, result, args.note)
    print("")
    print(text)
    print(f"files: {wav}\n       {mp3}\n       {analysis}\n       {comp_txt}")
    print(f"results table: {RESULTS_MD}")


if __name__ == "__main__":
    main()

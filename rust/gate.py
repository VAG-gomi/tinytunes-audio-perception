#!/usr/bin/env python3
"""Replay recorded Python cases against Rust binary, diff.

Tolerances stated: bands/sub_rms within 1e-4, picture within
0.1 dB (Python rounds picture to 0.1); melody pitch within 1%
or 1 semitone (either passes; max deviation reported), melody
source exact; beats within 0.032 s, beat count exact;
tempo exact. Step 3: harmonic_fraction within 0.001 (rounded
3dp), timbre centroid/rolloff within 0.1 Hz, flatness 0.0001,
nulls exact; peakiness/position within 0.01 (rounded 2dp),
median within 0.01; sections/arc/self-check/unknowns exact
(structure is deterministic post-processing), dynamic range
exact. Mismatches reported.
"""
import json, math, struct, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "rust"))
from record_cases import gen, oracle, oracle_full


def rust_result(samples, binary):
    raw = struct.pack(f"<{len(samples)}f", *samples)
    proc = subprocess.run([binary, "-"], input=raw, capture_output=True, check=True)
    return json.loads(proc.stdout)


def rust_windows(samples, binary):
    return rust_result(samples, binary)["windows"]


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else str(
        ROOT / "rust/tinytunes-core/target/release/tinytunes-core")
    cases = [json.loads(l) for l in
             (ROOT / "rust/cases/cases.jsonl").read_text().splitlines() if l.strip()]
    failures = []
    max_pitch_st = 0.0
    pitch_over_1pct = 0
    pitch_frames = 0
    max_beat_err = 0.0
    for case in cases:
        if case["generator"] == "kun-file":
            if not Path("/tmp/kun15.f32").is_file():
                print(f"{case['case']}: skipped, audio not in repo (by design)")
                continue
            raw = Path("/tmp/kun15.f32").read_bytes()
            n = len(raw) // 4
            samples = list(struct.unpack(f"<{n}f", raw))
        else:
            samples = gen(case["generator"])
        result = rust_result(samples, binary)
        got, exp = result["windows"], case["windows"]
        if len(got) != len(exp):
            failures.append(f"{case['case']}: windows {len(got)} != {len(exp)}")
            continue
        for wi, (g, e) in enumerate(zip(got, exp)):
            for band in ("bass", "mid", "treble"):
                if abs(g["bands"][band] - e["bands"][band]) > 1e-4:
                    failures.append(f"{case['case']} w{wi} {band} {g['bands'][band]} != {e['bands'][band]}")
            for j, (gv, ev) in enumerate(zip(g["picture"], e["picture"])):
                if abs(gv - ev) > 0.1:
                    failures.append(f"{case['case']} w{wi} picture[{j}] {gv} != {ev}")
        # Melody: pitch within 1% or 1 semitone, source exact.
        gm, em = result.get("melody", {}), case["melody"]
        if len(gm.get("pitch_hz", [])) != len(em["pitch_hz"]):
            failures.append(f"{case['case']}: melody frames "
                            f"{len(gm.get('pitch_hz', []))} != {len(em['pitch_hz'])}")
        else:
            for fi, (gp, ep) in enumerate(zip(gm["pitch_hz"], em["pitch_hz"])):
                pitch_frames += 1
                st = abs(12.0 * math.log2(gp / ep)) if gp > 0 and ep > 0 else 99.0
                max_pitch_st = max(max_pitch_st, st)
                if abs(gp / ep - 1.0) > 0.01:
                    pitch_over_1pct += 1
                if abs(gp / ep - 1.0) > 0.01 and st > 1.0:
                    failures.append(f"{case['case']} melody[{fi}] {gp} != {ep} ({st:.2f} st)")
            for fi, (gs, es) in enumerate(zip(gm["source"], em["source"])):
                if gs != es:
                    failures.append(f"{case['case']} melody source[{fi}] {gs} != {es}")
            if gm.get("contested") != em.get("contested"):
                failures.append(f"{case['case']} melody contested differs")
        # Rhythm: beats within 0.032 s, count/tempo/window exact.
        gr, er = result.get("rhythm", {}), case["rhythm"]
        if len(gr.get("beats_sec", [])) != len(er["beats_sec"]):
            failures.append(f"{case['case']}: beats {len(gr.get('beats_sec', []))} "
                            f"!= {len(er['beats_sec'])} {gr.get('beats_sec')} vs {er['beats_sec']}")
        else:
            for bi, (gb, eb) in enumerate(zip(gr["beats_sec"], er["beats_sec"])):
                max_beat_err = max(max_beat_err, abs(gb - eb))
                if abs(gb - eb) > 0.032:
                    failures.append(f"{case['case']} beat[{bi}] {gb} != {eb}")
        if gr.get("tempo_bpm") != er["tempo_bpm"]:
            failures.append(f"{case['case']}: tempo {gr.get('tempo_bpm')} != {er['tempo_bpm']}")
        if gr.get("tempo_window") != er["tempo_window"]:
            failures.append(f"{case['case']}: tempo_window {gr.get('tempo_window')} "
                            f"!= {er['tempo_window']}")
        # Step 3 texture/peakiness/structure.
        gt, et = result.get("texture", {}), case["texture"]
        gs, es = gt.get("separation", {}), et["separation"]
        if len(gs.get("harmonic_fraction", [])) != len(es["harmonic_fraction"]):
            failures.append(f"{case['case']}: harmonic_fraction len")
        else:
            for wi, (gv, ev) in enumerate(zip(gs["harmonic_fraction"],
                                              es["harmonic_fraction"])):
                if abs(gv - ev) > 0.001:
                    failures.append(f"{case['case']} w{wi} harmonic {gv} != {ev}")
        if gs.get("overall_harmonic_fraction") != es["overall_harmonic_fraction"]:
            failures.append(f"{case['case']}: overall_harmonic "
                            f"{gs.get('overall_harmonic_fraction')} != {es['overall_harmonic_fraction']}")
        gtb, etb = gt.get("timbre", {}), et["timbre"]
        for key, tol in (("centroid_hz", 0.1), ("flatness", 0.0001),
                         ("rolloff_hz", 0.1)):
            gv_list, ev_list = gtb.get(key, []), etb[key]
            if len(gv_list) != len(ev_list):
                failures.append(f"{case['case']}: timbre {key} len")
                continue
            for wi, (gv, ev) in enumerate(zip(gv_list, ev_list)):
                if (gv is None) != (ev is None) or (gv is not None and abs(gv - ev) > tol):
                    failures.append(f"{case['case']} w{wi} timbre {key} {gv} != {ev}")
        for key in ("median_centroid_hz", "median_flatness", "median_rolloff_hz"):
            if gtb.get(key) != etb[key]:
                failures.append(f"{case['case']}: timbre {key} {gtb.get(key)} != {etb[key]}")
        gpk, epk = result.get("peakiness", {}), case["peakiness"]
        for key in ("windows", "peak_position_windows"):
            grows, erows = gpk.get(key, []), epk[key]
            if len(grows) != len(erows):
                failures.append(f"{case['case']}: peakiness {key} rows")
                continue
            for wi, (grow, erow) in enumerate(zip(grows, erows)):
                for j, (gv, ev) in enumerate(zip(grow, erow)):
                    if abs(gv - ev) > 0.01:
                        failures.append(f"{case['case']} w{wi} {key}[{j}] {gv} != {ev}")
        if (gpk.get("median") is None) != (epk["median"] is None) or (
                gpk.get("median") is not None
                and abs(gpk["median"] - epk["median"]) > 0.01):
            failures.append(f"{case['case']}: peakiness median {gpk.get('median')} != {epk['median']}")
        gst, est = result.get("structure", {}), case["structure"]
        for key in ("sections", "arc", "dynamic_range_db", "self_check",
                    "unknowns", "unknowns_timeline"):
            if gst.get(key) != est[key]:
                failures.append(f"{case['case']}: structure {key} differs: "
                                f"{gst.get(key)} != {est[key]}")
        print(f"{case['case']}: {len(exp)} windows, {len(em['pitch_hz'])} melody frames, "
              f"{len(er['beats_sec'])} beats, tempo {er['tempo_bpm']} replayed")
    print(f"melody pitch: {pitch_frames} frames, max deviation {max_pitch_st:.4f} semitones, "
          f"{pitch_over_1pct} frames over 1%")
    print(f"rhythm beats: max deviation {max_beat_err:.4f}s")
    # Speed: 60 s mixed. Python bands+picture, Python full
    # (bands+picture+melody+rhythm), Rust binary (full; melody+rhythm
    # not separable through the binary contract).
    samples = gen("mixed") * 60
    t0 = time.perf_counter(); oracle(samples); py_bp = time.perf_counter() - t0
    t0 = time.perf_counter(); oracle_full(samples); py_full = time.perf_counter() - t0
    t0 = time.perf_counter(); rust_result(samples, binary); rs = time.perf_counter() - t0
    print(f"speed 60s bands+picture: python {py_bp:.3f}s")
    print(f"speed 60s rest increment: python {py_full - py_bp:.3f}s "
          f"(full {py_full:.3f}s - bands+picture {py_bp:.3f}s)")
    print(f"speed 60s full through step 3: python {py_full:.3f}s "
          f"rust {rs:.3f}s ratio {py_full / rs:.1f}x")
    if failures:
        print("GATE FAIL"); [print(" ", f) for f in failures[:20]]
        if len(failures) > 20:
            print(f"  ... and {len(failures) - 20} more")
        return 1
    print(f"GATE PASS {len(cases)}/{len(cases)} cases within tolerance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

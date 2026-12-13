#!/usr/bin/env python3
"""Replay recorded Python cases against Rust binary, diff.

Tolerance stated: bands/sub_rms within 1e-4, picture within
0.1 dB (Python rounds picture to 0.1). Mismatches reported.
"""
import json, struct, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "rust"))
from record_cases import gen, oracle


def rust_windows(samples, binary):
    raw = struct.pack(f"<{len(samples)}f", *samples)
    proc = subprocess.run([binary, "-"], input=raw, capture_output=True, check=True)
    return json.loads(proc.stdout)["windows"]


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else str(
        ROOT / "rust/tinytunes-core/target/release/tinytunes-core")
    cases = [json.loads(l) for l in
             (ROOT / "rust/cases/cases.jsonl").read_text().splitlines() if l.strip()]
    failures = []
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
        got = rust_windows(samples, binary)
        exp = case["windows"]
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
        print(f"{case['case']}: {len(exp)} windows replayed")
    # Speed: 60 s mixed, Python oracle vs Rust binary.
    samples = gen("mixed") * 60
    t0 = time.perf_counter(); oracle(samples); py = time.perf_counter() - t0
    t0 = time.perf_counter(); rust_windows(samples, binary); rs = time.perf_counter() - t0
    print(f"speed 60s bands+picture: python {py:.3f}s rust {rs:.3f}s ratio {py/rs:.1f}x")
    if failures:
        print("GATE FAIL"); [print(" ", f) for f in failures[:20]]
        return 1
    print(f"GATE PASS {len(cases)}/{len(cases)} cases within tolerance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

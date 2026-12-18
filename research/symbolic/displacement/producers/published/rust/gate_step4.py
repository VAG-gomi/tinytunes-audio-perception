#!/usr/bin/env python3
"""Step 4 replay gate: split/partials/lattice/.ttp vs oracle.

Tolerances stated: layer samples SNR >= 60 dB vs Python oracle
(float32 WAV storage; arithmetic identical in f64), energy and
assigned fractions exact after oracle rounding, mean_partials
exact, partial_energy_frac within 0.0001, block choices exact.
.ttp cross-checked both ways: Python-encoded decoded by Rust,
Rust-encoded loaded+decoded by Python (stored-block zlib).
Speed: Rust partials on 44.6 s stereo (the phone-pain scale);
Python partials on 5 s for ratio.
"""
import json, math, struct, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ministries.split import split_samples
from ministries.lattice import lattice_layers
from ministries.partials import partials_reconstruct_adaptive
from ministries.partials_data import (
    encode_partials, save_partials, load_partials, decode_partials)

BIN = str(ROOT / "rust/tinytunes-core/target/release/tinytunes-core")
SR = 16000
failures = []


def write_f32(path, samples):
    Path(path).write_bytes(struct.pack(f"<{len(samples)}f", *samples))


def read_wav_f32(path):
    raw = Path(path).read_bytes()
    pos = raw.find(b"data")
    size = struct.unpack_from("<I", raw, pos + 4)[0]
    n = size // 4
    return list(struct.unpack_from(f"<{n}f", raw, pos + 8))


def snr_db(ref, got):
    sig = sum(v * v for v in ref)
    err = sum((a - b) ** 2 for a, b in zip(ref, got))
    if err == 0:
        return 999.0
    return 10 * math.log10(sig / err) if sig else -999.0


def check(name, ref, got, min_snr=60.0):
    if len(ref) != len(got):
        failures.append(f"{name}: len {len(got)} != {len(ref)}")
        print(f"{name}: LEN FAIL {len(got)} != {len(ref)}")
        return
    s = snr_db(ref, got)
    maxerr = max((abs(a - b) for a, b in zip(ref, got)), default=0.0)
    print(f"{name}: SNR {s:.1f} dB maxerr {maxerr:.2e}")
    if s < min_snr:
        failures.append(f"{name}: SNR {s:.1f} < {min_snr}")


def run(*args):
    proc = subprocess.run([BIN, *args], capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def mono_case(name, samples, tmp):
    write_f32(f"{tmp}/in.f32", samples)
    # Split: oracle is split_samples; inputs <=30 s so blocked == plain.
    exp_h, exp_p = split_samples(samples)
    out = run("split", f"{tmp}/in.f32", f"{tmp}/sp")
    check(f"{name} holding", exp_h, read_wav_f32(f"{tmp}/sp-holding.wav"))
    check(f"{name} hitting", exp_p, read_wav_f32(f"{tmp}/sp-hitting.wav"))
    e_h = sum(v * v for v in exp_h); e_p = sum(v * v for v in exp_p)
    exp_frac = round(e_h / (e_h + e_p), 3) if e_h + e_p else None
    print(f"{name} holding_energy_fraction rust {out['holding_energy_fraction']} oracle {exp_frac}")
    if out["holding_energy_fraction"] != exp_frac:
        failures.append(f"{name}: holding fraction {out['holding_energy_fraction']} != {exp_frac}")
    # Lattice.
    exp_layers, exp_stats = lattice_layers(samples)
    out = run("lattice", f"{tmp}/in.f32", f"{tmp}/la")
    for li, lname in enumerate(["lattice-1", "lattice-2", "lattice-residual"]):
        check(f"{name} {lname}", exp_layers[li], read_wav_f32(f"{tmp}/la-{lname}.wav"))
    exp_frac = exp_stats.get("assigned_fraction")
    print(f"{name} assigned_fraction rust {out['assigned_fraction']} oracle {exp_frac}")
    if out["assigned_fraction"] != exp_frac:
        failures.append(f"{name}: assigned {out['assigned_fraction']} != {exp_frac}")


def stereo_synth(seconds, sr=44100):
    left, right = [], []
    for i in range(int(seconds * sr)):
        t = i / sr
        v = 0.3 * math.sin(2 * math.pi * 220 * t) + 0.2 * math.sin(2 * math.pi * 660 * t)
        if i % (sr // 2) < 200:
            v += 0.5
        left.append(v)
        right.append(0.25 * math.sin(2 * math.pi * 330 * t) + 0.15 * math.sin(2 * math.pi * 990 * t))
    # Binary contract is f32le; oracle must record the same
    # f32-rounded inputs (f64 oracle invents no quantization
    # peaks and would diff against a different input).
    f32 = lambda xs: list(struct.unpack(f"<{len(xs)}f", struct.pack(f"<{len(xs)}f", *xs)))
    return f32(left), f32(right)


def main():
    tmp = tempfile.mkdtemp(prefix="gate4-")
    mixed = [0.3 * math.sin(2 * math.pi * 220 * i / SR)
             + 0.2 * math.sin(2 * math.pi * 880 * i / SR)
             + (0.8 if i % 8000 == 0 else 0.0) for i in range(4 * SR)]
    mono_case("mixed4s", mixed, tmp)
    if Path("/tmp/kun15.f32").is_file():
        raw = Path("/tmp/kun15.f32").read_bytes()
        kun = list(struct.unpack(f"<{len(raw)//4}f", raw))
        mono_case("kun15", kun, tmp)
    else:
        print("kun15: skipped, audio not in repo (by design)")
    # Partials adaptive stereo 2 s.
    left, right = stereo_synth(2)
    inter = [v for pair in zip(left, right) for v in pair]
    write_f32(f"{tmp}/st.f32", inter)
    t0 = time.perf_counter()
    exp_l, exp_r, exp_st = partials_reconstruct_adaptive(left, right)
    py2 = time.perf_counter() - t0
    out = run("partials", f"{tmp}/st.f32", f"{tmp}/pa")
    got = read_wav_f32(f"{tmp}/pa-partials.wav")
    check("partials2s left", exp_l, got[0::2])
    check("partials2s right", exp_r, got[1::2])
    print(f"partials stats rust {out} oracle mean {exp_st['mean_partials']} "
          f"frac {exp_st['partial_energy_frac']} short {exp_st['short_blocks']} long {exp_st['long_blocks']}")
    if out["mean_partials"] != exp_st["mean_partials"]:
        failures.append("partials mean_partials differs")
    if abs(out["partial_energy_frac"] - exp_st["partial_energy_frac"]) > 0.0001:
        failures.append("partials partial_energy_frac differs")
    if (out["short_blocks"], out["long_blocks"]) != (exp_st["short_blocks"], exp_st["long_blocks"]):
        failures.append("partials block choices differ")
    # .ttp cross both ways.
    data = encode_partials(left, right)
    save_partials(data, f"{tmp}/py-partials.ttp")
    exp_l, exp_r = decode_partials(load_partials(f"{tmp}/py-partials.ttp"))
    out = run("ttp-decode", f"{tmp}/py-partials.ttp", f"{tmp}/py-dec.wav")
    got = read_wav_f32(f"{tmp}/py-dec.wav")
    check("ttp py->rust left", exp_l, got[0::2])
    check("ttp py->rust right", exp_r, got[1::2])
    out = run("ttp-encode", f"{tmp}/st.f32", f"{tmp}/rs")
    print(f"ttp rust-encoded {out}")
    dec_l, dec_r = decode_partials(load_partials(f"{tmp}/rs-partials.ttp"))
    check("ttp rust->py left vs py roundtrip", exp_l, dec_l)
    check("ttp rust->py right vs py roundtrip", exp_r, dec_r)
    # Speed: Rust 44.6 s stereo partials; Python 5 s ratio.
    left44, right44 = stereo_synth(44.6)
    inter44 = [v for pair in zip(left44, right44) for v in pair]
    write_f32(f"{tmp}/st44.f32", inter44)
    t0 = time.perf_counter(); run("partials", f"{tmp}/st44.f32", f"{tmp}/pa44")
    rs44 = time.perf_counter() - t0
    left5, right5 = stereo_synth(5)
    t0 = time.perf_counter(); partials_reconstruct_adaptive(left5, right5)
    py5 = time.perf_counter() - t0
    write_f32(f"{tmp}/st5.f32", [v for pair in zip(left5, right5) for v in pair])
    t0 = time.perf_counter(); run("partials", f"{tmp}/st5.f32", f"{tmp}/pa5")
    rs5 = time.perf_counter() - t0
    print(f"speed partials 44.6s stereo: rust {rs44:.3f}s")
    print(f"speed partials 5s stereo: python {py5:.3f}s rust {rs5:.3f}s ratio {py5/rs5:.1f}x")
    print(f"speed partials python 2s was {py2:.3f}s")
    if failures:
        print("GATE FAIL"); [print(" ", f) for f in failures]
        return 1
    print("GATE PASS step4 split/partials/lattice/ttp within tolerance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

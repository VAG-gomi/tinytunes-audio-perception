#!/usr/bin/env python3
"""Step 6 replay gate: Rust final pieces vs Python oracle.

Naming/stereo/fingerprint on synthetic + Kun segment (15 s,
audio not in repo, skipped if absent): labels/evidence exact,
numbers within rounding tolerance. Confidence/eye on a
fabricated analysis result + naming timeline: fields exact,
eye HTML same sections/segments/discards line. NPC: audio
refused exit 2, JSON picture rebuild SNR vs Python NPC,
.ttp rebuild SNR, proof fields equal. Listening: WAV render
SNR vs Python, MP3 bound exit 3 named. Speed measured.
"""
import json, math, random, struct, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ministries.naming import naming_features, name_from_features, naming_timeline
from ministries.stereo import stereo_fields
from ministries.fingerprint import fingerprint
from ministries.confidence import build_confidence
from ministries.eye import render_eye_html
from ministries.listening import listening_render
from tinytunes_npc import npc_rebuild

BIN = str(ROOT / "rust/tinytunes-core/target/release/tinytunes-core")
SR = 44100
failures = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
    if not ok:
        failures.append(name)


def run(args):
    t = time.time()
    p = subprocess.run([BIN] + args, capture_output=True, text=True)
    return p, time.time() - t


def write_f32(path, samples):
    Path(path).write_bytes(struct.pack(f"<{len(samples)}f", *samples))
    # oracle sees f32-rounded inputs, same as binary contract
    return list(struct.unpack(f"<{len(samples)}f", Path(path).read_bytes()))


def close(a, b, tol=0.002):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol


def compare_case(name, mono, left, right, tmp):
    mono = write_f32(Path(tmp) / "mono.f32", mono)
    inter = []
    for a, b in zip(left, right):
        inter += [a, b]
    inter = write_f32(Path(tmp) / "stereo.f32", inter)
    left = inter[0::2]; right = inter[1::2]

    t = time.time()
    py_named = name_from_features(naming_features(mono))
    py_timeline = naming_timeline(mono)
    py_fp = fingerprint(mono)
    py_st = stereo_fields(left, right)
    py_dt = time.time() - t

    p, rs1 = run(["naming", str(Path(tmp) / "mono.f32")])
    rs_named = json.loads(p.stdout)
    p2, rs2 = run(["fingerprint", str(Path(tmp) / "mono.f32")])
    rs_fp = json.loads(p2.stdout)
    p3, rs3 = run(["stereo", str(Path(tmp) / "stereo.f32")])
    rs_st = json.loads(p3.stdout)
    rs_dt = rs1 + rs2 + rs3

    ok = (rs_named["name"] == py_named["name"]
          and rs_named["evidence"] == py_named["evidence"]
          and rs_named["unknown"] == py_named["unknown"])
    for k, v in py_named["features"].items():
        if k == "bands":
            ok = ok and all(close(rs_named["features"][k][b], v[b]) for b in v)
        elif isinstance(v, (int, float)):
            ok = ok and close(rs_named["features"][k], v, 1.0 if k.endswith("_hz") else 0.005 if k in ("partial_frac", "residual_frac") else 0.002)
        else:
            ok = ok and rs_named["features"][k] == v
    ok = ok and rs_named["timeline"]["segments"] == [
        {**s, "windows": float(s["windows"])} for s in py_timeline["segments"]]
    ok = ok and [w["name"] for w in rs_named["timeline"]["windows"]] == \
        [w["name"] for w in py_timeline["windows"]]
    check(f"{name} naming", ok, f"py={py_named['name']!r} rs={rs_named['name']!r} ev={rs_named["evidence"]!r}")
    ok = rs_fp.get("pitch_hz") == py_fp.get("pitch_hz") \
        and rs_fp.get("unknown") == py_fp.get("unknown")
    if py_fp.get("pitch_hz") is not None:
        ok = ok and all(close(a, b, 0.01) for a, b in
                        zip(rs_fp["harmonics_rel"], py_fp["harmonics_rel"]))
        ok = ok and close(rs_fp["formant_peak_hz"], py_fp["formant_peak_hz"], 6)
        ok = ok and close(rs_fp["odd_even_power_ratio"],
                          py_fp["odd_even_power_ratio"], 0.05)
    check(f"{name} fingerprint", ok, f"pitch py={py_fp.get('pitch_hz')} rs={rs_fp.get('pitch_hz')}")

    ok = len(rs_st["windows"]) == len(py_st["windows"])
    for rw, pw in zip(rs_st["windows"], py_st["windows"]):
        for k, v in pw.items():
            ok = ok and close(rw[k], v, 1.0 if k == "centroid_full_hz" else 0.002)
    check(f"{name} stereo", ok, f"windows={len(py_st['windows'])}")
    print(f"  speed {name}: python {py_dt:.2f}s rust {rs_dt:.2f}s "
          f"= {py_dt / max(rs_dt, 1e-9):.1f}x")
    return py_named


def snr_wav(ref_path, got_path):
    import wave
    def read(path):
        data = Path(path).read_bytes()
        idx = data.find(b"data")
        raw = data[idx + 8:]
        vals = list(struct.unpack(f"<{len(raw)//4}f", raw[:len(raw)//4*4]))
        return vals, 1
    ref, _ = read(ref_path); got, _ = read(got_path)
    n = min(len(ref), len(got))
    sig = sum(v * v for v in ref[:n])
    err = sum((ref[i] - got[i]) ** 2 for i in range(n))
    return (999.0 if err == 0 else 10 * math.log10(sig / err)), len(ref), len(got)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        rng = random.Random(7)
        tone = [0.5 * math.sin(2 * math.pi * 220 * i / SR)
                + 0.2 * math.sin(2 * math.pi * 440 * i / SR)
                for i in range(SR * 6)]
        noise = [rng.gauss(0, 0.3) for _ in range(SR * 6)]
        clicks = [0.9 if i % (SR // 2) == 0 else 0.0 for i in range(SR * 6)]
        compare_case("tone", tone, tone, [v * 0.5 for v in tone], tmp)
        compare_case("noise", noise, noise, noise, tmp)
        compare_case("clicks", clicks, clicks, clicks, tmp)

        kun = Path.home() / "workspace/tinytunes-work/kun-segment-30-90.wav"
        if kun.is_file():
            from ministries.decoder import decode_audio
            inter, _ = decode_audio(kun, SR, 2, 15.0)
            left, right = inter[0::2], inter[1::2]
            mono, _ = decode_audio(kun, SR, 1, 15.0)
            compare_case("kun15", mono, left, right, tmp)
        else:
            print("kun15: skipped, audio not in repo (by design)")

        # confidence + eye on fabricated result
        result = {
            "source": {"duration_sec": 60.0, "file_name": "x.mp3",
                       "decoder": "tinytunes-mp3",
                       "discards": [
                           {"kind": "encoder-bandwidth",
                            "bandwidth_p50_hz": 9000,
                            "bandwidth_p95_hz": 6000,
                            "nyquist_hz": 22050},
                           {"kind": "bitrate",
                            "histogram_kbps": {"64": 100},
                            "detail": "64 kbps CBR"},
                           {"kind": "joint-stereo",
                            "joint_frame_share": 0.5,
                            "ms_frame_share": 0.4,
                            "intensity_frame_share": 0.1}],
                       "decoder_report": {"decoder": "tinytunes-mp3",
                                          "channels": 2}},
            "summary": {"estimated_tempo_bpm": 120,
                        "tempo_window_sec": [0, 30],
                        "average_rms_db": -16.0},
            "melody": {"yin_frames": 25, "ac_only_frames": 50,
                       "interp_frames": 25},
            "timeline": [{"end_sec": 0.25 * (i + 1),
                          "rms_db": -20.0 + (6.0 if i >= 40 else 0.0)}
                         for i in range(80)],
            "sections": [{"start_sec": 0.0, "end_sec": 10.0, "label": "quiet"},
                         {"start_sec": 10.0, "end_sec": 20.0, "label": "steady"}],
            "self_check": {"checks": [{"name": "a", "passed": True},
                                      {"name": "b", "passed": False}]},
            "picture": {"windows_db": [[-20.0 - b for b in range(64)]
                                       for _ in range(8)]},
            "naming": {"timeline": {"segments": [
                {"start_sec": 0.0, "end_sec": 30.0,
                 "name": "mixed sound, texture only", "windows": 6}]}},
        }
        result["confidence"] = build_confidence(result)
        rpath = Path(tmp) / "result.json"
        rpath.write_text(json.dumps(result))
        p, _ = run(["confidence", str(rpath)])
        rs_conf = json.loads(p.stdout)
        check("confidence exact", rs_conf == result["confidence"],
              "" if rs_conf == result["confidence"] else f"{rs_conf} vs {result['confidence']}")
        py_html = render_eye_html(result)
        p, _ = run(["eye", str(rpath), str(Path(tmp) / "eye")])
        rs_html = (Path(tmp) / "eye-eye.html").read_text()
        markers = ["Picture (64 frequency bins", "Loudness arc",
                   "Naming timeline", "Confidence per field",
                   "mixed sound, texture only", "64 kbps CBR",
                   "loudness_bands"]
        check("eye sections/numbers",
              all(m in rs_html and m in py_html for m in markers)
              and len(rs_html) > 3000,
              f"py {len(py_html)}B rs {len(rs_html)}B")

        # NPC refusal + JSON rebuild + .ttp rebuild
        p, _ = run(["npc", "song.mp3", str(Path(tmp) / "npc")])
        # Refusal contract since bug/glitch job: structured JSON
        # on stdout, exit 1 (gate check updated 2026-12-14).
        check("npc refuses audio", p.returncode == 1
              and "refuses original audio" in p.stdout, p.stdout.strip()[:80])
        info = {"picture": {
            "frequencies_hz": [100.0, 200.0, 400.0, 800.0],
            "window_sec": 0.25,
            "rows": [[-20.0, -30.0, -40.0, -50.0]] * 8}}
        ipath = Path(tmp) / "info.json"
        ipath.write_text(json.dumps(info))
        py_report = npc_rebuild(str(ipath), str(Path(tmp) / "pynpc"))
        p, _ = run(["npc", str(ipath), str(Path(tmp) / "rsnpc")])
        rs_report = json.loads(p.stdout)
        s, lr, lg = snr_wav(Path(tmp) / "pynpc-npc-rebuilt.wav",
                            Path(tmp) / "rsnpc-npc-rebuilt.wav")
        fields = ["npc", "proof_boundary", "information_used",
                  "information_missing", "decoder", "judgement"]
        check("npc json rebuild",
              p.returncode == 0 and s >= 90 and lr == lg
              and all(rs_report[f] == py_report[f] for f in fields)
              and (Path(tmp) / "rsnpc-npc-proof.md").is_file(),
              f"SNR {s:.1f} dB len {lr}/{lg}")
        # .ttp via rust encode then npc both engines
        inter = []
        for v in tone:
            inter += [v, v]
        write_f32(Path(tmp) / "tone-stereo.f32", inter)
        run(["ttp-encode", str(Path(tmp) / "tone-stereo.f32"),
             str(Path(tmp) / "tone")])
        ttp = Path(tmp) / "tone-partials.ttp"
        py_report = npc_rebuild(str(ttp), str(Path(tmp) / "pyttp"))
        p, _ = run(["npc", str(ttp), str(Path(tmp) / "rsttp")])
        rs_report = json.loads(p.stdout)
        s, lr, lg = snr_wav(Path(tmp) / "pyttp-npc-rebuilt.wav",
                            Path(tmp) / "rsttp-npc-rebuilt.wav")
        check("npc ttp rebuild",
              p.returncode == 0 and s >= 60 and lr == lg
              and all(rs_report[f] == py_report[f] for f in fields),
              f"SNR {s:.1f} dB len {lr}/{lg}")

        # listening WAV render + MP3 bound
        import wave as wavemod
        src = Path(tmp) / "src.wav"
        with wavemod.open(str(src), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            frames = b"".join(
                struct.pack("<hh", int(max(-1, min(1, v)) * 32767),
                            int(max(-1, min(1, v * 0.5)) * 32767))
                for v in tone)
            w.writeframes(frames)
        py_out = Path(tmp) / "py-listen.wav"
        listening_render(str(src), str(py_out))
        rs_out = Path(tmp) / "rs-listen.wav"
        p, rs_dt = run(["listening", str(src), str(rs_out)])
        s, lr, lg = snr_wav(py_out, rs_out)
        check("listening wav", p.returncode == 0 and s >= 90 and lr == lg,
              f"SNR {s:.1f} dB len {lr}/{lg} rust {rs_dt:.2f}s")
        p, _ = run(["listening", str(src), str(Path(tmp) / "x.mp3")])
        meta = json.loads(p.stdout) if p.stdout.strip() else {}
        check("listening mp3 bound", p.returncode == 3
              and meta.get("decoder") == "ffmpeg"
              and "needs FFmpeg" in meta.get("fallback_reason", ""),
              str(meta)[:100])

    print("GATE", "FAIL " + ",".join(failures) if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

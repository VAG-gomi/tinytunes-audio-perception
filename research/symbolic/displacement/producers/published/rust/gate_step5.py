#!/usr/bin/env python3
"""Step 5 replay gate: Rust decoders vs Python oracle.

Generated WAV/FLAC/MP3/AAC (ffmpeg encodes, test-only) decoded
by Python decode_audio and Rust `decode` mode at 44100/2 and
16000/1 (resample+channel conversion). Tolerances: lengths
exact, sample SNR >= 90 dB (f32 storage), discards and
discard-unknowns parsed-equal. Fallback: MP2 and garbage must
exit 3 with named reason, no samples guessed. Speed: Python
vs Rust decode same files. Owner video used if present
(first 5 s oracle comparison), never pushed.
"""
import json, math, struct, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ministries.decoder import decode_audio
from ministries.discards import discard_unknowns

BIN = str(ROOT / "rust/tinytunes-core/target/release/tinytunes-core")
failures = []


def snr(ref, got):
    n = min(len(ref), len(got))
    sig = sum(v * v for v in ref[:n])
    err = sum((ref[i] - got[i]) ** 2 for i in range(n))
    return 999.0 if err == 0 else 10 * math.log10(sig / err)


def rust_decode(path, rate, channels, tmp):
    out = Path(tmp) / "out.f32"
    t = time.time()
    p = subprocess.run([BIN, "decode", str(path), str(out),
                        str(rate), str(channels)],
                       capture_output=True, text=True)
    dt = time.time() - t
    meta = json.loads(p.stdout) if p.stdout.strip() else {}
    samples = []
    if out.exists() and p.returncode == 0:
        raw = out.read_bytes()
        samples = list(struct.unpack(f"<{len(raw)//4}f", raw))
    return p.returncode, meta, samples, dt


def check(name, path, tmp):
    for rate, channels in [(44100, 2), (16000, 1)]:
        t = time.time()
        ref, report = decode_audio(Path(path), rate, channels)
        py_dt = time.time() - t
        code, meta, got, rs_dt = rust_decode(path, rate, channels, tmp)
        ok = (code == 0 and len(ref) == len(got)
              and snr(ref, got) >= 90
              and meta.get("decoder") == report.get("decoder"))
        if rate == 44100:
            ok = ok and meta.get("discards") == report.get("discards")
            src = {"decoder": report.get("decoder"),
                   "discards": report.get("discards"),
                   "decoder_report": report}
            ok = ok and meta.get("discard_unknowns") == discard_unknowns(src)
        print(f"{name} {rate}/{channels}: len {len(ref)}={len(got)} "
              f"SNR {snr(ref, got):.1f} dB decoder {meta.get('decoder')} "
              f"py {py_dt:.3f}s rust {rs_dt:.3f}s "
              f"{py_dt/max(rs_dt,1e-9):.1f}x {'PASS' if ok else 'FAIL'}")
        if not ok:
            failures.append(f"{name} {rate}/{channels}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "tone.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i",
             "sine=frequency=440:sample_rate=44100:duration=3",
             "-f", "lavfi", "-i",
             "sine=frequency=660:sample_rate=44100:duration=3",
             "-filter_complex",
             "[0][1]amerge=inputs=2,pan=stereo|c0=c0|c1=c1[a]",
             "-map", "[a]", str(wav)], check=True)
        files = {"wav": wav}
        for name, args in [
                ("flac", []), ("mp3", ["-codec:a", "libmp3lame",
                                        "-b:a", "128k"]),
                ("mp3-64k", ["-codec:a", "libmp3lame", "-b:a", "64k"]),
                ("aac", ["-codec:a", "aac", "-b:a", "128k"])]:
            ext = "flac" if name == "flac" else (
                "m4a" if name == "aac" else "mp3")
            out = Path(tmp) / f"tone-{name}.{ext}"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                            str(wav), *args, str(out)], check=True)
            files[name] = out
        for name, path in files.items():
            check(name, path, tmp)
        # Fallback cases named, no samples guessed.
        mp2 = Path(tmp) / "tone.mp2"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav),
                        "-codec:a", "mp2", "-b:a", "128k", str(mp2)],
                       check=True)
        for name, path in [("mp2-fallback", mp2)]:
            code, meta, got, _ = rust_decode(path, 44100, 2, tmp)
            ok = code == 3 and bool(meta.get("fallback_reason"))
            print(f"{name}: exit {code} reason "
                  f"{meta.get('fallback_reason')!r} "
                  f"{'PASS' if ok else 'FAIL'}")
            if not ok:
                failures.append(name)
        garbage = Path(tmp) / "garbage.bin"
        garbage.write_bytes(b"not audio at all" * 100)
        code, meta, got, _ = rust_decode(garbage, 44100, 2, tmp)
        ok = code == 3 and bool(meta.get("fallback_reason"))
        print(f"garbage-fallback: exit {code} "
              f"{'PASS' if ok else 'FAIL'}")
        if not ok:
            failures.append("garbage")
        owner = ROOT.parent / ("user/media_library/video/24/"
                               "243619634e04d915a449f0b833f4b4830bedd631"
                               "f27802c8001f83bd749c5c8b.mp4")
        if owner.exists():
            ref, report = decode_audio(owner, 44100, 2,
                                       max_seconds=5)
            code, meta, got, rs_dt = rust_decode(owner, 44100, 2, tmp)
            seg = got[:len(ref)]
            ok = code == 0 and snr(ref, seg) >= 90
            print(f"owner-video 5s: SNR {snr(ref, seg):.1f} dB "
                  f"rust full decode {rs_dt:.3f}s "
                  f"{'PASS' if ok else 'FAIL'}")
            if not ok:
                failures.append("owner-video")
    print("GATE", "FAIL " + ",".join(failures) if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

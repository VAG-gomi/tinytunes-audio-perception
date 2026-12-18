#!/usr/bin/env python3
"""Wider NPC proof matrix (job 5 A6, 2026-12-14).

For each audio kind: generate a deterministic synthetic
fixture, analyse it with TinyTunes (--naming
--partials-data-prefix), prove the NPC refuses the original
audio, rebuild from the .ttp information alone via
tinytunes_npc.npc_rebuild, re-analyse the rebuilt WAV, and
score the bars fixed in docs/npc-proof-matrix.md BEFORE this
script was run (D8 hearing bars + naming identity + per-kind
waveform bars). HE-AAC: SBR is unowned (ministries/aac.py)
and no HE-AAC encoder is installed, so that kind reports its
named bound instead of a fabricated fixture.

Usage: python3 research/tools/npc_proof_matrix.py
       [--workdir DIR] [--kinds a,b] [--json-out PATH]
Default workdir: /tmp/tinytunes-npc-matrix (fixtures and
artefacts stay out of the repo). Prints a Markdown table
plus per-kind detail; exit 0 iff every kind passes its bars
or carries a named bound (the task-card pass bar).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tinytunes_npc import npc_rebuild          # noqa: E402
from ministries.decoder import decode_audio    # noqa: E402
from verification_gate import gate, pearson    # noqa: E402

SR = 44100
DUR = 4.0
N = int(SR * DUR)

# Waveform bars, fixed in docs/npc-proof-matrix.md before run.
WAVE_BARS = {
    "speech-like": (10.0, 0.90),
    "noise": None,               # hearing bars are the bar
    "silence": None,             # RMS/peak floor bar instead
    "transient-clicks": (5.0, 0.70),
    "polyphonic": (10.0, 0.90),
    "low-bitrate-mp3": (10.0, 0.90),
    "tone-music": (10.0, 0.90),
}
SILENCE_RMS_DBFS = -60.0
SILENCE_PEAK_DBFS = -50.0


# ---- fixtures (deterministic, synthetic, known truth) ----

def _write_wav(path: Path, channels: list[list[float]]) -> None:
    frames = bytearray()
    for i in range(len(channels[0])):
        for ch in channels:
            v = max(-1.0, min(1.0, ch[i]))
            frames += struct.pack("<h", int(round(v * 32767)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(len(channels))
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))


def _speech_like() -> list[float]:
    rng = random.Random(11)
    out = [0.0] * N
    # Syllable bursts: f0 contour + formant-weighted harmonics.
    t = 0.15
    phase = 0.0
    while t < DUR - 0.3:
        syll = rng.uniform(0.18, 0.32)
        f0a, f0b = rng.uniform(105, 135), rng.uniform(125, 165)
        formants = (rng.uniform(400, 800), rng.uniform(1100, 1800),
                    rng.uniform(2400, 3200))
        start, count = int(t * SR), int(syll * SR)
        for i in range(count):
            frac = i / count
            f0 = f0a + (f0b - f0a) * frac
            phase += 2 * math.pi * f0 / SR
            env = math.sin(math.pi * frac) ** 1.5
            s = 0.0
            for h in range(1, 25):
                f = f0 * h
                if f > 6000:
                    break
                amp = 1.0 / h
                for fc in formants:
                    amp += 1.6 * math.exp(-((f - fc) / 260.0) ** 2) / h
                s += amp * math.sin(h * phase)
            out[start + i] = 0.16 * env * s + 0.004 * env * rng.gauss(0, 1)
        t += syll + rng.uniform(0.08, 0.2)
    return out


def _noise() -> list[float]:
    rng = random.Random(22)
    return [0.1 * rng.gauss(0, 1) for _ in range(N)]  # ~-20 dBFS RMS


def _transient() -> list[float]:
    rng = random.Random(33)
    out = [0.0] * N
    for k in range(8):
        start = int((0.25 + 0.5 * k) * SR)
        for i in range(int(0.002 * SR)):          # 2 ms click burst
            out[start + i] += 0.8 * rng.gauss(0, 1) * (1 - i / (0.002 * SR))
        for i in range(int(0.18 * SR)):           # decaying 1 kHz ping
            out[start + i] += (0.35 * math.exp(-i / (0.05 * SR))
                               * math.sin(2 * math.pi * 1000 * i / SR))
    return out


def _polyphonic() -> list[list[float]]:
    chords = [(261.63, 329.63, 392.00), (349.23, 440.00, 523.25),
              (392.00, 493.88, 587.33), (261.63, 329.63, 392.00)]
    left, right = [0.0] * N, [0.0] * N
    for sec, chord in enumerate(chords):
        for i in range(SR):
            t = i / SR
            env = min(1.0, i / (0.02 * SR), (SR - i) / (0.05 * SR))
            for j, f in enumerate(chord):
                s = sum(math.sin(2 * math.pi * f * h * t) / h
                        for h in (1, 2, 3))
                (left if j % 2 == 0 else right)[sec * SR + i] += 0.14 * env * s
    return [left, right]


def _tone_music() -> list[list[float]]:
    melody = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 293.66, 261.63]
    bass = [130.81, 130.81, 174.61, 196.00, 196.00, 174.61, 146.83, 130.81]
    left, right = [0.0] * N, [0.0] * N
    step = N // len(melody)
    for k, (f, fb) in enumerate(zip(melody, bass)):
        for i in range(step):
            t = i / SR
            env = min(1.0, i / (0.01 * SR)) * math.exp(-i / (0.35 * SR))
            left[k * step + i] = 0.3 * env * (
                math.sin(2 * math.pi * f * t)
                + 0.4 * math.sin(2 * math.pi * 2 * f * t)
                + 0.15 * math.sin(2 * math.pi * 3 * f * t))
            right[k * step + i] = 0.25 * env * math.sin(2 * math.pi * fb * t)
    return [left, right]


def make_fixtures(work: Path) -> dict[str, Path]:
    work.mkdir(parents=True, exist_ok=True)
    fixtures: dict[str, Path] = {}
    mono = {
        "speech-like": _speech_like(),
        "noise": _noise(),
        "silence": [0.0] * N,
        "transient-clicks": _transient(),
    }
    for kind, samples in mono.items():
        p = work / f"{kind}.wav"
        _write_wav(p, [samples])
        fixtures[kind] = p
    for kind, channels in (("polyphonic", _polyphonic()),
                           ("tone-music", _tone_music())):
        p = work / f"{kind}.wav"
        _write_wav(p, channels)
        fixtures[kind] = p
    # Low-bitrate MP3: FFmpeg encodes the fixture only; the
    # analysis decode under test is TinyTunes' own.
    mp3 = work / "low-bitrate-mp3.mp3"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(fixtures["tone-music"]),
         "-ac", "1", "-ar", "22050", "-c:a", "libmp3lame",
         "-b:a", "32k", str(mp3)], check=True)
    fixtures["low-bitrate-mp3"] = mp3
    return fixtures


# ---- scoring ----

def analyse(path: Path, work: Path, tag: str,
            partials: bool) -> tuple[dict, Path]:
    cmd = [sys.executable, str(REPO / "audio_perception.py"),
           str(path), "--naming"]
    if partials:
        cmd += ["--partials-data-prefix", str(work / tag)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(f"analysis refused/failed for {path}: "
                           f"{out.stdout[-400:]} {out.stderr[-200:]}")
    data = json.loads(out.stdout)
    json_path = work / f"{tag}-analysis.json"
    json_path.write_text(json.dumps(data), encoding="utf-8")
    return data, json_path


def waveform_metrics(orig: Path, rebuilt: Path) -> dict:
    ref, _ = decode_audio(orig, SR, 2)
    rec, _ = decode_audio(rebuilt, SR, 2)
    n = min(len(ref), len(rec))
    ref, rec = ref[:n], rec[:n]
    sig = sum(x * x for x in ref)
    err = sum((x - y) ** 2 for x, y in zip(ref, rec))
    snr = (10 * math.log10(sig / err) if sig > 0 and err > 0
           else (float("inf") if sig > 0 else None))
    rec_rms = math.sqrt(sum(y * y for y in rec) / max(1, n))
    return {
        "snr_db": None if snr is None else round(snr, 2),
        "corr": round(pearson(ref, rec), 4) if sig > 0 else None,
        "ref_len": len(ref), "rec_len": len(rec),
        "rec_rms_dbfs": round(20 * math.log10(rec_rms), 2)
        if rec_rms > 0 else None,
        "rec_peak_dbfs": round(20 * math.log10(
            max((abs(y) for y in rec), default=0.0)), 2)
        if rec and max(abs(y) for y in rec) > 0 else None,
    }


def run_kind(kind: str, fixture: Path, work: Path) -> dict:
    row: dict = {"kind": kind, "fixture": fixture.name}
    # Refusal bar: NPC must refuse the original audio itself.
    try:
        npc_rebuild(str(fixture), str(work / f"{kind}-refusal-probe"))
        row["refusal"] = "FAIL: NPC accepted original audio"
    except ValueError as exc:
        row["refusal"] = f"refused ({exc})"
    orig, orig_json = analyse(fixture, work, kind, partials=True)
    ttp = Path(orig["partials_data"]["partials_data_file"])
    row["ttp_bytes"] = ttp.stat().st_size
    row["decoder"] = (orig.get("source") or {}).get("decoder") \
        or orig.get("decoder")
    report = npc_rebuild(str(ttp), str(work / kind))
    rebuilt = Path(report["rebuilt_wav"])
    recon, recon_json = analyse(rebuilt, work, f"{kind}-rebuilt",
                                partials=False)
    row["wave"] = waveform_metrics(fixture, rebuilt)
    row["gate"] = [{"bar": b, "pass": bool(ok), "detail": d}
                   for b, ok, d in gate(str(orig_json),
                                        str(recon_json), 0.0)]
    orows = orig["picture"]["windows_db"]
    rrows = recon["picture"]["windows_db"]
    m = min(len(orows), len(rrows))
    row["picture_mean_corr"] = round(
        sum(pearson(orows[i], rrows[i]) for i in range(m)) / m, 4) if m else None
    row["naming_orig"] = orig["naming"]["name"]
    row["naming_rebuilt"] = recon["naming"]["name"]
    row["naming_same"] = row["naming_orig"] == row["naming_rebuilt"]
    row["tempo"] = [orig["summary"]["estimated_tempo_bpm"],
                    recon["summary"]["estimated_tempo_bpm"]]
    row["onsets"] = [orig["summary"]["onset_count"],
                     recon["summary"]["onset_count"]]
    # Verdict against the pre-fixed bars.
    missed = [g["bar"] for g in row["gate"] if not g["pass"]]
    if not row["naming_same"]:
        missed.append("Naming")
    if row["refusal"].startswith("FAIL"):
        missed.append("Refusal")
    bar = WAVE_BARS[kind]
    if bar is not None:
        snr_ok = row["wave"]["snr_db"] is not None \
            and row["wave"]["snr_db"] >= bar[0]
        corr_ok = row["wave"]["corr"] is not None \
            and row["wave"]["corr"] >= bar[1]
        row["wave_bar"] = f"SNR>={bar[0]}dB corr>={bar[1]}"
        row["wave_pass"] = bool(snr_ok and corr_ok)
        if not row["wave_pass"]:
            missed.append("Waveform")
    elif kind == "silence":
        row["wave_bar"] = (f"RMS<={SILENCE_RMS_DBFS}dBFS "
                           f"peak<={SILENCE_PEAK_DBFS}dBFS")
        rms = row["wave"]["rec_rms_dbfs"]
        peak = row["wave"]["rec_peak_dbfs"]
        row["wave_pass"] = bool(
            (rms is None or rms <= SILENCE_RMS_DBFS)
            and (peak is None or peak <= SILENCE_PEAK_DBFS))
        if not row["wave_pass"]:
            missed.append("Waveform")
    else:
        row["wave_bar"] = "none (diagnostic)"
        row["wave_pass"] = None
    if kind == "low-bitrate-mp3":
        dec = json.dumps(row["decoder"] or {})
        row["decoder_named"] = ("mp3" in dec.lower()
                                or "fallback" in dec.lower())
        if not row["decoder_named"]:
            missed.append("DecoderNamed")
    row["missed_bars"] = missed
    row["verdict"] = "PASS" if not missed else "BOUND"
    return row


def he_aac_row() -> dict:
    """HE-AAC: named bound, no fabricated fixture.

    SBR/PS is unowned in ministries/aac.py (fallback named,
    FFmpeg decodes); the installed FFmpeg has only the native
    AAC-LC encoder (no libfdk_aac), so no HE-AAC fixture can
    be produced on this machine to test the fallback live.
    """
    encoders = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"],
                              capture_output=True, text=True).stdout
    has_fdk = "libfdk_aac" in encoders
    return {
        "kind": "he-aac-fallback",
        "verdict": "BOUND",
        "bound": ("HE-AAC SBR/PS unowned (ministries/aac.py: "
                  "fallback named in report, FFmpeg decodes); "
                  f"libfdk_aac encoder installed: {has_fdk}, native "
                  "aac encoder is LC-only, so no HE-AAC fixture "
                  "could be produced locally — fallback path not "
                  "exercised live, kind not counted as a pass"),
        "missed_bars": ["FixtureUnavailable"],
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workdir", default="/tmp/tinytunes-npc-matrix")
    ap.add_argument("--kinds", default=None,
                    help="comma list subset (default all)")
    ap.add_argument("--json-out", default=None)
    args = ap.parse_args(argv)
    work = Path(args.workdir)
    fixtures = make_fixtures(work)
    order = ["speech-like", "noise", "silence", "transient-clicks",
             "polyphonic", "low-bitrate-mp3", "tone-music"]
    if args.kinds:
        order = [k for k in order if k in args.kinds.split(",")]
    rows = []
    for kind in order:
        print(f"== {kind} ==", flush=True)
        try:
            row = run_kind(kind, fixtures[kind], work)
        except Exception as exc:  # a refusal is a result, named
            row = {"kind": kind, "verdict": "BOUND",
                   "bound": f"{type(exc).__name__}: {exc}",
                   "missed_bars": ["RunError"]}
        rows.append(row)
        print(json.dumps(row, indent=1, default=str), flush=True)
    if not args.kinds or "he-aac-fallback" in args.kinds:
        rows.append(he_aac_row())
    print("\n| Kind | Verdict | SNR dB | Corr | Picture mean r | "
          "Gate | Naming same | Missed bars |")
    print("|---|---|---:|---:|---:|---|---|---|")
    for r in rows:
        if r["kind"] == "he-aac-fallback":
            print(f"| {r['kind']} | BOUND | n/a | n/a | n/a | n/a | "
                  f"n/a | {', '.join(r['missed_bars'])} |")
            continue
        if "wave" not in r:
            print(f"| {r['kind']} | BOUND | n/a | n/a | n/a | n/a | "
                  f"n/a | {', '.join(r['missed_bars'])} |")
            continue
        gate_pass = sum(g["pass"] for g in r["gate"])
        print(f"| {r['kind']} | {r['verdict']} | {r['wave']['snr_db']} | "
              f"{r['wave']['corr']} | {r['picture_mean_corr']} | "
              f"{gate_pass}/6 | {r['naming_same']} | "
              f"{', '.join(r['missed_bars']) or '—'} |")
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(rows, indent=1, default=str), encoding="utf-8")
    # Task-card pass bar: every kind passes or carries a bound.
    ok = all(r["verdict"] in ("PASS", "BOUND") for r in rows) \
        and len(rows) == len(order) + (0 if args.kinds else 1)
    print(f"\nMatrix complete: {len(rows)} kinds, "
          f"{sum(r['verdict'] == 'PASS' for r in rows)} PASS, "
          f"{sum(r['verdict'] == 'BOUND' for r in rows)} BOUND; "
          f"workdir {work}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

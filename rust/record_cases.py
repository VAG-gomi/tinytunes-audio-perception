#!/usr/bin/env python3
"""Record Python oracle behaviour for Rust replay gate.

rust-anything method: record original, replay port, diff.
Cases: synthetic tones/silence/noise + Kun segment if present.
Writes rust/cases/cases.jsonl (inputs as f32le base64 omitted;
deterministic generators named instead, no audio pushed).
"""
import json, math, random, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ministries.bands import _BandFilters
from ministries.picture import _picture_coefficients, _picture_frequencies, _picture_row

SR = 16000
WIN = 4000


def gen(name):
    if name == "silence":
        return [0.0] * SR
    if name == "bass100":
        return [0.5 * math.sin(2 * math.pi * 100 * i / SR) for i in range(SR)]
    if name == "treble4000":
        return [0.5 * math.sin(2 * math.pi * 4000 * i / SR) for i in range(SR)]
    if name == "mixed":
        return [0.3 * math.sin(2 * math.pi * 220 * i / SR)
                + 0.2 * math.sin(2 * math.pi * 880 * i / SR) for i in range(SR)]
    if name == "noise":
        rng = random.Random(42)
        return [rng.uniform(-0.4, 0.4) for _ in range(SR)]
    raise ValueError(name)


def oracle(samples):
    filters = _BandFilters()
    coeffs = _picture_coefficients(_picture_frequencies())
    windows = []
    for start in range(0, len(samples), WIN):
        chunk = samples[start:start + WIN]
        if len(chunk) < WIN // 2:
            break
        bands, sum_sq, sub_rms = filters.process_window(chunk)
        windows.append({"bands": bands, "picture": _picture_row(chunk, coeffs),
                        "sub_rms": [round(v, 6) for v in sub_rms]})
    return windows


def main():
    cases = []
    for name in ["silence", "bass100", "treble4000", "mixed", "noise"]:
        samples = gen(name)
        cases.append({"case": name, "generator": name, "windows": oracle(samples)})
    kun = ROOT.parent / "tinytunes-work" / "kun-segment-orig16k.wav"
    if kun.is_file():
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(kun), "-t", "15",
             "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"],
            capture_output=True, check=True).stdout
        n = len(raw) // 4
        samples = list(struct.unpack(f"<{n}f", raw))
        cases.append({"case": "kun-segment-15s", "generator": "kun-file",
                      "windows": oracle(samples)})
        Path("/tmp/kun15.f32").write_bytes(raw)
    out = ROOT / "rust" / "cases" / "cases.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Kun windows recorded but audio itself not pushed.
    out.write_text("\n".join(json.dumps(c) for c in cases) + "\n")
    print(f"recorded {len(cases)} cases -> {out}")


if __name__ == "__main__":
    main()

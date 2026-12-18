"""Reconstruct audio from TinyTunes' own output (workspace experiment, NOT part of the repo).

The tool's JSON is the latent representation: per 0.25 s window, one
RMS loudness and one 64-bin picture row (dB per frequency, relative to
full scale). This script is the decoder: it turns that representation
back into sound, so the tool's experience can be heard — and so the
reconstruction can be fed back into the tool and compared with the
original. That round trip is the measure of the representation: what
survives it is what the tool actually hears; what is lost is what it
cannot.

Method, stated plainly:
- One picture bin's dB is the amplitude of a sinusoid at that
  frequency (a sine of amplitude A at the bin reads 20*log10(A) dB,
  per the tool's own picture definition).
- The tool is phase-blind, so phases are random, seeded (0) for a
  reproducible result. Random phases are the honest choice: the tool
  does not know them.
- Each window's 64-sine sum is scaled to the window's measured RMS,
  so loudness and spectral balance are the tool's, not the
  synthesizer's.
- Adjacent windows are joined with a 10 ms raised-cosine crossfade.
  Without it, the random-phase jumps click at every 0.25 s boundary
  (a 4 Hz click train the tool would itself read as onsets). The
  crossfade is a synthesis artifact, not a claim about the original;
  10 ms is below the tool's 31.25 ms slice resolution.
- Onsets, tempo, and sections are NOT injected: they must emerge from
  the reconstructed loudness and spectrum, or the comparison will say
  they did not survive.

Numpy is used here only, in the workspace. The tool itself stays
stdlib-only.

Run: python3 reconstruct_from_experience.py <analysis.json> <out.wav>
"""

import json
import math
import sys
import wave

import numpy as np

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window
FADE_SEC = 0.01  # 10 ms crossfade between windows


def main(analysis_path: str, out_path: str) -> None:
    with open(analysis_path) as fh:
        result = json.load(fh)
    freqs = np.array(result["picture"]["frequencies_hz"], dtype=np.float64)
    rows = result["picture"]["windows_db"]
    frames = result["timeline"]
    assert len(rows) == len(frames), f"picture rows {len(rows)} != frames {len(frames)}"

    rng = np.random.default_rng(0)  # deterministic phases
    t = np.arange(N, dtype=np.float64) / SAMPLE_RATE
    out = np.zeros(len(frames) * N, dtype=np.float64)
    fade = int(FADE_SEC * SAMPLE_RATE)
    ramp = np.arange(fade, dtype=np.float64) / fade  # 0 -> ~1
    last_sig = None

    for i, (frame, row) in enumerate(zip(frames, rows)):
        amps = 10.0 ** (np.array(row, dtype=np.float64) / 20.0)
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(freqs))
        sig = (amps * np.sin(2.0 * math.pi * freqs * t[:, None] + phases)).sum(axis=1)
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        cur = math.sqrt(float((sig ** 2).mean()))
        if cur > 0.0:
            sig *= target_rms / cur
        else:
            sig[:] = 0.0
        start = i * N
        if i == 0:
            out[start:start + N] = sig
        else:
            # Crossfade: the previous tail fades out, this head fades in,
            # over the fade samples before the boundary. This window's
            # head plays only inside the blend; its body starts at `start`.
            out[start - fade:start] = out[start - fade:start] * (1.0 - ramp) + sig[:fade] * ramp
            out[start:start + N - fade] = sig[fade:]
        last_sig = sig

    # The last window's tail never gets a boundary after it.
    if last_sig is not None:
        out[-fade:] = last_sig[-fade:]

    # Re-scale every window to its measured RMS. The crossfade above
    # mixes a loud neighbour into a quiet window's tail (the first
    # version read the near-silent window at 0.25 s as -50.6 dB
    # instead of -131.41 dB, and the dip's quiet windows a few dB
    # loud), so the RMS the tool will read is the blend's, not the
    # target's. Scaling each window back to its target makes the
    # loudness the tool measures exact by construction; the blend
    # shape (and its click suppression) stays, only its level is
    # corrected. This is the decoder's correction, found by comparing
    # the first reconstruction with the original.
    for i, frame in enumerate(frames):
        start = i * N
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
        if cur > 0.0 and target_rms > 0.0:
            seg *= target_rms / cur
        elif target_rms == 0.0:
            seg[:] = 0.0

    peak = float(np.max(np.abs(out))) if out.size else 0.0
    print(f"windows {len(frames)}, samples {out.size}, duration {out.size / SAMPLE_RATE:.3f} s")
    print(f"peak amplitude before normalisation {peak:.4f} (full scale is 1.0)")
    if peak > 1.0:
        # Random-phase sine sums have a higher crest factor than the
        # original music, so the loudest window can exceed full scale
        # even though its RMS is correct. Scale the whole file by the
        # peak instead of clipping: one global gain, stated here, so
        # every window's relative loudness and spectrum stay the
        # tool's. The comparison must allow for that global gain.
        gain = 1.0 / peak
        out *= gain
        print(f"normalised by {gain:.4f} ({20.0 * math.log10(gain):.2f} dB); peak now 1.0, nothing clipped")
    # NOTE: the `wave` module writes format code 1 (integer PCM), so a
    # 32-bit float payload would be misread as int32 and decode as
    # constant-magnitude noise (the v3 run: average RMS -6 dB, dynamic
    # range 0.31 dB, 0 onsets). Write the header by hand with format
    # code 3 (IEEE float) instead.
    import struct

    data = out.astype("<f4").tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + len(data), b"WAVE",
        b"fmt ", 16, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 32,
        b"data", len(data),
    )
    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(data)
    print(f"wrote {out_path} (IEEE float WAV)")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

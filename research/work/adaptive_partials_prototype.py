"""Adaptive-frame partials + residual prototype (numpy, workspace).

Encoder tries long frame (4096/hop1024) and short frame
(1024/hop256) per 1 s block, stores one choice bit per block,
keeps the lower-error rebuild. Decoder needs only the stored
partials/residual levels plus the choice bit. Owner direction
2026-12-12 after fast rhythm / white noise changed at rebuild
(no delay measured; transient smearing by the long frame).
"""
import subprocess, sys, json
import numpy as np

SR = 44100
TOP_K = 128
BANDS = 96
BLOCK = SR
CONTEXT = SR // 4
XFADE = 2205  # 50 ms


def decode(path, start, dur):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur),
         "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def band_ids(frame):
    bins = frame // 2 + 1
    edges = 30.0 * (20000.0 / 30.0) ** (np.arange(BANDS + 1) / BANDS)
    freqs = np.arange(bins) * SR / frame
    return np.clip(np.searchsorted(edges, freqs) - 1, 0, BANDS - 1)


def reconstruct_channel(x, frame, hop, rng):
    win = np.hanning(frame)
    padded = np.concatenate([np.zeros(frame), x, np.zeros(frame)])
    starts = range(0, len(padded) - frame + 1, hop)
    frames = np.stack([padded[s:s + frame] * win for s in starts])
    spec = np.fft.rfft(frames, axis=1)
    mag = np.abs(spec)
    bins = frame // 2 + 1
    lo = int(40 * frame / SR); hi = int(18000 * frame / SR)
    keep = np.zeros_like(mag, dtype=bool)
    for i in range(len(frames)):
        m = mag[i]
        peaks = [b for b in range(max(1, lo), min(bins - 1, hi))
                 if m[b] > m[b - 1] and m[b] >= m[b + 1] and m[b] > 0]
        peaks.sort(key=lambda b: -m[b])
        for b in peaks[:TOP_K]:
            keep[i, max(0, b - 1):min(bins, b + 2)] = True
    ids = band_ids(frame)
    resid = np.where(keep, 0, spec)
    band_rms = np.zeros((len(frames), BANDS))
    for band in range(BANDS):
        sel = ids == band
        if sel.any():
            vals = resid[:, sel]
            counts = (~keep[:, sel]).sum(1)
            power = (np.abs(vals) ** 2).sum(1)
            band_rms[:, band] = np.sqrt(power / np.maximum(counts, 1))
    noise = (rng.standard_normal(spec.shape) + 1j * rng.standard_normal(spec.shape))
    noise = np.where(keep, 0, noise)
    for band in range(BANDS):
        sel = ids == band
        if sel.any():
            vals = noise[:, sel]
            counts = (~keep[:, sel]).sum(1)
            rms = np.sqrt((np.abs(vals) ** 2).sum(1) / np.maximum(counts, 1))
            scale = np.where(rms > 0, band_rms[:, band] / np.maximum(rms, 1e-18), 0)
            noise[:, sel] = vals * scale[:, None]
    out_spec = np.where(keep, spec, noise)
    seg = np.fft.irfft(out_spec, n=frame, axis=1) * win
    out = np.zeros(len(padded) + frame)
    norm = np.zeros(len(padded) + frame)
    for i, s in enumerate(starts):
        out[s:s + frame] += seg[i]
        norm[s:s + frame] += win ** 2
    out = np.where(norm > 1e-8, out / np.maximum(norm, 1e-8), 0)
    return out[frame:frame + len(x)]


def reconstruct_stereo(x, frame, hop, seed):
    rng = np.random.default_rng(seed)
    return np.stack([reconstruct_channel(x[:, c], frame, hop, rng)
                     for c in range(2)], axis=1)


def adaptive(x, seed=7):
    n = len(x)
    out = np.zeros_like(x)
    weight = np.zeros(n)
    choices = []
    for bi, start in enumerate(range(0, n, BLOCK)):
        lo = max(0, start - CONTEXT)
        hi = min(n, start + BLOCK + CONTEXT)
        seg = x[lo:hi]
        cands = {}
        for name, frame, hop in (("long", 4096, 1024), ("short", 1024, 256)):
            rec = reconstruct_stereo(seg, frame, hop, seed + bi)
            cands[name] = rec
        # Encoder decision on the block body only; stored as 1 bit.
        body = slice(start - lo, start - lo + min(BLOCK, n - start))
        err = {k: float(((seg[body] - v[body]) ** 2).sum())
               for k, v in cands.items()}
        choice = min(err, key=err.get)
        choices.append(choice)
        rec = cands[choice]
        # Raised-cosine crossfade at block edges.
        keep_lo = start - lo
        keep_hi = keep_lo + min(BLOCK, n - start)
        piece = rec[keep_lo:keep_hi]
        w = np.ones(len(piece))
        if start > 0:
            w[:XFADE] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(XFADE) / XFADE)
        if start + BLOCK < n:
            w[-XFADE:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(XFADE) / XFADE)
        out[start:start + len(piece)] += piece * w[:, None]
        weight[start:start + len(piece)] += w
    out = out / np.maximum(weight, 1e-8)[:, None]
    gain = np.sqrt((x ** 2).sum() / max((out ** 2).sum(), 1e-18))
    return out * gain, choices


def write_wav(path, x):
    import wave
    pcm = np.clip(x, -1, 1)
    with wave.open(path, "wb") as fh:
        fh.setnchannels(2); fh.setsampwidth(2); fh.setframerate(SR)
        fh.writeframes((pcm * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    path, start, dur, prefix = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    x = decode(path, start, dur)
    rec, choices = adaptive(x)
    snr = 10 * np.log10((x ** 2).sum() / ((x - rec) ** 2).sum())
    write_wav(prefix + "-adaptive.wav", rec)
    print(json.dumps({"snr_db": round(float(snr), 2),
                      "blocks": len(choices),
                      "short_blocks": choices.count("short"),
                      "long_blocks": choices.count("long"),
                      "choices": choices}))

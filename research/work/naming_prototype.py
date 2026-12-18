"""Naming prototype: what is sounding, evidence-labelled.

Owner ruling: Muse is the namer first; tool measures, names
labelled OBSERVED / INFERRED / UNKNOWN, noises first.
New since first naming (2026-12-11): partials + residual and
adaptive frame evidence. Rules here are transparent thresholds
on measured features, not a trained model; instrument identity
stays UNKNOWN unless the evidence separates it.
"""
import subprocess, json
import numpy as np

SR = 44100


def decode(path, start, dur):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur),
         "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def features(x):
    mono = x.mean(1)
    frame, hop = 4096, 1024
    win = np.hanning(frame)
    starts = range(0, len(mono) - frame + 1, hop)
    frames = np.stack([mono[s:s + frame] * win for s in starts])
    spec = np.fft.rfft(frames, axis=1)
    mag = np.abs(spec)
    freqs = np.arange(mag.shape[1]) * SR / frame
    power = mag ** 2
    total = power.sum()
    bands = {}
    for name, lo, hi in (("bass", 20, 250), ("mid", 250, 4000), ("treble", 4000, 18000)):
        sel = (freqs >= lo) & (freqs < hi)
        bands[name] = round(float(power[:, sel].sum() / total), 3)
    centroid = float((power * freqs).sum() / total)
    flatness = float(np.median(np.exp(np.log(mag + 1e-12).mean(1)) / (mag.mean(1) + 1e-12)))
    # partial energy fraction, top-128 peaks
    keep_power = 0.0
    for i in range(len(frames)):
        m = mag[i]
        peaks = [b for b in range(4, len(m) - 1)
                 if m[b] > m[b - 1] and m[b] >= m[b + 1]]
        peaks.sort(key=lambda b: -m[b])
        keep = np.zeros(len(m), bool)
        for b in peaks[:128]:
            keep[max(0, b - 1):b + 2] = True
        keep_power += power[i][keep].sum()
    partial_frac = float(keep_power / total)
    # envelope / onsets
    w = 441
    m = len(mono) // w
    env = np.sqrt((mono[:m * w].reshape(m, w) ** 2).mean(1) + 1e-18)
    env_cv = float(env.std() / env.mean())
    jumps = np.diff(np.log(env + 1e-9))
    onset_rate = float((jumps > 0.5).sum() / (len(mono) / SR))
    crest = float(np.max(np.abs(mono)) / (np.sqrt((mono ** 2).mean()) + 1e-12))
    # pitch per 50ms by autocorrelation, 60-800 Hz
    pitches, confs = [], []
    pf, ph = 4410, 2205
    for s in range(0, len(mono) - pf, ph):
        seg = mono[s:s + pf] - mono[s:s + pf].mean()
        if np.sqrt((seg ** 2).mean()) < 1e-4:
            continue
        ac = np.correlate(seg, seg, "full")[pf - 1:]
        lo, hi = SR // 800, SR // 60
        lag = lo + int(np.argmax(ac[lo:hi]))
        conf = ac[lag] / (ac[0] + 1e-18)
        if conf > 0.3:
            pitches.append(SR / lag); confs.append(conf)
    pitch_med = float(np.median(pitches)) if pitches else None
    pitch_conf = float(np.median(confs)) if confs else 0.0
    pitch_spread = float(np.std(np.log2(pitches))) if len(pitches) > 2 else None
    corr = float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]) if x[:, 0].std() and x[:, 1].std() else 1.0
    return {
        "bands": bands, "centroid_hz": round(centroid),
        "flatness": round(flatness, 4),
        "partial_frac": round(partial_frac, 3),
        "residual_frac": round(1 - partial_frac, 3),
        "env_cv": round(env_cv, 3), "onset_rate_per_sec": round(onset_rate, 2),
        "crest": round(crest, 2),
        "pitch_median_hz": round(pitch_med) if pitch_med else None,
        "pitch_confidence": round(pitch_conf, 3),
        "pitch_spread_octaves": round(pitch_spread, 3) if pitch_spread is not None else None,
        "stereo_corr": round(corr, 3),
    }


def name(f):
    """Transparent rules; returns (name, evidence, unknown)."""
    if f["crest"] > 15:
        return ("sparse events in silence",
                f"crest factor {f['crest']}, envelope variation {f['env_cv']}",
                "what the events are")
    if f["partial_frac"] < 0.82 and f["pitch_confidence"] < 0.5:
        return ("noise-like sound, no stable pitch",
                f"residual {f['residual_frac']}, pitch confidence {f['pitch_confidence']}",
                "exact noise source")
    if f["onset_rate_per_sec"] >= 2.5 and f["env_cv"] > 0.8:
        return ("percussive / rhythmic hits",
                f"{f['onset_rate_per_sec']} onsets/s, envelope variation {f['env_cv']}",
                "which drum/instrument")
    if f["pitch_confidence"] >= 0.8 and f["pitch_median_hz"] and f["pitch_median_hz"] <= 200 \
            and f["partial_frac"] > 0.9 and f["onset_rate_per_sec"] < 2.0:
        return ("sustained pitched source, voice-like",
                f"pitch {f['pitch_median_hz']} Hz conf {f['pitch_confidence']}, partials {f['partial_frac']}",
                "voice vs instrument, words")
    if f["partial_frac"] > 0.98 and f["pitch_confidence"] < 0.6:
        return ("sustained tonal bed / pad, no single pitch",
                f"partials {f['partial_frac']}, pitch confidence {f['pitch_confidence']}",
                "which instrument")
    if f["pitch_confidence"] >= 0.6 and f["pitch_median_hz"] and 70 <= f["pitch_median_hz"] <= 500 \
            and f["partial_frac"] > 0.9 and f["onset_rate_per_sec"] < 1.0:
        return ("sustained pitched source, voice-like range",
                f"pitch {f['pitch_median_hz']} Hz conf {f['pitch_confidence']}, partials {f['partial_frac']}",
                "voice vs instrument, words")
    if f["partial_frac"] > 0.95 and f["env_cv"] < 0.45 and f["onset_rate_per_sec"] < 0.5:
        return ("sustained tonal bed / pad",
                f"partials {f['partial_frac']}, low envelope variation {f['env_cv']}",
                "which instrument")
    if f["partial_frac"] > 0.88 and f["bands"]["bass"] > 0.35:
        return ("dense bass-heavy ensemble",
                f"bass share {f['bands']['bass']}, partials {f['partial_frac']}, centroid {f['centroid_hz']} Hz",
                "individual instruments/voices, acoustic vs electronic")
    if f["partial_frac"] > 0.88:
        return ("tonal ensemble with rhythmic layer",
                f"partials {f['partial_frac']}, onsets {f['onset_rate_per_sec']}/s, centroid {f['centroid_hz']} Hz",
                "individual instruments/voices")
    return ("mixed sound, texture only",
            f"partials {f['partial_frac']}, flatness {f['flatness']}",
            "source identity")


CASES = [
    ("white-noise", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-white-noise.wav", 0, 15),
    ("fast-rhythm", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-fast-rhythm.wav", 0, 15),
    ("silence-events", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-silence-event.wav", 0, 15),
    ("beatless-pad", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-beatless-pad.wav", 0, 15),
    ("solo-melody", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-solo-melody.wav", 0, 15),
    ("solo-voice", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-solo-voice.wav", 0, 15),
    ("stereo", "/home/hatch/workspace/tinytunes-work/gate-tests/gate-stereo.wav", 0, 15),
    ("adhan", "/home/hatch/workspace/your_files/tinytunes-kinds-test/adhan-seg20-35.wav", 0, 15),
    ("weight", "/home/hatch/workspace/your_files/tinytunes-weight-session/step2/weight-seg50-80-original.wav", 0, 30),
    ("kun", "/home/hatch/workspace/your_files/kun-full-original.mp3", 120, 30),
]

if __name__ == "__main__":
    out = []
    for label, path, start, dur in CASES:
        f = features(decode(path, start, dur))
        nm, ev, unk = name(f)
        row = {"case": label, "name_inferred": nm, "evidence_observed": ev,
               "unknown": unk, "features": f}
        out.append(row)
        print(f"{label}: INFERRED {nm} | OBSERVED {ev} | UNKNOWN {unk}")
    json.dump(out, open("/home/hatch/workspace/your_files/tinytunes-kinds-test/naming-report.json", "w"), indent=1)

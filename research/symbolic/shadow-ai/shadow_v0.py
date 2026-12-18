#!/usr/bin/env python3
"""TinyTunes Shadow AI v0 runner.

Shadow law: shadow follows body, shadow cannot move body.
Input: NPC reconstruction (B) audio ONLY -- audio rebuilt from TinyTunes
information. Original audio is never read by this runner.
Output: INFERRED label proposals + disagreement log. Gate/UNKNOWN wins.
Rules frozen in SHADOW-CARD.md before scoring: mean-over-patches primary,
abstain if top mean < 0.30, raw top-5 always reported.
"""
import csv, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
MODEL = HERE / "model" / "yamnet_wave15600.onnx"
CLASSMAP = HERE / "model" / "yamnet_class_map.csv"
ABSTAIN = 0.30
PATCH, HOP = 15600, 7800

# Known/burned cases only. Truth/narration/ear from sealed records opened
# 2026-12-16 (run8 ear) and LISTENING-REVEAL.md (micemouse 8). No tuning.
EAR = [
    # case, truth family, body narration story, owner B-vs-A, narration agree
    (1, "machine-cycle", "machine-cycle", "partly", "agree"),
    (2, "sustained-pad", "sustained-pad", "partly", "agree"),
    (3, "stepped", "stepped", "matched", "agree"),
    (4, "swept", "swept", "partly", "partial"),
    (5, "bark-one-body", "layered two-body", "did-not", "agree"),
    (6, "layered-two-body", "layered two-body", "did-not", "agree"),
    (7, "sparse-silence", "sparse-silence", "did-not", "agree"),
    (8, "sparse-padded/event-bed", "sparse-padded/event-bed", "did-not", "partial"),
    (9, "voice-glide", "voice-glide", "matched", "agree"),
    (10, "static-hum", "static-hum", "partly", "agree"),
    (11, "clap/drum percussive", "clap/drum percussive", "partly", "agree"),
    (12, "bass-rhythmic", "machine-cycle", "did-not", "agree"),
    (13, "noise bed", "noise bed", "did-not", "agree"),
    (14, "tonal-high chirp", "tonal-high chirp", "did-not", "agree"),
    (15, "true mixed many-body", "UNKNOWN", "did-not", "agree"),
    (16, "single dense body", "UNKNOWN", "partly", "agree"),
]
MICE = [
    # case, truth, stack, weighted, owner ear short
    (1, "machine-cycle", "sustained-pad", "voice-like", "B low, freq mismatched"),
    (2, "stepped-hybrid", "sustained-pad", "mixed-unknown", "100% matched"),
    (3, "swept-tonal", "sustained-pad", "voice-like", "tune ok, timing delayed, bed breaking"),
    (4, "voice-like (bark_like double_burst)", "sustained-pad", "voice-like", "horn + grgrgrg + rain/FM"),
    (5, "layered two-body", "sustained-pad", "bass-body", "guitar string; B bed raised"),
    (6, "sustained-pad", "sustained-pad", "voice-like", "B rising/falling; motorbike-like"),
    (7, "voice-like (syllabic)", "UNKNOWN", "voice-like", "grr bed high, core low"),
    (8, "machine-cycle", "sparse-padded", "layered", "sound 100%, bars mismatched"),
]

def decode_b(path: Path) -> np.ndarray:
    """Decode reconstruction MP3 to 16 kHz mono float32 via ffmpeg."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def shadow_scores(sess, x: np.ndarray):
    starts = list(range(0, max(1, len(x) - PATCH + 1), HOP)) or [0]
    patches = []
    for s in starts:
        p = x[s:s + PATCH]
        if len(p) < PATCH:
            p = np.pad(p, (0, PATCH - len(p)))
        patches.append(p)
    name = sess.get_inputs()[0].name
    outs = []
    for p in patches:  # fixed [15600] input, one patch per call
        outs.append(sess.run(["scores"], {name: p.astype(np.float32)})[0][0])
    arr = np.stack(outs)
    return arr.mean(axis=0), arr.max(axis=0), len(patches)

def main():
    labels = []
    with open(CLASSMAP) as f:
        for row in csv.DictReader(f):
            labels.append(row["display_name"])
    assert len(labels) == 521, len(labels)
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    cases = []
    for n, truth, narr, ear_ab, ear_narr in EAR:
        cases.append(dict(
            set="run8-ear", case=n, truth=truth, body=narr,
            owner_ear=f"B {ear_ab}; narration {ear_narr}",
            recon=str(WS / "tinytunes-symbolic/displacement/run8/ear/package" / f"Case{n:02d}B.mp3")))
    for n, truth, stack, weighted, ear in MICE:
        cases.append(dict(
            set="micemouse", case=n, truth=truth,
            body=f"stack={stack}; weighted={weighted}", owner_ear=ear,
            recon=str(WS / "your_files/micemouse-listening" / f"Case{n}B.mp3")))
    results, t0 = [], time.time()
    for c in cases:
        p = Path(c["recon"])
        assert p.name.endswith("B.mp3"), p  # reconstruction only, by construction
        x = decode_b(p)
        mean, mx, npatch = shadow_scores(sess, x)
        top = np.argsort(-mean)[:5]
        top5 = [dict(label=labels[i], mean=round(float(mean[i]), 4),
                     max=round(float(mx[i]), 4)) for i in top]
        abstain = bool(mean[top[0]] < ABSTAIN)
        results.append({**c, "recon_sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                        "seconds": round(len(x) / 16000, 2), "patches": npatch,
                        "proposal": "UNKNOWN (abstain)" if abstain else top5[0]["label"],
                        "proposal_label": "INFERRED", "top5": top5})
        print(c["set"], c["case"], c["truth"], "->", results[-1]["proposal"],
              top5[0]["mean"], flush=True)
    out = dict(model="YAMNet ONNX (Google Apache-2.0, bragigmbh export)",
               model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),
               abstain_threshold=ABSTAIN, input="NPC reconstruction B only",
               runtime_s=round(time.time() - t0, 2), cases=results)
    (HERE / "shadow-results.json").write_text(json.dumps(out, indent=1))
    print("runtime", out["runtime_s"], "s for", len(results), "cases")

if __name__ == "__main__":
    main()

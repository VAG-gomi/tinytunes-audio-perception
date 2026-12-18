#!/usr/bin/env python3
"""Hunt#2 fix regression probes. Known/burned B only; negative probes
renamed-A refuse, shuffled map fail, empty/corrupt refuse, gain/padding
stability, determinism. Regression evidence, not proof."""
import csv, hashlib, json, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import onnxruntime as ort
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shadow as S

HERE = Path(__file__).resolve().parent
labels, cmap_hash = S.load_labels()
manifest = json.loads(S.MANIFEST.read_text())["recon_sha256"]
sess = ort.InferenceSession(str(S.MODEL), providers=["CPUExecutionProvider"])
v1 = json.loads((HERE / "shadow-results-v1.json").read_text())
cases = v1["cases"]
out = {}

def pipeline(x):
    y, prep = S.prepare(x)
    art = S.artefact_channels(y)
    arr, _ = S.patch_scores(sess, y)
    mean, mx, frac, churn = S.aggregation(arr, labels)
    return S.decide(mean, mx, frac, labels, art), art

# 1 determinism: rerun 24 through pipeline, compare proposals+scores
det = 0
for c in cases:
    x = S.decode_recon(c["recon"])
    dec, _ = pipeline(x)
    det += (dec["proposal"] == c["proposal"] and
            abs(dec["ranking_score"] - c["ranking_score"]) < 1e-9)
out["determinism"] = f"{det}/24"

# 2 gain stability +-6 dB (applied pre-normalisation, no clipping in float)
gain_changed = []
for c in cases:
    x = S.decode_recon(c["recon"])
    base, _ = pipeline(x)
    for g in (0.5, 2.0):
        dec, _ = pipeline((x * g).astype(np.float32))
        if dec["proposal"] != base["proposal"]:
            gain_changed.append((c["set"], c["case"], g,
                                 base["proposal"], dec["proposal"]))
out["gain_pm6db_proposal_changes"] = gain_changed
out["gain_pm6db_stable"] = f"{48 - len(gain_changed)}/48"

# 3 silence append 2 s: target 0 new/changed proposals
pad_changed = []
for c in cases:
    x = S.decode_recon(c["recon"])
    base, _ = pipeline(x)
    dec, _ = pipeline(np.concatenate([x, np.zeros(32000, dtype=np.float32)]))
    if dec["proposal"] != base["proposal"]:
        pad_changed.append((c["set"], c["case"], base["proposal"], dec["proposal"]))
out["silence_append_2s_proposal_changes"] = pad_changed

# 4 renamed-A refuse: copy an A file to a B-like name in temp, verify refuses.
# (Probe reads A bytes only to prove refusal; never scored.)
with tempfile.TemporaryDirectory() as td:
    a_src = Path(cases[0]["recon"].replace("Case01B.mp3", "Case01A.mp3"))
    fake = Path(td) / "Case01B.mp3"
    shutil.copy(a_src, fake)
    try:
        S.verify_recon(fake, manifest); out["renamed_A"] = "FAIL: accepted"
    except ValueError as e:
        out["renamed_A"] = f"refused ({str(e)[:60]}…)"
    # hash mismatch at a manifest path shape: tampered copy under manifest key
    tampered = Path(td) / "tamperedB.mp3"
    tampered.write_bytes(Path(cases[0]["recon"]).read_bytes() + b"x")
    try:
        S.verify_recon(tampered, {str(tampered): manifest[cases[0]["recon"]]})
        out["tampered_recon"] = "FAIL: accepted"
    except ValueError:
        out["tampered_recon"] = "refused (hash mismatch)"
    # 5 shuffled class map fails loudly
    rows = list(csv.DictReader(open(S.CLASSMAP)))
    rows[0], rows[1] = rows[1], rows[0]
    shuf = Path(td) / "shuffled.csv"
    with open(shuf, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["index", "mid", "display_name"])
        w.writeheader(); w.writerows(rows)
    try:
        S.load_labels(shuf); out["shuffled_map"] = "FAIL: accepted"
    except ValueError:
        out["shuffled_map"] = "refused (index validation)"
    # 6 empty/corrupt refusal (S1)
    empty = Path(td) / "emptyB.mp3"; empty.write_bytes(b"")
    corrupt = Path(td) / "corruptB.mp3"; corrupt.write_bytes(b"not audio" * 100)
    for name, p in (("empty", empty), ("corrupt", corrupt)):
        try:
            S.decode_recon(p); out[name] = "FAIL: accepted"
        except ValueError:
            out[name] = "refused (honest refusal)"

# 7 MP3-vs-wav format agreement: transcode B mp3 -> wav (same decoded
# content, format seam only; NOT NPC wav — bound named in report)
agree = 0; disagreements = []
with tempfile.TemporaryDirectory() as td:
    for c in cases:
        wav = Path(td) / "case.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", c["recon"],
                        "-ac", "1", "-ar", "16000", str(wav)],
                       check=True, capture_output=True)
        dec, _ = pipeline(S.decode_recon(wav))
        if dec["proposal"] == c["proposal"]:
            agree += 1
        else:
            disagreements.append((c["set"], c["case"], c["proposal"], dec["proposal"]))
out["mp3_vs_wav_transcode_agreement"] = f"{agree}/24"
out["mp3_vs_wav_disagreements"] = disagreements

# 8 calibration machinery sanity on synthetic toy (NOT regression cases):
# overconfident scores -> fitted T>1; curve bins sum to n.
rng = np.random.default_rng(0)
toy_scores = rng.uniform(0.01, 0.99, size=(200, 5))
toy_targets = (rng.uniform(size=(200, 5)) <
               1 / (1 + np.exp(-np.log(toy_scores / (1 - toy_scores)) / 3))).astype(float)
fit = S.fit_temperature_nll(toy_scores, toy_targets)
curve = S.calibration_curve(toy_scores, toy_targets)
out["calibration_toy"] = dict(fit=fit, curve_n=sum(b["n"] for b in curve),
                              note="synthetic toy only; no T fitted on cases")

# 9 label mapping coverage
from collections import Counter
out["label_class_counts"] = dict(Counter(S.label_class(l) for l in labels))
out["class_map_sha256"] = cmap_hash
out["resampler_used"] = S._resampler

(HERE / "fix-probe-results.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))

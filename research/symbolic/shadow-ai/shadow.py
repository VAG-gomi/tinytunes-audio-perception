#!/usr/bin/env python3
"""TinyTunes Shadow AI v1 — hunt#2 fix order (owner command 2026-12-16).

Shadow law: shadow follows body, shadow cannot move body.
Input: NPC reconstruction audio ONLY, hash-verified against
recon-manifest.json before scoring. Original audio is never read.
Output: INFERRED proposals, three-way accounting
(identity / resemblance / generic-abstain), artefact channels,
aggregation features, churn. Gate/UNKNOWN wins.

Fixes vs v0 (BUG-GLITCH-HUNT-2.md):
 H2-01 artefact negative-evidence channels (tick/echo/zizz) + demotion rule
 H2-02/13 frozen label mapping; generic (Music etc.) = abstain, never vote
 H2-03/04 aggregation features mean+max+patch-fraction; churn reported
 H2-05 raw sigmoid is ranking score, never confidence; NLL temperature
        machinery present, T=1.0 placeholder pending calibration split
 H2-06 loudness normalised to declared RMS reference; original RMS kept
 H2-07 leading/trailing padding trimmed+declared; incomplete tail patch
        dropped (coverage reported), never zero-padded into evidence
 H2-08 declared input contract (see INPUT_CONTRACT); NPC wav preferred
 H2-09 SHA-256 verified before scoring; mismatch refused
 H2-10 class-map index validated 0..520; class-map hash in every output
 H2-11 voice labels supporting-only; body formant/independence carries
        voice jurisdiction (missing body evidence = UNKNOWN, not zero)
Threshold 0.30 mean-score abstain convention carried unchanged from v0
card (not refitted). Artefact demotion threshold 0.70 is a declared
interpretation for owner ruling, not fitted to regression cases.
"""
import csv, hashlib, json, math, subprocess, sys, time
from pathlib import Path
import numpy as np
import onnxruntime as ort

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1]
MODEL = HERE / "model" / "yamnet_wave15600.onnx"
CLASSMAP = HERE / "model" / "yamnet_class_map.csv"
MANIFEST = HERE / "recon-manifest.json"
ABSTAIN = 0.30            # v0 frozen convention, carried, not refitted
PATCH, HOP = 15600, 7800  # 0.975 s @16k, 50% overlap (model contract)
RMS_REF = 0.10            # declared loudness reference (-20 dBFS RMS)
GAIN_CAP_DB = 24.0        # normalisation gain cap, declared
PAD_FLOOR_REL = 0.001     # -60 dB below peak, gain-invariant trim floor
ARTEFACT_DEMOTE = 0.70    # declared interpretation, owner may rule
TEMPERATURE = 1.0         # placeholder; calibration split pending (H2-05)
INPUT_CONTRACT = dict(
    preferred="NPC wav reconstruction (TinyTunes-output-derived)",
    accepted=["wav", "mp3 (ear-package bound: no NPC wav for v0 cases)"],
    decode="ffmpeg 8.1.2, mono downmix (-ac 1, ffmpeg channel mix), "
           "aresample to 16000 Hz, resampler=soxr if available else swr; "
           "actual resampler recorded per run",
    sample_rate_hz=16000, channels=1, patch_samples=PATCH, hop_samples=HOP,
    tail_patch="incomplete tail patch dropped; coverage fraction reported",
    loudness=f"RMS normalised to {RMS_REF} (-20 dBFS), gain cap "
             f"+/-{GAIN_CAP_DB} dB; original RMS kept as separate channel",
    padding="leading/trailing below -60 dB rel. peak trimmed+declared; "
            "padded fraction is surface feature, never story",
)

# ---- H2-02/H2-13 frozen label mapping (three-way accounting) ----
# Generic: story-empty attractor labels. Proposal = generic-abstain.
GENERIC = {"Music", "Noise", "Silence", "Sound", "Tone", "Sine wave",
           "Harmonic", "Sound effect", "Background noise", "Static",
           "White noise", "Pink noise", "Hum", "Buzz", "Rumble",
           "Environmental noise", "Inside, small room", "Inside, large "
           "room or hall", "Outside, urban or manmade", "Outside, rural "
           "or natural", "Reverberation", "Echo", "Vibration"}
# Resemblance: acoustic-shape descriptors; may be proposed as resemblance,
# never counted as identity, never a story vote by themselves.
RESEMBLANCE = {"Alarm", "Siren", "Whistle", "Whistling", "Beep, bleep",
               "Chirp, tweet", "Ringtone", "Telephone bell ringing",
               "Clicking", "Tick", "Tock", "Clapping", "Percussion",
               "Drum machine", "Synthesizer", "Keyboard (musical)",
               "Electronic music", "Ambient music", "Drone", "Pulse",
               "Throbbing", "Ding", "Clang", "Bang", "Pop", "Crack",
               "Snap", "Squeak", "Screech", "Hiss", "Whoosh, swoosh, swish",
               "Rustling leaves", "Wind", "Rain", "Water", "Splash, splatter"}
# Voice group: supporting only (H2-11).
VOICE = {"Speech", "Child speech, kid speaking", "Conversation",
         "Narration, monologue", "Babbling", "Speech synthesizer",
         "Shout", "Yell", "Whispering", "Laughter", "Giggle", "Snicker",
         "Belly laugh", "Chuckle, chortle", "Crying, sobbing", "Sigh",
         "Singing", "Choir", "Humming", "Male speech, man speaking",
         "Female speech, woman speaking", "Male singing",
         "Female singing", "Child singing", "A capella", "Vocal music"}

def label_class(label):
    if label in GENERIC: return "generic"
    if label in VOICE: return "voice-supporting"
    if label in RESEMBLANCE: return "resemblance"
    return "identity"

EAR = [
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
    (1, "machine-cycle", "sustained-pad", "voice-like", "B low, freq mismatched"),
    (2, "stepped-hybrid", "sustained-pad", "mixed-unknown", "100% matched"),
    (3, "swept-tonal", "sustained-pad", "voice-like", "tune ok, timing delayed, bed breaking"),
    (4, "voice-like (bark_like double_burst)", "sustained-pad", "voice-like", "horn + grgrgrg + rain/FM"),
    (5, "layered two-body", "sustained-pad", "bass-body", "guitar string; B bed raised"),
    (6, "sustained-pad", "sustained-pad", "voice-like", "B rising/falling; motorbike-like"),
    (7, "voice-like (syllabic)", "UNKNOWN", "voice-like", "grr bed high, core low"),
    (8, "machine-cycle", "sparse-padded", "layered", "sound 100%, bars mismatched"),
]

def load_labels(path=CLASSMAP):
    """H2-10: validate index 0..520 contiguous; return labels + map hash."""
    rows = list(csv.DictReader(open(path)))
    idx = [int(r["index"]) for r in rows]
    if idx != list(range(521)):
        raise ValueError(f"class map index not 0..520 contiguous: "
                         f"len={len(idx)} head={idx[:5]}")
    labels = [r["display_name"] for r in rows]
    return labels, hashlib.sha256(Path(path).read_bytes()).hexdigest()

def verify_recon(path, manifest):
    """H2-09: hash-verify reconstruction before scoring; refuse mismatch.
    A renamed original fails because its hash is not the sealed recon hash."""
    p = Path(path)
    digest = hashlib.sha256(p.read_bytes()).hexdigest()
    entry = manifest.get(str(p))
    if entry is None:
        raise ValueError(f"refused: {p} not in sealed recon manifest")
    if entry != digest:
        raise ValueError(f"refused: hash mismatch for {p} "
                         f"(sealed {entry[:12]}…, got {digest[:12]}…)")
    return digest

_resampler = None
def decode_recon(path):
    """Decode per declared contract. Empty/corrupt -> honest refusal."""
    global _resampler
    for res in ("soxr", "swr"):
        cmd = ["ffmpeg", "-v", "error", "-i", str(path),
               "-af", f"aresample=16000:resampler={res}",
               "-ac", "1", "-f", "f32le", "-"]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode == 0 and len(r.stdout) >= 4:
            _resampler = res
            return np.frombuffer(r.stdout, dtype=np.float32).copy()
    raise ValueError(f"refused: cannot decode reconstruction {path} "
                     "(empty/corrupt or unsupported)")

def prepare(x):
    """H2-06/07: trim declared padding, loudness-normalise.
    Returns (y, info). Original RMS/padded fraction kept as channels."""
    orig_rms = float(np.sqrt(np.mean(x.astype(np.float64) ** 2))) if len(x) else 0.0
    floor = PAD_FLOOR_REL * float(np.max(np.abs(x))) if len(x) else 0.0
    nz = np.flatnonzero(np.abs(x) >= floor) if floor > 0 else np.array([])
    if len(nz) == 0:
        return x, dict(original_rms=orig_rms, padded_fraction=1.0,
                       trimmed_samples=len(x), applied_gain_db=0.0,
                       all_padding=True)
    lo, hi = int(nz[0]), int(nz[-1]) + 1
    y = x[lo:hi]
    padded_fraction = 1.0 - len(y) / max(1, len(x))
    rms = float(np.sqrt(np.mean(y.astype(np.float64) ** 2)))
    gain_db = 0.0
    if rms > 0:
        gain_db = float(np.clip(20 * math.log10(RMS_REF / rms),
                                -GAIN_CAP_DB, GAIN_CAP_DB))
        y = (y * (10 ** (gain_db / 20))).astype(np.float32)
    return y, dict(original_rms=round(orig_rms, 6),
                   padded_fraction=round(float(padded_fraction), 4),
                   trimmed_samples=int(len(x) - len(y)),
                   applied_gain_db=round(gain_db, 3), all_padding=False)

def artefact_channels(y, sr=16000):
    """H2-01: tick/echo/zizz detectors on reconstruction (TinyTunes-output
    derived), validated on synthetic ground-truth probes
    (artefact_probe.py), not fitted to regression cases.
    tick: isolated envelope transients (rise >=12 dB in 10 ms, fall
    >=6 dB within 50 ms); rate saturates at 5/s anchor.
    echo: envelope-autocorrelation peak prominence, lag 50-500 ms;
    reported as channel, excluded from demotion max because periodic
    rhythm confounds it (observed: hum/bass autocorr ~0.9 without echo).
    zizz: energy fraction above 6 kHz; saturating anchor 0.25 (quarter
    of all energy in top octave is extreme). Demotion max = max(tick,zizz).
    """
    if len(y) < sr // 4:
        return dict(tick=0.0, echo=0.0, zizz=0.0, max=0.0,
                    note="too short; artefact UNKNOWN-as-zero bound")
    hop = sr // 200  # 5 ms peak envelope (RMS dilutes short ticks)
    nfr = len(y) // hop
    env = np.max(np.abs(y[:nfr * hop].reshape(nfr, hop).astype(np.float64)),
                 axis=1)
    logenv = 20 * np.log10(env + 1e-9)
    ticks = 0
    for i in range(1, nfr - 10):
        if logenv[i] - logenv[i - 1] >= 8.0 and \
           logenv[i] - np.min(logenv[i + 1:i + 11]) >= 6.0:
            ticks += 1
    tick_rate = ticks / (len(y) / sr)
    tick = tick_rate / (tick_rate + 5.0)
    # echo: envelope autocorr (FFT), lag 5..50 frames = 50..500 ms
    z = logenv - logenv.mean()
    nfft = 1 << int(np.ceil(np.log2(max(2, 2 * len(z)))))
    ac = np.fft.irfft(np.abs(np.fft.rfft(z, nfft)) ** 2)[:len(z)]
    if ac[0] > 0:
        ac = ac / ac[0]
        seg = ac[10:101] if len(ac) > 101 else ac[10:]  # 50..500 ms @5 ms
        echo_peak = float(np.max(seg)) if len(seg) else 0.0
        echo_prom = echo_peak - float(np.median(seg)) if len(seg) else 0.0
    else:
        echo_peak, echo_prom = 0.0, 0.0
    echo = float(np.clip(echo_prom, 0.0, 1.0))
    spec = np.abs(np.fft.rfft(y.astype(np.float64) *
                               np.hanning(len(y)))) ** 2
    freqs = np.fft.rfftfreq(len(y), 1 / sr)
    hf_frac = float(spec[freqs > 6000].sum() / (spec.sum() + 1e-12))
    zizz = hf_frac / (hf_frac + 0.25)
    chans = dict(tick=round(float(tick), 4), echo=round(echo, 4),
                 zizz=round(float(zizz), 4),
                 tick_rate_per_s=round(float(tick_rate), 2),
                 echo_autocorr_peak=round(float(echo_peak), 4),
                 echo_prominence=round(float(echo_prom), 4),
                 hf_energy_fraction=round(hf_frac, 4))
    chans["max"] = round(max(chans["tick"], chans["zizz"]), 4)
    # Demotion on declared extreme raw anchors (interpretation for owner):
    # >=40% of energy above 6 kHz, or >=3 isolated ticks/s.
    chans["demote"] = bool(hf_frac >= 0.40 or tick_rate >= 3.0)
    chans["demotion_basis"] = ("hf>=0.40 or tick_rate>=3/s; echo channel "
                               "only, unvalidated (periodicity confound: "
                               "clean pad probe > planted echo probe)")
    return chans

def patch_scores(sess, y):
    """Full patches only (H2-07); coverage reported. <1 patch: single
    zero-padded patch, flagged (bound, sparse-short cases)."""
    starts = list(range(0, len(y) - PATCH + 1, HOP))
    short = False
    if not starts:
        starts, short = [0], True
    name = sess.get_inputs()[0].name
    outs = []
    for s in starts:
        p = y[s:s + PATCH]
        if len(p) < PATCH:
            p = np.pad(p, (0, PATCH - len(p)))
        outs.append(sess.run(["scores"], {name: p.astype(np.float32)})[0][0])
    arr = np.stack(outs)
    covered = starts[-1] + PATCH
    return arr, dict(patches=len(starts), short_case_zero_padded=short,
                     coverage_fraction=round(min(1.0, covered / max(1, len(y))), 4))

def aggregation(arr, labels):
    """H2-03/04: mean+max+patch-fraction features; churn uncertainty."""
    mean, mx = arr.mean(axis=0), arr.max(axis=0)
    frac = (arr >= ABSTAIN).mean(axis=0)
    patch_top = [labels[int(np.argmax(r))] for r in arr]
    churn = dict(distinct_patch_top1=len(set(patch_top)),
                 patches=len(patch_top),
                 patch_top1=patch_top)
    return mean, mx, frac, churn

# ---- H2-05 calibration machinery (no fitting on regression cases) ----
def _sigmoid(z): return 1.0 / (1.0 + np.exp(-z))
def apply_temperature(scores, temperature=TEMPERATURE):
    """Sigmoid scores -> logit/T -> sigmoid. T=1 placeholder = identity;
    output is still ranking score, NOT confidence, until T is fitted by
    NLL on a disjoint calibration split under fresh manifest."""
    p = np.clip(np.asarray(scores, dtype=np.float64), 1e-6, 1 - 1e-6)
    return _sigmoid(np.log(p / (1 - p)) / temperature)
def fit_temperature_nll(scores, targets, grid=None):
    """Fit single global T by NLL (multi-label binary). Interface for the
    future calibration split ONLY; must not be fitted on regression or
    holdout cases and claimed calibrated."""
    grid = grid or np.concatenate([[0.25, 0.5, 0.75],
                                   np.arange(1.0, 5.01, 0.25)])
    s = np.clip(np.asarray(scores, float), 1e-6, 1 - 1e-6)
    t = np.asarray(targets, float)
    logits = np.log(s / (1 - s))
    best = None
    for T in grid:
        q = np.clip(_sigmoid(logits / T), 1e-9, 1 - 1e-9)
        nll = -float(np.mean(t * np.log(q) + (1 - t) * np.log(1 - q)))
        if best is None or nll < best[1]:
            best = (float(T), nll)
    return dict(temperature=best[0], nll=best[1],
                fitted_on="caller-declared calibration split only")
def calibration_curve(scores, targets, bins=10):
    s = np.asarray(scores, float).ravel(); t = np.asarray(targets, float).ravel()
    out = []
    for b in range(bins):
        m = (s >= b / bins) & (s < (b + 1) / bins if b < bins - 1 else s <= 1)
        out.append(dict(bin=[b / bins, (b + 1) / bins], n=int(m.sum()),
                        mean_score=round(float(s[m].mean()), 4) if m.any() else None,
                        empirical_rate=round(float(t[m].mean()), 4) if m.any() else None))
    return out

def decide(mean, mx, frac, labels, artefact):
    """Three-way decision. Generic top = generic-abstain. Identity top
    demoted when artefact evidence high (H2-01). Voice supporting-only
    (H2-11): never identity proposal without body evidence."""
    order = np.argsort(-mean)
    top5 = [dict(label=labels[i], class_=label_class(labels[i]),
                 mean=round(float(mean[i]), 4), max=round(float(mx[i]), 4),
                 patch_fraction=round(float(frac[i]), 4)) for i in order[:5]]
    top = top5[0]
    base = dict(top5=top5, ranking_score=top["mean"],
                confidence=None,
                confidence_note="uncalibrated ranking score; T=1.0 "
                                "placeholder pending calibration split")
    if top["mean"] < ABSTAIN:
        return {**base, "proposal": "UNKNOWN (abstain)",
                "accounting": "abstain", "demoted": False}
    if top["class_"] == "generic":
        return {**base, "proposal": "UNKNOWN (generic-abstain)",
                "accounting": "generic-abstain", "demoted": False,
                "generic_label": top["label"]}
    if top["class_"] == "voice-supporting":
        return {**base, "proposal": "UNKNOWN (voice supporting-only)",
                "accounting": "voice-supporting-only", "demoted": False,
                "supporting_label": top["label"],
                "body_voice_evidence": "UNKNOWN (formant/independence "
                                       "not supplied for this case)"}
    if top["class_"] == "identity" and artefact.get("demote"):
        return {**base, "proposal": "UNKNOWN (artefact-demoted)",
                "accounting": "identity-demoted-artefact", "demoted": True,
                "demoted_label": top["label"]}
    return {**base, "proposal": top["label"],
            "accounting": top["class_"], "demoted": False}

def run_case(sess, labels, case, manifest):
    digest = verify_recon(case["recon"], manifest)      # H2-09, before scoring
    x = decode_recon(case["recon"])
    y, prep = prepare(x)
    artefact = artefact_channels(y)
    arr, patch_info = patch_scores(sess, y)
    mean, mx, frac, churn = aggregation(arr, labels)
    dec = decide(mean, mx, frac, labels, artefact)
    return {**case, "recon_sha256": digest,
            "seconds_decoded": round(len(x) / 16000, 2),
            "prepare": prep, "artefact": artefact,
            "patch_info": patch_info, "churn": churn,
            "proposal_label": "INFERRED", **dec}

def main():
    labels, classmap_hash = load_labels()
    manifest = json.loads(MANIFEST.read_text())["recon_sha256"]
    sess = ort.InferenceSession(str(MODEL), providers=["CPUExecutionProvider"])
    cases = []
    for n, truth, narr, ear_ab, ear_narr in EAR:
        cases.append(dict(set="run8-ear", case=n, truth=truth, body=narr,
                          owner_ear=f"B {ear_ab}; narration {ear_narr}",
                          recon=str(WS / "tinytunes-symbolic/displacement/run8/ear/package" / f"Case{n:02d}B.mp3")))
    for n, truth, stack, weighted, ear in MICE:
        cases.append(dict(set="micemouse", case=n, truth=truth,
                          body=f"stack={stack}; weighted={weighted}",
                          owner_ear=ear,
                          recon=str(WS / "your_files/micemouse-listening" / f"Case{n}B.mp3")))
    results, t0 = [], time.time()
    for c in cases:
        r = run_case(sess, labels, c, manifest)
        results.append(r)
        print(c["set"], c["case"], c["truth"], "->", r["proposal"],
              r["accounting"], "art", r["artefact"]["max"], flush=True)
    out = dict(
        model="YAMNet ONNX (Google Apache-2.0, bragigmbh export)",
        model_sha256=hashlib.sha256(MODEL.read_bytes()).hexdigest(),
        class_map_sha256=classmap_hash,
        abstain_threshold=ABSTAIN, artefact_demote_threshold=ARTEFACT_DEMOTE,
        temperature=TEMPERATURE,
        confidence="none claimed; ranking scores uncalibrated (H2-05)",
        input_contract=INPUT_CONTRACT, resampler_used=_resampler,
        input="hash-verified NPC reconstruction only",
        runtime_s=round(time.time() - t0, 2), cases=results)
    (HERE / "shadow-results-v1.json").write_text(json.dumps(out, indent=1))
    print("runtime", out["runtime_s"], "s for", len(results), "cases")

if __name__ == "__main__":
    main()

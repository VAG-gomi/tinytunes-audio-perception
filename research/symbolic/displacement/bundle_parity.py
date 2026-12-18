#!/usr/bin/env python3
"""Bundle parity gates on declared smoke fixtures only.
Reference producers: A published extract, B frozen FIX3, C connections-clean.
Bundle outputs compared byte/object identical where claimed; .ttp/NPC
compared with frame-choice + quantized-gain semantic differences measured.
"""
import hashlib, json, math, os, struct, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
BUNDLE = os.path.join(ROOT, "bundle/target/release/tinytunes-bundle")
REF_A = "/tmp/refA-target/release/tinytunes-core"
REF_B = os.path.expanduser("~/workspace/tinytunes-symbolic/stack/run/comparator/rust/tinytunes-core/target/release/tinytunes-core")
REF_C = os.path.expanduser("~/workspace/tinytunes-connections-clean/rust/tinytunes-core/target/release/tinytunes-core")
OUT = os.path.join(ROOT, "bundle-out/parity")
FIXTURES = ["glide_stereo", "silence_mono", "two_trains_stereo", "noise_stereo"]

def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{args} rc={r.returncode} {r.stderr[:400]} {r.stdout[:400]}")
    return r.stdout

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    with open(p, "rb") as f: return sha_bytes(f.read())

def ttml_tensors(path):
    with open(path, "rb") as f: data = f.read()
    hlen = struct.unpack("<Q", data[:8])[0]
    header = json.loads(data[8:8+hlen])
    body = data[8+hlen:]
    out = {}
    for name, meta in header.items():
        if name == "__metadata__":
            out[name] = meta; continue
        a, b = meta["data_offsets"]
        out[name] = (meta["dtype"], tuple(meta["shape"]), sha_bytes(body[a:b]))
    return out

def wav_samples(path):
    with open(path, "rb") as f: data = f.read()
    # float wav written by write_float_wav: find data chunk
    i = data.find(b"data")
    size = struct.unpack("<I", data[i+4:i+8])[0]
    raw = data[i+8:i+8+size]
    return list(struct.unpack(f"<{len(raw)//4}f", raw))

def snr_db(ref, got):
    n = min(len(ref), len(got))
    sig = sum(v*v for v in ref[:n]); err = sum((ref[i]-got[i])**2 for i in range(n))
    if err == 0: return float("inf")
    if sig == 0: return float("-inf")
    return 10*math.log10(sig/err)

results = {}
os.makedirs(OUT, exist_ok=True)
for fx in FIXTURES:
    wav = os.path.join(ROOT, "smoke", fx + ".wav")
    d = os.path.join(OUT, fx); os.makedirs(d, exist_ok=True)
    # bundle (fresh prefix)
    summary = json.loads(run([BUNDLE, "bundle", wav, os.path.join(d, "bundle")]))
    # reference views via C decode mode
    run([REF_C, "decode", wav, os.path.join(d, "mono16.f32"), "16000", "1"])
    run([REF_C, "decode", wav, os.path.join(d, "mono44.f32"), "44100", "1"])
    run([REF_C, "decode", wav, os.path.join(d, "stereo44.f32"), "44100", "2"])
    checks = {}
    def cmp_bytes(name, ref_text, bundle_file):
        with open(os.path.join(d, bundle_file), "rb") as f: got = f.read()
        checks[name] = (ref_text.encode().strip() == got.strip())
    def cmp_obj(name, ref_text, bundle_file):
        with open(os.path.join(d, bundle_file)) as f: got = json.load(f)
        checks[name] = (json.loads(ref_text) == got)
    cmp_bytes("core_C", run([REF_C, os.path.join(d, "mono16.f32")]), "bundle-C-core.json")
    cmp_obj("connections_C", run([REF_C, "connections", os.path.join(d, "mono16.f32"), "all", os.path.join(d, "stereo44.f32")]), "bundle-C-connections.json")
    cmp_obj("naming_A", run([REF_A, "naming", os.path.join(d, "mono44.f32")]), "bundle-A-naming.json")
    cmp_obj("naming_C", run([REF_C, "naming", os.path.join(d, "mono44.f32")]), "bundle-C-naming.json")
    cmp_obj("naming_B", run([REF_B, "naming", os.path.join(d, "mono44.f32")]), "bundle-B-naming.json")
    cmp_obj("stereo_C", run([REF_C, "stereo", os.path.join(d, "stereo44.f32")]), "bundle-C-stereo.json")
    cmp_obj("fingerprint_C", run([REF_C, "fingerprint", os.path.join(d, "mono44.f32")]), "bundle-C-fingerprint.json")
    # .ttml: reference analysis = bundle-constructed objects from reference outputs
    core = json.loads(run([REF_C, os.path.join(d, "mono16.f32")]))
    naming = json.loads(run([REF_C, "naming", os.path.join(d, "mono44.f32")]))
    stereo = json.loads(run([REF_C, "stereo", os.path.join(d, "stereo44.f32")]))
    finger = json.loads(run([REF_C, "fingerprint", os.path.join(d, "mono44.f32")]))
    # picture rows from connections rows are inside bundle analysis; reconstruct
    # reference analysis the same declared way using bundle core picture if present
    with open(os.path.join(d, "bundle-C-core.json")) as f: bcore = json.load(f)
    analysis = {
        "picture": {"windows_db": [w["picture"] for w in core["windows"]],
                    "frequencies_hz": core["frequencies_hz"]},
        "melody": {"pitch_hz": core["melody"].get("pitch_hz", [])},
        "timeline": [{"rms_db": w["rms_db"], "bass": w["bands"]["bass"],
                      "mid": w["bands"]["mid"], "treble": w["bands"]["treble"]}
                     for w in core["windows"]],
        "naming": naming, "stereo": stereo, "fingerprint": finger,
    }
    with open(os.path.join(d, "analysis.json"), "w") as f: json.dump(analysis, f)
    run([REF_C, "ml-export", os.path.join(d, "stereo44.f32"), os.path.join(d, "analysis.json"), os.path.join(d, "ref")])
    ref_t = ttml_tensors(os.path.join(d, "ref-ml.ttml"))
    got_t = ttml_tensors(os.path.join(d, "bundle-C-ml.ttml"))
    tensor_cmp = {k: (ref_t.get(k) == got_t.get(k)) for k in sorted(set(ref_t) | set(got_t))}
    # .ttp reference trial encode + decode
    run([REF_C, "ttp-encode", os.path.join(d, "stereo44.f32"), os.path.join(d, "ref")])
    run([REF_C, "ttp-decode", os.path.join(d, "ref-partials.ttp"), os.path.join(d, "ref-rebuilt.wav")])
    run([REF_C, "ttp-decode", os.path.join(d, "bundle-C-partials.ttp"), os.path.join(d, "bundle-ttp-decoded.wav")])
    orig = wav_samples(os.path.join(d, "bundle-C-npc-rebuilt.wav"))  # placeholder replaced below
    # original stereo samples from f32
    with open(os.path.join(d, "stereo44.f32"), "rb") as f: raw = f.read()
    orig = list(struct.unpack(f"<{len(raw)//4}f", raw))
    ref_rec = wav_samples(os.path.join(d, "ref-rebuilt.wav"))
    got_rec = wav_samples(os.path.join(d, "bundle-C-npc-rebuilt.wav"))
    dec_rec = wav_samples(os.path.join(d, "bundle-ttp-decoded.wav"))
    # re-analysis reference on bundle rebuilt wav
    run([REF_C, "decode", os.path.join(d, "bundle-C-npc-rebuilt.wav"), os.path.join(d, "re-mono16.f32"), "16000", "1"])
    run([REF_C, "decode", os.path.join(d, "bundle-C-npc-rebuilt.wav"), os.path.join(d, "re-mono44.f32"), "44100", "1"])
    cmp_bytes("reanalysis_core", run([REF_C, os.path.join(d, "re-mono16.f32")]), "bundle-C-reanalysis-core.json")
    cmp_obj("reanalysis_naming", run([REF_C, "naming", os.path.join(d, "re-mono44.f32")]), "bundle-C-reanalysis-naming.json")
    # frame trial agreement
    trial = json.loads(run([BUNDLE, "frame-trial", wav]))
    results[fx] = {
        "checks": checks,
        "ttml_tensors": tensor_cmp,
        "frame_trial": trial["blocks"],
        "frame_agree": sum(1 for b in trial["blocks"] if b["agree"]),
        "frame_blocks": len(trial["blocks"]),
        "snr_ref_trial_db": snr_db(orig, ref_rec),
        "snr_bundle_db": snr_db(orig, got_rec),
        "npc_vs_ttp_decode_identical": got_rec == dec_rec,
        "ttp_bytes_ref": os.path.getsize(os.path.join(d, "ref-partials.ttp")),
        "ttp_bytes_bundle": os.path.getsize(os.path.join(d, "bundle-C-partials.ttp")),
        "gain_bundle": summary["gain"],
        "total_ms_single": summary["total_ms"],
    }
    print(fx, checks, "ttml", tensor_cmp, "frame", results[fx]["frame_agree"], "/", results[fx]["frame_blocks"],
          "snr ref/bundle", round(results[fx]["snr_ref_trial_db"],2), round(results[fx]["snr_bundle_db"],2),
          "npc==ttpdecode", results[fx]["npc_vs_ttp_decode_identical"])

with open(os.path.join(OUT, "parity-results.json"), "w") as f:
    json.dump(results, f, indent=1, default=str)
print("wrote", os.path.join(OUT, "parity-results.json"))

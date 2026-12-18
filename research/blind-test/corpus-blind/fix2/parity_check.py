"""FIX2 bar-17 parity: Python vs Rust naming exact
label+confidence+evidence+basis, whole-file and timeline windows.
Samples are f32-rounded before both engines (gate_step6 pattern).
Sets: fresh sweep (regenerated, seed 54), old fixtures 96,
burned+pilot clips, Kun/Weight (Rust-decoded mono44).
Fresh holdout is NOT generated here; stage 4 adds it once."""
from __future__ import annotations
import json, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

H = Path.home()
ROOT = H / "workspace/tinytunes-audio-perception"
CB = H / "workspace/tinytunes-blind-test/corpus-blind"
BIN = ROOT / "rust/tinytunes-core/target/release/tinytunes-core"
sys.path.insert(0, str(ROOT))

def f32(samples):
    return [struct.unpack("<f", struct.pack("<f", s))[0] for s in samples]

def rust_naming(samples):
    with tempfile.NamedTemporaryFile(suffix=".f32", delete=False) as fh:
        fh.write(struct.pack("<%df" % len(samples), *samples))
        path = fh.name
    out = subprocess.run([str(BIN), "naming", path],
                         capture_output=True, text=True, timeout=600)
    Path(path).unlink(missing_ok=True)
    if out.returncode != 0:
        raise RuntimeError(f"rust naming failed: {out.stderr[:500]}")
    return json.loads(out.stdout)

def py_naming(samples):
    from ministries.measure import naming_features
    from ministries.naming import name_from_features, naming_timeline
    whole = name_from_features(naming_features(samples))
    timeline = naming_timeline(samples)
    return whole, timeline

def compare(label, samples):
    samples = f32(samples)
    rust = rust_naming(samples)
    whole, timeline = py_naming(samples)
    diffs = []
    def chk(where, a, b):
        if a != b:
            diffs.append(f"{where}: py={a!r} rust={b!r}")
    chk("name", whole["name"], rust["name"])
    chk("confidence", whole["confidence"]["confidence"],
        rust["confidence"]["confidence"])
    chk("evidence", whole["evidence"], rust["evidence"])
    chk("basis", whole["confidence"]["basis"],
        rust["confidence"]["basis"])
    rw = rust["timeline"]["windows"]
    pw = timeline["windows"]
    chk("window_count", len(pw), len(rw))
    for i, (p, r) in enumerate(zip(pw, rw)):
        chk(f"win{i}.name", p["name"], r["name"])
        chk(f"win{i}.confidence", p["confidence"]["confidence"],
            r["confidence"]["confidence"])
        chk(f"win{i}.evidence", p["evidence"], r["evidence"])
        chk(f"win{i}.basis", p["confidence"]["basis"],
            r["confidence"]["basis"])
    caps = []
    ev = whole["evidence"]
    if "counter-evidence cap:" in ev:
        caps = [c.strip() for c in
                ev.split("counter-evidence cap:")[1].split(";")]
    return {"label": label, "ok": not diffs, "diffs": diffs[:5],
            "name": whole["name"],
            "confidence": whole["confidence"]["confidence"],
            "caps": caps, "windows": len(pw)}

def _job(args):
    label, samples = args
    if isinstance(samples, tuple) and samples and samples[0] == "old96":
        sys.path.insert(0, str(ROOT / "research/tools"))
        from naming_route_fixtures import fixture
        samples, _e, _m = fixture(samples[1], samples[2])
    try:
        return compare(label, samples)
    except Exception as e:  # noqa
        return {"label": label, "ok": False, "diffs": [repr(e)],
                "name": None, "confidence": None, "caps": [],
                "windows": 0}

def run_set(name, items, workers=2):
    with ProcessPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_job, items))
    ok = sum(r["ok"] for r in results)
    print(f"{name}: {ok}/{len(results)} exact")
    for r in results:
        if not r["ok"]:
            print("  DIFF", r["label"], r["diffs"])
    return results

if __name__ == "__main__":
    which = sys.argv[1:] or ["fresh_sweep"]
    all_results = {}
    if "fresh_sweep" in which:
        sys.path.insert(0, str(CB / "fix2"))
        import stage1_probe as sp
        manifest = json.loads((CB / "fix2/MANIFEST.json").read_text())
        items = []
        for fam in manifest["families"]:
            for slot in range(4):
                shape = fam["shapes_per_half"][slot]
                dur = fam["duration_multiset_sec_each_half"][
                    (slot + fam["shape_duration_rotation_offset"]) % 4]
                lo, hi = fam["sweep_range"]
                rng, _digest = sp.slot_rng(fam["family"], slot, 0)
                mech = rng.uniform(lo, hi)
                samples = sp.SYNTH[fam["family"]](rng, dur, shape, mech)
                items.append((f"fresh_sweep/{fam['family']}/{slot}",
                              samples))
        all_results["fresh_sweep"] = run_set("fresh_sweep", items)
    if "old96" in which:
        sys.path.insert(0, str(ROOT / "research/tools"))
        from naming_route_fixtures import fixture, FAMILIES
        items = []
        for idx, (fam, _fn) in enumerate(FAMILIES):
            for variant in range(8):
                items.append((f"old96/{fam}/{variant}",
                              ("old96", idx, variant)))
        all_results["old96"] = run_set("old96", items)
    if "burned_pilot" in which:
        from ministries.naming import _decode_mono
        items = []
        for i in range(1, 25):
            path = CB / f"run/clip{i:02d}.wav"
            samples = _decode_mono(path, None)
            items.append((f"burned/clip{i:02d}", samples))
        for fn in ("clip_1_0_h73b.wav", "clip_2_0_26d1.wav",
                   "clip_3_1_suc7.wav", "clip_4_2_7wu7.wav",
                   "clip_5_0_ij96.mp3", "clip_6_1_d5zw.wav"):
            samples = _decode_mono(
                H / "workspace/user/files" / fn, None)
            items.append((f"pilot/{fn}", samples))
        all_results["burned_pilot"] = run_set("burned_pilot", items)
    caps_seen = sorted({c for rs in all_results.values()
                        for r in rs for c in r["caps"]})
    print("caps fired:", caps_seen)
    out = CB / "fix2/parity-results.json"
    out.write_text(json.dumps(all_results, indent=1))
    print("wrote", out)

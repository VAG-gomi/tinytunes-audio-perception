"""Kun/Weight Python<->Rust naming parity exact
label+confidence+evidence+basis, whole + 5s windows.
Input: Rust-decoded mono44 f32 files."""
from __future__ import annotations
import json, struct, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

H = Path.home(); ROOT = H / "workspace/tinytunes-audio-perception"
BIN = ROOT / "rust/tinytunes-core/target/release/tinytunes-core"
sys.path.insert(0, str(ROOT))
SR = 44100; WIDTH = 5 * SR

def load(path):
    data = Path(path).read_bytes()
    return list(struct.unpack("<%df" % (len(data) // 4), data))

def py_window(args):
    samples, = args
    from ministries.measure import naming_features
    from ministries.naming import name_from_features
    n = name_from_features(naming_features(samples))
    return n["name"], n["confidence"]["confidence"], n["evidence"], \
        n["confidence"]["basis"]

def check(label, path):
    samples = load(path)
    rust = json.loads(subprocess.run(
        [str(BIN), "naming", path], capture_output=True,
        text=True, timeout=600).stdout)
    windows = []
    for start in range(0, len(samples), WIDTH):
        seg = samples[start:start + WIDTH]
        if len(seg) < SR:
            break
        windows.append((seg,))
    with ProcessPoolExecutor(max_workers=2) as ex:
        py_wins = list(ex.map(py_window, windows))
    from ministries.measure import naming_features
    from ministries.naming import name_from_features
    whole = name_from_features(naming_features(samples))
    diffs = []
    if whole["name"] != rust["name"]:
        diffs.append(f"whole name {whole['name']} vs {rust['name']}")
    if whole["confidence"]["confidence"] != \
            rust["confidence"]["confidence"]:
        diffs.append("whole confidence")
    if whole["evidence"] != rust["evidence"]:
        diffs.append(f"whole evidence py={whole['evidence']!r} "
                     f"rust={rust['evidence']!r}")
    if whole["confidence"]["basis"] != rust["confidence"]["basis"]:
        diffs.append("whole basis")
    rw = rust["timeline"]["windows"]
    if len(rw) != len(py_wins):
        diffs.append(f"window count {len(py_wins)} vs {len(rw)}")
    for i, ((name, conf, ev, basis), r) in enumerate(zip(py_wins, rw)):
        if name != r["name"] or conf != r["confidence"]["confidence"] \
                or ev != r["evidence"] \
                or basis != r["confidence"]["basis"]:
            diffs.append(f"win{i} py={name}/{conf} "
                         f"rust={r['name']}/{r['confidence']['confidence']}")
    print(label, "whole", whole["name"],
          whole["confidence"]["confidence"],
          "windows", len(py_wins), "diffs", diffs[:5],
          "exact" if not diffs else "DIFF")
    return {"label": label, "windows": len(py_wins), "diffs": diffs,
            "whole_name": whole["name"],
            "whole_confidence": whole["confidence"]["confidence"]}

if __name__ == "__main__":
    results = [check("kun", "/tmp/kun-mono44.f32"),
               check("weight", "/tmp/weight-mono44.f32")]
    out = H / "workspace/tinytunes-blind-test/corpus-blind/fix2/parity-kunweight.json"
    out.write_text(json.dumps(results, indent=1))
    print("wrote", out)

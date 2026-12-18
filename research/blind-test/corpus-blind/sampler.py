#!/usr/bin/env python3
"""TinyTunes corpus-blind sampler — step 1 artifact, fixed before seed.

Workflow (RUBRIC.md is the contract; this header is the checklist):
  1. RUBRIC.md + this file hashed and reported to owner (HASHES.md).
  2. Owner gives ONE seed number + CORA-counting ruling.
  3. Real run (only with --seed AND --i-confirm-real-run):
     fetch ESC-50 meta CSV, stratified draw, download ONLY the 24
     selected audio files, rename clip01..clip24.wav, write truth.json
     sealed and report its SHA-256 WITHOUT printing its contents.
  4. TinyTunes naming runs on renamed clips only; predictions file
     hashed and reported to owner BEFORE truth.json is opened.
  5. Truth opened, scored by RUBRIC.md. One run only; no reseed.

Refusals: no --seed -> refuse. --seed without confirmation -> refuse.
--self-test uses a synthetic fake manifest, no network, proves
determinism/strata/sealing. Network code below is NOT executed in
step 1.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

# TinyTunes texture labels, copied from ministries/naming.py at
# frozen commit fdf622f2e932dc28dabbce9f97eae14b2b4645d7.
NOISE = "noise-like sound, no stable pitch"
PERC = "percussive / rhythmic hits"
SPARSE = "sparse events in silence"
VOICE = "sustained pitched source, voice-like"
VOICE_R = "sustained pitched source, voice-like range"
BED = "sustained tonal bed / pad, no single pitch"
BASS = "dense bass-heavy sound"
LAYERED = "tonal layered sound with rhythmic layer"
MIXED = "mixed sound, texture only"  # never acceptable: generic = MISS
HF_TONAL = "high-frequency tonal sound above core bound"
HF_NOISE = "high-frequency noise-like sound above core bound"

# Eligible ESC-50 classes: class -> (stratum, acceptable labels).
# Mapping fixed before seed; see RUBRIC.md for reasoning.
ELIGIBLE = {
    # stratum noise-bed
    "sea_waves": ("noise-bed", [NOISE]),
    "wind": ("noise-bed", [NOISE]),
    "pouring_water": ("noise-bed", [NOISE]),
    "toilet_flush": ("noise-bed", [NOISE]),
    "washing_machine": ("noise-bed", [NOISE, BASS]),
    "airplane": ("noise-bed", [NOISE, BASS]),
    "chainsaw": ("noise-bed", [NOISE, BASS]),
    # stratum bass-rhythmic
    "helicopter": ("bass-rhythmic", [BASS, LAYERED, PERC]),
    "train": ("bass-rhythmic", [BASS, LAYERED, PERC]),
    "thunderstorm": ("bass-rhythmic", [BASS, NOISE]),
    # stratum percussive
    "clapping": ("percussive", [PERC]),
    "footsteps": ("percussive", [PERC, SPARSE]),
    "keyboard_typing": ("percussive", [PERC]),
    "glass_breaking": ("percussive", [PERC, SPARSE]),
    "fireworks": ("percussive", [PERC, SPARSE]),
    "can_opening": ("percussive", [PERC, SPARSE]),
    # stratum sparse
    "water_drops": ("sparse", [SPARSE]),
    "mouse_click": ("sparse", [SPARSE, PERC]),
    "clock_tick": ("sparse", [SPARSE, PERC]),
    "door_wood_knock": ("sparse", [SPARSE, PERC]),
    "sneezing": ("sparse", [SPARSE]),
    "coughing": ("sparse", [SPARSE]),
    "dog": ("sparse", [SPARSE]),
    "crow": ("sparse", [SPARSE]),
    # stratum voice-pitched
    "crying_baby": ("voice-pitched", [VOICE, VOICE_R]),
    "laughing": ("voice-pitched", [VOICE, VOICE_R, PERC]),
    "cat": ("voice-pitched", [VOICE, VOICE_R]),
    "cow": ("voice-pitched", [VOICE, VOICE_R]),
    "sheep": ("voice-pitched", [VOICE, VOICE_R]),
    "rooster": ("voice-pitched", [VOICE, VOICE_R]),
    "hen": ("voice-pitched", [VOICE, VOICE_R, SPARSE]),
    "pig": ("voice-pitched", [VOICE, VOICE_R, SPARSE]),
    "frog": ("voice-pitched", [VOICE, VOICE_R, PERC]),
    "snoring": ("voice-pitched", [VOICE, VOICE_R, NOISE]),
    # stratum tonal-high
    "siren": ("tonal-high", [VOICE_R, BED]),
    "church_bells": ("tonal-high", [BED, VOICE_R, PERC]),
    "clock_alarm": ("tonal-high", [BED, VOICE_R, PERC]),
    "car_horn": ("tonal-high", [VOICE_R, BED]),
    "crickets": ("tonal-high", [HF_TONAL, BED, NOISE]),
    "chirping_birds": ("tonal-high", [VOICE_R, SPARSE, HF_TONAL]),
    "insects": ("tonal-high", [HF_TONAL, HF_NOISE, NOISE, BED]),
}

# Excluded before seed, with reasons (RUBRIC.md mirrors this).
EXCLUDED = {
    "rain": "pilot kind (rain on tin roof); rules tuned on it",
    "crackling_fire": "frying-sizzle adjacent to pilot kind",
    "brushing_teeth": "scratching adjacent to pilot kind",
    "hand_saw": "scratching adjacent to pilot kind",
    "vacuum_cleaner": "steady machine noise, ceiling-fan adjacent pilot kind",
    "engine": "engine rumble, auto-rickshaw adjacent pilot kind",
    "door_wood_creaks": "no honest single texture family; creaks vary tonal/noise/sparse",
    "drinking_sipping": "very quiet, level-dependent; sparse/noise mapping not honest",
    "breathing": "very quiet, level-dependent; noise mapping not honest at corpus levels",
}

STRATA_QUOTA = {"noise-bed": 4, "bass-rhythmic": 3, "percussive": 4,
                "sparse": 4, "voice-pitched": 5, "tonal-high": 4}
N = sum(STRATA_QUOTA.values())  # 24
PASS_BAR = 20  # >=20/24 texture matches AND zero identity claims

META_URL = "https://raw.githubusercontent.com/karolpiczak/ESC-50/master/meta/esc50.csv"
AUDIO_URL = "https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{filename}"


def draw(seed, manifest):
    """Deterministic stratified draw. manifest: class -> [filenames]."""
    rng = random.Random(seed)
    picks = []
    for stratum in sorted(STRATA_QUOTA):
        classes = sorted(c for c, (s, _) in ELIGIBLE.items() if s == stratum)
        rng.shuffle(classes)
        for cls in classes[:STRATA_QUOTA[stratum]]:
            files = sorted(manifest[cls])
            idx = rng.randrange(len(files))
            picks.append({"class": cls, "stratum": stratum,
                          "filename": files[idx], "index": idx,
                          "acceptable": ELIGIBLE[cls][1]})
    rng.shuffle(picks)  # neutral order: stratum not revealed by clip number
    for i, p in enumerate(picks, 1):
        p["clip"] = f"clip{i:02d}.wav"
    return picks


def seal_truth(picks, out_path):
    """Write truth file, return its SHA-256. Contents not printed."""
    data = json.dumps({"picks": picks}, indent=2, sort_keys=True).encode()
    Path(out_path).write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def fake_manifest():
    return {cls: [f"fake-{cls}-{i:02d}.wav" for i in range(40)]
            for cls in ELIGIBLE}


def self_test():
    m = fake_manifest()
    a = draw(12345, m)
    b = draw(12345, m)
    c = draw(54321, m)
    assert a == b, "same seed must give same picks"
    assert [p["filename"] for p in a] != [p["filename"] for p in c], \
        "different seed must give different picks"
    assert len(a) == N == 24
    from collections import Counter
    counts = Counter(p["stratum"] for p in a)
    assert dict(counts) == STRATA_QUOTA, counts
    assert len({p["class"] for p in a}) == 24, "no class repeats"
    assert [p["clip"] for p in a] == [f"clip{i:02d}.wav" for i in range(1, 25)]
    import tempfile, os
    with tempfile.TemporaryDirectory() as d:
        h = seal_truth(a, os.path.join(d, "truth.json"))
        raw = Path(d, "truth.json").read_bytes()
        assert hashlib.sha256(raw).hexdigest() == h
    # refusal logic
    assert main([]) == 2
    assert main(["--seed", "1"]) == 2
    print("SELF-TEST PASS: determinism, seed sensitivity, strata "
          f"{dict(sorted(counts.items()))}, N=24, no class repeat, "
          "truth sealing hash verified, refusal without seed/confirmation")
    return 0


def real_run(seed, out_dir):
    """NETWORK PATH — not executed in step 1. Downloads meta CSV and
    only the 24 selected audio files (no 600 MB zip). Replacement
    rule: failed download -> next index in same class, logged, max
    3 attempts per clip, then abort whole run (no reseed)."""
    import csv, io, urllib.request
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(META_URL) as r:
        rows = list(csv.DictReader(io.TextIOWrapper(r, encoding="utf-8")))
    manifest = {}
    for row in rows:
        manifest.setdefault(row["category"], []).append(row["filename"])
    picks = draw(seed, manifest)
    log = []
    for p in picks:
        files = sorted(manifest[p["class"]])
        for attempt in range(3):
            fname = files[(p["index"] + attempt) % len(files)]
            try:
                with urllib.request.urlopen(AUDIO_URL.format(filename=fname)) as r:
                    data = r.read()
                (out / p["clip"]).write_bytes(data)
                if attempt:
                    log.append(f"{p['clip']}: replacement index "
                               f"{p['index']}->{(p['index']+attempt) % len(files)} "
                               f"after download failure")
                    p["filename"] = fname
                break
            except Exception as e:  # named failure, mechanical replacement
                log.append(f"{p['clip']}: attempt {attempt} failed: {e}")
        else:
            print("ABORT: download failed 3x; run void, no reseed. Log:")
            print("\n".join(log))
            return 1
    h = seal_truth(picks, out / "truth.json")
    (out / "download-log.txt").write_text("\n".join(log) or "no failures")
    print(f"24 clips written to {out}; truth sealed, SHA-256 {h}")
    print("Next: naming on renamed clips only; predictions hashed "
          "and reported BEFORE truth.json is opened.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--i-confirm-real-run", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out-dir", default="corpus-blind-run")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.seed is None:
        print("REFUSED: no --seed. Owner seed comes after hashes reported.",
              file=sys.stderr)
        return 2
    if not args.i_confirm_real_run:
        print("REFUSED: real sampling needs --i-confirm-real-run.",
              file=sys.stderr)
        return 2
    return real_run(args.seed, args.out_dir)


if __name__ == "__main__":
    sys.exit(main())

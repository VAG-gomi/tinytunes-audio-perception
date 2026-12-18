#!/usr/bin/env python3
"""Run the verification gate on diverse audio kinds (blind-spot hunt).

For each test file: analyse with the current tool, reconstruct with
the accepted spread+envelope decoder, analyse the reconstruction,
compute the proposed D8 bars. Prints the tool's own reading of the
original (tempo, onsets, sections, timbre) beside the bars, so a
blind spot in the reading itself is visible, not only in the gate.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verification_gate import gate

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(BASE, "tinytunes-work", "gate-tests")
TOOL = os.path.join(BASE, "tinytunes-audio-perception", "audio_perception.py")
DECODER = os.path.join(BASE, "tinytunes-work", "spread_envelope_decoder.py")

KINDS = [
    ("solo voice (adhan, real)", "gate-solo-voice.wav"),
    ("solo melody (piano-like)", "gate-solo-melody.wav"),
    ("white noise", "gate-white-noise.wav"),
    ("silence with events", "gate-silence-event.wav"),
    ("beatless pad", "gate-beatless-pad.wav"),
    ("fast rhythm 180 BPM", "gate-fast-rhythm.wav"),
    ("stereo, different channels", "gate-stereo.wav"),
]


def analyse(path, out):
    with open(out, "w") as fh:
        subprocess.run([sys.executable, TOOL, path], stdout=fh, check=True)
    return json.load(open(out))


for label, name in KINDS:
    stem = name[:-4]
    src = os.path.join(TESTS, name)
    orig_json = os.path.join(TESTS, stem + "-analysis.json")
    recon_wav = os.path.join(TESTS, stem + "-reconstruction.wav")
    recon_json = os.path.join(TESTS, stem + "-reconstruction-analysis.json")
    orig = analyse(src, orig_json)
    dec = subprocess.run([sys.executable, DECODER, orig_json, recon_wav],
                         capture_output=True, text=True, check=True)
    m = re.search(r"normalised by [0-9.]+ \((-?[0-9.]+) dB\)", dec.stdout)
    gain = float(m.group(1)) if m else 0.0
    recon = analyse(recon_wav, recon_json)
    s = orig["summary"]
    print(f"=== {label} ===")
    print(f"tool reading: tempo {s['estimated_tempo_bpm']}, onsets {s['onset_count']}, "
          f"sections {len(orig['sections'])} {[x['label'] for x in orig['sections']]}, "
          f"harmonic {orig['separation']['overall_harmonic_fraction']}, "
          f"timbre centroid {orig['timbre']['median_centroid_hz']} "
          f"flatness {orig['timbre']['median_flatness']}, "
          f"melody yin {orig['melody']['yin_frames']}/{len(orig['melody']['pitch_hz'])}")
    print(f"recon reading: tempo {recon['summary']['estimated_tempo_bpm']}, "
          f"onsets {recon['summary']['onset_count']}, sections {len(recon['sections'])}, "
          f"flatness {recon['timbre']['median_flatness']}, "
          f"melody yin {recon['melody']['yin_frames']}")
    passed = 0
    for bar, ok, detail in gate(orig_json, recon_json, gain):
        print(f"  {'PASS' if ok else 'FAIL'}  {bar:9s} {detail}")
        passed += ok
    print(f"  MEASURABLE BARS: {passed}/6 (decoder gain {gain} dB)")
    print()

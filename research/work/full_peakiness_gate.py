#!/usr/bin/env python3
"""Full-song peakiness reconstruction + gate (2026-12-12)."""
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, TOOL, BASE
from attempt_engine_v4 import shield_account
from peakiness_channel import decode

orig = json.load(open(os.path.join(BASE, "tinytunes-work", "kun-full-peak.json")))
decoder = Decoder(orig)
peakiness = np.maximum(np.array(orig["peakiness"]["windows"], dtype=float), 1.0) ** 0.5
audio = decode(decoder, 0, peakiness)
wav = os.path.join(BASE, "tinytunes-work", "kun-reconstruction-peakiness.wav")
write_wav(wav, audio)
mp3 = os.path.join(BASE, "your_files", "kun-reconstruction-peakiness.mp3")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, mp3], check=True)
out = subprocess.run([sys.executable, TOOL, wav], capture_output=True, text=True, check=True)
recon = json.loads(out.stdout)
json.dump(recon, open(os.path.join(BASE, "tinytunes-work", "kun-recon-peak.json"), "w"))
print("orig summary", orig["summary"])
print("recon summary", recon["summary"])
print("shield harvest:", {d: round(v["harvest"], 3)
                           for d, v in shield_account(orig, recon).items()})
print("flatness median orig/recon", orig["timbre"]["median_flatness"],
      recon["timbre"]["median_flatness"])
print("yin frames orig/recon", orig["melody"]["yin_frames"],
      recon["melody"]["yin_frames"])
print("harmonic orig/recon", orig["separation"]["overall_harmonic_fraction"],
      recon["separation"]["overall_harmonic_fraction"])

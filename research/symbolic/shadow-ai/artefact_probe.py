#!/usr/bin/env python3
"""Synthetic ground-truth validation for artefact detectors (H2-01).
Detectors must fire on planted artefact, stay low on clean controls.
Not fitted to regression cases."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import shadow as S
sr = 16000; t = np.arange(4 * sr) / sr; rng = np.random.default_rng(1)
sine = (0.3 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
pad = (0.2 * np.sin(2 * np.pi * 220 * t) + 0.15 * np.sin(2 * np.pi * 331 * t)).astype(np.float32)
clicks = sine.copy()
for s in range(0, len(t), sr // 2):  # tick-tick 2/s
    clicks[s:s + 80] += np.hanning(80).astype(np.float32) * 0.9
echo = sine.copy(); echo[int(0.2 * sr):] += 0.6 * sine[:-int(0.2 * sr)]
# echo on a burst train (envelope echo visible)
burst = np.zeros_like(sine)
for s in range(0, len(t), sr):
    burst[s:s + sr // 10] = 0.5 * np.sin(2 * np.pi * 660 * t[s:s + sr // 10])
burst_echo = burst.copy(); burst_echo[int(0.25 * sr):] += 0.7 * burst[:-int(0.25 * sr)]
zizz = (sine + 0.5 * rng.standard_normal(len(t)).astype(np.float32) *
        np.sin(2 * np.pi * 7000 * t)).astype(np.float32)
noise = (0.3 * rng.standard_normal(len(t))).astype(np.float32)
probes = dict(clean_sine=sine, clean_pad=pad, tick_train_2hz=clicks,
              sine_plus_echo200ms=echo, burst_train=burst,
              burst_plus_echo250ms=burst_echo, sine_plus_hf_zizz=zizz,
              white_noise=noise)
out = {k: S.artefact_channels(v) for k, v in probes.items()}
(Path(__file__).parent / "artefact-probe-results.json").write_text(
    json.dumps(out, indent=1))
for k, v in out.items():
    print(k, "tick", v["tick"], v["tick_rate_per_s"], "/s echo", v["echo"],
          "zizz", v["zizz"], "hf", v["hf_energy_fraction"], "max", v["max"])

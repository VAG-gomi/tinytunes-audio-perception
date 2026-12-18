#!/usr/bin/env python3
"""Make diverse gate-test audio (option 3: hunt for blind spots).

Kinds the gate has never seen: solo melody (piano-like), white
noise, silence with events, beatless pad, fast rhythm above the
150 BPM half-rate limit, and stereo with different channels. The
solo voice test uses the existing adhan recording (cut separately).
All 30 s, 16 kHz, written to workspace/tinytunes-work/gate-tests/.
"""
import math
import os
import wave

import numpy as np

SR = 16000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate-tests")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def write_wav(name, samples, channels=1):
    path = os.path.join(OUT, name)
    data = np.clip(samples, -1.0, 1.0)
    frames = (data * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(frames)
    print("wrote", path)


def note(freq, dur, decay=2.5, harmonics=(1.0, 0.5, 0.25, 0.12)):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-decay * t)
    sig = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t)
              for i, a in enumerate(harmonics))
    return 0.5 * env * sig / sum(harmonics)


# 1. Solo melody: piano-like notes, a simple tune with rests, 30 s.
melody = np.zeros(SR * 30)
scale = [261.6, 293.7, 329.6, 349.2, 392.0, 440.0, 493.9, 523.3]
tune = [0, 2, 4, 7, 4, 2, 0, None, 1, 3, 5, 4, 2, 1, 0, None,
        4, 4, 5, 7, 5, 4, 2, None, 0, 2, 4, 2, 0, None]
pos = 0.0
for step in tune:
    if step is not None:
        seg = note(scale[step], 1.0)
        start = int(pos * SR)
        melody[start:start + len(seg)] += seg[:max(0, len(melody) - start)]
    pos += 1.0
write_wav("gate-solo-melody.wav", melody)

# 2. White noise, 30 s, steady level.
write_wav("gate-white-noise.wav", 0.3 * rng.standard_normal(SR * 30))

# 3. Silence with events: near-silence, three tones and two clicks.
sil = 0.0005 * rng.standard_normal(SR * 30)
for at, freq in ((5.0, 440.0), (15.0, 660.0), (25.0, 330.0)):
    seg = note(freq, 2.0, decay=1.0)
    start = int(at * SR)
    sil[start:start + len(seg)] += seg
for at in (10.0, 20.0):
    start = int(at * SR)
    sil[start:start + 80] += 0.8 * rng.standard_normal(80)
write_wav("gate-silence-event.wav", sil)

# 4. Beatless pad: slow chords crossfading, no onsets, 30 s.
pad = np.zeros(SR * 30)
chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6),
          (196.0, 246.9, 293.7), (220.0, 261.6, 329.6)]
for i, chord in enumerate(chords):
    start = int(i * 7.5 * SR)
    dur = int(10 * SR)
    t = np.arange(dur) / SR
    env = np.sin(np.pi * np.arange(dur) / dur) ** 2
    sig = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
              for f in chord) / len(chord)
    seg = 0.4 * env * sig
    end = min(len(pad), start + dur)
    pad[start:end] += seg[:end - start]
write_wav("gate-beatless-pad.wav", pad)

# 5. Fast rhythm: 180 BPM beats (above the 150 BPM half-rate limit).
fast = np.zeros(SR * 30)
beat = 60.0 / 180.0
t = 0.0
while t < 30.0:
    start = int(t * SR)
    seg = note(150.0, 0.15, decay=18.0, harmonics=(1.0, 0.6, 0.3))
    end = min(len(fast), start + len(seg))
    fast[start:end] += seg[:end - start]
    t += beat
write_wav("gate-fast-rhythm.wav", fast)

# 6. Stereo: low melody left, high melody right, different tunes.
left = np.zeros(SR * 30)
right = np.zeros(SR * 30)
for i in range(15):
    seg = note(scale[i % 4] / 2, 2.0, decay=1.5)
    start = int(i * 2.0 * SR)
    left[start:start + len(seg)] += seg
    seg = note(scale[7 - (i % 4)], 2.0, decay=1.5)
    right[start:start + len(seg)] += seg
stereo = np.empty((SR * 30, 2))
stereo[:, 0] = left
stereo[:, 1] = right
write_wav("gate-stereo.wav", stereo, channels=2)

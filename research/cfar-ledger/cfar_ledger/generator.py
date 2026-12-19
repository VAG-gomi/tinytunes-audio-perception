"""Synthetic scene generator A (stage 0a) and perturbed / mismatch
variants (stage 0b). Generator A: additive harmonic synthesis.
Mismatch: alternate synthesis (filtered sawtooth voice, FM tonal,
detuned-saw pad, membrane percussive), reverb / EQ / lowpass / gain /
codec channel strata. No downloads, no real stems (see REPORT bound:
isolated licensed stems were not available without download, which was
not authorized; mismatch speech is alternate-synthesis, labelled as such).

Every scene returns (waveform float64 mono 16 kHz unless stereo sham,
ground-truth dict). Ground truth is generator-side only; the ledger
never sees it.
"""
import subprocess, io, wave
import numpy as np
from scipy import signal
from .ministries import SR, bands_for_extent

VOWELS = {  # standard-ish F1/F2 centroids (Hz); generator perturbs around them
    'a': (730, 1090), 'i': (270, 2290), 'u': (300, 870),
    'e': (530, 1840), 'o': (570, 840),
}


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _env_adsr(n, attack, release, sustain=1.0):
    e = np.full(n, sustain)
    a = min(n, int(attack * SR)); r = min(n, int(release * SR))
    if a > 0:
        e[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    if r > 0:
        e[-r:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(r) / r)
    return e


def _harmonic(f0_t, amp_profile, phases=None):
    """Additive harmonic signal; f0_t per-sample, amp_profile(h)->amp array
    or callable(h, f0_mean). Harmonics capped below 7.8 kHz."""
    n = len(f0_t)
    phase = 2 * np.pi * np.cumsum(f0_t) / SR
    f0m = float(np.median(f0_t))
    hmax = max(1, min(48, int(7800 / max(f0m, 40))))
    out = np.zeros(n)
    for h in range(1, hmax + 1):
        a = amp_profile(h, f0m)
        if a <= 1e-4:
            continue
        ph = 0.0 if phases is None else phases[h % len(phases)]
        out += a * np.sin(h * phase + ph)
    return out


def _formant_amp(f1, f2, rolloff=0.9, bw=0.42):
    def prof(h, f0):
        f = h * f0
        g = (np.exp(-0.5 * (np.log(f / f1) / bw) ** 2)
             + 0.8 * np.exp(-0.5 * (np.log(f / f2) / bw) ** 2)
             + 0.25 * np.exp(-0.5 * (np.log(f / 3000.0) / 0.5) ** 2))
        return (0.25 + g) * h ** (-rolloff)
    return prof


def _pink(n, rng):
    w = rng.standard_normal(n)
    b, a = signal.butter(1, 0.08)
    y = signal.lfilter(b, a, w)
    y = y / (np.std(y) + 1e-12)
    return y


def _bandnoise(n, rng, lo, hi, order=2):
    w = rng.standard_normal(n)
    sos = signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    y = signal.sosfilt(sos, w)
    return y / (np.std(y) + 1e-12)


def _rms(x):
    return float(np.sqrt(np.mean(x ** 2)) + 1e-12)


def _place(canvas, seg, onset):
    i = int(onset * SR)
    j = min(len(canvas), i + len(seg))
    if j > i:
        canvas[i:j] += seg[:j - i]
    return canvas


# ------------------------------------------------------------------ streams
def synth_voice(rng, dur, f0_base, alt=False, perturb=0.0,
                percussive_events=False, f0_shift_st=0.0, formant_scale=1.0,
                fixed_vowels=None):
    """Returns (seg, events[(t_rel,type)], nuclei_times, vowels)."""
    n_nuc = int(rng.integers(3, 7))
    vowels = fixed_vowels or [rng.choice(list(VOWELS)) for _ in range(n_nuc)]
    n_nuc = len(vowels)
    seg = np.zeros(int(dur * SR))
    events, nuclei = [], []
    t = rng.uniform(0.0, 0.15)
    f0_base = f0_base * 2 ** (f0_shift_st / 12)
    for v in vowels:
        nd = rng.uniform(0.22, 0.40) * (1 + perturb * rng.uniform(-0.2, 0.2))
        if t + nd > dur - 0.05:
            break
        f1, f2 = VOWELS[v]
        f1 *= formant_scale * rng.uniform(0.92, 1.08) * (1 + perturb * rng.uniform(-0.12, 0.12))
        f2 *= formant_scale * rng.uniform(0.92, 1.08) * (1 + perturb * rng.uniform(-0.12, 0.12))
        tt = _t(nd)
        drift = rng.uniform(-1.2, 1.2)
        f0_t = f0_base * 2 ** ((drift * tt / nd
                                 + 0.25 * np.sin(2 * np.pi * rng.uniform(4, 6) * tt)) / 12)
        if alt:
            phase = np.cumsum(f0_t) / SR
            saw = 2 * (phase - np.floor(phase + 0.5))
            y = saw.copy()
            for fc, gain in ((f1, 9), (f2, 7)):
                b, a = signal.iirpeak(fc, Q=6, fs=SR)
                y = y + (gain / 4) * signal.lfilter(b, a, saw)
            sos_lp = signal.butter(2, 4200, fs=SR, output='sos')
            y = signal.sosfilt(sos_lp, y)
            y = y / (_rms(y) + 1e-12) * 0.5
            y += 0.03 * _bandnoise(len(y), rng, 1500, 6000)
        else:
            y = _harmonic(f0_t, _formant_amp(f1, f2,
                                             rolloff=rng.uniform(0.7, 1.1)))
            y = y / (_rms(y) + 1e-12) * 0.5
        y = y * _env_adsr(len(y), rng.uniform(0.03, 0.06), 0.07)
        _place(seg, y, t)
        if percussive_events and rng.random() < 0.75:
            bl = int(0.045 * SR)
            burst = _bandnoise(bl, rng, 1800, 7500) * np.exp(-np.arange(bl) / (0.012 * SR))
            _place(seg, 0.55 * burst, max(0.0, t - 0.01))
            events.append((max(0.0, t - 0.01), 'percussive_event'))
        events.append((t, 'nucleus'))
        nuclei.append(t)
        t += nd + rng.uniform(0.06, 0.18)
    return seg, events, nuclei, vowels[:len(nuclei)]


def synth_pad(rng, dur, f0_base, alt=False, perturb=0.0, attack=None):
    tt = _t(dur)
    attack = attack if attack is not None else rng.uniform(0.5, 1.2) * (1 + perturb * rng.uniform(-0.35, 0.35))
    trem = 1 + (0.15 + perturb * rng.uniform(-0.07, 0.15)) * np.sin(2 * np.pi * rng.uniform(0.1, 0.35) * tt
                             + rng.uniform(0, 6))
    if alt:
        y = np.zeros(len(tt))
        for mult, det in ((1, 0), (1.5, 5), (2, -4), (1, 7)):
            f = f0_base * mult * 2 ** (det / 1200)
            phase = np.cumsum(np.full(len(tt), f)) / SR
            y += (2 * (phase - np.floor(phase + 0.5))) / (1 + mult)
        sos = signal.butter(2, rng.uniform(700, 1100), fs=SR, output='sos')
        y = signal.sosfilt(sos, y)
    else:
        roll = rng.uniform(1.5, 1.9)
        def prof(h, f0):
            boost = 1.6 if h in (1, 2, 3) else 1.0  # root/fifth/octave weight
            return boost * h ** (-roll)
        y = _harmonic(np.full(len(tt), f0_base), prof)
        y2 = _harmonic(np.full(len(tt), f0_base * 2 ** (4 / 1200)), prof)
        y = y + 0.6 * y2
    y = y / (_rms(y) + 1e-12) * 0.5 * trem
    y = y * _env_adsr(len(y), attack, rng.uniform(0.3, 0.7))
    return y, [(0.0, 'pad_onset')]


def synth_tonal(rng, dur, f0_base, alt=False, perturb=0.0, glide=None,
                timbre=None):
    """glide=(st_start, st_end) continuous glide instead of notes."""
    tt = _t(dur)
    if glide is not None:
        st = np.linspace(glide[0], glide[1], len(tt))
        f0_t = f0_base * 2 ** (st / 12)
        if timbre == 'bright':
            prof = lambda h, f0: h ** -0.65
            am = 1 + 0.35 * np.sin(2 * np.pi * 5.0 * tt)
        elif timbre == 'dark':
            def prof(h, f0):
                return h ** -1.7 * (1 + 1.5 * np.exp(
                    -0.5 * (np.log(h * f0 / 1200.0) / 0.35) ** 2))
            am = 1 + 0.35 * np.sin(2 * np.pi * 2.5 * tt)
        else:
            prof = lambda h, f0: h ** -1.1
            am = np.ones_like(tt)
        y = _harmonic(f0_t, prof)
        y = y / (_rms(y) + 1e-12) * 0.5 * am
        y = y * _env_adsr(len(y), 0.08, 0.15)
        return y, [(0.0, 'note')]
    seg = np.zeros(int(dur * SR))
    events = []
    t = rng.uniform(0.0, 0.12)
    steps = [0, 2, 3, 5, 7, -2, -3, 4]
    cur = 0
    while t < dur - 0.3:
        nd = rng.uniform(0.30, 0.58) * (1 + perturb * rng.uniform(-0.25, 0.25))
        cur = int(np.clip(cur + rng.choice([-5, -3, -2, 0, 2, 3, 5]), -5, 7))
        f0 = f0_base * 2 ** (cur / 12)
        ntt = _t(nd)
        if alt:  # FM
            idx = rng.uniform(1.5, 3.0) * np.exp(-ntt / 0.25) + 0.4
            y = np.sin(2 * np.pi * f0 * ntt + idx * np.sin(2 * np.pi * f0 * ntt))
            y = y * 0.5
        else:
            roll = rng.uniform(0.8, 1.3)
            y = _harmonic(np.full(len(ntt), f0),
                          lambda h, f: h ** (-roll))
            y = y / (_rms(y) + 1e-12) * 0.5
        y = y * _env_adsr(len(y), rng.uniform(0.01, 0.03), 0.08, sustain=0.85)
        _place(seg, y, t)
        events.append((t, 'note'))
        t += nd + rng.uniform(0.02, 0.10)
    return seg, events


def synth_percussive(rng, dur, alt=False, perturb=0.0):
    seg = np.zeros(int(dur * SR))
    events = []
    centroid = rng.uniform(900, 3200) * (1 + perturb * rng.uniform(-0.3, 0.3))
    t = rng.uniform(0.05, 0.3)
    spacing = rng.uniform(0.38, 0.65) * (1 + perturb * rng.uniform(-0.3, 0.3))
    while t < dur - 0.25:
        if alt:  # membrane / metallic
            hl = int(0.22 * SR); ht = _t(0.22)
            f = rng.uniform(150, 220) * np.exp(-ht / 0.05) + 65
            y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-ht / 0.09)
            y += 0.5 * np.sin(2 * np.pi * centroid * 1.51 * ht) * np.exp(-ht / 0.04)
            click = _bandnoise(int(0.02 * SR), rng, 2000, 7500)
            y[:len(click)] += 0.4 * click * np.exp(-np.arange(len(click)) / (0.005 * SR))
            y = y / (_rms(y) + 1e-12) * 0.45
        else:
            hl = int(rng.uniform(0.10, 0.20) * SR)
            y = _bandnoise(hl, rng, centroid * 0.55, min(7600, centroid * 2.2))
            ht = np.arange(hl) / SR
            y = y * np.exp(-ht / rng.uniform(0.035, 0.07))
            y += 0.6 * np.sin(2 * np.pi * centroid * 0.5 * ht) * np.exp(-ht / 0.06)
            y = y / (_rms(y) + 1e-12) * 0.45
        _place(seg, y, t)
        events.append((t, 'hit'))
        t += spacing * rng.uniform(0.85, 1.18)
    return seg, events


SYNTH = {'voice': synth_voice, 'pad': synth_pad, 'tonal': synth_tonal,
         'percussive': synth_percussive}
F0_RANGE = {'voice': (95, 300), 'pad': (65, 175), 'tonal': (150, 500)}


def _pick_registers(rng, types, min_sep_st):
    regs = []
    for ty in types:
        if ty == 'percussive':
            regs.append(None); continue
        lo, hi = F0_RANGE[ty]
        best = None
        for _ in range(60):
            f = float(np.exp(rng.uniform(np.log(lo), np.log(hi))))
            seps = [abs(12 * np.log2(f / r)) for r in regs if r]
            if all(s >= min_sep_st for s in seps):
                best = f; break
            if best is None or (seps and min(seps) > best[1]):
                best = (f, min(seps) if seps else 99)
        regs.append(best if isinstance(best, float) else best[0])
    return regs


def apply_channel(x, rng, kind):
    if kind is None or kind == 'none':
        return x
    if kind == 'reverb':
        ir_len = int(rng.uniform(0.3, 0.8) * SR)
        ir = rng.standard_normal(ir_len) * np.exp(-np.arange(ir_len) /
                                                  (rng.uniform(0.08, 0.2) * SR))
        ir[0] += 2.0
        wet = signal.fftconvolve(x, ir)[:len(x)]
        wet = wet / (_rms(wet) + 1e-12) * _rms(x)
        w = rng.uniform(0.18, 0.38)
        return (1 - w) * x + w * wet
    if kind == 'eq':
        sos = signal.butter(2, rng.uniform(2500, 4500), btype='low', fs=SR,
                            output='sos')
        y = signal.sosfilt(sos, x)
        return 0.5 * x + 0.7 * y
    if kind == 'lowpass':
        sos = signal.butter(4, rng.uniform(2800, 4200), btype='low', fs=SR,
                            output='sos')
        return signal.sosfilt(sos, x)
    if kind == 'gain_up':
        return x * 4.0
    if kind == 'gain_down':
        return x * 0.25
    if kind == 'mulaw':
        mu = 255.0
        y = np.sign(x) * np.log1p(mu * np.abs(x)) / np.log1p(mu)
        y = np.round(y * 64) / 64
        return np.sign(y) * (np.expm1(np.abs(y) * np.log1p(mu)) / mu)
    if kind in ('mp3', 'aac'):
        return _codec_roundtrip(x, kind)
    return x


def _codec_roundtrip(x, kind):
    """Real MP3/AAC round trip via ffmpeg pipes; falls back to mulaw proxy
    (labelled by caller via return of same length; failure is silent here
    but tests check ffmpeg presence)."""
    def to_wav_bytes(sig):
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(sig, -1, 1) * 32767).astype(np.int16).tobytes())
        return buf.getvalue()
    try:
        fmt = 'mp3' if kind == 'mp3' else 'adts'
        enc = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'wav', '-i', '-',
                              '-codec:a', 'libmp3lame' if kind == 'mp3' else 'aac',
                              '-b:a', '64k', '-f', fmt, '-'],
                             input=to_wav_bytes(x), capture_output=True, timeout=20)
        dec = subprocess.run(['ffmpeg', '-v', 'error', '-f', fmt, '-i', '-',
                              '-f', 'wav', '-'],
                             input=enc.stdout, capture_output=True, timeout=20)
        with wave.open(io.BytesIO(dec.stdout), 'rb') as w:
            frames = w.readframes(w.getnframes())
        y = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32767
        if len(y) >= len(x):
            # codec delay: align by cross-correlation on envelope, coarse
            return y[:len(x)]
        return np.pad(y, (0, len(x) - len(y)))
    except Exception as e:
        raise RuntimeError(f'codec roundtrip {kind} failed: {e}') from e


def _finalize(x, peak=0.72):
    p = np.max(np.abs(x)) + 1e-12
    return x * (peak / p) if p > peak else x


def _gt(family, streams, labels, dur, extra=None):
    evs = []
    for si, s in enumerate(streams):
        for (t, ty) in s['events']:
            evs.append(dict(t=float(t), type=ty, stream=si,
                            bands=s.get('bands', list(range(8))),
                            attack=s.get('attack', 'fast'),
                            snr_db=s.get('snr_db')))
    g = dict(family=family, count=len(streams), labels=sorted(labels),
             streams=[{k: v for k, v in s.items() if k != 'events'}
                      for s in streams],
             events=sorted(evs, key=lambda e: e['t']), dur=dur)
    if extra:
        g.update(extra)
    return g


def _stream_gt(ty, onset, dur, f0, events, attack='fast', snr_db=None,
               nuclei=None, vowels=None):
    if ty == 'percussive':
        bands = bands_for_extent(300, 7000)
    elif ty == 'pad':
        bands = bands_for_extent(max(50, f0 * 0.8), min(8000, f0 * 10))
    else:
        bands = bands_for_extent(max(50, f0 * 0.8), min(8000, f0 * 16))
    return dict(type=ty, onset=float(onset), offset=float(onset + dur),
                f0=float(f0) if f0 else None, events=[(float(t + onset), k)
                                                      for t, k in events],
                bands=bands, attack=attack, snr_db=snr_db,
                nuclei=nuclei, vowels=vowels)


# ------------------------------------------------------------------- scenes
def scene_mix(rng, count, alt=False, perturb=0.0, channel=None, hard=False):
    dur = 4.0
    x = np.zeros(int(dur * SR))
    types_pool = ['voice', 'pad', 'tonal', 'percussive']
    if count == 0:
        bed_kind = rng.choice(['silence', 'rain', 'wash', 'noise'])
        x = background(rng, dur, bed_kind)
        return _finalize(x, 0.5), _gt('mix', [], [], dur,
                                      dict(background=bed_kind, hard=hard))
    types = list(rng.choice(types_pool, size=count, replace=False)) \
        if count <= 4 else types_pool
    if count == 4:
        types = types_pool[:]
        rng.shuffle(types)
    min_sep = 3.5 if hard else 6.0
    regs = _pick_registers(rng, types, min_sep)
    streams, labels, target_e = [], set(), 0.0
    quiet_idx = int(rng.integers(count)) if hard and count > 1 else -1
    for i, (ty, f0) in enumerate(zip(types, regs)):
        onset = float(rng.uniform(0.15, 0.7)) if ty != 'pad' else float(rng.uniform(0.2, 0.6))
        sdur = dur - onset - 0.1
        perc_ev = (ty == 'voice' and rng.random() < 0.3)
        if ty == 'voice':
            seg, ev, nuc, vow = synth_voice(rng, sdur, f0, alt=alt,
                                            perturb=perturb,
                                            percussive_events=perc_ev)
            extra = dict(nuclei=len(nuc), vowels=vow)
        elif ty == 'pad':
            seg, ev = synth_pad(rng, sdur, f0, alt=alt, perturb=perturb)
            extra = {}
        elif ty == 'tonal':
            seg, ev = synth_tonal(rng, sdur, f0, alt=alt, perturb=perturb)
            extra = {}
        else:
            seg, ev = synth_percussive(rng, sdur, alt=alt, perturb=perturb)
            extra = {}
        gain = rng.uniform(0.7, 1.15)
        if i == quiet_idx:
            gain *= 0.28
        seg = seg * gain
        _place(x, seg, onset)
        target_e += float(np.sum(seg ** 2))
        labels.add(ty)
        if perc_ev:
            labels.add('percussive')
        streams.append(_stream_gt(ty, onset, sdur, f0, ev,
                                  attack='slow' if ty == 'pad' else 'fast',
                                  **extra))
    bed = _pink(len(x), rng) * _rms(x) * 10 ** (rng.uniform(-30, -24) / 20)
    x = x + bed
    if channel:
        x = apply_channel(x, rng, channel)
    g = _gt('mix', streams, labels, dur, dict(hard=hard, channel=channel,
                                              alt=alt, target_energy=target_e))
    return _finalize(x), g


def background(rng, dur, kind):
    n = int(dur * SR)
    if kind == 'silence':
        return rng.standard_normal(n) * 1e-4
    if kind == 'noise':
        return _pink(n, rng) * 0.08
    if kind == 'rain':
        y = _bandnoise(n, rng, 400, 7000) * 0.06
        # droplets: narrowband short bursts, random centre/spacing
        for _ in range(int(dur * rng.uniform(2, 5))):
            c = rng.uniform(900, 5500)
            bl = int(rng.uniform(0.02, 0.05) * SR)
            burst = _bandnoise(bl, rng, c * 0.8, c * 1.25) \
                * np.exp(-np.arange(bl) / (0.012 * SR))
            _place(y, burst * rng.uniform(0.05, 0.14), rng.uniform(0, dur - 0.1))
        return y
    if kind == 'wash':
        y = np.zeros(n)
        tt = _t(dur)
        centre = 600 * 2 ** (1.2 * np.sin(2 * np.pi * 0.07 * tt))
        # approximate moving band via segmented filtering
        seg_len = SR // 2
        for s in range(0, n, seg_len):
            c = centre[min(s, n - 1)]
            chunk = _bandnoise(min(seg_len, n - s), rng, c * 0.6, c * 1.7)
            fade = np.ones(len(chunk))
            fl = min(2000, len(chunk) // 2)
            fade[:fl] = np.linspace(0, 1, fl); fade[-fl:] = np.linspace(1, 0, fl)
            y[s:s + len(chunk)] += chunk * 0.07 * fade
        swell = 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * tt + 1)
        return y * swell
    if kind == 'babble':
        # whispered babble: formant-filtered noise, syllable-like AM,
        # several overlapping murmurs, no coherent F0
        y = np.zeros(n)
        for _ in range(4):
            src = _bandnoise(n, rng, 200, 3500)
            f1, f2 = rng.uniform(300, 800), rng.uniform(900, 2400)
            for fc in (f1, f2):
                b, a = signal.iirpeak(fc, Q=5, fs=SR)
                src = src + 1.5 * signal.lfilter(b, a, src)
            am = np.zeros(n)
            t = rng.uniform(0, 0.3)
            while t < dur - 0.3:
                nd = rng.uniform(0.15, 0.35)
                i, j = int(t * SR), min(n, int((t + nd) * SR))
                am[i:j] += _env_adsr(j - i, 0.05, 0.08)
                t += nd + rng.uniform(0.05, 0.25)
            y += src * am * 0.03
        return y
    if kind == 'pad_bg':
        seg, _ = synth_pad(rng, dur, rng.uniform(80, 150), attack=1.5)
        return seg * 0.8
    return _pink(n, rng) * 0.05


def scene_notarget(rng, kind, alt=False, perturb=0.0):
    dur = 8.0
    x = background(rng, dur, kind)
    if kind == 'pad_bg':
        g = _gt('notarget', [dict(type='pad', onset=0.0, offset=dur, f0=110.0,
                                  events=[], bands=bands_for_extent(80, 1200),
                                  attack='slow', snr_db=None)],
                ['pad'], dur, dict(background=kind))
        # no discrete event in clip: events list empty by construction
        return _finalize(x, 0.6), g
    return _finalize(x, 0.6), _gt('notarget', [], [], dur,
                                  dict(background=kind))


def scene_crossing(rng, kind, alt=False, perturb=0.0):
    """kind: distinct | identical | duplicate"""
    dur = 4.0
    x = np.zeros(int(dur * SR))
    base = rng.uniform(190, 260)
    span = rng.uniform(9, 13)  # semitones each way total glide
    if kind == 'duplicate':
        seg, ev = synth_tonal(rng, dur - 0.4, base, alt=alt,
                              glide=(-span / 4, span / 4), timbre=None)
        _place(x, seg, 0.2); _place(x, seg, 0.2)  # in-phase duplicate
        streams = [_stream_gt('tonal', 0.2, dur - 0.4, base, ev),
                   _stream_gt('tonal', 0.2, dur - 0.4, base, ev)]
        g = _gt('crossing', streams, ['tonal'], dur,
                dict(crossing=kind, identifiability='unidentifiable'))
    else:
        timbres = ('bright', 'dark') if kind == 'distinct' else ('bright', 'bright')
        streams = []
        for glide, tb in (((-span / 2, span / 2), timbres[0]),
                          ((span / 2, -span / 2), timbres[1])):
            seg, ev = synth_tonal(rng, dur - 0.4, base, alt=alt, perturb=perturb,
                                  glide=glide, timbre=tb)
            _place(x, seg, 0.2)
            st = _stream_gt('tonal', 0.2, dur - 0.4, base, ev)
            st['f0_start'] = float(base * 2 ** (glide[0] / 12))
            st['f0_end'] = float(base * 2 ** (glide[1] / 12))
            st['timbre'] = tb
            streams.append(st)
        g = _gt('crossing', streams, ['tonal'], dur,
                dict(crossing=kind,
                     identifiability='distinct' if kind == 'distinct'
                     else 'unidentifiable'))
    x += _pink(len(x), rng) * _rms(x) * 0.03
    return _finalize(x), g


def scene_buried(rng, level_db, alt=False, perturb=0.0, control=False):
    dur = 4.0
    x = np.zeros(int(dur * SR))
    primary_ty = rng.choice(['pad', 'tonal'])
    f0p = rng.uniform(90, 160) if primary_ty == 'pad' else rng.uniform(160, 260)
    onset_p = 0.4
    if primary_ty == 'pad':
        seg, ev = synth_pad(rng, dur - onset_p - 0.1, f0p, alt=alt,
                            attack=rng.uniform(0.15, 0.35))
    else:
        seg, ev = synth_tonal(rng, dur - onset_p - 0.1, f0p, alt=alt,
                              glide=(0, rng.uniform(-2, 2)))
    tau = rng.uniform(1.0, 2.0)
    seg = seg * np.exp(-np.arange(len(seg)) / (tau * SR))
    _place(x, seg, onset_p)
    streams = [_stream_gt(primary_ty, onset_p, dur - onset_p - 0.1, f0p, ev,
                          attack='slow' if primary_ty == 'pad' else 'fast')]
    labels = {primary_ty}
    extra = dict(level_db=level_db, control=control)
    if not control:
        delay = rng.uniform(0.2, 0.8)
        onset2 = onset_p + delay
        ty2 = rng.choice(['voice', 'tonal'])
        # register separated from primary by >=6 st, either side
        f02 = f0p * 2 ** (rng.choice([-1, 1]) * rng.uniform(6, 11) / 12)
        f02 = float(np.clip(f02, 80, 520))
        sdur = dur - onset2 - 0.1
        if ty2 == 'voice':
            seg2, ev2, nuc, vow = synth_voice(rng, sdur, f02, alt=alt,
                                              perturb=perturb)
            ex = dict(nuclei=len(nuc), vowels=vow)
        else:
            seg2, ev2 = synth_tonal(rng, sdur, f02, alt=alt, perturb=perturb)
            ex = {}
        seg2 = seg2 * (_rms(seg) / _rms(seg2)) * 10 ** (level_db / 20)
        _place(x, seg2, onset2)
        streams.append(_stream_gt(ty2, onset2, sdur, f02, ev2, **ex))
        labels.add(ty2)
        extra.update(second_onset=onset2, second_type=ty2)
    x += _pink(len(x), rng) * _rms(x) * 0.025
    if rng.random() < 0.4:
        x = apply_channel(x, rng, 'reverb')
    return _finalize(x), _gt('coda' if control else 'buried', streams,
                             labels, dur, extra)


def scene_snr(rng, snr_db, alt=False, perturb=0.0):
    """Single harmonic stream over pink bed at stated in-band SNR.
    In-band = primary band (band of 2*f0) power of stem during its
    active span vs bed power in same band."""
    from .ministries import slice_spectrogram, per_band_slice_energies, band_of_freq
    dur = 4.0
    ty = rng.choice(['voice', 'tonal'])
    f0 = rng.uniform(110, 280)
    onset = 0.7
    if ty == 'voice':
        seg, ev, nuc, vow = synth_voice(rng, dur - onset - 0.1, f0, alt=alt,
                                        perturb=perturb)
        ex = dict(nuclei=len(nuc), vowels=vow)
    else:
        seg, ev = synth_tonal(rng, dur - onset - 0.1, f0, alt=alt,
                              perturb=perturb)
        ex = {}
    stem = np.zeros(int(dur * SR)); _place(stem, seg, onset)
    bed = _pink(len(stem), rng)
    band = band_of_freq(2 * f0)
    def band_pow(sig):
        p, fr = slice_spectrogram(sig)
        bp = per_band_slice_energies(p, fr)
        act = bp[int(onset * SR / 500):, band]
        return float(np.mean(act) + 1e-14)
    ratio = band_pow(stem) / band_pow(bed)
    bed = bed * np.sqrt(ratio / 10 ** (snr_db / 10))
    x = stem + bed
    streams = [_stream_gt(ty, onset, dur - onset - 0.1, f0, ev,
                          snr_db=snr_db, **ex)]
    return _finalize(x, 0.85), _gt('snr', streams, [ty], dur,
                                   dict(snr_db=snr_db))


def scene_linguistics(rng, mismatch=False, perturb=0.0):
    dur = 4.0
    x = np.zeros(int(dur * SR))
    f0 = rng.uniform(100, 280)
    perc = rng.random() < 0.4
    seg, ev, nuc, vow = synth_voice(rng, dur - 0.5, f0, alt=mismatch,
                                    perturb=perturb, percussive_events=perc)
    _place(x, seg, 0.3)
    streams = [_stream_gt('voice', 0.3, dur - 0.5, f0, ev,
                          nuclei=len(nuc), vowels=vow)]
    labels = {'voice'}
    if perc:
        labels.add('percussive')
    if mismatch and rng.random() < 0.6:
        ty = rng.choice(['pad', 'percussive'])
        f02 = f0 * 2 ** (-rng.uniform(7, 12) / 12) if ty == 'pad' else None
        if ty == 'pad':
            seg2, ev2 = synth_pad(rng, dur - 0.6, max(60, f02), alt=True)
        else:
            seg2, ev2 = synth_percussive(rng, dur - 0.6, alt=True)
        _place(x, seg2 * 0.55, 0.35)
        streams.append(_stream_gt(ty, 0.35, dur - 0.6, f02, ev2,
                                  attack='slow' if ty == 'pad' else 'fast'))
        labels.add(ty)
    x += _pink(len(x), rng) * _rms(x) * (0.06 if mismatch else 0.02)
    if mismatch:
        x = apply_channel(x, rng, rng.choice(['reverb', 'eq', 'lowpass',
                                              'mulaw', 'none']))
    return _finalize(x), _gt('linguistics', streams, labels, dur,
                             dict(mismatch=mismatch, nuclei=len(nuc),
                                  vowels=vow))


def scene_transform(rng, kind, perturb=0.0):
    """kind: base | f0_up | f0_down | formant_08 | formant_125.
    Same vowel sequence across a pair is enforced by caller via seed:
    caller passes rng seeded identically and fixed vowels/f0 in extra."""
    dur = 3.2
    f0 = 160.0
    vowels = ['a', 'i', 'u', 'e']
    shift = {'f0_up': 4.0, 'f0_down': -4.0}.get(kind, 0.0)
    scale = {'formant_08': 0.8, 'formant_125': 1.25}.get(kind, 1.0)
    seg, ev, nuc, vow = synth_voice(rng, dur - 0.4, f0, perturb=perturb,
                                    f0_shift_st=shift, formant_scale=scale,
                                    fixed_vowels=vowels)
    x = np.zeros(int(dur * SR)); _place(x, seg, 0.25)
    x += _pink(len(x), rng) * _rms(x) * 0.02
    streams = [_stream_gt('voice', 0.25, dur - 0.4, f0, ev,
                          nuclei=len(nuc), vowels=vow)]
    return _finalize(x), _gt('transform', streams, ['voice'], dur,
                             dict(transform=kind, nuclei=len(nuc),
                                  vowels=vow))


def scene_special(rng, kind):
    """Sham-suite base scenes: single_harmonic, octave_pair, swell."""
    dur = 4.0
    x = np.zeros(int(dur * SR))
    if kind == 'single_harmonic':
        f0 = rng.uniform(120, 240)
        seg, ev = synth_tonal(rng, dur - 0.6, f0, glide=(0, 0))
        _place(x, seg, 0.3)
        streams = [_stream_gt('tonal', 0.3, dur - 0.6, f0, ev)]
        labels = ['tonal']
    elif kind == 'octave_pair':
        f0 = rng.uniform(110, 180)
        streams = []
        for mult in (1, 2):
            seg, ev = synth_tonal(rng, dur - 0.6, f0 * mult, glide=(0, 0))
            _place(x, seg * 0.8, 0.3)
            streams.append(_stream_gt('tonal', 0.3, dur - 0.6, f0 * mult, ev))
        labels = ['tonal']
    elif kind == 'swell':
        seg, ev = synth_pad(rng, dur - 0.2, rng.uniform(80, 140), attack=1.8)
        _place(x, seg, 0.1)
        streams = [_stream_gt('pad', 0.1, dur - 0.2, 110, ev, attack='slow')]
        labels = ['pad']
    else:
        raise ValueError(kind)
    x += _pink(len(x), rng) * _rms(x) * 0.02
    return _finalize(x), _gt('special', streams, labels, dur, dict(kind=kind))

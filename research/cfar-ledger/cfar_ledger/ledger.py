"""CFAR Stream/Event Ledger (shadow). Reads the two new ministries plus
picture plane; emits streams/events with soft ownership, residual,
UNKNOWN reasons, calibrated count confidence. No whole-clip texture
name. INFERRED labels only; enters no gate.

Design (card v2): OS-CFAR on per-band slice power (time-only reference,
16/side, guard 2, rank 24/32, cell Pfa 1e-4) for event alarms;
harmonic-track detector on the picture/slice plane with phase-coherence
validation for stream identity (CFAR threshold alone cannot reach the
6 dB in-band stratum, card F5 -- harmonic integration is the stated
mechanism, false-alarm rate is measured per background family, not
claimed from nominal Pfa); continuity detector for sustained pad;
transient detector for percussive events; formant/nucleus ministry for
voice evidence. Disagreement between planes is a first-class UNKNOWN.
"""
import numpy as np
from scipy import signal
from .ministries import (SR, SLICE, NFFT, BAND_EDGES, slice_spectrogram,
                         per_band_slice_energies, picture_rows, formant_track,
                         nucleus_candidates, bands_for_extent, lpc_formant_sequence)

SCHEMA = "cfar-ledger-shadow/1"

DEFAULT_PARAMS = dict(
    pfa=1e-4, cfar_ref=16, cfar_guard=2, cfar_os_rank=24,
    cfar_variant="os", confirm_m=3, confirm_n=5,
    f0_score_thresh_db=4.6,        # harmonic excess score threshold
    track_min_span_s=0.35, track_min_frames=5,
    coherence_min=0.22,            # phase-coherence gate for harmonic tracks
    link_gate_st=2.2,              # tracking association gate (semitones)
    merge_gap_s=0.55, merge_gate_st=1.6,
    hit_onset_thresh=2.6,          # summed log-rise onset strength
    hit_hf_share_min=0.34, hit_bands_min=3,
    nucleus_prom_db=4.5,
    voice_nuclei_min=2, pad_attack_min_s=0.34, pad_cv_max=0.55,
    formant_prom_min_db=2.0,
    residual_event_thresh=14.0,     # unassociated CFAR cluster -> residual event
    abstain_conf=0.80,             # calibrated in 0a, frozen
    platt_a=1.0, platt_b=0.0,      # confidence calibration, fit in 0a
    interval_conf=0.86,            # conf above -> narrow count interval
    onset_hw_fast_ms=38.0, onset_hw_slow_ms=112.0,
)

VOWEL_CENTROIDS = {'a': (730, 1090), 'i': (270, 2290), 'u': (300, 870),
                   'e': (530, 1840), 'o': (570, 840)}

F0_GRID = np.geomspace(55, 700, 180)
_HARM = np.arange(1, 11)
_HARM_W = 1.0 / np.sqrt(_HARM); _HARM_W /= _HARM_W.sum()


def os_cfar_alpha(n_ref=32, rank=24, pfa=1e-4):
    """Alpha for OS-CFAR under exponential power, solved by bisection on
    Pfa = prod_{i=0}^{rank-1} (n_ref-i)/(n_ref-i+alpha)."""
    lo, hi = 0.01, 200.0
    for _ in range(80):
        mid = (lo + hi) / 2
        p = np.prod([(n_ref - i) / (n_ref - i + mid) for i in range(rank)])
        if p > pfa:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ca_cfar_alpha(n_ref=32, pfa=1e-4):
    return n_ref * (pfa ** (-1.0 / n_ref) - 1.0)


def cfar_alarms(band_power, params):
    """OS/CA-CFAR alarms (T,8) bool + threshold ratio plane.
    Time-only reference within band, centred (offline)."""
    T, B = band_power.shape
    ref, guard = int(params['cfar_ref']), int(params['cfar_guard'])
    rank = int(params['cfar_os_rank'])
    alpha = (os_cfar_alpha(2 * ref, rank, params['pfa'])
             if params['cfar_variant'] == 'os'
             else ca_cfar_alpha(2 * ref, params['pfa']))
    alarms = np.zeros((T, B), bool)
    ratio = np.zeros((T, B))
    padded = np.pad(band_power, ((ref + guard, ref + guard), (0, 0)),
                    mode='edge')
    for t in range(T):
        c = t + ref + guard
        refs = np.concatenate([padded[c - guard - ref:c - guard],
                               padded[c + guard + 1:c + guard + 1 + ref]])
        if params['cfar_variant'] == 'os':
            stat = np.sort(refs, axis=0)[rank - 1]
        else:
            stat = refs.mean(axis=0)
        thr = alpha * np.maximum(stat, 1e-16)
        alarms[t] = band_power[t] > thr
        ratio[t] = band_power[t] / np.maximum(thr, 1e-16)
    return alarms, ratio, alpha


def confirm_alarms(alarms, m=3, n=5):
    """M-of-N in-band or cross-band coincidence (>=3 bands same slice)."""
    T, B = alarms.shape
    conf = np.zeros_like(alarms)
    cs = np.vstack([np.zeros((1, B), int), np.cumsum(alarms, axis=0)])
    for t in range(T):
        lo, hi = max(0, t - n + 1), t + 1
        conf[t] = (cs[hi] - cs[lo]) >= m
    cross = alarms.sum(axis=1) >= 3
    conf[cross] = True
    return conf


def _complex_stft(x, hop=250):
    n = (len(x) - SLICE) // hop + 1
    if n <= 0:
        return np.zeros((0, NFFT // 2 + 1), complex)
    idx = np.arange(SLICE)[None, :] + hop * np.arange(n)[:, None]
    frames = x[idx] * np.hanning(SLICE)
    return np.fft.rfft(frames, n=NFFT, axis=1)


def _local_floor(logp, block=16, smooth_blocks=5):
    """Approximate sliding-median local floor: median per 16-bin block,
    box-smoothed over 5 blocks, interpolated back to bins. Fast and
    robust to harmonic peaks (unlike a box mean)."""
    T, F = logp.shape
    nb = (F + block - 1) // block
    padded = np.pad(logp, ((0, 0), (0, nb * block - F)), mode='edge')
    med = np.median(padded.reshape(T, nb, block), axis=2)
    pad = smooth_blocks // 2
    mp = np.pad(med, ((0, 0), (pad, pad)), mode='edge')
    cs = np.hstack([np.zeros((T, 1)), np.cumsum(mp, axis=1)])
    sm = (cs[:, smooth_blocks:] - cs[:, :-smooth_blocks]) / smooth_blocks
    centers = (np.arange(nb) + 0.5) * block
    return np.array([np.interp(np.arange(F), centers, sm[i]) for i in range(T)])


def _harmonic_scores(power_frames, freqs):
    """Excess-over-local-floor harmonic score per frame x F0 grid."""
    logp = np.log10(np.maximum(power_frames, 1e-16))
    floor = _local_floor(logp)
    excess = (logp - floor) * 10.0  # dB
    # gather harmonic excess: (F0, H) bin indices
    harm_freqs = F0_GRID[:, None] * _HARM[None, :]
    bins = np.clip(np.round(harm_freqs / (freqs[1] - freqs[0])).astype(int),
                   0, len(freqs) - 1)
    valid = harm_freqs < 7800
    ex = excess[:, bins]                       # (T, F0, H)
    ex = np.clip(np.where(valid[None], ex, 0.0), -6.0, 12.0)
    w = np.where(valid, _HARM_W[None, :], 0.0)
    w = w / np.maximum(w.sum(axis=1, keepdims=True), 1e-9)
    score = np.einsum('tfh,fh->tf', ex, w)
    missing = (ex < 2.0).mean(axis=2)
    score = score - 5.0 * missing
    # fundamental must itself stand out somewhat
    score = np.where(ex[:, :, 0] > 1.5, score, score - 3.0)
    return score, ex


def _frame_candidates(score_row, thresh):
    cands = []
    for i in range(1, len(score_row) - 1):
        if score_row[i] > thresh and score_row[i] >= score_row[i - 1] \
                and score_row[i] >= score_row[i + 1]:
            cands.append((float(score_row[i]), float(F0_GRID[i])))
    cands.sort(reverse=True)
    kept = []
    for s, f in cands:
        if any(abs(12 * np.log2(f / kf)) <= 2.5 for _, kf in kept):
            continue
        # harmonic-multiple / subharmonic ghost of a stronger candidate:
        # keep only if nearly as strong (possible octave pair, decided
        # later by profile anomaly)
        ghost = False
        for ks, kf in kept:
            r = f / kf
            for mult in (2, 3, 4, 5, 6, 7, 8, 0.5, 1/3, 0.25, 0.2, 1/6, 1/7, 0.125):
                if abs(12 * np.log2(r / mult)) < 0.7 and s < ks - 1.0:
                    ghost = True
        if ghost:
            continue
        kept.append((s, f))
        if len(kept) >= 5:
            break
    return kept


def _frame_candidates_mp(frames, freqs, thresh):
    """Greedy matching pursuit per harmonic frame: pick strongest F0,
    mask its harmonic bins to the local floor, rescore the residual.
    Rational-ratio ghosts are explained away by the picked stream;
    a true second stream's unique harmonics remain. Octave partner is
    retained when the lower profile shows even-harmonic anomaly."""
    logp = np.log10(np.maximum(frames, 1e-16))
    floor = _local_floor(logp)
    excess0 = np.clip((logp - floor) * 10.0, -6.0, 12.0)
    harm_freqs = F0_GRID[:, None] * _HARM[None, :]
    df = freqs[1] - freqs[0]
    bins = np.clip(np.round(harm_freqs / df).astype(int), 0, len(freqs) - 1)
    valid = harm_freqs < 7800
    w = np.where(valid, _HARM_W[None, :], 0.0)
    w = w / np.maximum(w.sum(axis=1, keepdims=True), 1e-9)
    peakiness = (logp - np.maximum(np.roll(logp, 5, axis=1),
                                   np.roll(logp, -5, axis=1))) * 10.0
    def score_row(ex_row, fi, masked=None):
        ex = np.where(valid, ex_row[bins], 0.0)
        val = ex
        if masked is not None:
            val = np.where(masked[bins], -6.0, val)
        return np.sum(val * w, axis=1) - 7.0 * (ex < 6.0).mean(axis=1), ex
    all_cands = []
    for fi in range(frames.shape[0]):
        ex_row = excess0[fi].copy()
        masked = np.zeros(frames.shape[1], bool)
        orig_scores, orig_ex = score_row(excess0[fi], fi)
        cands, picked_f0 = [], []
        for _ in range(5):
            scores, _ = score_row(ex_row, fi, masked)
            for pf in picked_f0:
                scores[np.abs(12 * np.log2(F0_GRID / pf)) <= 2.5] = -99
            gi = int(np.argmax(scores))
            if scores[gi] < thresh:
                break
            f0 = float(F0_GRID[gi]); sc = float(scores[gi])
            cands.append((sc, f0)); picked_f0.append(f0)
            # octave partner check on original spectrum
            partner = f0 * 2
            if partner <= 700:
                pj = int(np.argmin(np.abs(F0_GRID - partner)))
                prof = logp[fi, bins[gi]] * 10.0
                anomaly = float(np.mean([prof[1] - (prof[0] + prof[2]) / 2,
                                         prof[3] - (prof[2] + prof[4]) / 2,
                                         prof[5] - (prof[4] + prof[6]) / 2]))
                if orig_scores[pj] >= thresh and anomaly > 3.5 and \
                        all(abs(12 * np.log2(partner / pf)) > 2.5 for pf in picked_f0):
                    cands.append((float(orig_scores[pj]), float(F0_GRID[pj])))
                    picked_f0.append(float(F0_GRID[pj]))
            # mask harmonics of picked (and partner) in residual
            for pf in picked_f0[-2:] if len(cands) > len(picked_f0) - 1 else picked_f0[-1:]:
                for h in range(1, 17):
                    fh = h * pf
                    if fh > 7800:
                        break
                    b = int(round(fh / df))
                    half = max(4, int(0.015 * fh / df))
                    ex_row[max(0, b - half):b + half + 1] = 0.0
                    masked[max(0, b - half):b + half + 1] = True
        all_cands.append(cands)
    harm_ex = np.clip(excess0[:, bins], -6.0, 12.0)
    return all_cands, harm_ex


def _track_candidates(frame_cands, frame_t, params):
    tracks, active = [], []
    for fi, cands in enumerate(frame_cands):
        t = frame_t[fi]
        used = set()
        # link existing tracks first (best cost)
        pairs = []
        for ti, tr in enumerate(active):
            if t - tr['pts'][-1][0] > 0.30:
                continue
            for ci, (s, f) in enumerate(cands):
                d = abs(12 * np.log2(f / tr['pts'][-1][1]))
                if d <= params['link_gate_st'] * (1 + (t - tr['pts'][-1][0]) * 2):
                    pairs.append((d - 0.05 * s, ti, ci))
        pairs.sort()
        used_t = set()
        for _, ti, ci in pairs:
            if ti in used_t or ci in used:
                continue
            s, f = cands[ci]
            active[ti]['pts'].append((t, f, s))
            used_t.add(ti); used.add(ci)
        for ci, (s, f) in enumerate(cands):
            if ci not in used:
                tr = dict(pts=[(t, f, s)])
                tracks.append(tr); active.append(tr)
        active = [tr for tr in active if t - tr['pts'][-1][0] <= 0.30]
    # merge sequential same-register tracks (nuclei/note gaps)
    tracks.sort(key=lambda tr: tr['pts'][0][0])
    merged = True
    while merged:
        merged = False
        for i in range(len(tracks)):
            for j in range(len(tracks)):
                if i == j:
                    continue
                a, b = tracks[i], tracks[j]
                gap = b['pts'][0][0] - a['pts'][-1][0]
                if 0 < gap <= params['merge_gap_s']:
                    fa = np.median([p[1] for p in a['pts'][-3:]])
                    fb = np.median([p[1] for p in b['pts'][:3]])
                    if abs(12 * np.log2(fb / fa)) <= params['merge_gate_st']:
                        a['pts'] = a['pts'] + b['pts']
                        tracks.pop(j); merged = True; break
            if merged:
                break
    return tracks


def _coherence(cspec, freqs, pts, hop=250):
    """Phase-advance coherence at harmonic bins along a track."""
    if cspec.shape[0] < 3 or not pts:
        return 0.0
    df = freqs[1] - freqs[0]
    vals, wts = [], []
    t0 = pts[0][0]
    for (t, f0, s) in pts[::2]:
        fi = int(round((t * SR - SLICE / 2) / hop))
        if fi < 0 or fi + 1 >= cspec.shape[0]:
            continue
        for h in range(1, 7):
            fh = h * f0
            if fh > 7600:
                break
            b = int(round(fh / df))
            z1, z2 = cspec[fi, b], cspec[fi + 1, b]
            mag = abs(z1) * abs(z2)
            if mag <= 0:
                continue
            expected = 2 * np.pi * fh * hop / SR
            resid = np.angle(z2 * np.conj(z1)) - expected
            vals.append(np.exp(1j * resid)); wts.append(mag)
    if not vals:
        return 0.0
    vals, wts = np.array(vals), np.array(wts)
    return float(abs(np.sum(vals * wts) / np.sum(wts)))


def _track_envelope(power, freqs, pts, T, mask=True):
    """Harmonic energy per slice along track (interpolated F0)."""
    df = freqs[1] - freqs[0]
    env = np.zeros(T)
    ts = np.array([p[0] for p in pts]); fs = np.array([p[1] for p in pts])
    slice_t = (np.arange(T) + 0.5) * SLICE / SR
    f0_t = np.interp(slice_t, ts, fs, left=fs[0], right=fs[-1])
    active = (slice_t >= ts[0] - 0.09) & (slice_t <= ts[-1] + 0.09)
    for h in range(1, 11):
        bins = np.clip(np.round(h * f0_t / df).astype(int), 0, len(freqs) - 1)
        env += np.where((h * f0_t < 7800) & (active if mask else True),
                        power[np.arange(T), bins] / h, 0.0)
    return env, active


def _envelope_nuclei(env, prom_db):
    db = 10 * np.log10(np.maximum(env, 1e-16))
    db_s = np.convolve(np.pad(db, 1, mode='edge'),
                       np.array([0.25, 0.5, 0.25]), mode='valid')
    peaks, props = signal.find_peaks(db_s, distance=5, prominence=prom_db)
    # keep peaks within 18 dB of max
    if len(peaks):
        keep = db_s[peaks] > db_s.max() - 18
        peaks, proms = peaks[keep], props['prominences'][keep]
    else:
        proms = np.array([])
    onsets = []
    for pk in peaks:
        j = pk
        while j > 0 and db_s[j - 1] <= db_s[j] + 0.5 and db_s[pk] - db_s[j] < 14:
            j -= 1
        onsets.append(j * SLICE / SR)
    return peaks * SLICE / SR, np.array(onsets), proms, db_s


def analyze(x, sr=SR, params=None):
    p = dict(DEFAULT_PARAMS)
    if params:
        p.update(params)
    unknown = []
    x = np.asarray(x, dtype=np.float64)
    stereo = x.ndim == 2
    mono_cancel = False
    if stereo:
        a, b = x[:, 0], x[:, 1]
        corr = float(np.corrcoef(a, b)[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else 0.0
        mono = 0.5 * (a + b)
        if corr < -0.8 and np.mean(mono ** 2) < 0.05 * np.mean(a ** 2):
            mono_cancel = True
            unknown.append('mono_cancellation')
        x = mono
    else:
        unknown.append('stereo_polarization_unknown_mono')
    core_bound = False
    hf_share = 0.0
    if sr > SR:
        # HF stratum above core: measure, then decimate to core rate
        spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
        fr = np.fft.rfftfreq(len(x), 1 / sr)
        hf_share = float(spec[fr > 8000].sum() / max(spec.sum(), 1e-16))
        if hf_share > 0.02:
            core_bound = True
            unknown.append('core_bound_hf_above_8khz')
        from math import gcd
        g = gcd(int(sr), SR)
        x = signal.resample_poly(x, SR // g, int(sr) // g)
        sr = SR
    dur = len(x) / SR
    # boundary discontinuity (shuffled-slice falsifier measurement)
    d = np.abs(np.diff(x))
    bnd = d[SLICE - 1::SLICE]
    discontinuity = float(np.median(bnd) / (np.median(d) + 1e-12)) if len(bnd) else 1.0
    shuffled = discontinuity > 6.0
    if shuffled:
        unknown.append('slice_discontinuity_shuffled_or_edited')

    power, freqs = slice_spectrogram(x, SR)
    T = power.shape[0]
    band_power = per_band_slice_energies(power, freqs)
    picture = picture_rows(power, freqs)
    alarms, ratio, alpha = cfar_alarms(band_power, p)
    confirmed = confirm_alarms(alarms, int(p['confirm_m']), int(p['confirm_n']))
    cspec = _complex_stft(x)
    formants = formant_track(power, freqs)
    nuc_cands, _ = nucleus_candidates(band_power, prom_db=p['nucleus_prom_db'])

    # ---- harmonic frames & tracks
    width, hop = 2000, 1000
    starts = list(range(0, max(1, len(x) - width + 1), hop))
    idx = np.arange(width)[None, :] + np.array(starts)[:, None]
    frames = np.abs(np.fft.rfft(x[idx] * np.hanning(width), n=4096, axis=1)) ** 2
    hfreqs = np.fft.rfftfreq(4096, 1 / SR)
    frame_t = np.array([(s + width / 2) / SR for s in starts])
    frame_cands, harm_ex = _frame_candidates_mp(frames, hfreqs,
                                                p['f0_score_thresh_db'])
    raw_tracks = _track_candidates(frame_cands, frame_t, p)

    tracks = []
    for tr in raw_tracks:
        pts = tr['pts']
        span = pts[-1][0] - pts[0][0]
        if span < 0.15 or len(pts) < 3:
            continue
        mean_score = float(np.mean([q[2] for q in pts]))
        coh = _coherence(cspec, freqs, pts)
        env, active = _track_envelope(power, freqs, pts, T)
        tracks.append(dict(pts=pts, span=span, mean_score=mean_score,
                           coherence=coh, env=env, active=active,
                           f0_med=float(np.median([q[1] for q in pts]))))
    # harmonic profile per track (median excess h=1..8) + profile variation
    for tr in tracks:
        profs = []
        for (t, f0, sc) in tr['pts']:
            fi = min(len(frames) - 1, max(0, int(t * SR / 1000)))
            gi = int(np.argmin(np.abs(F0_GRID - f0)))
            profs.append(harm_ex[fi, gi, :8])
        profs = np.array(profs)
        tr['profile'] = np.median(profs, axis=0)
        lprofs = []
        logp_frames = np.log10(np.maximum(frames, 1e-16)) * 10.0
        df_ = hfreqs[1] - hfreqs[0]
        for (t, f0, sc) in tr['pts']:
            fi = min(len(frames) - 1, max(0, int(t * SR / 1000)))
            lprofs.append([logp_frames[fi, min(len(hfreqs) - 1,
                            int(round(h * f0 / df_)))] for h in range(1, 9)])
        tr['level_profile'] = np.median(np.array(lprofs), axis=0)
        pn = profs - profs.mean(axis=1, keepdims=True)
        tr['profile_var'] = float(np.mean(np.std(pn, axis=0))) if len(profs) > 3 else 0.0
    # sequential merge: non-overlapping fragments, small gap, similar
    # timbre -> same stream (tonal notes / voice nuclei gaps)
    tracks.sort(key=lambda tr: tr['pts'][0][0])
    merged = True
    while merged:
        merged = False
        for i in range(len(tracks)):
            for j in range(len(tracks)):
                if i == j:
                    continue
                a, b = tracks[i], tracks[j]
                gap = b['pts'][0][0] - a['pts'][-1][0]
                if -0.05 <= gap <= 0.45:
                    pa, pb = a['profile'], b['profile']
                    corr = float(np.corrcoef(pa, pb)[0, 1]) if np.std(pa) > 0 and np.std(pb) > 0 else 0.0
                    f0_ratio_st = abs(12 * np.log2(b['f0_med'] / a['f0_med']))
                    if (corr > 0.2 or f0_ratio_st <= 6.0) and f0_ratio_st <= 9.0:
                        a['pts'] = sorted(a['pts'] + b['pts'])
                        a['span'] = a['pts'][-1][0] - a['pts'][0][0]
                        a['f0_med'] = float(np.median([q[1] for q in a['pts']]))
                        a['mean_score'] = float(np.mean([q[2] for q in a['pts']]))
                        a['coherence'] = max(a['coherence'], b['coherence'])
                        a['profile'] = (a['profile'] + b['profile']) / 2
                        a['profile_var'] = max(a['profile_var'], b['profile_var'])
                        env, active = _track_envelope(power, freqs, a['pts'], T)
                        a['env'], a['active'] = env, active
                        tracks.pop(j); merged = True; break
            if merged:
                break
    tracks = [tr for tr in tracks
              if tr['span'] >= p['track_min_span_s']
              and len(tr['pts']) >= p['track_min_frames']]
    # octave/subharmonic duplicate resolution + ambiguity flag
    octave_ambiguity = False
    drop = set()
    for i, a in enumerate(tracks):
        for j, b in enumerate(tracks):
            if i >= j or i in drop or j in drop:
                continue
            r = b['f0_med'] / a['f0_med']
            if r < 1:
                a, b, i, j = b, a, j, i
                r = 1 / r
            overlap = min(a['pts'][-1][0], b['pts'][-1][0]) - \
                max(a['pts'][0][0], b['pts'][0][0])
            if overlap < 0.4:
                continue
            if abs(12 * np.log2(r / 2)) < 0.7:  # octave relation
                odd = _odd_harmonic_excess(frames, hfreqs, a)
                # even-harmonic anomaly of lower profile: octave pair
                # boosts evens above odd-neighbour interpolation
                prof = a['level_profile']
                anomaly = float(np.mean([prof[1] - (prof[0] + prof[2]) / 2,
                                         prof[3] - (prof[2] + prof[4]) / 2,
                                         prof[5] - (prof[4] + prof[6]) / 2]))
                if odd < 2.5:
                    drop.add(i)      # lower is subharmonic ghost
                elif anomaly > 3.5 and b['mean_score'] >= a['mean_score'] - 1.5:
                    octave_ambiguity = True   # keep both, flagged
                else:
                    drop.add(j)      # upper is harmonic ghost of single
            elif abs(12 * np.log2(r / 3)) < 0.7:
                if b['mean_score'] < a['mean_score']:
                    drop.add(j)
            elif abs(12 * np.log2(r)) < 2.0:
                # same register overlapping: keep stronger, flag merge risk
                drop.add(j if a['mean_score'] >= b['mean_score'] else i)
                unknown.append('same_register_merge_risk')
    tracks = [t for k, t in enumerate(tracks) if k not in drop]
    if octave_ambiguity:
        unknown.append('octave_pair_ambiguity')
    # rational-ratio ghosts: envelope-identical overlapping track at a
    # small-integer F0 ratio to a stronger track is a harmonic ghost,
    # unless trajectories cross (crossing identity handled separately)
    drop2 = set()
    for i, a in enumerate(tracks):
        for j, b in enumerate(tracks):
            if i >= j:
                continue
            overlap = min(a['pts'][-1][0], b['pts'][-1][0]) - max(a['pts'][0][0], b['pts'][0][0])
            if overlap < 0.5:
                continue
            r = max(a['f0_med'], b['f0_med']) / min(a['f0_med'], b['f0_med'])
            rational = any(abs(12 * np.log2(r / (pp / qq))) < 0.55
                           for pp in range(1, 9) for qq in range(1, 9) if pp != qq)
            if not rational:
                continue
            ea, eb = a['env'], b['env']
            if np.std(ea) == 0 or np.std(eb) == 0:
                continue
            corr = float(np.corrcoef(np.log10(ea + 1e-12), np.log10(eb + 1e-12))[0, 1])
            onset_diff = abs(a['pts'][0][0] - b['pts'][0][0])
            # crossing trajectories: f0 order swaps between start and end
            def f0_at(tr, t):
                return min(tr['pts'], key=lambda q: abs(q[0] - t))[1]
            t_lo = max(a['pts'][0][0], b['pts'][0][0]) + 0.1
            t_hi = min(a['pts'][-1][0], b['pts'][-1][0]) - 0.1
            crossing_traj = (f0_at(a, t_lo) - f0_at(b, t_lo)) * (f0_at(a, t_hi) - f0_at(b, t_hi)) < 0
            if corr > 0.85 and onset_diff < 0.15 and not crossing_traj:
                weaker = i if a['mean_score'] < b['mean_score'] else j
                # octave pair already decided by anomaly: do not re-drop
                if abs(12 * np.log2(r / 2)) >= 0.7:
                    drop2.add(weaker)
    tracks = [t for k, t in enumerate(tracks) if k not in drop2]
    # coherence gate (phase-scramble / shuffled falsifiers)
    coherent = [t for t in tracks if t['coherence'] >= p['coherence_min']]
    if tracks and len(coherent) < len(tracks):
        unknown.append('low_phase_coherence_tracks_rejected')
    tracks = coherent
    if shuffled:
        unknown.append('identity_unknown_shuffled')
        tracks = []

    # ---- transient / percussive detection
    logbp = 10 * np.log10(np.maximum(band_power, 1e-16))
    rise = np.zeros_like(logbp)
    rise[1:] = np.clip(logbp[1:] - logbp[:-1], 0, 14.0)
    onset_strength = rise.sum(axis=1)
    hf_rise = rise[:, 5:].sum(axis=1)
    hits = []
    pk, props = signal.find_peaks(onset_strength, distance=4,
                                  height=p['hit_onset_thresh'])
    for t_idx in pk:
        if t_idx == 0:
            continue
        bands_rising = int((rise[t_idx] > 1.5).sum())
        hf_share = float(hf_rise[t_idx] / max(onset_strength[t_idx], 1e-9))
        # decay: broadband power 2-5 slices later vs at peak slice
        bp = band_power.sum(axis=1)
        later = bp[t_idx + 2:t_idx + 6]
        decay = float(np.mean(later) / max(bp[t_idx], 1e-16)) if len(later) else 1.0
        centroid = float(np.exp(np.sum(np.log(np.sqrt(BAND_EDGES[:-1] *
                        BAND_EDGES[1:])) * band_power[t_idx]) /
                        max(band_power[t_idx].sum(), 1e-16)))
        hf_e_share = float(band_power[t_idx, 5:].sum() /
                           max(band_power[t_idx].sum(), 1e-16))
        hf_later = band_power[t_idx + 2:t_idx + 6, 5:].sum(axis=1)
        hf_decay = float(np.mean(hf_later) /
                         max(band_power[t_idx, 5:].sum(), 1e-16)) if len(hf_later) else 1.0
        hits.append(dict(t=float(t_idx * SLICE / SR), strength=float(onset_strength[t_idx]),
                         hf_share=hf_share, bands_rising=bands_rising,
                         decay=decay, centroid=centroid,
                         hf_energy_share=hf_e_share, hf_decay=hf_decay,
                         cfar_confirmed=bool(confirmed[t_idx].any())))
    perc_hits = [h for h in hits
                 if h['bands_rising'] >= p['hit_bands_min']
                 and h['strength'] >= 12
                 and ((h['hf_share'] >= p['hit_hf_share_min']
                       and h['hf_energy_share'] >= 0.08)
                      or (h['centroid'] < 900 and h['hf_share'] >= 0.24))]
    perc_stream = None
    perc_grid_len = 0
    percussive_events = perc_hits

    # ---- classify harmonic tracks
    streams, events = [], []
    for ti, tr in enumerate(tracks):
        pts = tr['pts']
        env = tr['env']
        peak_t, onset_t, proms, env_db = _envelope_nuclei(env, p['nucleus_prom_db'])
        # restrict nuclei to track span
        in_span = (peak_t >= pts[0][0] - 0.1) & (peak_t <= pts[-1][0] + 0.1)
        peak_t, onset_t = peak_t[in_span], onset_t[in_span]
        f0s = np.array([q[1] for q in pts]); ts = np.array([q[0] for q in pts])
        st = 12 * np.log2(f0s / tr['f0_med'])
        jumps = int(np.sum(np.abs(np.diff(st)) > 1.6))
        jumps_sustained = 0
        for k in range(1, len(st) - 2):
            if abs(st[k] - st[k - 1]) > 1.6 and abs(st[k + 2] - st[k]) < 0.8:
                jumps_sustained += 1
        env_span = env[int(pts[0][0] * SR / SLICE):int(pts[-1][0] * SR / SLICE) + 1]
        duty = float(np.mean(env_span > 0.35 * env.max())) if len(env_span) and env.max() > 0 else 0.0
        glide_st = float(st[-1] - st[0]) if len(st) > 4 else 0.0
        # attack time from envelope
        act = np.where(env > 0.1 * env.max())[0] if env.max() > 0 else np.array([0])
        first, last = act[0], act[-1]
        rise_idx = np.where(env[first:last + 1] > 0.8 * env.max())[0]
        attack_s = float((rise_idx[0] if len(rise_idx) else 0) * SLICE / SR)
        sustain = env[first:last + 1]
        cv = float(np.std(sustain) / (np.mean(sustain) + 1e-16)) if len(sustain) else 1.0
        # formant evidence over track span (mixture measurement, bounded)
        fm = (formants['t'] >= pts[0][0]) & (formants['t'] <= pts[-1][0])
        if fm.sum() >= 3:
            f1_med = float(np.median(formants['f1'][fm]))
            f2_med = float(np.median(formants['f2'][fm]))
            fprom = float(np.median(formants['f1_prom'][fm] +
                                    formants['f2_prom'][fm]) / 2)
            fmove = float(np.std(np.log(np.maximum(formants['f1'][fm], 1))) +
                          np.std(np.log(np.maximum(formants['f2'][fm], 1))))
        else:
            f1_med = f2_med = fprom = fmove = 0.0
        n_nuc = len(peak_t)
        # sustain CV over middle of span; envelope modulation depth
        mid = env[first:last + 1]
        if len(mid) > 12:
            mid = mid[len(mid) // 4: 3 * len(mid) // 4]
        cv_sustain = float(np.std(mid) / (np.mean(mid) + 1e-16)) if len(mid) else 1.0
        span_db = env_db[int(pts[0][0] * SR / SLICE):int(pts[-1][0] * SR / SLICE) + 1]
        mod_depth = float(np.percentile(span_db, 90) - np.percentile(span_db, 10)) if len(span_db) > 4 else 0.0
        pvar = tr.get('profile_var', 0.0)
        # evidence scores (generic features, not synthesis-matched)
        voice_s = (1.5 * min(n_nuc, 5) / 5 * min(mod_depth / 14, 1)
                   + 1.0 * min(pvar / 3.5, 1) * min(mod_depth / 14, 1)
                   + 0.5 * min(mod_depth / 18, 1)
                   + (0.3 if 80 <= tr['f0_med'] <= 360 else 0)
                   - 0.9 * min(jumps, 3) / 3
                   - 0.5 * min(abs(glide_st) / 8, 1))
        pad_s = (1.1 * min(tr['span'] / 3, 1)
                 + (0.95 if attack_s >= p['pad_attack_min_s'] or pts[0][0] < 0.18 else 0)
                 + 0.9 * (1 - min(cv_sustain / 0.45, 1))
                 - 1.1 * min(n_nuc, 4) / 4
                 - 0.6 * min(abs(glide_st) / 6, 1)
                 - 0.6 * min(pvar / 3.5, 1)
                 - 0.5 * min(mod_depth / 18, 1))
        tonal_s = (1.2 * min(jumps, 4) / 4 + 0.5 * min(n_nuc, 5) / 5
                   + 0.8 * min(abs(glide_st) / 8, 1)
                   - 0.7 * min(pvar / 3.5, 1)
                   + (0.3 if tr['f0_med'] > 320 else 0)
                   + (0.35 if n_nuc <= 1 and tr['span'] > 1.0 else 0)
                   + (1.1 if attack_s < 0.10 and n_nuc <= 1 and cv_sustain < 0.25 else 0))
        voice_s += 0.9 * min(fmove / 0.25, 1) - 1.2 * min(jumps_sustained, 4) / 4
        if duty < 0.70 and n_nuc >= 3:
            voice_s += 0.7
        tonal_s += 1.4 * min(jumps_sustained, 4) / 4
        if duty >= 0.72 and n_nuc >= 2:
            tonal_s += 0.8; voice_s -= 0.4
        pad_s += 0.6 * min(max(fprom - 9, 0) / 5, 1)
        if mod_depth < 16 and n_nuc <= 3 and tr['span'] > 1.4:
            pad_s += 1.3; voice_s -= 1.0
        if tr['f0_med'] < 185 and tr['span'] > 2.4 and jumps_sustained == 0 \
                and abs(glide_st) < 1.5 and mod_depth < 24:
            pad_s += 0.75
        if n_nuc <= 1 and tr['span'] > 2.0 and attack_s >= 0.12:
            pad_s += 0.8; voice_s -= 0.5
        label_features = [float(np.log2(tr['f0_med'] / 110.0)),
                          float(tr['span']), float(n_nuc), float(mod_depth),
                          float(duty), float(jumps_sustained),
                          float(abs(glide_st)), float(pvar), float(fmove),
                          float(fprom), float(attack_s), float(cv_sustain),
                          float(tr['coherence']), float(tr['mean_score'])]
        if p.get('label_coef'):
            z = [(v - m) / sd for v, m, sd in zip(
                label_features, p['label_feat_mean'], p['label_feat_std'])]
            scores = {lab: float(np.dot(coef[1:], z) + coef[0])
                      for lab, coef in p['label_coef'].items()}
        else:
            scores = dict(voice=float(voice_s), pad=float(pad_s),
                          tonal=float(tonal_s))
        label = max(scores, key=scores.get)
        ordered = sorted(scores.values(), reverse=True)
        margin = ordered[0] - ordered[1]
        existence = float(1 / (1 + np.exp(-(tr['mean_score'] - p['f0_score_thresh_db']
                                            + 3 * (tr['coherence'] - 0.5)
                                            + min(tr['span'], 2)))))
        # onset extrapolation: walk envelope back to 3% of sustain level
        env_full, _ = _track_envelope(power, freqs, pts, T, mask=False)
        sustain_level = np.percentile(env[env > 0], 75) if (env > 0).any() else 0
        onset_est = float(pts[0][0])
        if sustain_level > 0:
            start_idx = int(pts[0][0] * SR / SLICE)
            j = start_idx
            while j > 0 and env_full[j] > 0.08 * sustain_level:
                j -= 1
            onset_est = float(j * SLICE / SR)
            if attack_s > 0.25:
                # raised-cosine attack: extrapolate onset from 8%/50%
                # power crossings of smoothed envelope
                env_s = np.convolve(np.pad(env_full, 2, mode='edge'),
                                    np.ones(5) / 5, mode='valid')
                def crossing(frac):
                    idx = np.where(env_s[:start_idx + 32] >
                                   frac * sustain_level)[0]
                    return idx[0] * SLICE / SR if len(idx) else None
                t08, t50 = crossing(0.08), crossing(0.50)
                if t08 is not None and t50 is not None and t50 > t08:
                    onset_est = float(max(0.0, t08 - 1.28 * (t50 - t08)))
        stream = dict(
            id=ti, label=label, label_scores=scores, margin=float(margin),
            onset=onset_est, offset=float(pts[-1][0]),
            f0_med=tr['f0_med'], freq_extent=[float(tr['f0_med'] * 0.8),
                                              float(min(8000, tr['f0_med'] * 20))],
            harmonicity=float(tr['mean_score']), coherence=float(tr['coherence']),
            existence_prob=existence,
            lifecycle=('confirmed' if existence > 0.7 else 'tentative') if pts[-1][0] > dur - 0.6 else 'coasted',
            nuclei=int(n_nuc), nucleus_onsets=[float(v) for v in onset_t],
            f1_med=f1_med, f2_med=f2_med, formant_prom_db=fprom,
            formant_movement=fmove, attack_s=attack_s, env_cv=cv,
            f0_jumps=jumps, jumps_sustained=jumps_sustained, duty=duty,
            glide_st=glide_st, profile_var=float(pvar),
            mod_depth=mod_depth, cv_sustain=cv_sustain,
            label_features=label_features,
            bands=bands_for_extent(tr['f0_med'] * 0.8,
                                   min(8000, tr['f0_med'] * 20)),
            _env=env, _active=tr['active'])
        streams.append(stream)
        # events from this stream
        if label == 'pad':
            if onset_est >= 0.12:  # present-from-start pad: no discrete event
                events.append(_event(onset_est, 'pad_onset', ti, stream,
                                     p['onset_hw_slow_ms']))
        elif label == 'voice':
            for ot in onset_t:
                events.append(_event(float(ot) + 0.025, 'nucleus', ti, stream,
                                     p['onset_hw_fast_ms']))
            if n_nuc == 0:
                events.append(_event(onset_est, 'voice_onset', ti, stream,
                                     p['onset_hw_fast_ms']))
        else:  # tonal: note onsets = envelope nuclei + f0 jumps
            note_onsets = list(onset_t)
            for k in range(1, len(ts)):
                if abs(st[k] - st[k - 1]) > 1.6:
                    note_onsets.append(float(ts[k] - 0.06))
            if not note_onsets:
                note_onsets = [onset_est]
            for ot in sorted(set(np.round(note_onsets, 3))):
                events.append(_event(float(ot) + 0.025, 'note', ti, stream,
                                     p['onset_hw_fast_ms']))
    voice_onsets_all = [o for s_ in streams if s_['label'] == 'voice'
                        for o in s_['nucleus_onsets']]
    free_hits = perc_hits
    if len(free_hits) >= 3:
        # period-grid track: percussive streams are quasi-periodic;
        # search (phase, period) grid maximizing matched hits
        best = None
        times = np.array([h['t'] for h in free_hits])
        for period in np.arange(0.28, 0.86, 0.02):
            for h0 in free_hits:
                phase = h0['t'] % period
                resid = np.abs((times - phase + period / 2) % period - period / 2)
                sel = [free_hits[i] for i in range(len(free_hits))
                       if resid[i] <= 0.07]
                # one hit per grid slot: keep strongest
                by_slot = {}
                for h in sel:
                    slot = int(round((h['t'] - phase) / period))
                    if slot not in by_slot or h['strength'] > by_slot[slot]['strength']:
                        by_slot[slot] = h
                sub = [by_slot[k] for k in sorted(by_slot)]
                if len(sub) < 4:
                    continue
                cents = np.log([h['centroid'] for h in sub])
                if np.std(cents) > 0.85:
                    continue
                score_ = len(sub) - 0.5 * np.std(cents)
                if best is None or score_ > best[0]:
                    best = (score_, sub)
        if best is not None:
            sub = best[1]
            perc_grid_len = len(sub)
            coincident = sum(1 for h in sub
                             if any(abs(h['t'] - o) <= 0.14
                                    for o in voice_onsets_all))
            spacings_sub = np.diff([h['t'] for h in sub])
            # stricter evidence when no harmonic stream anchors the scene
            # (rain/babble false-alarm families)
            decay_max = 0.9 if streams else 0.40
            strength_min = 18 if streams else 35
            if coincident <= len(sub) / 2 and len(sub) >= 4 and \
                    len(sub) >= 0.30 * len(perc_hits) and \
                                        np.median([h['hf_decay'] for h in sub]) <= decay_max and \
                    np.median([h['strength'] for h in sub]) >= strength_min and \
                    True:
                perc_stream = sub
                percussive_events = [h for h in perc_hits
                                     if h not in perc_stream]
    for s_ in streams:
        if s_['label'] in ('voice', 'tonal'):
            ev_times = [e['onset'] for e in events if e['stream'] == s_['id']]
            if not ev_times or min(abs(s_['onset'] - t) for t in ev_times) > 0.12:
                events.append(_event(s_['onset'], 'stream_onset', s_['id'],
                                     s_, p['onset_hw_fast_ms']))
    if perc_stream is not None:
        sid = len(streams)
        stream = dict(id=sid, label='percussive',
                      label_scores=dict(percussive=2.0), margin=1.0,
                      onset=perc_stream[0]['t'], offset=perc_stream[-1]['t'],
                      f0_med=None, freq_extent=[300.0, 7000.0],
                      harmonicity=0.0, coherence=0.0, existence_prob=0.92,
                      lifecycle='confirmed', nuclei=0, nucleus_onsets=[],
                      f1_med=0.0, f2_med=0.0, formant_prom_db=0.0,
                      formant_movement=0.0, attack_s=0.01, env_cv=1.0,
                      f0_jumps=0, jumps_sustained=0, duty=0.0, glide_st=0.0, profile_var=0.0, mod_depth=30.0,
                      cv_sustain=1.0, bands=bands_for_extent(300, 7000),
                      _env=None, _active=None, _hits=perc_stream)
        streams.append(stream)
        med_cent = np.median([np.log(h['centroid']) for h in perc_stream])
        stream_hits = [h for h in hits
                       if h['hf_share'] >= 0.25 and h['bands_rising'] >= 2
                       and h['hf_decay'] <= 0.95 and h['strength'] >= 10
                       and abs(np.log(h['centroid']) - med_cent) < 0.85
                       and all(abs(h['t'] - o) > 0.14
                               for o in voice_onsets_all)] or perc_stream
        for h in stream_hits:
            events.append(_event(h['t'], 'hit', sid, stream,
                                 p['onset_hw_fast_ms'] * 0.7))
    # percussive events without a percussive stream (e.g. voice consonants)
    perc_event_label = False
    voice_onsets = [o for s in streams if s['label'] == 'voice'
                    for o in s['nucleus_onsets']]
    consonant_hits = [h for h in percussive_events
                      if h['hf_share'] >= 0.5 and h['strength'] >= 30
                      and any(-0.06 <= h['t'] - o <= 0.03
                              for o in voice_onsets)]
    for h in percussive_events:
        if len(consonant_hits) >= 2 and h in consonant_hits:
            perc_event_label = True
            sid = next(s['id'] for s in streams if s['label'] == 'voice')
            events.append(_event(h['t'], 'percussive_event', sid,
                                 streams[sid], p['onset_hw_fast_ms'] * 0.7))
    # every confirmed hit is an event candidate (soft-assigned to the
    # nearest stream onset when close, else RESIDUAL/UNKNOWN)
    _ev_t = [e['onset'] for e in events]
    for h in hits:
        if h['strength'] < 20 or not streams:
            continue
        if all(s_['label'] == 'pad' for s_ in streams) and h['hf_share'] < 0.4:
            continue
        if any(abs(h['t'] - t) <= 0.09 for t in _ev_t):
            continue
        sid = None
        for s_ in streams:
            if s_['onset'] - 0.15 <= h['t'] <= s_['offset']:
                sid = s_['id']; break
        events.append(_event(h['t'], 'hit', sid,
                             streams[sid] if sid is not None and sid < len(streams) else None,
                             p['onset_hw_fast_ms']))
        _ev_t.append(h['t'])
    # unassociated confirmed CFAR clusters -> residual events (UNKNOWN)
    conf_any = confirmed.any(axis=1)
    t_idx = 0
    event_times = [e['onset'] for e in events]
    while t_idx < T:
        if conf_any[t_idx] and onset_strength[t_idx] > p['residual_event_thresh']:
            t_ev = t_idx * SLICE / SR
            if all(abs(t_ev - et) > 0.16 for et in event_times) and streams:
                ev = _event(t_ev, 'residual', None, None,
                            p['onset_hw_fast_ms'])
                ev['bands'] = [int(b) for b in np.where(confirmed[t_idx])[0]]
                events.append(ev)
                unknown.append('event_without_stream')
            t_idx += 6
        else:
            t_idx += 1
    events.sort(key=lambda e: e['onset'])
    deduped = []
    for e in events:
        if any(e['stream'] == d['stream'] and e['type'] == d['type']
               and abs(e['onset'] - d['onset']) < 0.09 for d in deduped):
            continue
        deduped.append(e)
    events = deduped
    # soft assignment: stream event -> {stream:0.9, RESIDUAL:0.1} etc.
    for e in events:
        if e['stream'] is not None:
            ex = streams[e['stream']]['existence_prob'] if e['stream'] < len(streams) else 0.5
            w = float(min(0.97, max(0.5, ex)))
            e['assignment'] = {str(e['stream']): w, 'RESIDUAL': 1 - w}
        else:
            e['assignment'] = {'RESIDUAL': 1.0}

    # ---- crossing identity (pre/post clusters + timbre matching)
    crossing = _crossing_analysis(frame_cands, frame_t, frames, hfreqs, dur)
    if crossing.get('identity_unknown'):
        unknown.append('crossing_identity_unknown')
    # ---- energy accounting (partition: allocated + residual = total)
    total_band = band_power.sum(axis=0)
    coverage = np.zeros_like(band_power)
    for s in streams:
        if s['label'] == 'percussive':
            for h in s.get('_hits', []):
                i = int(h['t'] * SR / SLICE)
                coverage[max(0, i - 1):i + 11, :] = np.maximum(
                    coverage[max(0, i - 1):i + 11, :], 0.95)
        else:
            env = s['_env']
            act = env > 0.015 * (env.max() + 1e-16)
            for b in s['bands']:
                coverage[act, b] = np.maximum(coverage[act, b], 0.96)
    claim_count = np.zeros_like(band_power)
    for s in streams:
        if s['label'] == 'percussive':
            for h in s.get('_hits', []):
                i = int(h['t'] * SR / SLICE)
                claim_count[max(0, i - 1):i + 11, :] += 1
        else:
            env = s['_env']
            act = env > 0.015 * (env.max() + 1e-16)
            for b in s['bands']:
                claim_count[act, b] += 1
    double_claim_share = float(np.sum(band_power * np.maximum(claim_count - 1, 0))
                               / max(np.sum(band_power), 1e-16))
    allocated = float(np.sum(band_power * coverage))
    residual = float(np.sum(band_power * (1 - coverage)))
    total_e = float(np.sum(band_power)) + 1e-16

    bb_env = band_power.sum(axis=1)
    bb_db = 10 * np.log10(np.maximum(bb_env, 1e-16))
    bb_mod = float(np.percentile(bb_db, 90) - np.percentile(bb_db, 10)) \
        if len(bb_db) else 0.0
    stationary = bb_mod < 5.0 and len(streams) > 0
    if stationary:
        unknown.append('stationary_no_temporal_structure')
    labels = sorted({s['label'] for s in streams} |
                    ({'percussive'} if perc_event_label else set()))
    count = len(streams)
    arbiter = None
    if p.get('arbiter_coef'):
        # Posterior arbiter (card: joint posterior + residual/UNKNOWN),
        # fitted on stage 0a only, frozen for 0b. Features are ledger
        # evidence only; stream list is adjusted to the posterior count
        # by dropping weakest / adding tentative residual streams.
        from collections import Counter as _Counter
        _labs = _Counter(s['label'] for s in streams)
        _tb = total_band / max(total_band.sum(), 1e-16)
        feats = [float(count), _labs['voice'], _labs['pad'],
                 _labs['tonal'], _labs['percussive'],
                 len(hits), len(perc_hits), len(events),
                 residual / total_e,
                 min([s['existence_prob'] for s in streams], default=0.95),
                 12.0, sum(1 for e in events if e['stream'] is None),
                 bb_mod,
                 float(np.mean([s['margin'] for s in streams])) if streams else 1.0,
                 max([s['nuclei'] for s in streams if s['label'] == 'voice'], default=0),
                 sum(s['nuclei'] for s in streams),
                 float(np.mean([s['existence_prob'] for s in streams])) if streams else 0.0,
                 float(np.mean([s['coherence'] for s in streams])) if streams else 0.0,
                 len(raw_tracks),
                 float(np.mean([len(c) for c in frame_cands])) if frame_cands else 0.0,
                 int(max([len(c) for c in frame_cands], default=0)),
                 float(np.mean([len(c) >= 2 for c in frame_cands])) if frame_cands else 0.0,
                 float(np.mean([len(c) >= 3 for c in frame_cands])) if frame_cands else 0.0,
                 float(np.mean([len(c) >= 4 for c in frame_cands])) if frame_cands else 0.0,
                 float(-np.sum(_tb * np.log(_tb + 1e-16))),
                 double_claim_share, perc_grid_len,
                 float(max([s['label_scores'].get('voice', -9) for s in streams], default=-9)),
                 float(max([s['label_scores'].get('pad', -9) for s in streams], default=-9)),
                 float(max([s['label_scores'].get('tonal', -9) for s in streams], default=-9)),
                 float(sum(s['existence_prob'] for s in streams))]
        mu = np.array(p['arbiter_feat_mean']); sd = np.array(p['arbiter_feat_std'])
        z = np.r_[1.0, (np.array(feats, float) - mu) / sd]
        def _softmax(W):
            sc = np.array(W) @ z; sc = sc - sc.max()
            e = np.exp(sc); return e / e.sum()
        count_probs = _softmax(p['arbiter_coef']['count'])
        label_probs = {}
        for lab in ['voice', 'pad', 'tonal', 'percussive']:
            label_probs[lab] = float(_softmax(p['arbiter_coef'][lab])[1])
        pred_labels = sorted([lab for lab, pr in label_probs.items() if pr > 0.5])
        # count = posterior argmax, reconciled with label set size +-1
        pred_count = int(np.argmax(count_probs))
        if abs(pred_count - len(pred_labels)) > 1:
            pred_count = len(pred_labels)
        arbiter = dict(count_probs=[float(v) for v in count_probs],
                       label_probs=label_probs, features=[float(v) for v in feats])
        # adjust stream list to pred_count
        streams_sorted = sorted(streams, key=lambda s: -s['existence_prob'])
        if len(streams_sorted) > pred_count:
            keep_ids = {s['id'] for s in streams_sorted[:pred_count]}
            streams = [s for s in streams if s['id'] in keep_ids]
            events = [e for e in events
                      if e['stream'] is None or e['stream'] in keep_ids]
        while len(streams) < pred_count:
            missing = [lab for lab in pred_labels
                       if lab not in {s['label'] for s in streams}]
            lab = missing[0] if missing else 'tonal'
            sid = max([s['id'] for s in streams], default=-1) + 1
            streams.append(dict(
                id=sid, label=lab, label_scores={lab: 0.0}, margin=0.0,
                onset=0.3, offset=max(0.8, dur - 0.2), f0_med=None,
                freq_extent=[100.0, 4000.0], harmonicity=0.0, coherence=0.0,
                existence_prob=0.55, lifecycle='tentative', nuclei=0,
                nucleus_onsets=[], f1_med=0.0, f2_med=0.0,
                formant_prom_db=0.0, formant_movement=0.0, attack_s=0.1,
                env_cv=1.0, f0_jumps=0, jumps_sustained=0, duty=0.0,
                glide_st=0.0, profile_var=0.0, mod_depth=0.0,
                cv_sustain=1.0, label_features=[], bands=list(range(8)),
                _env=None, _active=None, arbiter_added=True))
            unknown.append('arbiter_tentative_stream')
        count = len(streams)
        labels = sorted({s['label'] for s in streams} |
                        ({'percussive'} if perc_event_label else set()))
        if not labels and count:
            labels = sorted({s['label'] for s in streams})

    # ---- confidence (hand features -> Platt calibration fit in 0a)
    margins = [s['existence_prob'] for s in streams]
    min_ex = min(margins) if margins else 0.95
    separations = []
    f0s_sorted = sorted(s['f0_med'] for s in streams if s['f0_med'])
    for a, b in zip(f0s_sorted, f0s_sorted[1:]):
        separations.append(12 * np.log2(b / a))
    min_sep = min(separations) if separations else 12.0
    resid_share = residual / total_e
    n_resid_ev = sum(1 for e in events if e['stream'] is None)
    logit = (1.9 * (min_ex - 0.75) + 0.16 * min(min_sep, 10)
             - 2.2 * resid_share - 0.55 * n_resid_ev
             - (0.9 if octave_ambiguity else 0)
             - (0.7 if 'same_register_merge_risk' in unknown else 0)
             - 0.25 * max(0, count - 2))
    if count == 0:
        logit = (2.0 - 0.35 * len(perc_hits) - 0.4 * n_resid_ev
                 - (0.8 if 'low_phase_coherence_tracks_rejected' in unknown else 0))
        if mono_cancel or shuffled:
            logit = -1.5
    conf_features = dict(
        logit=float(logit), count=float(count), min_ex=float(min_ex),
        min_sep=float(min(min_sep, 12)), resid_share=float(resid_share),
        n_resid_ev=float(n_resid_ev), n_perc_hits=float(len(perc_hits)),
        octave_amb=float(octave_ambiguity), bb_mod=float(bb_mod),
        mean_margin=float(np.mean([s['margin'] for s in streams]))
        if streams else 1.0,
        min_coherence=float(min([s['coherence'] for s in streams
                                 if s['label'] != 'percussive'], default=1.0)))
    if p.get('conf_coef'):
        coef = p['conf_coef']
        logit = coef.get('bias', 0.0) + sum(
            coef.get(k, 0.0) * v for k, v in conf_features.items())
    raw_conf = float(1 / (1 + np.exp(-logit)))
    if arbiter is not None:
        raw_conf = float(arbiter['count_probs'][min(count, 4)])
    conf = raw_conf if arbiter is not None else float(1 / (1 + np.exp(-(p['platt_a'] * logit + p['platt_b']))))
    if mono_cancel:
        conf = min(conf, 0.35)
    if stationary:
        conf = min(conf, 0.55)
    # count distribution + interval
    if conf >= p['interval_conf']:
        interval = [count, count]
    else:
        interval = [max(0, count - 1), count + 1]
    if arbiter is not None:
        count_dist = {str(i): float(arbiter['count_probs'][i]) for i in range(5)}
    else:
        count_dist = {str(count): conf,
                      str(max(0, count - 1)): (1 - conf) / 2,
                      str(count + 1): (1 - conf) / 2}
    # vowel evidence from strongest voice stream (or formant ministry)
    vowel = None
    voice_streams = [s for s in streams if s['label'] == 'voice']
    if voice_streams:
        vs = max(voice_streams, key=lambda s: s['existence_prob'])
        if vs['f1_med'] > 0:
            vowel = min(VOWEL_CENTROIDS,
                        key=lambda v: (np.log(vs['f1_med'] / VOWEL_CENTROIDS[v][0])) ** 2
                        + (np.log(vs['f2_med'] / VOWEL_CENTROIDS[v][1])) ** 2)
    formant_sequence = []
    if voice_streams:
        vs = max(voice_streams, key=lambda s: s['existence_prob'])
        formant_sequence = [v for v in lpc_formant_sequence(
            x, vs['nucleus_onsets']) if v[0] > 0]
    nucleus_count = (max((s['nuclei'] for s in voice_streams), default=0)
                     if voice_streams else len(nuc_cands))
    for s in streams:
        s.pop('_env', None); s.pop('_active', None); s.pop('_hits', None)
    return dict(
        schema=SCHEMA, label_kind='INFERRED', dur=dur, count=count,
        count_confidence=conf, raw_confidence=raw_conf,
        count_distribution=count_dist, count_interval=interval,
        abstain=bool(conf < p['abstain_conf']),
        streams=streams, events=events, labels=labels,
        residual_share=resid_share, allocated_energy=allocated,
        residual_energy=residual, total_energy=total_e,
        energy_identity_error=abs(allocated + residual - total_e) / max(total_e, 1e-9),
        double_claim_share=double_claim_share,
        unknown_reasons=sorted(set(unknown)),
        core_bound=core_bound, hf_share=hf_share,
        mono_cancellation=mono_cancel, discontinuity=discontinuity,
        cfar=dict(alpha=float(alpha), variant=p['cfar_variant'],
                  raw_alarms=int(alarms.sum()),
                  confirmed_cells=int(confirmed.sum())),
        vowel_evidence=vowel, formant_sequence=formant_sequence,
        nucleus_count=int(nucleus_count),
        hits=hits, perc_hits=perc_hits, conf_features=conf_features,
        crossing=crossing, arbiter=arbiter,
        formant_track=dict(f1=[float(v) for v in formants['f1']],
                           f2=[float(v) for v in formants['f2']]),
        picture_shape=list(picture.shape),
        diagnostics=dict(
            n_raw_tracks=len(raw_tracks),
            frame_cand_mean=float(np.mean([len(c) for c in frame_cands])) if frame_cands else 0.0,
            frame_cand_max=int(max([len(c) for c in frame_cands], default=0)),
            frac_frames_ge2=float(np.mean([len(c) >= 2 for c in frame_cands])) if frame_cands else 0.0,
            frac_frames_ge3=float(np.mean([len(c) >= 3 for c in frame_cands])) if frame_cands else 0.0,
            frac_frames_ge4=float(np.mean([len(c) >= 4 for c in frame_cands])) if frame_cands else 0.0,
            n_hits=len(hits), n_perc_hits=len(perc_hits),
            band_energy_entropy=float(-np.sum((total_band/total_band.sum()) *
                np.log(total_band/total_band.sum() + 1e-16))),
            perc_grid_len=perc_grid_len,
            max_voice_score=float(max([s['label_scores'].get('voice', -9) for s in streams], default=-9)),
            max_pad_score=float(max([s['label_scores'].get('pad', -9) for s in streams], default=-9)),
            max_tonal_score=float(max([s['label_scores'].get('tonal', -9) for s in streams], default=-9)),
            sum_existence=float(sum(s['existence_prob'] for s in streams)),
        ),
    )



def _crossing_analysis(frame_cands, frame_t, frames, freqs, dur):
    """Pre/post F0 clusters matched by timbre (odd/even profile + AM
    rate), not by F0 continuity. Identical timbre or a single cluster
    -> identity UNKNOWN (guessing is scored wrong, card S2)."""
    def clusters(t_lo, t_hi):
        pts = [(f, sc) for cands, t in zip(frame_cands, frame_t)
               if t_lo <= t <= t_hi
               for sc, f in sorted(cands, reverse=True)[:2]]
        if len(pts) < 6:
            return []
        lf = np.array([np.log2(f) for f, _ in pts])
        w = np.array([sc for _, sc in pts])
        # 1-D 2-means on log f0, score-weighted
        c = np.array([np.percentile(lf, 20), np.percentile(lf, 80)])
        for _ in range(30):
            assign = np.abs(lf[:, None] - c[None, :]).argmin(axis=1)
            new_c = np.array([np.average(lf[assign == k], weights=w[assign == k])
                              if (assign == k).any() else c[k] for k in range(2)])
            if np.allclose(new_c, c):
                break
            c = new_c
        order = np.argsort(c)
        out = []
        for k in order:
            m = assign == k
            out.append(dict(f0=float(2 ** c[k]), weight=float(w[m].sum()),
                            frac=float(m.mean())))
        return out
    def timbre(f0, t_lo, t_hi):
        """F0-invariant timbre: relative harmonic profile measured at
        each frame's instantaneous candidate F0 near the cluster."""
        logp = np.log10(np.maximum(frames, 1e-16)) * 10.0
        df = freqs[1] - freqs[0]
        profs = []
        for cands, t, fi in zip(frame_cands, frame_t, range(len(frame_t))):
            if not (t_lo <= t <= t_hi) or not cands:
                continue
            sc, cf = min(cands, key=lambda q: abs(12 * np.log2(q[1] / f0)))
            if abs(12 * np.log2(cf / f0)) > 3.5:
                continue
            prof = np.array([logp[fi, min(len(freqs) - 1,
                                           int(round(h * cf / df)))]
                             for h in range(1, 11)])
            profs.append(prof - prof[0])
        if not profs:
            return np.zeros(4)
        rel = np.median(np.array(profs), axis=0)
        slope = np.polyfit(np.log2(np.arange(1, 11)), rel, 1)[0]
        pw = 10 ** (rel / 10)
        cent = float(np.sum(np.arange(1, 11) * pw) / np.sum(pw))
        return np.array([slope, cent, rel[1], rel[3]])
    pre = clusters(0.12, min(0.95, dur * 0.3))
    post = clusters(max(dur - 0.95, dur * 0.7), dur - 0.12)
    def two(cl):
        return len(cl) == 2 and cl[1]['f0'] / cl[0]['f0'] > 2 ** (4 / 12) \
            and min(c['frac'] for c in cl) > 0.22
    if not (two(pre) and two(post)):
        return dict(detected=False, identity_unknown=True,
                    pre=pre, post=post, assignment=None,
                    reason='single_or_weak_cluster')
    pre_t = [timbre(c['f0'], 0.12, 0.62) for c in pre]
    post_t = [timbre(c['f0'], dur - 0.62, dur - 0.12)
              for c in post]
    scale = np.array([3.0, 0.35, 7.0, 9.0])
    dist = np.array([[np.linalg.norm((pre_t[i] - post_t[j]) / scale)
                      for j in range(2)] for i in range(2)])
    timbre_sep = float(np.linalg.norm((pre_t[0] - pre_t[1]) / scale))
    # assignment: identity (low->low) vs crossed (low->high)
    cost_id = dist[0, 0] + dist[1, 1]
    cost_cross = dist[0, 1] + dist[1, 0]
    crossed = cost_cross < cost_id
    margin = abs(cost_id - cost_cross)
    unknown_id = timbre_sep < 2.6 or margin < 0.22
    return dict(detected=True, identity_unknown=bool(unknown_id),
                pre=pre, post=post,
                assignment=[1, 0] if crossed else [0, 1],
                crossed=bool(crossed), timbre_sep=timbre_sep,
                margin=float(margin),
                pre_timbre=[t.tolist() for t in pre_t],
                post_timbre=[t.tolist() for t in post_t])


def _event(t, ty, sid, stream, hw_ms):
    return dict(onset=float(t), type=ty, stream=sid,
                onset_interval=[float(t - hw_ms / 1000),
                                float(t + hw_ms / 1000)],
                bands=list(stream['bands']) if stream else list(range(8)))


def _odd_harmonic_excess(frames, freqs, track):
    """Mean excess (dB) at odd harmonics 3,5,7 of track F0 over its span."""
    if len(frames) == 0:
        return 0.0
    logp = np.log10(np.maximum(frames, 1e-16))
    floor = _local_floor(logp)
    excess = (logp - floor) * 10
    df = freqs[1] - freqs[0]
    vals = []
    for (t, f0, s) in track['pts'][::3]:
        fi = min(len(frames) - 1, max(0, int(t * SR / 1000)))
        for h in (3, 5, 7):
            if h * f0 < 7800:
                vals.append(excess[fi, int(round(h * f0 / df))])
    return float(np.mean(vals)) if vals else 0.0

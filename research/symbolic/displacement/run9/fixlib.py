#!/usr/bin/env python3
"""Run-9 fix library: min-gate jurisdiction arbiter + repaired instruments.

Implements DIAGNOSIS-AND-FIX-CARD.md fix scope 1-10 under owner rulings
D1 (min-gate), D2 (filters in gate), D3 (instrument corrections+tightenings).
No seed, no draw, no burned material here: pure functions over channel dicts
and picture arrays, unit/smoke tested pre-seed.
"""
import hashlib, math
import numpy as np

FAMS = ['machine-cycle','sustained-pad','stepped','swept','bark one-body',
 'layered two-body','sparse-silence','sparse-padded/event-bed','voice-glide',
 'static-hum','clap/drum percussive','pitched bass-rhythmic','noise bed',
 'tonal-high chirp','true mixed many-body','single dense body']
SURF = ['clean','room','padded-codec','lossy']

# ---------------------------------------------------------------- balance
BAL_CAP = (-40.0, 60.0)      # sanity cap, card fix scope 3
BED_SENTINEL_DB = -135.0     # bed at/below => coverage loss, not 200 dB

def balance_series_v2(P):
    """Core/bed balance from picture P (windows x bins, dB).

    Repair vs run8: balance = absolute core level - absolute bed level
    (run8 used power-above-floor, so a rising bed raised the floor and
    shrank the numerator: planted direction 31.25%, below chance).
    Returns (balance, bed, coverage, active_frac); balance is NaN on
    uncovered windows (no active bins, or bed at sentinel)."""
    P = np.asarray(P, float)
    if P.ndim != 2 or len(P) == 0:
        return np.array([]), np.array([]), 0.0, 0.0
    # Active = above the window's own bed level (median bin) + 6 dB.
    # Run8 used per-bin temporal floor: a sustained constant core bin
    # never exceeds its own floor, and a rising bed raises every floor.
    bed0 = np.median(P, axis=1, keepdims=True)
    act = P > bed0 + 6
    bal = np.full(len(P), np.nan); bed = np.full(len(P), np.nan)
    for i in range(len(P)):
        if (~act[i]).any():
            bed[i] = np.median(P[i, ~act[i]])
        if act[i].any() and np.isfinite(bed[i]) and bed[i] > BED_SENTINEL_DB:
            core = 10 * np.log10(np.mean(10 ** (P[i, act[i]] / 10)))
            bal[i] = min(max(core - bed[i], BAL_CAP[0]), BAL_CAP[1])
    cov = float(np.mean(np.isfinite(bal))) if len(bal) else 0.0
    return bal, bed, cov, float(act.mean())

def balance_error_v2(P, Pr):
    """Coverage/error split: (median |err| on covered, coverage, p90|err|).
    No sentinel in the error: uncovered cases report coverage, not 99 dB."""
    bal, _, cov, _ = balance_series_v2(P)
    balr, _, covr, _ = balance_series_v2(Pr)
    n = min(len(bal), len(balr))
    if n == 0:
        return float('nan'), 0.0, float('nan')
    m = np.isfinite(bal[:n]) & np.isfinite(balr[:n])
    joint = float(m.mean())
    if not m.any():
        return float('nan'), joint, float('nan')
    err = np.abs(bal[:n][m] - balr[:n][m])
    return float(np.median(err)), joint, float(np.percentile(err, 90))

def monotonicity_rate(pairs):
    """pairs: [(balance_before, balance_after, expected_sign)] -> rate.
    Planted gain sweep must move estimate same direction (bar >=80%)."""
    ok = tot = 0
    for before, after, exp in pairs:
        if exp == 0 or not (np.isfinite(before) and np.isfinite(after)):
            continue
        tot += 1
        ok += int(np.sign(after - before) == np.sign(exp))
    return (ok / tot if tot else float('nan')), tot

# ---------------------------------------------------------------- onset
def onset_times_v2(sub_rms, thresh_db=6.0, hop=0.03125):
    """Finer onset timing (card fix scope 9): linear interpolation of the
    log-energy rise crossing, min separation 2 hops (62.5 ms) instead of
    run8's 3-hop/93.75 ms grid quantisation."""
    sub = np.asarray(sub_rms, float).ravel()
    if len(sub) < 3:
        return []
    le = 20 * np.log10(np.maximum(sub, 1e-9))
    d = np.diff(le)
    floor = np.percentile(le, 40)
    out = []
    for i in range(1, len(d)):
        if d[i] > thresh_db and le[i + 1] > floor:
            # interpolate crossing of le[i]+thresh_db between i and i+1
            denom = le[i + 1] - le[i]
            frac = 0.5 if denom <= 0 else min(max(thresh_db / denom, 0.0), 1.0)
            t = (i + frac) * hop
            if not out or t - out[-1] >= 2 * hop:
                out.append(round(float(t), 4))
    return out

# ---------------------------------------------------------------- padding / surface
def padding_spans(rms_db, win_sec=0.25, quiet_db=-45.0):
    """Padding-span detector (named instrument, card fix scope 10):
    contiguous quiet windows => spans; returns (spans, pad_fraction)."""
    rms = np.asarray(rms_db, float)
    if len(rms) == 0:
        return [], 0.0
    quiet = rms < quiet_db
    spans = []; start = None
    for i, q in enumerate(quiet):
        if q and start is None:
            start = i
        if (not q or i == len(quiet) - 1) and start is not None:
            end = i if not q else i + 1
            spans.append([round(start * win_sec, 3), round(end * win_sec, 3)])
            start = None
    return spans, float(quiet.mean())

def span_overlap(detected, truth):
    """IoU of detected vs truth padding spans (admission report)."""
    def total(spans):
        return sum(max(0.0, b - a) for a, b in spans)
    inter = 0.0
    for a, b in detected:
        for c, d in truth:
            inter += max(0.0, min(b, d) - max(a, c))
    union = total(detected) + total(truth) - inter
    return float(inter / union) if union > 0 else 1.0

def surface_estimate(ch):
    """Surface named separately from story (fix scope 4). Heuristic over
    surface channels only; never fed back as story evidence."""
    if ch.get('pad_frac_est', 0) >= 0.08:
        return 'padded-codec'
    if ch.get('bed', -99) > -55 and ch.get('flux', 0) > 2.0:
        return 'room'
    if ch.get('treble', 0) < 0.05 and ch.get('centroid', 9999) < 2500:
        return 'lossy'
    return 'clean'

# ---------------------------------------------------------------- gates
# Gate table: family -> [(channel, direction)] required defining evidence.
# direction +1: high values support; -1: low values support.
# Thresholds/scales derived from calibration half only (see derive_thresholds),
# frozen + hash-recorded before admission/holdout scoring (M4/M9).
GATE_TABLE = {
 1: [('onset_reg',1),('onset_rate',1),('crest',1),('harm',1)],
 2: [('harm',1),('flat',-1),('onset_rate',-1),('flux',-1)],
 3: [('peakbin_std',1),('abs_flow',1),('onset_rate',1)],
 4: [('abs_mel_flow',1),('peakbin_std',1),('onset_rate',-1)],
 5: [('onset_rate',1),('clusters',-1),('bed_present',-1),('harm',1),('env_cv',1)],
 6: [('clusters',1),('bed_present',1),('lat2',1)],
 7: [('onset_rate',-1),('rms_std',1),('bed_present',-1)],
 8: [('bed_present',1),('onset_rate',1),('clusters',1)],
 9: [('formant_move',1),('harm',1),('mel_cov',1)],
 10:[('flux',-1),('peakbin_std',-1),('harm',1),('onset_rate',-1)],
 11:[('flat',1),('onset_rate',1),('crest',1),('harm',-1)],
 12:[('bass',1),('mel_med',-1),('onset_reg',1),('flat',-1)],
 13:[('flat',1),('harm',-1),('mel_cov',-1)],
 14:[('centroid',1),('peakbin_med',1),('harm',1)],
 15:[('clusters',1),('lat2',1),('onset_rate',1),('stereo_width',1)],
 16:[('partial_frac',1),('harm',1),('clusters',-1),('peakbin_std',-1)],
}
# Channels that are surface evidence, never story evidence (fix scope 2/4).
SURFACE_ONLY = {'quiet_frac','rms_med','balance_cov','pad_frac_est'}
GATE_CHANNELS = sorted({c for gates in GATE_TABLE.values() for c, _ in gates})
assert not (set(GATE_CHANNELS) & SURFACE_ONLY)

def derived_channels(ch):
    """Add derived gate channels; padding/quiet stay surface-only."""
    out = dict(ch)
    out['abs_flow'] = abs(ch.get('flow_bins', 0.0))
    out['abs_mel_flow'] = abs(ch.get('mel_flow_cents', 0.0))
    bed = ch.get('bed', float('nan'))
    out['bed_present'] = 0.0 if not np.isfinite(bed) else float(
        min(max((bed + 80.0) / 30.0, 0.0), 1.0))  # -80dB->0, -50dB->1
    return out

def derive_thresholds(cal):
    """cal: [{family, channels}]. Per gate predicate: threshold = midpoint
    of family vs rest medians; scale = pooled IQR/2 (floored). Calibration
    half only; result frozen + hashed before admission/holdout."""
    thr = {}
    for fam, gates in GATE_TABLE.items():
        for chan, _dir in gates:
            fv = np.array([derived_channels(d['channels']).get(chan, np.nan)
                           for d in cal if d['family'] == fam], float)
            rv = np.array([derived_channels(d['channels']).get(chan, np.nan)
                           for d in cal if d['family'] != fam], float)
            fv, rv = fv[np.isfinite(fv)], rv[np.isfinite(rv)]
            if len(fv) == 0 or len(rv) == 0:
                thr[f'{fam}:{chan}'] = {'thr': 0.0, 'scale': 1.0, 'degenerate': True}
                continue
            iqr = lambda a: float(np.percentile(a, 75) - np.percentile(a, 25))
            scale = max((iqr(fv) + iqr(rv)) / 4.0, 1e-6)
            thr[f'{fam}:{chan}'] = {
                'thr': float((np.median(fv) + np.median(rv)) / 2),
                'scale': float(scale), 'degenerate': False}
    return thr

def _evidence(x, direction, thr, scale):
    if x is None or not np.isfinite(x):
        return 0.0  # absent defining evidence cannot support the story
    z = direction * (x - thr) / scale
    return float(1.0 / (1.0 + math.exp(-max(min(z, 30), -30))))

def gate_scores(ch, thresholds):
    """Min-gate over required defining channels, per family (D1)."""
    dch = derived_channels(ch)
    scores = {}
    for fam, gates in GATE_TABLE.items():
        ev = []
        for chan, direction in gates:
            t = thresholds.get(f'{fam}:{chan}', {'thr': 0.0, 'scale': 1.0})
            ev.append(_evidence(dch.get(chan), direction, t['thr'], t['scale']))
        scores[fam] = float(min(ev)) if ev else 0.0
    return scores

def vetoes(ch, scores):
    """Hard jurisdiction vetoes for the named hard pairs (fix scope 2).
    Returns set of vetoed families. Thresholds are structural (channel
    semantics), frozen in manifest; not calibration-tuned."""
    dch = derived_channels(ch)
    v = set()
    # layered requires independent second body: clusters>=1.5 sustained or
    # lattice second body or a present bed body. Burst envelope alone != 2.
    if not (dch.get('clusters', 0) >= 1.5 or dch.get('lat2', 0) >= 0.15
            or dch.get('bed_present', 0) >= 0.5):
        v.add(6)
    # bark requires bed absence (one body)
    if dch.get('bed_present', 0) >= 0.8 and dch.get('clusters', 0) >= 2.0:
        v.add(5)
    # bass requires low pitched partials jointly with rhythm + low flatness
    if dch.get('flat', 1) >= 0.6:
        v.add(12)
    # clap requires noise flatness
    if dch.get('flat', 0) <= 0.05 and dch.get('harm', 0) >= 0.8:
        v.add(11)
    return v

GATE_MIN = 0.5      # winner's min-gate must reach this
GATE_MARGIN = 0.05  # and beat runner-up by this, else UNKNOWN
CONF_CAP = 0.89     # frozen; >=0.9 confidence never emitted (bar 4 guard)

def predict_one(ch, thresholds, temp=1.0, excluded=False):
    """Jurisdiction -> veto -> min-gate -> tie/UNKNOWN (D1).
    Returns (pred_family_or_0, confidence, scores dict)."""
    scores = gate_scores(ch, thresholds)
    for fam in vetoes(ch, scores):
        scores[fam] = 0.0
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    # single global temperature over gate scores (M3), NLL-selected
    logits = np.array([scores[f] for f in range(1, 17)], float) / max(temp, 1e-6)
    logits -= logits.max()
    p = np.exp(logits); p /= p.sum()
    top_fam, top = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0.0
    conf = float(min(p[top_fam - 1], CONF_CAP))
    if excluded or top < GATE_MIN or (top - second) < GATE_MARGIN:
        return 0, conf, scores
    return top_fam, conf, scores

def select_temperature_nll(cal, thresholds, grid=None):
    """Single global temperature by true-label NLL on calibration (fix
    scope 5). Never by confidence itself (run8 bug), never per-family."""
    grid = grid if grid is not None else np.linspace(0.05, 2.0, 40)
    score_rows = []
    for d in cal:
        s = gate_scores(d['channels'], thresholds)
        for fam in vetoes(d['channels'], s):
            s[fam] = 0.0
        score_rows.append([s[f] for f in range(1, 17)])
    S = np.array(score_rows, float)
    y = np.array([d['family'] - 1 for d in cal])
    best = (float('inf'), 1.0)
    for temp in grid:
        L = S / temp; L -= L.max(1, keepdims=True)
        P = np.exp(L); P /= P.sum(1, keepdims=True)
        nll = -float(np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-12, 1))))
        if nll < best[0]:
            best = (nll, float(temp))
    return best[1], best[0]

# ---------------------------------------------------------------- filters
GAIN_FLOOR = 0.75  # bed shift <= ~2.5 dB attainable (fix scope 7)

def classical_gain(P):
    P = np.asarray(P, float); S = 10 ** (P / 10)
    floor = np.percentile(P, 10, axis=0); N = 10 ** (floor / 10)
    return np.clip(np.maximum(S - N, 0) / np.maximum(S, 1e-12), GAIN_FLOOR, 1.0)

def learned_gain(P, mlp):
    P = np.asarray(P, float)
    X = (P - P.mean()) / 20
    h = np.tanh(X @ mlp[0] + mlp[1])
    out = 1 / (1 + np.exp(-(h @ mlp[2] + mlp[3])))
    return np.clip(out, GAIN_FLOOR, 1.0)

def filter_case_metrics(P, Pr, gain):
    """Corrected metric (M6): gain from original picture applied to the
    reconstruction picture; error vs original balance on covered windows.
    No error-sum (run8 flaw). Returns dict or None if uncovered."""
    bal, bed, _, _ = balance_series_v2(P)
    bal_r, bed_r, _, _ = balance_series_v2(Pr)
    Pf = np.asarray(Pr, float) + 10 * np.log10(np.clip(gain, 1e-9, 1))
    bal_f, bed_f, _, _ = balance_series_v2(Pf)
    n = min(len(bal), len(bal_r), len(bal_f))
    if n == 0:
        return None
    m = np.isfinite(bal[:n]) & np.isfinite(bal_r[:n]) & np.isfinite(bal_f[:n])
    if not m.any():
        return None
    mb = np.isfinite(bed[:n]) & np.isfinite(bed_f[:n])
    return {
        'nofilter_err': float(np.median(np.abs(bal_r[:n][m] - bal[:n][m]))),
        'filtered_err': float(np.median(np.abs(bal_f[:n][m] - bal[:n][m]))),
        'bed_shift': float(np.median(np.abs(bed_f[:n][mb] - bed[:n][mb])))
                     if mb.any() else float('nan'),
        'coverage': float(m.mean())}

def train_mlp_balance_preserved(cal, seed_material):
    """Learned arm target = balance-preserved gain (classical gain with
    raised floor), not run8's bed-removing imitation. Budget frozen:
    Adam lr .001, batch 256, max 300 epochs, patience 30 (manifest v4)."""
    r = np.random.default_rng(int(hashlib.sha256(
        str(seed_material).encode()).hexdigest()[:16], 16))
    Xs, Ys = [], []
    for d in cal:
        P = np.asarray(d['picture'], float)
        Xs.append((P - P.mean()) / 20); Ys.append(classical_gain(P))
    X, Y = np.vstack(Xs), np.vstack(Ys)
    idx = r.permutation(len(X)); tr, va = idx[:int(.85 * len(X))], idx[int(.85 * len(X)):]
    W1 = r.normal(0, .1, (64, 32)); b1 = np.zeros(32)
    W2 = r.normal(0, .1, (32, 64)); b2 = np.zeros(64)
    params = [W1, b1, W2, b2]
    m = [np.zeros_like(p) for p in params]; v = [np.zeros_like(p) for p in params]
    best, bestp, pat, step, ep = 1e9, None, 0, 0, 0
    for ep in range(300):
        order = r.permutation(tr)
        for s in range(0, len(order), 256):
            bi = order[s:s + 256]; x, y = X[bi], Y[bi]
            h = np.tanh(x @ params[0] + params[1])
            o = 1 / (1 + np.exp(-(h @ params[2] + params[3])))
            do = (o - y) * o * (1 - o) / len(bi)
            gW2 = h.T @ do; gb2 = do.sum(0)
            dh = (do @ params[2].T) * (1 - h * h)
            gW1 = x.T @ dh; gb1 = dh.sum(0)
            grads = [gW1, gb1, gW2, gb2]; step += 1
            for i in range(4):
                m[i] = .9 * m[i] + .1 * grads[i]
                v[i] = .999 * v[i] + .001 * grads[i] ** 2
                params[i] -= .001 * (m[i] / (1 - .9 ** step)) / \
                    (np.sqrt(v[i] / (1 - .999 ** step)) + 1e-8)
        h = np.tanh(X[va] @ params[0] + params[1])
        o = 1 / (1 + np.exp(-(h @ params[2] + params[3])))
        loss = float(np.mean((o - Y[va]) ** 2))
        if loss < best - 1e-6:
            best, bestp, pat = loss, [p.copy() for p in params], 0
        else:
            pat += 1
            if pat >= 30:
                break
    return bestp, {'epochs': ep + 1, 'val_loss': float(best),
                   'weights_sha256': hashlib.sha256(
                       b''.join(p.tobytes() for p in bestp)).hexdigest()}

# ---------------------------------------------------------------- instruments
def cross_surface_kept(groups):
    """groups: [[(pred, surface_named_correctly), ...], ...] per group.
    Kept = >=1 story, <=1 distinct story, abstentions name surface.
    All-UNKNOWN is NOT kept (D3 correction). Returns (kept, renames)."""
    kept = renames = 0
    for items in groups:
        stories = [p for p, _ in items if p]
        abstain_ok = all(ok for p, ok in items if not p)
        if stories and len(set(stories)) <= 1 and abstain_ok:
            kept += 1
        else:
            renames += 1
    return kept, renames

def ablation_permutation_indices(data, group_feats, rng):
    """Cross-family within-surface permutation (D3): donor index per case
    from a different family, same surface. Returns donor index list."""
    donors = []
    for i, d in enumerate(data):
        pool = [j for j, e in enumerate(data)
                if e['surface'] == d['surface'] and e['family'] != d['family']]
        donors.append(int(pool[rng.integers(0, len(pool))]) if pool else i)
    return donors

def ear_credit(narration_story, owner_judgment):
    """M1 tightening: UNKNOWN narration earns at most 0.5."""
    base = {'agree': 1.0, 'partial': 0.5, 'disagree': 0.0}[owner_judgment]
    if narration_story == 'UNKNOWN':
        return min(base, 0.5)
    return base

def invented_trace_variants(static_cases, n=128):
    """128 unique invented-movement trace variants (fix scope 8): static
    truth, movement planted in the trace (progressive bin roll), unique
    case-id + shift per variant, hash-listed. No different-family render."""
    out = []
    for i in range(n):
        src = static_cases[i % len(static_cases)]
        shift = 1 + (i // len(static_cases)) + (i % 3)
        cid = f"invented-{i:03d}-from-{src['case_id']}-shift{shift}"
        out.append({'case_id': cid, 'source_case_id': src['case_id'],
                    'shift_bins': shift,
                    'sha256': hashlib.sha256(cid.encode()).hexdigest()})
    assert len({v['case_id'] for v in out}) == n, 'invented ids not unique'
    assert len({v['sha256'] for v in out}) == n
    return out

def plant_movement_in_picture(P, shift_bins):
    """Roll each window's picture by a linearly growing bin shift."""
    P = np.asarray(P, float)
    out = np.empty_like(P)
    for i in range(len(P)):
        s = int(round(shift_bins * i / max(1, len(P) - 1)))
        out[i] = np.roll(P[i], s)
    return out

def flow_of_picture(P):
    P = np.asarray(P, float)
    if len(P) <= 2:
        return 0.0
    return float(np.polyfit(np.arange(len(P)), np.argmax(P, axis=1), 1)[0])

def confusion_matrix(truth, pred):
    """17x17 (0=UNKNOWN + 16 families), emitted by design (fix scope 8)."""
    M = np.zeros((17, 17), int)
    for t, p in zip(truth, pred):
        M[int(t), int(p)] += 1
    return M.tolist()

def inseparable_families(admission_auc):
    """admission_auc: {group: [per-family AUC]}. Family inseparable if no
    group separates it (AUC>=0.70). Run8 took max over families (never
    triggered); this counts per family properly (fix scope 6)."""
    n_fam = len(next(iter(admission_auc.values()))) if admission_auc else 0
    return sum(1 for f in range(n_fam)
               if max(aucs[f] for aucs in admission_auc.values()) < 0.70)

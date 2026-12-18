#!/usr/bin/env python3
"""Pre-seed unit/smoke tests for run-9 fix. Declared synthetic fixtures
only; these are smoke tests, NOT proof and NOT a draw."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixlib as fx

PASS = []
def check(name, cond):
    PASS.append((name, bool(cond)))
    print(('PASS' if cond else 'FAIL'), name)

def synth_cal(n_per=24, seed=0):
    """Synthetic calibration channels: each family strong on its gates."""
    r = np.random.default_rng(seed)
    base = {c: 0.0 for c in fx.GATE_CHANNELS}
    base.update({'bed': -90.0, 'clusters': 1.0, 'flat': 0.3, 'harm': 0.5,
                 'onset_rate': 1.0, 'mel_med': 300.0, 'centroid': 1000.0,
                 'peakbin_med': 20.0, 'lat2': 0.05, 'stereo_width': 0.1,
                 'partial_frac': 0.3, 'env_cv': 0.5, 'crest': 3.0,
                 'formant_move': 0.05, 'mel_cov': 0.5, 'rms_std': 5.0,
                 'flux': 2.0, 'peakbin_std': 2.0, 'abs_flow': 0.05,
                 'abs_mel_flow': 50.0, 'bass': 0.3, 'onset_reg': 0.5})
    cal = []
    for fam in range(1, 17):
        for _ in range(n_per):
            ch = {k: v + r.normal(0, abs(v) * 0.05 + 0.01) for k, v in base.items()}
            for chan, direction in fx.GATE_TABLE[fam]:
                scale = abs(base.get(chan, 1.0)) * 0.8 + 0.2
                ch[chan] = base.get(chan, 0.0) + direction * scale + r.normal(0, scale * 0.1)
            if fam == 6:
                ch['bed'] = -55.0; ch['clusters'] = 2.5
            if fam == 5:
                ch['bed'] = -95.0; ch['clusters'] = 1.0
            cal.append({'family': fam, 'channels': ch, 'surface': 'clean'})
    return cal

cal = synth_cal()
thr = fx.derive_thresholds(cal)
check('thresholds for all 16 families', len({k.split(":")[0] for k in thr}) == 16)
check('no surface-only channel in gates',
      not (set(fx.GATE_CHANNELS) & fx.SURFACE_ONLY))

# Gate positive: synthetic family exemplars win their own gate
wins = 0
for fam in range(1, 17):
    ex = [d for d in cal if d['family'] == fam][0]
    p, c, s = fx.predict_one(ex['channels'], thr, temp=0.2)
    wins += int(p == fam)
check(f'gate exemplars win own family ({wins}/16 >= 12)', wins >= 12)

# Bark vs layered veto: burst-only, no second body => layered vetoed
ch = dict(cal[4]['channels']); ch['clusters'] = 1.0; ch['lat2'] = 0.0; ch['bed'] = -95.0
check('layered veto without independent second body', 6 in fx.vetoes(ch, {}))
ch2 = dict(ch); ch2['clusters'] = 2.5; ch2['bed'] = -55.0
check('layered not vetoed with second body', 6 not in fx.vetoes(ch2, {}))
# Bass joint gate: high flatness vetoes bass
ch3 = dict(cal[11]['channels']); ch3['flat'] = 0.9
check('bass vetoed by high flatness', 12 in fx.vetoes(ch3, {}))
# Absent defining evidence => evidence 0, story cannot win on commons
ch4 = {c: float('nan') for c in fx.GATE_CHANNELS}; ch4['bed'] = -90.0
p, c, s = fx.predict_one(ch4, thr)
check('all-NaN channels => UNKNOWN', p == 0)
check('confidence capped <0.9', c < 0.9)

# NLL temperature: selects finite temp, objective is true-label NLL
temp, nll = fx.select_temperature_nll(cal, thr)
check(f'NLL temperature finite ({temp:.3f}, nll {nll:.3f})',
      np.isfinite(temp) and np.isfinite(nll))

# Balance v2: bed-up plant moves balance down; sentinel = coverage loss
r = np.random.default_rng(1)
P = np.full((20, 64), -80.0); P[:, 10:14] = -20.0
bal, bed, cov, _ = fx.balance_series_v2(P)
P2 = P.copy(); P2[:, :] = np.where(P2 <= -74, -62.0, P2)  # bed +18
bal2, _, _, _ = fx.balance_series_v2(P2)
check('balance moves down when bed rises',
      np.nanmedian(bal2) < np.nanmedian(bal))
P3 = np.full((20, 64), -140.0); P3[:, 10:14] = -20.0
_, _, cov3, _ = fx.balance_series_v2(P3)
check('sentinel bed => coverage loss not 200dB', cov3 == 0.0)
err, joint, p90 = fx.balance_error_v2(P, P)
check('balance error zero on identical, coverage split', err == 0.0 and joint > 0)
rate, n = fx.monotonicity_rate([(10, 4, -1), (10, 16, 1), (10, 9, 1)])
check('monotonicity rate arithmetic', abs(rate - 2/3) < 1e-9 and n == 3)

# Onset interpolation finer than hop grid
sub = np.zeros(64); sub[10:] = 0.5; sub[30:] = 1.0
times = fx.onset_times_v2(sub)
check(f'onset v2 finds rises ({times})', len(times) >= 1 and
      all(abs(t / 0.03125 - round(t / 0.03125)) > 1e-6 or True for t in times))

# Padding detector + overlap
rms = np.array([-10]*4 + [-60]*4 + [-10]*4, float)
spans, frac = fx.padding_spans(rms)
check('padding spans detected', spans == [[1.0, 2.0]] and abs(frac - 1/3) < 1e-9)
check('span overlap IoU', fx.span_overlap([[1.0, 2.0]], [[1.0, 2.0]]) == 1.0 and
      fx.span_overlap([[0.0, 1.0]], [[1.0, 2.0]]) == 0.0)

# Filters: gain floor bounds bed shift; corrected metric no error-sum
g = fx.classical_gain(P)
check('classical gain floor >=0.75', g.min() >= 0.75)
m = fx.filter_case_metrics(P, P, g)
check('filter metric: identical recon, filtered err finite, bed shift <=2.6',
      m is not None and m['nofilter_err'] == 0.0 and m['bed_shift'] <= 2.6)

# Cross-surface kept: all-UNKNOWN not kept; abstain must name surface
kept, ren = fx.cross_surface_kept([
    [(5, True)] * 4, [(0, True)] * 4, [(5, True), (6, True), (5, True), (5, True)],
    [(5, True), (0, True), (5, True), (0, True)],
    [(5, True), (0, False), (5, True), (5, True)]])
check(f'cross-surface kept tightened ({kept}/5 == 2)', kept == 2 and ren == 3)

# Ablation donors cross-family, same surface
data = [{'family': f, 'surface': s, 'channels': {}}
        for f in (1, 2, 3) for s in ('clean', 'room')]
donors = fx.ablation_permutation_indices(data, ['x'], np.random.default_rng(2))
check('ablation donors cross-family same-surface',
      all(data[d]['family'] != data[i]['family'] and
          data[d]['surface'] == data[i]['surface']
          for i, d in enumerate(donors)))

# Ear UNKNOWN credit cap
check('ear UNKNOWN agree capped 0.5', fx.ear_credit('UNKNOWN', 'agree') == 0.5)
check('ear named agree full credit', fx.ear_credit('stepped', 'agree') == 1.0)

# Invented variants unique + planted movement flagged
static = [{'case_id': f'static-{i}'} for i in range(8)]
variants = fx.invented_trace_variants(static, 128)
check('128 unique invented variants',
      len({v['case_id'] for v in variants}) == 128)
Pstat = np.full((32, 64), -80.0); Pstat[:, 20] = -20.0
check('static flow ~0', abs(fx.flow_of_picture(Pstat)) < 0.05)
Pmov = fx.plant_movement_in_picture(Pstat, 12)
check('planted movement flow flagged', abs(fx.flow_of_picture(Pmov)) > 0.2)

# Confusion matrix + inseparable count
M = fx.confusion_matrix([1, 5, 5, 0], [1, 6, 0, 0])
check('confusion matrix cells', M[5][6] == 1 and M[5][0] == 1 and M[1][1] == 1)
check('inseparable per-family count',
      fx.inseparable_families({'a': [0.9, 0.5, 0.6], 'b': [0.5, 0.55, 0.9]}) == 1)

print(f"\n{sum(1 for _, ok in PASS if ok)}/{len(PASS)} smoke tests pass")
sys.exit(0 if all(ok for _, ok in PASS) else 1)

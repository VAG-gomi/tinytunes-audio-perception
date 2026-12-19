#!/usr/bin/env python3
"""Stage runner. 0a: develop on generator A, select CFAR variant (ROC),
fit baselines, calibrate confidence/intervals, freeze ALL parameters.
0b: verify freeze, seed derived from freeze hash, perturbed+mismatch
dataset generated after freeze, run ONCE (refuses to overwrite an
existing 0b result: no rescue), sensitivity + compute checks, verdict.
No stage 1 / real exam / CORA in this runner."""
import argparse, hashlib, json, os, resource, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cfar_ledger import analyze, DEFAULT_PARAMS
from cfar_ledger.dataset import build_dataset, LAYOUT
from cfar_ledger.metrics import evaluate, macro_f1, match_events
from cfar_ledger.baselines import fit_baselines, predict_baselines
from cfar_ledger import generator as G

HERE = os.path.dirname(os.path.abspath(__file__))


def code_hash():
    h = hashlib.sha256()
    for root, _, files in os.walk(os.path.join(HERE, 'cfar_ledger')):
        for f in sorted(files):
            if f.endswith('.py'):
                h.update(open(os.path.join(root, f), 'rb').read())
    h.update(open(os.path.join(HERE, 'run_stage.py'), 'rb').read())
    return h.hexdigest()


def run_clips(clips, params, progress=True):
    results = []
    t0 = time.time()
    for i, c in enumerate(clips):
        ts = time.time()
        pred = analyze(c['x'], sr=c.get('sr', 16000), params=params)
        results.append(dict(gt=c['gt'], pred=pred,
                            runtime_s=time.time() - ts))
        if progress and (i + 1) % 200 == 0:
            print(f"  {i+1}/{len(clips)} clips, {time.time()-t0:.0f}s",
                  flush=True)
    return results


def sham_ablation(results, seed=0):
    """Permute predicted label sets across clips matched on GT count."""
    rng = np.random.default_rng(seed)
    rep = [r for r in results if r['gt']['family'] in ('mix', 'linguistics')]
    gt_sets = [set(r['gt']['labels']) for r in rep]
    pred_sets = [set(r['pred']['labels']) for r in rep]
    perm = list(range(len(rep)))
    by_count = {}
    for i, r in enumerate(rep):
        by_count.setdefault(r['gt']['count'], []).append(i)
    for idxs in by_count.values():
        shuffled = list(idxs); rng.shuffle(shuffled)
        for a, b in zip(idxs, shuffled):
            perm[a] = b
    sham_sets = [pred_sets[perm[i]] for i in range(len(rep))]
    f1, _ = macro_f1(gt_sets, sham_sets)
    return f1



def fit_label_classifier(results):
    """Multinomial logistic label classifier fitted on 0a mix tracks
    matched to ground-truth streams by register (0a tuning only)."""
    X, y = [], []
    labels = ['voice', 'pad', 'tonal']
    for r in results:
        if r['gt']['family'] != 'mix':
            continue
        for s in r['pred']['streams']:
            if s['label'] == 'percussive' or 'label_features' not in s:
                continue
            best = None
            for gs in r['gt']['streams']:
                if gs['type'] == 'percussive':
                    continue
                d = abs(12 * np.log2(s['f0_med'] / gs['f0']))
                if best is None or d < best[0]:
                    best = (d, gs['type'])
            if best and best[0] < 2.5:
                X.append(s['label_features']); y.append(labels.index(best[1]))
    X = np.array(X); y = np.array(y)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    A = np.hstack([np.ones((len(Z), 1)), Z])
    W = np.zeros((3, Z.shape[1] + 1))
    for _ in range(800):
        S = A @ W.T; S -= S.max(1, keepdims=True)
        P = np.exp(S); P /= P.sum(1, keepdims=True)
        Gm = P.copy(); Gm[np.arange(len(y)), y] -= 1
        grad = Gm.T @ A / len(y) + 0.02 * np.hstack(
            [np.zeros((3, 1)), W[:, 1:]])
        W -= 0.5 * grad
    return {'label_coef': {lab: [float(v) for v in W[i]]
                           for i, lab in enumerate(labels)},
            'label_feat_mean': [float(v) for v in mu],
            'label_feat_std': [float(v) for v in sd],
            'label_fit_n': int(len(y))}


def calibrate(results):
    """Multivariate logistic confidence calibration + abstention /
    interval / onset-width calibration on stage 0a only."""
    mix = [r for r in results if r['gt']['family'] == 'mix']
    keys = sorted(mix[0]['pred']['conf_features'].keys())
    X = np.array([[r['pred']['conf_features'][k] for k in keys] for r in mix])
    mu, sd = X.mean(axis=0), X.std(axis=0) + 1e-9
    Xs = (X - mu) / sd
    y = np.array([r['pred']['count'] == r['gt']['count'] for r in mix],
                 dtype=float)
    Xd = np.hstack([Xs, np.ones((len(mix), 1))])
    w = np.zeros(Xd.shape[1])
    for _ in range(80):
        p = 1 / (1 + np.exp(-Xd @ w))
        g = Xd.T @ (p - y) + 2.0 * np.r_[w[:-1], 0]
        W = p * (1 - p) + 1e-9
        H = Xd.T @ (Xd * W[:, None]) + 2.0 * np.diag(
            np.r_[np.ones(len(w) - 1), 0])
        step = np.linalg.solve(H + 1e-6 * np.eye(len(w)), g)
        w -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    # convert standardized coefficients back to raw feature space
    coef = {k: float(w[i] / sd[i]) for i, k in enumerate(keys)}
    coef['bias'] = float(w[-1] - np.sum(w[:-1] * mu / sd))
    conf = 1 / (1 + np.exp(-Xd @ w))
    abstain = float(np.percentile(conf, 20))
    best = (1e9, 0.86)
    for thr in np.linspace(0.5, 0.98, 49):
        cov = np.mean([(r['pred']['count'] == r['gt']['count']) if c >= thr
                       else abs(r['pred']['count'] - r['gt']['count']) <= 1
                       for r, c in zip(mix, conf)])
        if abs(cov - 0.90) < best[0]:
            best = (abs(cov - 0.90), float(thr))
    ratios = []
    for r in results:
        if r['gt']['family'] not in ('mix', 'buried', 'snr', 'linguistics'):
            continue
        pairs = []
        for gi, ge in enumerate(r['gt']['events']):
            for pi, pe in enumerate(r['pred']['events']):
                if abs(pe['onset'] - ge['t']) <= 0.125:
                    pairs.append((abs(pe['onset'] - ge['t']), gi, pi))
        pairs.sort(); ug, up = set(), set()
        for dt, gi, pi in pairs:
            if gi in ug or pi in up:
                continue
            ug.add(gi); up.add(pi)
            lo, hi = r['pred']['events'][pi]['onset_interval']
            ratios.append(dt / max((hi - lo) / 2, 1e-9))
    scale = float(np.clip(np.percentile(ratios, 90) if ratios else 1.0,
                          0.4, 2.5))
    return dict(conf_coef=coef, abstain_conf=abstain,
                interval_conf=best[1], onset_hw_scale=scale)


def roc_variant(clips, params):
    """CFAR variant/Pfa ROC on SNR-6 + no-target subset (0a only)."""
    subset = [c for c in clips
              if (c['gt']['family'] == 'snr' and c['gt'].get('snr_db') == 6)
              or c['gt']['family'] == 'notarget']
    roc = []
    for variant in ['os', 'ca']:
        for pfa in [1e-3, 1e-4, 1e-5]:
            p = dict(params); p['cfar_variant'] = variant; p['pfa'] = pfa
            det_tot = det_hit = false_ev = 0
            minutes = 0.0
            for c in subset:
                pred = analyze(c['x'], params=p)
                if c['gt']['family'] == 'snr':
                    used, _, _ = match_events(c['gt']['events'],
                                              pred['events'])
                    det_tot += len(c['gt']['events']); det_hit += len(used)
                else:
                    false_ev += len(pred['events'])
                    minutes += c['gt']['dur'] / 60
            roc.append(dict(variant=variant, pfa=pfa,
                            detection_snr6=det_hit / max(det_tot, 1),
                            false_per_min=false_ev / max(minutes, 1e-9)))
            print('  ROC', roc[-1], flush=True)
    return roc


def arbiter_features(pred):
    from collections import Counter
    labs = Counter(s['label'] for s in pred['streams'])
    d = pred['diagnostics']; cf = pred['conf_features']
    return [float(pred['count']), labs['voice'], labs['pad'], labs['tonal'],
            labs['percussive'], d['n_hits'], d['n_perc_hits'],
            len(pred['events']), pred['residual_share'], cf['min_ex'], 12.0,
            cf['n_resid_ev'], cf['bb_mod'], cf['mean_margin'],
            pred['nucleus_count'],
            sum(s['nuclei'] for s in pred['streams']),
            float(np.mean([s['existence_prob'] for s in pred['streams']])) if pred['streams'] else 0.0,
            float(np.mean([s['coherence'] for s in pred['streams']])) if pred['streams'] else 0.0,
            d['n_raw_tracks'], d['frame_cand_mean'], d['frame_cand_max'],
            d['frac_frames_ge2'], d['frac_frames_ge3'], d['frac_frames_ge4'],
            d['band_energy_entropy'], pred['double_claim_share'],
            d['perc_grid_len'], d['max_voice_score'], d['max_pad_score'],
            d['max_tonal_score'], d['sum_existence']]


def fit_arbiter(results):
    rows = [(arbiter_features(r['pred']), r['gt']) for r in results
            if r['gt']['family'] == 'mix']
    X = np.array([r[0] for r in rows], float)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    A = np.hstack([np.ones((len(X), 1)), (X - mu) / sd])
    def fit(y, K, reg=0.02):
        W = np.zeros((K, A.shape[1]))
        for _ in range(800):
            S = A @ W.T; S -= S.max(1, keepdims=True)
            P = np.exp(S); P /= P.sum(1, keepdims=True)
            Gm = P.copy(); Gm[np.arange(len(y)), y] -= 1
            W -= 0.5 * (Gm.T @ A / len(y) +
                        reg * np.hstack([np.zeros((K, 1)), W[:, 1:]]))
        return W.tolist()
    coef = {'count': fit(np.array([min(r[1]['count'], 4) for r in rows]), 5)}
    for lab in ['voice', 'pad', 'tonal', 'percussive']:
        coef[lab] = fit(np.array([lab in r[1]['labels'] for r in rows],
                                 dtype=int), 2)
    return dict(arbiter_coef=coef, arbiter_feat_mean=mu.tolist(),
                arbiter_feat_std=sd.tolist(), arbiter_fit_n=len(rows))


def joint_pass_probability(bars_0a):
    """Approximate joint all-pass probability at target performance =
    0a observed value for proportion-like bars (normal approx)."""
    from math import erf, sqrt
    def Phi(z):
        return 0.5 * (1 + erf(z / sqrt(2)))
    probs = []
    for b in bars_0a:
        if b['n'] and 0 <= b['value'] <= 1 and 0 < b['threshold'] < 1:
            p, thr, n = b['value'], b['threshold'], b['n']
            se = sqrt(max(p * (1 - p), 1e-6) / n)
            z = (p - thr) / se if b['direction'] == '>=' else (thr - p) / se
            probs.append((b['name'], float(Phi(z))))
    joint = float(np.prod([p for _, p in probs])) if probs else 0.0
    return joint, probs


def song_test(params):
    rng = np.random.default_rng(99)
    dur = 180.0
    x = np.zeros(int(dur * 16000))
    t = 0.0
    while t < dur - 8:
        seg_x, gt = G.scene_mix(rng, 3)
        i = int(t * 16000)
        x[i:i + len(seg_x)] += seg_x
        t += 4.0
    ts = time.time()
    pred = analyze(x, params=params)
    elapsed = time.time() - ts
    return dict(dur_s=dur, runtime_s=elapsed,
                realtime_factor=elapsed / dur,
                count=pred['count'], labels=pred['labels'],
                maxrss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)


def stage_0a():
    print('Stage 0a: generator A, seed 20261218')
    clips = build_dataset('0a', 20261218)
    print(f'  {len(clips)} clips')
    params = dict(DEFAULT_PARAMS)
    print('  ROC / CFAR variant selection...')
    roc = roc_variant(clips, params)
    # select variant at pfa=1e-4 with higher detection, false<=1/min
    cand = [r for r in roc if r['pfa'] == 1e-4]
    cand.sort(key=lambda r: (r['false_per_min'] <= 1.0, r['detection_snr6']),
              reverse=True)
    params['cfar_variant'] = cand[0]['variant']
    print(f"  selected CFAR variant: {params['cfar_variant']}")
    results = run_clips(clips, params)
    rep_clips = [c for c in clips
                 if c['gt']['family'] in ('mix', 'linguistics')]
    fitted = fit_baselines(rep_clips)
    base_out = predict_baselines(rep_clips, fitted)
    bars, summary = evaluate(results, base_out, sham_ablation(results))
    calib = calibrate(results)
    print('  calibration:', calib)
    params.update(fit_label_classifier(results))
    params.update(fit_arbiter(results))
    print('  arbiter fit n:', params['arbiter_fit_n'], flush=True)
    print('  label classifier fit n:', params['label_fit_n'], flush=True)
    params['conf_coef'] = calib['conf_coef']
    params['platt_a'] = 1.0; params['platt_b'] = 0.0
    params['abstain_conf'] = calib['abstain_conf']
    params['interval_conf'] = calib['interval_conf']
    params['onset_hw_fast_ms'] *= calib['onset_hw_scale']
    params['onset_hw_slow_ms'] *= calib['onset_hw_scale']
    # re-run with calibrated params = frozen design, 0a record
    results2 = run_clips(clips, params)
    bars2, summary2 = evaluate(results2, base_out, sham_ablation(results2))
    joint, probs = joint_pass_probability(bars2)
    if joint < 0.5:
        out = dict(stage='0a', seed=20261218, n_clips=len(clips),
                   bars_pre_calibration=bars, summary_pre_calibration=summary,
                   bars=bars2, summary=summary2, freeze_hash=None,
                   joint_pass_probability=joint,
                   freeze_refused='joint all-pass <0.5 at 0a targets (card M7): return to 0a development, do not spend 0b')
        with open(os.path.join(HERE, 'results_0a.json'), 'w') as f:
            json.dump(out, f, indent=2, default=str)
        print_bars(bars2)
        print(f"  joint all-pass prob at 0a targets: {joint:.3f}")
        print('  FREEZE REFUSED: joint <0.5, stage 0b not spent')
        return out
    freeze = dict(params=params, fitted_baselines=fitted,
                  code_hash=code_hash(), layout=LAYOUT,
                  calibration=calib, roc=roc,
                  joint_pass_probability_at_0a_targets=joint,
                  per_bar_power=probs)
    freeze['freeze_hash'] = hashlib.sha256(
        json.dumps(freeze, sort_keys=True).encode()).hexdigest()
    with open(os.path.join(HERE, 'params_frozen.json'), 'w') as f:
        json.dump(freeze, f, indent=2)
    out = dict(stage='0a', seed=20261218, n_clips=len(clips),
               bars_pre_calibration=bars, summary_pre_calibration=summary,
               bars=bars2, summary=summary2, freeze_hash=freeze['freeze_hash'],
               joint_pass_probability=joint)
    with open(os.path.join(HERE, 'results_0a.json'), 'w') as f:
        json.dump(out, f, indent=2, default=str)
    print_bars(bars2)
    print(f"  joint all-pass prob at 0a targets: {joint:.3f}")
    print(f"  freeze hash: {freeze['freeze_hash']}")
    return out


SENSITIVITY_PARAMS = ['pfa', 'f0_score_thresh_db', 'track_min_span_s',
                      'coherence_min', 'link_gate_st', 'hit_onset_thresh',
                      'hit_hf_share_min', 'nucleus_prom_db',
                      'pad_attack_min_s', 'residual_event_thresh',
                      'confirm_m', 'cfar_os_rank']


def sensitivity(clips, results, params):
    by_fam = {}
    for i, c in enumerate(clips):
        by_fam.setdefault(c['gt']['family'], []).append(i)
    subset_idx = []
    for fam, idxs in by_fam.items():
        step = max(1, len(idxs) // 24)
        subset_idx.extend(idxs[::step][:24])
    subset_idx = sorted(subset_idx)
    subset = [clips[i] for i in subset_idx]
    def headline(res):
        mix = [r for r in res if r['gt']['family'] == 'mix']
        acc = np.mean([r['pred']['count'] == r['gt']['count'] for r in mix])
        tg = sum(len(r['gt']['events']) for r in res)
        tm = sum(len(match_events(r['gt']['events'], r['pred']['events'])[0])
                 for r in res)
        gt_sets = [set(r['gt']['labels']) for r in mix]
        pred_sets = [set(r['pred']['labels']) for r in mix]
        f1, _ = macro_f1(gt_sets, pred_sets)
        return dict(count_acc=float(acc), detection=float(tm / max(tg, 1)),
                    macro_f1=float(f1))
    base = headline([results[i] for i in subset_idx])
    rows = []
    for name in SENSITIVITY_PARAMS:
        for factor in [0.8, 1.2]:
            p = dict(params)
            v = params[name] * factor
            if isinstance(params[name], int):
                v = max(1, int(round(v)))
            p[name] = v
            res = run_clips(subset, p, progress=False)
            h = headline(res)
            drop = max(base[k] - h[k] for k in base)
            rows.append(dict(param=name, factor=factor, value=v,
                             headline=h, max_drop=float(drop)))
            print(f"  sensitivity {name} x{factor}: max drop {drop:.3f}",
                  flush=True)
    return dict(base=base, rows=rows,
                max_drop=float(max(r['max_drop'] for r in rows)),
                n_subset=len(subset))


def stage_0b():
    out_path = os.path.join(HERE, 'results_0b.json')
    if os.path.exists(out_path):
        print('REFUSING: results_0b.json exists. 0b runs once; '
              'no rescue / no rerun after seeing the verdict.')
        return None
    freeze = json.load(open(os.path.join(HERE, 'params_frozen.json')))
    fh = freeze.pop('freeze_hash')
    check = hashlib.sha256(json.dumps(freeze, sort_keys=True).encode()).hexdigest()
    assert check == fh, 'freeze hash mismatch'
    assert freeze['code_hash'] == code_hash(), \
        'code changed since freeze: 0b would not be the frozen design'
    seed = int(fh[:8], 16)
    print(f'Stage 0b: seed {seed} derived from freeze hash {fh[:16]}...')
    clips = build_dataset('0b', seed)
    print(f'  {len(clips)} clips')
    params = freeze['params']
    results = run_clips(clips, params)
    rep_clips = [c for c in clips
                 if c['gt']['family'] in ('mix', 'linguistics')]
    base_out = predict_baselines(rep_clips, freeze['fitted_baselines'])
    bars, summary = evaluate(results, base_out, sham_ablation(results, seed=1),
                             seed=1)
    print('  sensitivity (perturb each frozen param +-20%, subset)...')
    sens = sensitivity(clips, results, params)
    bars.append(dict(name='sensitivity_max_drop', value=sens['max_drop'],
                     threshold=0.10, direction='<=',
                     pass_=bool(sens['max_drop'] <= 0.10), ci=None,
                     n=sens['n_subset'],
                     note='headline bars on stratified subset'))
    print('  song-length scaling test...')
    song = song_test(params)
    bars.append(dict(name='song_3min_realtime_factor',
                     value=song['realtime_factor'], threshold=2.0,
                     direction='<=', pass_=bool(song['realtime_factor'] <= 2.0),
                     ci=None, n=1, note=f"maxrss {song['maxrss_mb']:.0f} MB"))
    bars.append(dict(name='memory_maxrss_mb', value=song['maxrss_mb'],
                     threshold=2048, direction='<=',
                     pass_=bool(song['maxrss_mb'] <= 2048), ci=None, n=1,
                     note='process peak RSS incl. dataset in memory'))
    verdict = all(b['pass_'] for b in bars) and summary.get(
        'brier_ci_excludes_zero', False)
    out = dict(stage='0b', seed=seed, freeze_hash=fh, n_clips=len(clips),
               bars=bars, summary=summary, sensitivity=sens, song_test=song,
               measured_bars_all_pass=bool(verdict),
               card_verdict=('NOT ESTABLISHED: real-stem mismatch family absent; '
                             'measured-bars verdict only, see bounds'),
               bounds=['real-stem mismatch family NOT ESTABLISHED: no '
                       'isolated licensed stems available without download '
                       '(not authorized); mismatch = alternate synthesis '
                       '+ channel strata, labelled as such',
                       'HF >8kHz core_bound: clips at 16kHz, HF stratum '
                       'exempt per card M3, reported via core_bound flag'])
    with open(out_path, 'w') as f:
        json.dump(out, f, indent=2, default=str)
    print_bars(bars)
    print('MEASURED BARS ALL PASS' if verdict else 'MEASURED BARS: FAIL')
    return out


def print_bars(bars):
    for b in bars:
        ci = f" CI[{b['ci'][0]:.3f},{b['ci'][1]:.3f}]" if b.get('ci') else ''
        print(f"  {'PASS' if b['pass_'] else 'FAIL'} {b['name']}: "
              f"{b['value']:.4f} {b['direction']} {b['threshold']}{ci} "
              f"n={b['n']} {b.get('note','')}")


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', choices=['0a', '0b'], required=True)
    args = ap.parse_args()
    stage_0a() if args.stage == '0a' else stage_0b()

#!/usr/bin/env python3
"""v5 dev fitting: candidate-pool heads + offline subset calibration
with conditional-residual term. Dev seeds 20261218 (burned) +
777001 only. Fresh seed 20261221 is predeclared in
REDESIGN-V5-PLAN.md and runs only if dev all bars pass AND joint
>=0.50; otherwise refused here."""
import argparse, copy, hashlib, json, os, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cfar_ledger import analyze, DEFAULT_PARAMS
from cfar_ledger.dataset import build_dataset, LAYOUT
from cfar_ledger.metrics import evaluate
from cfar_ledger.baselines import fit_baselines, predict_baselines
from cfar_ledger import generator as G
from run_stage import print_bars, sham_ablation, joint_bootstrap, code_hash

HERE = os.path.dirname(os.path.abspath(__file__))
DEV_SEEDS = [20261218, 777001]
FRESH_SEED = 20261221
CACHE = os.path.join(HERE, '.dev_cache_v5.json')  # schema-versioned:
# v5 features (39) + resid cells + reverb2 augmentation; a v4 cache
# must never silently enter v5 fitting
FIT_FAMILIES = ('mix', 'buried', 'coda', 'linguistics', 'notarget', 'sham')


def augment(clips):
    """Invariance augmentation v4: ALL transform kinds per dev
    mix+linguistics clip (reverse/reverb/clipping-jitter/mulaw),
    GT carried over; plus generic synthetic octave-pair clips
    (varied f0/gain/onset offset; not scene_special sham scenes)
    so the existence head sees a true upper octave stream."""
    out = []
    kinds = ['time_reverse', 'reverb', 'reverb2', 'clipping_dc']
    for i, c in enumerate(clips):
        if c['gt']['family'] not in ('mix', 'linguistics'):
            continue
        for ki, kind in enumerate(kinds):
            rng = np.random.default_rng(900000 + 10 * i + ki)
            x = c['x']
            if kind == 'time_reverse':
                x2 = x[::-1].copy()
            elif kind == 'reverb':
                x2 = G.apply_channel(x, rng, 'reverb')
            elif kind == 'reverb2':
                # stronger reverb (channel twice): sham reverb was
                # the worst invariance bar in v4 (0.594)
                x2 = G.apply_channel(G.apply_channel(x, rng, 'reverb'),
                                     rng, 'reverb')
            else:
                gain = rng.uniform(1.6, 3.0); rail = rng.uniform(0.55, 0.85)
                x2 = np.clip(x * gain, -rail, rail) + rng.uniform(-0.1, 0.1)
            gt = copy.deepcopy(c['gt']); gt['aug'] = kind
            out.append(dict(x=x2, gt=gt, sr=c.get('sr', 16000)))
    # generic octave pairs: two tonal streams f0 + 2*f0
    for j in range(80):
        rng = np.random.default_rng(950000 + j)
        dur = 4.0; f0 = rng.uniform(100, 200)
        x = np.zeros(int(dur * 16000)); streams = []
        for mult in (1, 2):
            seg, _ev = G.synth_tonal(rng, dur - 0.6, f0 * mult,
                                     glide=(0, 0))
            onset = 0.3 + (rng.uniform(0, 0.25) if mult == 2 else 0.0)
            gain = rng.uniform(0.55, 1.0) if mult == 2 else 0.8
            s0 = int(onset * 16000)
            x[s0:s0 + len(seg)] += seg[:len(x) - s0] * gain
            streams.append(dict(type='tonal', onset=onset,
                                offset=onset + dur - 0.6, f0=f0 * mult,
                                bands=[2, 3, 4, 5, 6, 7], attack='fast',
                                snr_db=None, nuclei=None, vowels=None))
        gt = dict(family='aug_octave', count=2, labels=['tonal'],
                  streams=streams, events=[], dur=dur, aug='octave')
        out.append(dict(x=G._finalize(x), gt=gt, sr=16000))
    return out

def _cache_one(args):
    seed, c = args
    pred = analyze(c['x'], sr=c.get('sr', 16000),
                   params=dict(DEFAULT_PARAMS))
    for k in ('hits', 'perc_hits', 'formant_track', 'streams',
              'events'):
        pred.pop(k, None)
    # resid_cells are heavy; posterior carries per-mask explained
    # shares + claimed shares, which is all offline scoring needs
    for cand in pred['candidate_pool']:
        cand.pop('resid_cells', None)
    return dict(seed=seed, gt=c['gt'], pred=pred)


def _cache_path(seed):
    return os.path.join(HERE, f'.dev_cache_v5_seed{seed}.json')


def build_cache_seed(seed):
    """One seed per process: dataset+rows for both seeds in one
    process OOM-killed the v5 cache build (resid shares + aug)."""
    clips = build_dataset('0a', seed)
    fit_clips = [c for c in clips if c['gt']['family'] in FIT_FAMILIES]
    del clips
    aug = augment(fit_clips)
    allc = fit_clips + aug
    print(f'seed {seed}: {len(fit_clips)} fit + {len(aug)} aug clips',
          flush=True)
    rows = []
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(2) as pool:
        for i, row in enumerate(pool.imap(
                _cache_one, [(seed, c) for c in allc], chunksize=8)):
            rows.append(row)
            if (i + 1) % 500 == 0:
                print(f'  {i+1}/{len(allc)} {time.time()-t0:.0f}s',
                      flush=True)
    with open(_cache_path(seed), 'w') as f:
        json.dump(rows, f, default=lambda o: float(o)
                  if hasattr(o, 'item') else str(o))
    print(f'cache seed {seed} rows {len(rows)}', flush=True)
    return rows


def build_cache():
    import subprocess
    for seed in DEV_SEEDS:
        if os.path.exists(_cache_path(seed)):
            print(f'cache seed {seed} exists, skipping', flush=True)
            continue
        subprocess.run([sys.executable, os.path.abspath(__file__),
                        '--stage', 'cache-seed', '--seed', str(seed)],
                       check=True)
    return load_cache()


def load_cache():
    if all(os.path.exists(_cache_path(s)) for s in DEV_SEEDS):
        rows = []
        for s in DEV_SEEDS:
            rows += json.load(open(_cache_path(s)))
        return rows
    return build_cache()


def match_pool(gt, pool):
    """Greedy GT harmonic stream <-> pool candidate by f0 distance.
    Returns dict pool_id -> gt type."""
    pairs = []
    for gs in gt['streams']:
        if gs['type'] == 'percussive' or not gs.get('f0'):
            continue
        for c in pool:
            if c['kind'] != 'harmonic' or not c['f0_med']:
                continue
            d = abs(12 * np.log2(c['f0_med'] / gs['f0']))
            if d < (7.0 if gs['type'] == 'tonal' else 3.0):
                pairs.append((d, c['id'], gs['type']))
    pairs.sort()
    used_c, used_g, out = set(), set(), {}
    gt_keys = [i for i, gs in enumerate(gt['streams'])
               if gs['type'] != 'percussive' and gs.get('f0')]
    # pair tuples lose gt index; redo with index
    pairs = []
    for gi in gt_keys:
        gs = gt['streams'][gi]
        for c in pool:
            if c['kind'] != 'harmonic' or not c['f0_med']:
                continue
            d = abs(12 * np.log2(c['f0_med'] / gs['f0']))
            # tonal notes step +-7 st around base: f0_med tolerance
            # must cover note distribution, not just register
            if d < (7.0 if gs['type'] == 'tonal' else 3.0):
                pairs.append((d, c['id'], gi))
    pairs.sort()
    for d, cid, gi in pairs:
        if cid in used_c or gi in used_g:
            continue
        used_c.add(cid); used_g.add(gi)
        out[cid] = gt['streams'][gi]['type']
    return out


def fit_logistic(X, y, reg=0.005, iters=800):
    X = np.array(X, float); y = np.array(y, float)
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    if X.shape[1] > 10:  # quadratic head for existence dimensions
        Z = np.hstack([Z, np.clip(Z, -3, 3) ** 2])
    A = np.hstack([np.ones((len(X), 1)), Z])
    wgt = np.where(y > 0.5, len(y) / max(2 * y.sum(), 1),
                   len(y) / max(2 * (len(y) - y.sum()), 1))
    w = np.zeros(A.shape[1])
    for _ in range(iters):
        p = 1 / (1 + np.exp(-A @ w))
        g = A.T @ (wgt * (p - y)) / len(y) + reg * np.r_[0, w[1:]]
        w -= 0.5 * g
    return w, mu, sd


def head_dict(prefix, w, mu, sd, n):
    return {f'{prefix}_coef': [float(v) for v in w],
            f'{prefix}_feat_mean': [float(v) for v in mu],
            f'{prefix}_feat_std': [float(v) for v in sd],
            f'{prefix}_fit_n': int(n)}


def collect(rows):
    lab_X, lab_y = [], []
    ex_X, ex_y, ex_seed = [], [], []
    perc_X, perc_y = [], []
    dim_X, dim_y = [], []
    labels = ['voice', 'pad', 'tonal']
    for r in rows:
        gt, pool = r['gt'], r['pred']['candidate_pool']
        matched = match_pool(gt, pool)
        for c in pool:
            if c['kind'] == 'harmonic':
                assert len(c['existence_features']) == 39, \
                    ('stale cache feature schema',
                     len(c['existence_features']))
                ex_X.append(c['existence_features'])
                ex_y.append(1 if c['id'] in matched else 0)
                ex_seed.append(r['seed'])
                if c['id'] in matched and c['label_features']:
                    lab_X.append(c['label_features'])
                    lab_y.append(labels.index(matched[c['id']]))
            else:
                perc_X.append(c['existence_features'])
                perc_y.append(1 if any(gs['type'] == 'percussive'
                                       for gs in gt['streams']) else 0)
        has_voice = any(gs['type'] == 'voice' for gs in gt['streams'])
        has_perc_stream = any(gs['type'] == 'percussive'
                              for gs in gt['streams'])
        if has_voice and not has_perc_stream:
            dim_X.append(r['pred']['posterior']['perc_dim_features'])
            dim_y.append(1 if 'percussive' in gt['labels'] else 0)
    return dict(lab=(lab_X, lab_y), ex=(ex_X, ex_y, ex_seed),
                perc=(perc_X, perc_y), dim=(dim_X, dim_y))


def fit_heads(rows, reg=0.005):
    d = collect(rows)
    params = dict(DEFAULT_PARAMS)
    # label classifier (multinomial, as before but pool-matched)
    X, y = np.array(d['lab'][0]), np.array(d['lab'][1])
    mu, sd = X.mean(0), X.std(0) + 1e-9
    Z = (X - mu) / sd
    Z = np.hstack([Z, np.clip(Z, -3, 3) ** 2])
    A = np.hstack([np.ones((len(X), 1)), Z])
    W = np.zeros((3, A.shape[1]))
    for _ in range(800):
        S = A @ W.T; S -= S.max(1, keepdims=True)
        P = np.exp(S); P /= P.sum(1, keepdims=True)
        Gm = P.copy(); Gm[np.arange(len(y)), y] -= 1
        W -= 0.5 * (Gm.T @ A / len(y) +
                    reg * np.hstack([np.zeros((3, 1)), W[:, 1:]]))
    params['label_coef'] = {lab: [float(v) for v in W[i]] for i, lab in
                            enumerate(['voice', 'pad', 'tonal'])}
    params['label_feat_mean'] = [float(v) for v in mu]
    params['label_feat_std'] = [float(v) for v in sd]
    params['label_fit_n'] = int(len(y))
    for name, key in [('existence', 'ex'), ('perc_existence', 'perc'),
                      ('perc_dim', 'dim')]:
        Xk, yk = d[key][0], d[key][1]
        w, mu, sd = fit_logistic(Xk, yk, reg=reg)
        pre = {'existence': 'existence', 'perc_existence': 'perc',
               'perc_dim': 'perc_dim'}[name]
        params.update(head_dict(pre, w, mu, sd, len(yk)))
        print(f'{name}: n={len(yk)} pos={sum(yk)}')
    print(f"label: n={len(y)}")
    # aggregate count prior (subset-size evidence, no invented streams)
    mix = [r for r in rows if not r['gt'].get('aug')
           and r['gt']['family'] in ('mix', 'notarget')]
    # agg_features last 6 are top hand logits in cache; replace with
    # fitted-head logits for consistency with analyze()
    def agg(r):
        base = list(r['pred']['posterior']['agg_features'][:13])
        lg = sorted(logits_for(r['pred']['candidate_pool'], params),
                    reverse=True) + [-3.0] * 6
        return base + lg[:6]
    Xc = np.array([agg(r) for r in mix])
    yc = np.array([min(r['gt']['count'], 4) for r in mix])
    muc, sdc = Xc.mean(0), Xc.std(0) + 1e-9
    Ac = np.hstack([np.ones((len(Xc), 1)), (Xc - muc) / sdc])
    Wc = np.zeros((5, Ac.shape[1]))
    for _ in range(800):
        S = Ac @ Wc.T; S -= S.max(1, keepdims=True)
        P = np.exp(S); P /= P.sum(1, keepdims=True)
        Gm = P.copy(); Gm[np.arange(len(yc)), yc] -= 1
        Wc -= 0.5 * (Gm.T @ Ac / len(yc) +
                     0.15 * np.hstack([np.zeros((5, 1)), Wc[:, 1:]]))
    params['count_prior_coef'] = Wc.tolist()
    params['count_prior_feat_mean'] = [float(v) for v in muc]
    params['count_prior_feat_std'] = [float(v) for v in sdc]
    params['count_prior_weight'] = 1.0
    print('count prior argmax acc',
          float(np.mean((Ac @ Wc.T).argmax(1) == yc)))
    return params


def logits_for(pool, params):
    def head(feats, pre):
        coef = params[f'{pre}_coef']
        z = [(v - m) / s for v, m, s in zip(
            feats, params[f'{pre}_feat_mean'], params[f'{pre}_feat_std'])]
        if len(coef) == 2 * len(z) + 1:
            z = z + [float(np.clip(v, -3, 3)) ** 2 for v in z]
        return float(coef[0] + np.dot(coef[1:], z))
    out = []
    for c in pool:
        if c['kind'] == 'percussive':
            out.append(head(c['existence_features'], 'perc')
                       - 0.6 * max(0.0, -c['existence_features'][3] - 2.0))
        else:
            out.append(head(c['existence_features'], 'existence'))
    return out



def _row_components(r, params):
    """Per-row subset-score components, cached per params object so
    calibration grids are vector arithmetic, not re-analysis.
    Components: logit_sum, counts, pen_sum, count_log_prior,
    resid_explained_share, resid_claimed_sum (all per subset mask),
    perc_dim_prob."""
    cache = r.setdefault('_off_cache', {})
    key = id(params)
    if key in cache:
        return cache[key]
    pool = r['pred']['candidate_pool']
    n = len(pool)
    masks = np.arange(1 << n)
    bits = ((masks[:, None] >> np.arange(n)[None, :]) & 1).astype(float) \
        if n else np.zeros((1, 0))
    logit_sum = bits @ np.array(logits_for(pool, params)) if n \
        else np.zeros(1)
    counts = bits.sum(axis=1)
    pen_sum = np.zeros(1 << n)
    for k, v in r['pred']['posterior']['pair_penalties'].items():
        a, b = (int(t) for t in k.split(','))
        if a < n and b < n:
            pen_sum = pen_sum + v * bits[:, a] * bits[:, b]
    if params.get('count_prior_coef'):
        base = list(r['pred']['posterior']['agg_features'][:13])
        lg = sorted(logits_for(pool, params), reverse=True) + [-3.0] * 6
        z = np.r_[1.0, (np.array(base + lg[:6]) -
                        np.array(params['count_prior_feat_mean'])) /
                  np.array(params['count_prior_feat_std'])]
        sc = np.array(params['count_prior_coef']) @ z
        sc = sc - sc.max()
        clp = sc - np.log(np.exp(sc).sum())
    else:
        clp = np.zeros(5)
    # conditional-residual plane: per-mask explained shares are
    # computed by ledger.py (exact union) and carried in posterior
    post = r['pred']['posterior']
    assert 'resid_explained_shares' in post, 'stale cache: no resid shares'
    explained = np.array(post['resid_explained_shares'], float)
    claimed = np.array(post['resid_claimed_shares'], float)
    claimed_sum = bits @ claimed if n else np.zeros(1)
    feats = r['pred']['posterior']['perc_dim_features']
    coef = params['perc_dim_coef']
    z = [(v - m) / s for v, m, s in zip(feats,
                                        params['perc_dim_feat_mean'],
                                        params['perc_dim_feat_std'])]
    if len(coef) == 2 * len(z) + 1:
        z = z + [float(np.clip(v, -3, 3)) ** 2 for v in z]
    pd = float(1 / (1 + np.exp(-(coef[0] + np.dot(coef[1:], z)))))
    comp = dict(n=n, logit_sum=logit_sum, counts=counts,
                pen_sum=pen_sum, clp=clp, explained=explained,
                claimed_sum=claimed_sum, perc_dim_prob=pd)
    cache[key] = comp
    return comp


def subset_map_row(r, params, prior, pen_scale=1.0, cpw=1.0,
                   resid_w=0.0, over_w=0.0):
    comp = _row_components(r, params)
    if comp['n'] == 0:
        return []
    over = np.maximum(comp['claimed_sum'] - comp['explained'], 0.0)
    sc = comp['logit_sum'] - prior * comp['counts'] \
        - pen_scale * comp['pen_sum'] \
        + cpw * comp['clp'][np.minimum(comp['counts'].astype(int), 4)] \
        + resid_w * comp['explained'] - over_w * over
    best = int(np.argmax(sc))
    return [i for i in range(comp['n']) if best >> i & 1]


def offline_eval(rows, params, prior, pen_scale=1.0, cpw=1.0,
                 resid_w=0.0, over_w=0.0):
    """Proxy bars from cached pools (mix count/strata, coda, wash,
    buried count>=2, exact label proxy, sham agreement)."""
    res = {}
    def _sel(r):
        pool = r['pred']['candidate_pool']
        idx = subset_map_row(r, params, prior, pen_scale, cpw,
                             resid_w, over_w)
        labs = {pool[i]['label'] for i in idx}
        pd = _row_components(r, params)['perc_dim_prob']
        if pd >= 0.5 and 'voice' in labs and 'percussive' not in labs:
            labs.add('percussive')
        return idx, labs
    mix = [r for r in rows if r['gt']['family'] == 'mix' and not r['gt'].get('aug')]
    correct, strata = [], {c: [] for c in range(5)}
    exact = []
    for r in mix:
        idx, labs = _sel(r)
        correct.append(len(idx) == r['gt']['count'])
        strata[r['gt']['count']].append(len(idx) == r['gt']['count'])
        exact.append(labs == set(r['gt']['labels']))
    res['mix_count'] = float(np.mean(correct))
    res['strata'] = {c: float(np.mean(v)) for c, v in strata.items()}
    res['exact_label_mix_proxy'] = float(np.mean(exact))
    for fam, key in [('coda', 'coda_false2'), ('buried', 'buried_count2')]:
        sub = [r for r in rows if r['gt']['family'] == fam and not r['gt'].get('aug')]
        vals = [len(_sel(r)[0]) >= 2 for r in sub]
        res[key] = float(np.mean(vals)) if vals else None
    wash = [r for r in rows if r['gt'].get('background') in
            ('wash', 'babble', 'rain', 'silence')
            and r['gt']['family'] == 'notarget']
    wsel = [len(_sel(r)[0]) for r in wash]
    res['wash_selected_mean'] = float(np.mean(wsel)) if wsel else None
    res['wash_selected_max'] = int(max(wsel)) if wsel else None
    refs = {(r['seed'], r['gt']['sham_pair']): r for r in rows
            if r['gt'].get('sham', '').startswith('ref_')}
    agree = {}
    for r in rows:
        kind = r['gt'].get('sham')
        if kind and not kind.startswith('ref_') and \
                (r['seed'], r['gt'].get('sham_pair')) in refs:
            a_idx, a_labs = _sel(r)
            b_idx, b_labs = _sel(refs[(r['seed'], r['gt']['sham_pair'])])
            agree.setdefault(kind, []).append(
                1.0 if len(a_idx) == len(b_idx) and a_labs == b_labs
                else 0.0)
    res['sham_agree'] = {k: float(np.mean(v)) for k, v in agree.items()}
    paired = [res['sham_agree'][k] for k in
              ('time_reverse', 'clipping_dc', 'reverb', 'codec_mp3')
              if k in res['sham_agree']]
    res['sham_agree_paired'] = float(np.mean(paired)) if paired else 0.0
    return res


def oracle(rows):
    tot = hit = 0
    for r in rows:
        if r['gt'].get('aug'):
            continue
        matched = match_pool(r['gt'], r['pred']['candidate_pool'])
        harm_gt = [gs for gs in r['gt']['streams']
                   if gs['type'] != 'percussive']
        tot += len(harm_gt); hit += len(matched)
    return hit / max(tot, 1)


def calibrate(rows, params):
    best = None
    for pen_scale in [0.15, 0.3]:
     for cpw in [1.0, 2.0]:
      for resid_w in [0.0, 3.0, 6.0, 12.0]:
       for over_w in [0.0, 3.0, 6.0]:
        for prior in [-0.5, -0.25, 0.0, 0.25]:
            ev = offline_eval(rows, params, float(prior), pen_scale,
                              cpw, resid_w, over_w)
            # bar-shortfall terms for the binding bars (strata 3/4,
            # buried, reverb specifically), not only headline mix
            score = ev['mix_count'] + 0.3 * ev['exact_label_mix_proxy'] \
                + 0.5 * ev.get('sham_agree_paired', 0.0) \
                - 1.5 * max(0.0, 0.75 - ev['strata'][3]) \
                - 1.5 * max(0.0, 0.75 - ev['strata'][4]) \
                - 1.0 * max(0.0, 0.85 - (ev['buried_count2'] or 0)) \
                - 1.0 * max(0.0, 0.80 - ev['sham_agree'].get(
                    'reverb', 0.0)) \
                - 2.0 * max(0, (ev['coda_false2'] or 0) - 0.03) \
                - 2.0 * (ev['wash_selected_mean'] or 0)
            if best is None or score > best[0]:
                best = (score, float(prior), ev, pen_scale, cpw,
                        resid_w, over_w)
                print(f"penx{pen_scale} cpw{cpw} resid{resid_w} "
                      f"over{over_w} prior {prior:+.2f} mix "
                      f"{ev['mix_count']:.3f} strata "
                      f"{[round(ev['strata'][c],2) for c in range(5)]} "
                      f"exact {ev['exact_label_mix_proxy']:.3f} coda2 "
                      f"{ev['coda_false2']:.3f} buried2 "
                      f"{ev['buried_count2']:.3f} washSel "
                      f"{ev['wash_selected_mean']:.2f}/"
                      f"{ev['wash_selected_max']} shamPair "
                      f"{ev['sham_agree_paired']:.3f} score {score:.3f}",
                      flush=True)
    return best


def stage_fit():
    rows = load_cache()
    print('oracle pool recall (harmonic GT in pool):', round(oracle(rows), 4))
    # cross-seed falsifier both directions
    for a, b in [(DEV_SEEDS[0], DEV_SEEDS[1]), (DEV_SEEDS[1], DEV_SEEDS[0])]:
        pa = fit_heads([r for r in rows if r['seed'] == a])
        _, prior_a, _, pen_a, cpw_a, rw_a, ow_a = calibrate(
            [r for r in rows if r['seed'] == a], pa)
        ev_b = offline_eval([r for r in rows if r['seed'] == b], pa,
                            prior_a, pen_a, cpw_a, rw_a, ow_a)
        ev_b_abl = offline_eval([r for r in rows if r['seed'] == b], pa,
                                prior_a, pen_a, cpw_a, 0.0, 0.0)
        print(f'cross-seed fit {a} -> eval {b}: prior {prior_a} '
              f'resid {rw_a} over {ow_a} {ev_b}')
        print(f'cross-seed ablation resid=over=0 {a} -> {b}: '
              f'mix {ev_b_abl["mix_count"]:.3f} strata '
              f'{ev_b_abl["strata"]} shamPair '
              f'{ev_b_abl["sham_agree_paired"]:.3f}')
    params = fit_heads(rows)
    _, prior, ev, pen_scale, cpw, resid_w, over_w = calibrate(rows, params)
    ev_abl = offline_eval(rows, params, prior, pen_scale, cpw, 0.0, 0.0)
    print('ablation resid=over=0 (same prior/pen/cpw):', ev_abl)
    for _nm, _rw, _ow in [('resid-only', resid_w, 0.0),
                          ('over-only', 0.0, over_w)]:
        _ev = offline_eval(rows, params, prior, pen_scale, cpw, _rw, _ow)
        print(f'ablation {_nm}: mix {_ev["mix_count"]:.3f} strata '
              f'{_ev["strata"]} shamPair {_ev["sham_agree_paired"]:.3f} '
              f'reverb {_ev["sham_agree"].get("reverb")}')
    params['subset_prior'] = prior
    params['penalty_scale'] = pen_scale
    params['count_prior_weight'] = cpw
    params['resid_weight'] = resid_w
    params['overclaim_weight'] = over_w
    params['count_temperature'] = 1.0
    params['interval_mass'] = 0.62
    params['perc_dim_thresh'] = 0.5
    out = dict(params=params, offline=ev, offline_ablation=ev_abl, oracle_pool_recall=oracle(rows))
    with open(os.path.join(HERE, 'dev_params.json'), 'w') as f:
        json.dump(out, f, indent=2, default=str)
    print('chosen prior', prior, ev)
    return out


def eval_full(seed, params, stage_label):
    clips = build_dataset('0a', seed)
    print(f'{stage_label}: seed {seed} {len(clips)} clips', flush=True)
    # baselines fitted on dev rep clips (both seeds, cached generation)
    base_path = os.path.join(HERE, 'fitted_baselines.json')
    if os.path.exists(base_path):
        fitted = json.load(open(base_path))
    else:
        dev_rep = []
        for ds in DEV_SEEDS:
            dev_rep += [c for c in build_dataset('0a', ds)
                        if c['gt']['family'] in ('mix', 'linguistics')]
        fitted = fit_baselines(dev_rep)
        json.dump(fitted, open(base_path, 'w'), default=str)
    results = []
    t0 = time.time()
    for i, c in enumerate(clips):
        ts = time.time()
        pred = analyze(c['x'], sr=c.get('sr', 16000), params=params)
        results.append(dict(gt=c['gt'], pred=pred,
                            runtime_s=time.time() - ts))
        if (i + 1) % 500 == 0:
            print(f'  {i+1}/{len(clips)} {time.time()-t0:.0f}s', flush=True)
    rep = [c for c in clips if c['gt']['family'] in ('mix', 'linguistics')]
    base_out = predict_baselines(rep, fitted)
    sham_f1 = sham_ablation(results)
    bars, summary = evaluate(results, base_out, sham_f1)
    print_bars(bars)
    npass = sum(b['pass_'] for b in bars)
    print('bars pass', npass, '/', len(bars),
          'brierCI', summary.get('brier_ci_excludes_zero'))
    j, fails = joint_bootstrap(results, base_out, sham_f1)
    print('joint bootstrap', round(j, 3), list(fails.items())[:12])
    # sham flip decomposition + wash cap
    refs = {r['gt']['sham_pair']: r for r in results
            if r['gt'].get('sham', '').startswith('ref_')}
    flips = {}
    for r in results:
        kind = r['gt'].get('sham')
        if kind and not kind.startswith('ref_') and \
                r['gt'].get('sham_pair') in refs:
            ref = refs[r['gt']['sham_pair']]
            d = flips.setdefault(kind, dict(n=0, count_flip=0,
                                            label_flip=0, both_ok=0))
            d['n'] += 1
            d['count_flip'] += r['pred']['count'] != ref['pred']['count']
            d['label_flip'] += set(r['pred']['labels']) != set(ref['pred']['labels'])
            d['both_ok'] += (r['pred']['count'] == ref['pred']['count']
                             and set(r['pred']['labels']) == set(ref['pred']['labels']))
    wash = [r for r in results if r['gt'].get('background') == 'wash'
            and r['gt']['family'] == 'notarget']
    wash_cap = max([len(r['pred']['events']) for r in wash], default=0)
    print('sham flips', flips)
    print('wash max events/clip', wash_cap)
    out = dict(stage=stage_label, seed=seed, n_clips=len(clips), bars=bars,
               summary=summary, joint_bootstrap=j, joint_fail_counts=fails,
               sham_flips=flips, wash_max_events_per_clip=wash_cap,
               bars_pass=npass)
    return out, results, fitted


def stage_eval2():
    dev = json.load(open(os.path.join(HERE, 'dev_params.json')))
    out, _, _ = eval_full(DEV_SEEDS[1], dev['params'],
                          'dev2-tuning-validation-v5')
    out['offline'] = dev['offline']
    out['oracle_pool_recall'] = dev['oracle_pool_recall']
    with open(os.path.join(HERE, 'results_dev_v5.json'), 'w') as f:
        json.dump(out, f, indent=2, default=str)
    return out


def stage_fresh():
    dev_res = json.load(open(os.path.join(HERE, 'results_dev_v5.json')))
    if not (dev_res['bars_pass'] == len(dev_res['bars'])
            and dev_res['joint_bootstrap'] >= 0.5):
        print(f"REFUSING fresh {FRESH_SEED}: dev bars "
              f"{dev_res['bars_pass']}/{len(dev_res['bars'])} joint "
              f"{dev_res['joint_bootstrap']:.3f} -- joint>=0.50 not "
              'plausible; seed NOT burned.')
        return None
    out_path = os.path.join(HERE, 'results_fresh0a_v5.json')
    if os.path.exists(out_path):
        print('REFUSING: fresh v5 result exists; no rerun/rescue.')
        return None
    dev = json.load(open(os.path.join(HERE, 'dev_params.json')))
    candidate = dict(params=dev['params'], code_hash=code_hash(),
                     layout=LAYOUT)
    candidate['candidate_hash'] = hashlib.sha256(
        json.dumps(candidate, sort_keys=True, default=str).encode()).hexdigest()
    print('candidate hash (pre-fresh-run):', candidate['candidate_hash'])
    out, _, fitted = eval_full(FRESH_SEED, dev['params'], 'fresh0a-v5')
    out['candidate_hash'] = candidate['candidate_hash']
    all_pass = all(b['pass_'] for b in out['bars']) and \
        out['summary'].get('brier_ci_excludes_zero', False)
    out['all_bars_pass'] = bool(all_pass)
    earned = bool(all_pass and out['joint_bootstrap'] >= 0.5)
    out['freeze_earned'] = earned
    with open(out_path, 'w') as f:
        json.dump(out, f, indent=2, default=str)
    if earned:
        freeze = dict(params=dev['params'], fitted_baselines=fitted,
                      code_hash=code_hash(), layout=LAYOUT,
                      joint_bootstrap=out['joint_bootstrap'],
                      fresh0a_candidate_hash=candidate['candidate_hash'])
        freeze['freeze_hash'] = hashlib.sha256(
            json.dumps(freeze, sort_keys=True, default=str).encode()).hexdigest()
        with open(os.path.join(HERE, 'params_frozen.json'), 'w') as f:
            json.dump(freeze, f, indent=2, default=str)
        print('FREEZE EARNED', freeze['freeze_hash'])
    else:
        print('FREEZE REFUSED -- 0b NOT spent')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', choices=['cache', 'cache-seed', 'fit', 'eval2', 'fresh'],
                    required=True)
    ap.add_argument('--seed', type=int, default=0)
    a = ap.parse_args()
    if a.stage == 'cache-seed':
        build_cache_seed(a.seed)
    else:
        {'cache': build_cache, 'fit': stage_fit, 'eval2': stage_eval2,
         'fresh': stage_fresh}[a.stage]()

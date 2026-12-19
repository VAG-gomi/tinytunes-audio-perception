"""Bar evaluation with CIs. Every bar: value, threshold, pass, CI, n.
Event-level CIs are cluster-bootstrapped by clip (card S1)."""
import numpy as np

LABELS = ['voice', 'pad', 'percussive', 'tonal']


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (float(max(0, c - h)), float(min(1, c + h)))


def boot_ci(values, rng, n_boot=400):
    """Bootstrap CI for mean of per-clip values."""
    v = np.asarray(values, dtype=float)
    if len(v) == 0:
        return (0.0, 0.0)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    means = v[idx].mean(axis=1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def match_events(gt_events, pred_events, tol=0.125):
    """Greedy match by |dt| with band overlap >=50% of GT bands.
    Returns (matched_gt_idx, onset_errors, matched_pred_idx)."""
    pairs = []
    for gi, ge in enumerate(gt_events):
        for pi, pe in enumerate(pred_events):
            dt = abs(pe['onset'] - ge['t'])
            if dt <= tol:
                gb, pb = set(ge['bands']), set(pe['bands'])
                overlap = len(gb & pb) / max(len(gb), 1)
                if overlap >= 0.5:
                    pairs.append((dt, gi, pi))
    pairs.sort()
    used_g, used_p, errs = set(), set(), []
    for dt, gi, pi in pairs:
        if gi in used_g or pi in used_p:
            continue
        used_g.add(gi); used_p.add(pi)
        errs.append(pred_events[pi]['onset'] - gt_events[gi]['t'])
    return used_g, errs, used_p


def macro_f1(gt_label_sets, pred_label_sets):
    f1s = {}
    for lab in LABELS:
        tp = sum(1 for g, p in zip(gt_label_sets, pred_label_sets)
                 if lab in g and lab in p)
        fp = sum(1 for g, p in zip(gt_label_sets, pred_label_sets)
                 if lab not in g and lab in p)
        fn = sum(1 for g, p in zip(gt_label_sets, pred_label_sets)
                 if lab in g and lab not in p)
        prec = tp / (tp + fp) if tp + fp else 1.0
        rec = tp / (tp + fn) if tp + fn else 1.0
        f1s[lab] = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return float(np.mean(list(f1s.values()))), f1s


def boot_ci_ratio(pairs, rng, n_boot=400):
    """Cluster bootstrap (by clip) CI for pooled ratio sum(m)/sum(t)."""
    pairs = [(m, t) for m, t in pairs if t > 0]
    if len(pairs) < 5:
        return None
    arr = np.array(pairs, dtype=float)
    vals = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(arr), len(arr))
        vals.append(arr[idx, 0].sum() / max(arr[idx, 1].sum(), 1))
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def bar(name, value, threshold, direction='>=', ci=None, n=None, note=''):
    ok = value >= threshold if direction == '>=' else value <= threshold
    return dict(name=name, value=float(value), threshold=float(threshold),
                direction=direction, pass_=bool(ok),
                ci=[float(ci[0]), float(ci[1])] if ci else None,
                n=int(n) if n is not None else None, note=note)


def evaluate(results, baselines_out=None, sham_ablation_f1=None, seed=0):
    """results: list of dicts {gt, pred, runtime_s}. Returns (bars, summary)."""
    rng = np.random.default_rng(seed)
    bars, S = [], {}
    def fam(name):
        return [r for r in results if r['gt']['family'] == name]
    mix = fam('mix')
    # ---- count (headline: mix strata)
    correct = [r['pred']['count'] == r['gt']['count'] for r in mix]
    acc = np.mean(correct)
    bars.append(bar('count_exact_mix', acc, 0.85, ci=wilson(sum(correct), len(mix)),
                    n=len(mix)))
    per_count = {}
    for c in range(5):
        sub = [r for r in mix if r['gt']['count'] == c]
        a = np.mean([r['pred']['count'] == c for r in sub]) if sub else 0
        per_count[c] = float(a)
        bars.append(bar(f'count_exact_stratum_{c}', a, 0.75,
                        ci=wilson(int(a * len(sub)), len(sub)), n=len(sub)))
    err_gt1 = np.mean([abs(r['pred']['count'] - r['gt']['count']) > 1
                       for r in mix])
    bars.append(bar('count_error_gt1', err_gt1, 0.05, '<=',
                    ci=wilson(int(err_gt1 * len(mix)), len(mix)), n=len(mix)))
    S['per_count_acc'] = per_count
    # ---- detection + onset (mix/buried/coda/snr/linguistics events)
    det_clips = [r for r in results if r['gt']['family'] in
                 ('mix', 'buried', 'coda', 'snr', 'linguistics')]
    per_clip_det, onset_errs, onset_by_attack = [], [], {'fast': [], 'slow': []}
    tot_gt = tot_match = 0
    interval_hits = interval_tot = 0
    for r in det_clips:
        used_g, errs, used_p = match_events(r['gt']['events'],
                                            r['pred']['events'])
        if r['gt']['events']:
            per_clip_det.append(len(used_g) / len(r['gt']['events']))
        tot_gt += len(r['gt']['events']); tot_match += len(used_g)
        onset_errs.extend([abs(e) * 1000 for e in errs])
        # interval coverage: matched pred interval contains GT t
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
            interval_tot += 1
            interval_hits += lo <= r['gt']['events'][gi]['t'] <= hi
            onset_by_attack[r['gt']['events'][gi].get('attack', 'fast')].append(dt * 1000)
    det = tot_match / max(tot_gt, 1)
    bars.append(bar('detection_overall', det, 0.90,
                    ci=boot_ci_ratio([(len(match_events(r['gt']['events'], r['pred']['events'])[0]), len(r['gt']['events'])) for r in det_clips], rng), n=tot_gt,
                    note='cluster bootstrap by clip'))
    for snr, floor in [(6, 0.80), (10, 0.90), (15, 0.95)]:
        sub = [r for r in fam('snr') if r['gt'].get('snr_db') == snr]
        tg = sum(len(r['gt']['events']) for r in sub)
        tm = sum(len(match_events(r['gt']['events'], r['pred']['events'])[0])
                 for r in sub)
        pc = [len(match_events(r['gt']['events'], r['pred']['events'])[0]) /
              max(len(r['gt']['events']), 1) for r in sub]
        bars.append(bar(f'detection_snr_{snr}db', tm / max(tg, 1), floor,
                        ci=boot_ci_ratio([(len(match_events(r['gt']['events'], r['pred']['events'])[0]), len(r['gt']['events'])) for r in sub], rng), n=tg))
    if onset_errs:
        bars.append(bar('onset_median_ms', np.median(onset_errs), 62.5, '<=',
                        n=len(onset_errs)))
        bars.append(bar('onset_p90_ms', np.percentile(onset_errs, 90), 125,
                        '<=', n=len(onset_errs)))
    S['onset_by_attack_ms'] = {k: dict(median=float(np.median(v)) if v else None,
                                       p90=float(np.percentile(v, 90)) if v else None,
                                       n=len(v))
                               for k, v in onset_by_attack.items()}
    # ---- false confirmed per background family
    for kind in ['silence', 'rain', 'wash', 'babble', 'pad_bg']:
        sub = [r for r in fam('notarget') if r['gt'].get('background') == kind]
        minutes = sum(r['gt']['dur'] for r in sub) / 60
        false_ev = sum(len(r['pred']['events']) for r in sub)
        bars.append(bar(f'false_confirmed_per_min_{kind}',
                        false_ev / max(minutes, 1e-9), 1.0, '<=',
                        n=len(sub), note=f'{false_ev} events / {minutes:.2f} min'))
    # ---- buried second / false second
    for level, floor in [(-6, 0.85), (-12, 0.70)]:
        sub = [r for r in fam('buried') if r['gt'].get('level_db') == level]
        hits = []
        for r in sub:
            t2 = r['gt'].get('second_onset', 9e9)
            hits.append(any(abs(e['onset'] - t2) <= 0.125
                            for e in r['pred']['events'])
                        and r['pred']['count'] >= 2)
        bars.append(bar(f'buried_second_{level}db', np.mean(hits), floor,
                        ci=wilson(sum(hits), len(sub)), n=len(sub)))
    coda = fam('coda')
    false_second = np.mean([r['pred']['count'] >= 2 for r in coda])
    bars.append(bar('false_second_coda', false_second, 0.05, '<=',
                    ci=wilson(int(false_second * len(coda)), len(coda)),
                    n=len(coda)))
    # ---- crossings
    distinct = [r for r in fam('crossing')
                if r['gt'].get('crossing') == 'distinct']
    ident_ok = [bool(r['pred']['crossing'].get('crossed'))
                and r['pred']['crossing'].get('assignment') == [1, 0]
                and not r['pred']['crossing']['identity_unknown']
                for r in distinct]
    bars.append(bar('crossing_identity_distinct', np.mean(ident_ok), 0.85,
                    ci=wilson(sum(ident_ok), len(distinct)), n=len(distinct)))
    unident = [r for r in fam('crossing')
               if r['gt'].get('identifiability') == 'unidentifiable']
    unk_ok = [bool(r['pred']['crossing']['identity_unknown']) for r in unident]
    bars.append(bar('crossing_identity_unknown_unidentifiable',
                    np.mean(unk_ok), 0.90,
                    ci=wilson(sum(unk_ok), len(unident)), n=len(unident)))
    # ---- residual + precision pairing (mix)
    resid_target = []
    for r in mix:
        te = r['gt'].get('target_energy')
        if te:
            # residual energy in slice-power units vs target waveform
            # energy: use share of total as proxy scaled by target share
            resid_target.append(r['pred']['residual_share'])
    bars.append(bar('residual_share_median_mix', np.median(resid_target),
                    0.10, '<=', n=len(resid_target),
                    note='residual/total slice-power, median over mix'))
    # stream precision: pred stream matched to GT stream by label+f0/onset
    tp = fp = 0
    for r in mix:
        gt_streams = list(r['gt']['streams'])
        for ps in r['pred']['streams']:
            match = None
            for gs in gt_streams:
                if gs['type'] != ps['label']:
                    continue
                if gs['type'] == 'percussive' or (
                        gs['f0'] and ps['f0_med'] and
                        abs(12 * np.log2(ps['f0_med'] / gs['f0'])) <= 6.5):
                    match = gs; break
            if match:
                tp += 1; gt_streams.remove(match)
            else:
                fp += 1
    precision = tp / max(tp + fp, 1)
    bars.append(bar('stream_precision_mix', precision, 0.80,
                    ci=wilson(tp, tp + fp), n=tp + fp))
    ident_err = max(r['pred']['energy_identity_error'] for r in results)
    bars.append(bar('energy_identity_max_error', ident_err, 0.05, '<=',
                    n=len(results)))
    # ---- uncertainty (mix count correctness vs confidence)
    conf = np.array([r['pred']['count_confidence'] for r in mix])
    corr = np.array(correct, dtype=float)
    order = np.argsort(conf)
    n = len(mix); n_ab = int(round(0.2 * n))
    abstained = order[:n_ab]; retained = order[n_ab:]
    gap = corr[retained].mean() - corr[abstained].mean()
    bars.append(bar('abstention_gap_retained80_minus_abstained20', gap, 0.25,
                    n=n, note=f"retained acc {corr[retained].mean():.3f} "
                              f"abstained acc {corr[abstained].mean():.3f}"))
    base = corr.mean()
    brier = np.mean((conf - corr) ** 2)
    brier_base = np.mean((base - corr) ** 2)
    improvement = 1 - brier / max(brier_base, 1e-12)
    # bootstrap CI for Brier improvement
    idx = rng.integers(0, n, size=(400, n))
    imps = []
    for row in idx:
        b = corr[row].mean()
        bb = np.mean((b - corr[row]) ** 2)
        imps.append(1 - np.mean((conf[row] - corr[row]) ** 2) / max(bb, 1e-12))
    bars.append(bar('brier_improvement_vs_base', improvement, 0.20,
                    ci=(float(np.percentile(imps, 2.5)),
                        float(np.percentile(imps, 97.5))), n=n,
                    note='CI must also exclude 0 (checked in summary)'))
    S['brier_ci_excludes_zero'] = bool(np.percentile(imps, 2.5) > 0)
    # ECE 5 pre-registered equal-width bins
    ece, bin_info = 0.0, []
    for lo in np.linspace(0.0, 0.8, 5):
        m = (conf >= lo) & (conf < lo + 0.2 if lo < 0.8 else conf <= 1.0)
        if m.sum():
            ece += m.mean() * abs(conf[m].mean() - corr[m].mean())
            bin_info.append(dict(bin=[float(lo), float(lo + 0.2)],
                                 n=int(m.sum()),
                                 conf=float(conf[m].mean()),
                                 acc=float(corr[m].mean())))
    S['ece'] = float(ece); S['ece_bins'] = bin_info
    # inversion test
    top_bin = conf >= 0.8
    if top_bin.sum() < 40:
        top_bin = conf >= np.percentile(conf, 75)
    q_gap = corr[top_bin].mean() - corr[conf <= np.percentile(conf, 25)].mean()
    bars.append(bar('confidence_quartile_gap', q_gap, 0.15, n=n))
    bars.append(bar('top_confidence_bin_acc_minus_overall',
                    corr[top_bin].mean() - base, -0.05, n=int(top_bin.sum()),
                    note='top bin conf>=0.8, quartile fallback if n<40'))
    # interval coverage + width
    cov = np.mean([r['pred']['count_interval'][0] <= r['gt']['count']
                   <= r['pred']['count_interval'][1] for r in mix])
    width = np.mean([r['pred']['count_interval'][1] -
                     r['pred']['count_interval'][0] for r in mix])
    bars.append(bar('count_interval_coverage', cov, 0.85, n=n,
                    note=f'also must be <=0.95; width mean {width:.2f}'))
    bars.append(bar('count_interval_coverage_upper', cov, 0.95, '<=', n=n))
    bars.append(bar('count_interval_width_mean', width, 2.0, '<=', n=n))
    if interval_tot:
        ocov = interval_hits / interval_tot
        bars.append(bar('onset_interval_coverage', ocov, 0.85, n=interval_tot,
                        note='also must be <=0.95'))
        bars.append(bar('onset_interval_coverage_upper', ocov, 0.95, '<=',
                        n=interval_tot))
        widths = [ (e['onset_interval'][1]-e['onset_interval'][0])*1000
                   for r in det_clips for e in r['pred']['events']]
        bars.append(bar('onset_interval_width_p90_ms',
                        float(np.percentile(widths,90)) if widths else 0,
                        250, '<=', n=len(widths)))
    # ---- representation + anti-stealing
    rep_clips = mix + fam('linguistics')
    gt_sets = [set(r['gt']['labels']) for r in rep_clips]
    pred_sets = [set(r['pred']['labels']) for r in rep_clips]
    f1, per_label = macro_f1(gt_sets, pred_sets)
    S['ledger_macro_f1'] = f1; S['ledger_per_label_f1'] = per_label
    if baselines_out:
        S['baselines'] = baselines_out
        best = max(v['macro_f1'] for v in baselines_out.values())
        bars.append(bar('anti_stealing_macro_f1_margin', f1 - best, 0.10,
                        n=len(rep_clips),
                        note=f'ledger {f1:.3f} best baseline {best:.3f}'))
    if sham_ablation_f1 is not None:
        bars.append(bar('sham_ablation_drop', f1 - sham_ablation_f1, 0.10,
                        n=len(rep_clips),
                        note=f'sham F1 {sham_ablation_f1:.3f}'))
    # ---- linguistics
    for fam_name, floor_nuc, floor_rep in [('synthetic', 0.90, 0.90),
                                           ('mismatch_alt_synthesis', 0.80, 0.80)]:
        sub = [r for r in fam('linguistics')
               if r['gt'].get('ling_family') == fam_name]
        nuc_ok = [r['pred']['nucleus_count'] == r['gt']['nuclei'] for r in sub]
        bars.append(bar(f'nucleus_exact_{fam_name}', np.mean(nuc_ok),
                        floor_nuc, ci=wilson(sum(nuc_ok), len(sub)),
                        n=len(sub),
                        note=f"denominator clips={len(sub)} nuclei="
                             f"{sum(r['gt']['nuclei'] for r in sub)}"))
        rep_ok = [set(r['gt']['labels']) <= set(r['pred']['labels']) and len(set(r['pred']['labels'])-set(r['gt']['labels']))==0
                  for r in sub]
        bars.append(bar(f'representation_{fam_name}', np.mean(rep_ok),
                        floor_rep, ci=wilson(sum(rep_ok), len(sub)),
                        n=len(sub)))
    # transformations
    trans = fam('transform')
    pairs = {}
    for r in trans:
        pairs.setdefault(r['gt']['pair_id'], {})[r['gt']['transform']] = r
    f0_preserve, form_change = [], []
    for pid, d in pairs.items():
        if 'base' not in d:
            continue
        base_seq = d['base']['pred'].get('formant_sequence', [])
        for kind, r in d.items():
            seq = r['pred'].get('formant_sequence', [])
            if not base_seq or not seq:
                dist = None
            else:
                m = min(len(base_seq), len(seq))
                dist = float(np.mean([np.hypot(
                    np.log(seq[i][0] / base_seq[i][0]),
                    np.log(seq[i][1] / base_seq[i][1])) for i in range(m)]))
            if kind in ('f0_up', 'f0_down'):
                f0_preserve.append(dist is not None and dist < 0.07)
            elif kind in ('formant_08', 'formant_125'):
                form_change.append(dist is not None and dist > 0.07)
    if f0_preserve:
        bars.append(bar('transform_f0_shift_preserves_vowel',
                        np.mean(f0_preserve), 0.90,
                        ci=wilson(sum(f0_preserve), len(f0_preserve)),
                        n=len(f0_preserve)))
    if form_change:
        bars.append(bar('transform_formant_scale_changes_vowel',
                        np.mean(form_change), 0.90,
                        ci=wilson(sum(form_change), len(form_change)),
                        n=len(form_change)))
    # ---- sham suite
    sham = fam('sham') + [r for r in fam('special') if r['gt'].get('sham')]
    sham_by_kind = {}
    for r in sham:
        sham_by_kind.setdefault(r['gt']['sham'], []).append(r)
    S['sham'] = {}
    refs = {}
    for r in sham:
        if r['gt'].get('sham', '').startswith('ref_'):
            refs[r['gt'].get('sham_pair')] = r
    for kind, sub in sorted(sham_by_kind.items()):
        if kind.startswith('ref_'):
            continue
        passes = []
        for r in sub:
            ref = refs.get(r['gt'].get('sham_pair'))
            if ref is not None:
                # preservation vs paired reference prediction
                passes.append(r['pred']['count'] == ref['pred']['count'])
            else:
                passes.append(_sham_pass(kind, r))
        S['sham'][kind] = dict(pass_rate=float(np.mean(passes)), n=len(sub))
        bars.append(bar(f'sham_{kind}', np.mean(passes), 0.80,
                        ci=wilson(sum(passes), len(sub)), n=len(sub)))
    # ---- compute
    runtimes = [r.get('runtime_s', 0) for r in results]
    audio_min = sum(r['gt']['dur'] for r in results) / 60
    S['compute'] = dict(total_runtime_s=float(sum(runtimes)),
                        audio_minutes=float(audio_min),
                        runtime_per_audio_minute=float(sum(runtimes) / audio_min),
                        realtime_factor=float(sum(runtimes) / (audio_min * 60)))
    bars.append(bar('compute_realtime_factor', S['compute']['realtime_factor'],
                    2.0, '<=', n=len(results),
                    note='cap 2x real-time per clip-minute'))
    S['n_clips'] = len(results)
    S['count_acc_mix'] = float(acc)
    S['detection_overall'] = float(det)
    return bars, S


def _sham_pass(kind, r):
    gt, pred = r['gt'], r['pred']
    if kind == 'time_reverse':
        return pred['count'] == gt['count']
    if kind == 'phase_scramble':
        return (pred['count'] == 0 or pred['count_confidence'] < 0.6
                or 'stationary_no_temporal_structure' in pred['unknown_reasons']
                or 'low_phase_coherence_tracks_rejected' in pred['unknown_reasons'])
    if kind == 'shuffle_slices':
        return (pred['count'] == 0 or pred['count_confidence'] < 0.6
                or 'slice_discontinuity_shuffled_or_edited' in pred['unknown_reasons'])
    if kind == 'swell':
        return len(pred['events']) <= 1 and pred['count'] == 1
    if kind == 'single_harmonic':
        return pred['count'] == 1
    if kind == 'octave_pair':
        return pred['count'] == 2 or 'octave_pair_ambiguity' in pred['unknown_reasons']
    if kind == 'clipping_dc':
        return pred['count'] == gt['count'] or pred['count_confidence'] < 0.6
    if kind == 'mono_cancel':
        return pred['mono_cancellation'] and pred['count_confidence'] < 0.6
    if kind in ('gain_up', 'gain_down', 'codec_mp3', 'reverb'):
        return pred['count'] == gt['count']
    return pred['count'] == gt['count']

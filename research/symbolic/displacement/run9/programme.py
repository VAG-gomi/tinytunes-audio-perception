#!/usr/bin/env python3
"""Run-9 displacement programme: confirmed fix card implementation.

STOP GATE: refuses to draw anything unless RUN9_SEED is set AND the
manifest hash matches MANIFEST-v5.json on disk (owner approves hash first,
then gives seed). Pre-seed work is unit/smoke tests only (test_fix.py).
"""
import os, sys, json, hashlib, time, subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixlib as fx

RUN = os.path.dirname(os.path.abspath(__file__))
MAN = os.path.join(RUN, 'MANIFEST-v5.json')

def manifest_hash():
    return hashlib.sha256(open(MAN, 'rb').read()).hexdigest()

def require_seed_gate():
    seed = os.environ.get('RUN9_SEED')
    approved = os.environ.get('RUN9_MANIFEST_APPROVED_SHA256')
    if not seed or not approved:
        raise SystemExit(
            'STOP at manifest gate: owner must approve MANIFEST-v5 hash '
            f'({manifest_hash()}) first, then give seed. No draw made.')
    if approved != manifest_hash():
        raise SystemExit('STOP: approved hash != manifest on disk. No draw.')
    return seed

# Channel wrapper: base extraction + repaired instruments.
def make_channels(base):
    orig = base.channels
    def channels(cid):
        c = orig(cid)
        P = np.array(c['picture'], float)
        Pr = np.array(c.get('recon_picture') or [], float)
        bal, bed, cov, act = fx.balance_series_v2(P)
        ch = c['channels']
        finite = bal[np.isfinite(bal)]
        ch['balance'] = float(np.median(finite)) if len(finite) else float('nan')
        bedf = bed[np.isfinite(bed)]
        ch['bed'] = float(np.median(bedf)) if len(bedf) else float('nan')
        ch['balance_cov'] = cov
        ch['active_frac'] = act
        if Pr.shape == P.shape and len(P):
            err, joint, p90 = fx.balance_error_v2(P, Pr)
            c['balance_error'] = err; c['balance_p90'] = p90
            c['balance_cov'] = joint
        else:
            c['balance_error'] = float('nan'); c['balance_p90'] = float('nan')
            c['balance_cov'] = 0.0
        # padding spans from rms windows (surface evidence only)
        core = base.loadj(os.path.join(base.RUN, 'cases', cid, cid + '-C-core.json'))
        rms = np.array([w['rms_db'] for w in core.get('windows', [])], float)
        spans, pad_frac = fx.padding_spans(rms)
        ch['pad_frac_est'] = pad_frac
        c['padding_spans_est'] = spans
        # story flux on non-padded windows only (fix scope 2)
        if len(P) > 1 and len(rms) == len(P):
            keep = rms >= -45.0
            idx = np.where(keep)[0]
            if len(idx) > 1:
                ch['flux'] = float(np.mean(np.abs(np.diff(P[idx], axis=0))))
        # finer onsets from sub_rms (fix scope 9)
        sub = np.array([w['sub_rms'] for w in core.get('windows', [])]).ravel()
        c['onset_times'] = fx.onset_times_v2(sub)
        dur = max(1.0, core.get('duration_sec', 1))
        ch['onset_rate'] = len(c['onset_times']) / dur
        if len(c['onset_times']) > 2:
            ch['onset_reg'] = float(1 / (1 + np.std(np.diff(c['onset_times']))))
        c['channels'] = fx.derived_channels(ch)
        return c
    return channels

def predict_all(data, thresholds, temp):
    pred, conf, all_scores = [], [], []
    for d in data:
        p, c, s = fx.predict_one(d['channels'], thresholds, temp,
                                 excluded=bool(d.get('excluded')))
        pred.append(p); conf.append(c); all_scores.append(s)
    return np.array(pred), np.array(conf), all_scores

def score(pred, data):
    return int(np.sum(pred == np.array([d['family'] for d in data])))

def main():
    seed = require_seed_gate()
    os.environ['RUN9_SEED'] = seed
    import base
    base.SEED = seed
    base.channels = make_channels(base)
    MH = manifest_hash()
    assert base.MH == MH
    t0 = time.time(); timing = {}
    code_hash = hashlib.sha256(
        open(__file__, 'rb').read() + open(os.path.join(RUN, 'fixlib.py'), 'rb').read()
        + open(os.path.join(RUN, 'base.py'), 'rb').read()).hexdigest()
    json.dump({'manifest_sha256': MH, 'seed': seed, 'code_sha256': code_hash,
               'frozen_before_draw': True},
              open(os.path.join(RUN, 'FREEZE.json'), 'w'), indent=1)

    ts = time.time(); sweep_truth = base.produce('sweep')
    timing['sweep_produce_sec'] = time.time() - ts
    sweep = base.collect(sweep_truth)
    cal = [d for d in sweep if d['replicate'] == 0]
    adm = [d for d in sweep if d['replicate'] == 1]

    # Gate thresholds from calibration only, frozen + hashed (M4/M9).
    thresholds = fx.derive_thresholds(cal)
    temp, cal_nll = fx.select_temperature_nll(cal, thresholds)
    freeze = {'thresholds': thresholds, 'temperature': temp,
              'calibration_nll': cal_nll,
              'thresholds_sha256': hashlib.sha256(json.dumps(
                  thresholds, sort_keys=True).encode()).hexdigest()}
    json.dump(freeze, open(os.path.join(RUN, 'GATE-FREEZE.json'), 'w'), indent=1)

    # Trained model: reported comparator inside programme, never candidate.
    X = np.array([base.vec(d['channels']) for d in cal])
    y = np.array([d['family'] - 1 for d in cal])
    trained = base.Model().fit(X, y)
    adm_pred, adm_conf, _ = predict_all(adm, thresholds, temp)
    adm_score = score(adm_pred, adm)
    trained_adm = score(base.predict(trained, adm)[0], adm)

    # Channel admission AUC per family (proper inseparable count).
    admission_auc = {}
    for g, feats in base.GROUPS.items():
        aucs = []
        for fam in range(1, 17):
            lab = np.array([d['family'] == fam for d in adm], int)
            aucs.append(max(max(base.auc(np.array(
                [d['channels'].get(f, 0) for d in adm], float), lab),
                1 - base.auc(np.array(
                [d['channels'].get(f, 0) for d in adm], float), lab))
                for f in feats))
        admission_auc[g] = aucs
    inseparable = fx.inseparable_families(admission_auc)

    # Admission locks (M10) + balance monotonicity probe (calibration).
    adm_fam = {fam: int(np.sum(adm_pred[np.array(
        [d['family'] for d in adm]) == fam] == fam)) for fam in range(1, 17)}
    adm_padded = int(np.sum(
        adm_pred[np.array([d['surface'] for d in adm]) == 'padded-codec'] ==
        np.array([d['family'] for d in adm])[
            np.array([d['surface'] for d in adm]) == 'padded-codec']))
    # monotonicity: planted gain sweep on calibration stems via picture shift
    mono_pairs = []
    for d in cal[:64]:
        P = np.array(d['picture'], float)
        bal0, _, _, _ = fx.balance_series_v2(P)
        # bed-up plant: raise low bins (bed) by 6 dB in picture domain
        floor = np.percentile(P, 10, axis=0)
        P2 = np.where(P <= floor + 6, P + 6, P)
        bal1, _, _, _ = fx.balance_series_v2(P2)
        b0 = np.nanmedian(bal0); b1 = np.nanmedian(bal1)
        mono_pairs.append((b0, b1, -1))  # bed up => balance down
    mono_rate, mono_n = fx.monotonicity_rate(mono_pairs)

    probe = {'admission_score': adm_score, 'admission_denominator': 256,
             'admission_per_family': adm_fam, 'admission_padded_codec': adm_padded,
             'inseparable_families': inseparable,
             'balance_monotonicity_rate': mono_rate, 'monotonicity_n': mono_n,
             'trained_comparator_admission': trained_adm,
             'temperature': temp, 'calibration_nll': cal_nll}
    json.dump(probe, open(os.path.join(RUN, 'PROBE.json'), 'w'), indent=1)
    locks_ok = adm_fam[5] >= 8 and adm_fam[12] >= 8 and adm_padded >= 40
    if adm_score < 144 or inseparable >= 7 or not locks_ok or \
            (np.isfinite(mono_rate) and mono_rate < 0.80):
        report = {'verdict': 'STOP probe (holdout unspent)', 'probe': probe,
                  'timing': timing}
        json.dump(report, open(os.path.join(RUN, 'REPORT.json'), 'w'),
                  indent=1, default=str)
        print(json.dumps(report, default=str)[:3000]); return

    # Filters: separate arms in gate (D2), trained calibration-only.
    mlp, learn_info = fx.train_mlp_balance_preserved(cal, (MH, seed, 'learned-init'))

    def filter_arm(data, kind):
        rows = []
        for d in data:
            P = np.array(d['picture'], float)
            Pr = np.array(d.get('recon_picture') or [], float)
            if Pr.shape != P.shape or not len(P):
                continue
            gain = fx.classical_gain(P) if kind == 'classical' \
                else fx.learned_gain(P, mlp)
            m = fx.filter_case_metrics(P, Pr, gain)
            if m:
                rows.append(m)
        if not rows:
            return {'median_balance_error': float('nan'),
                    'median_nofilter_error': float('nan'),
                    'median_bed_shift': float('nan'), 'n': 0}
        return {'median_balance_error': float(np.median(
                    [r['filtered_err'] for r in rows])),
                'median_nofilter_error': float(np.median(
                    [r['nofilter_err'] for r in rows])),
                'median_bed_shift': float(np.median(
                    [r['bed_shift'] for r in rows])),
                'n': len(rows)}

    # Holdout: produce sealed, score once.
    ts = time.time(); hold_truth = base.produce('holdout')
    timing['holdout_produce_sec'] = time.time() - ts
    seal = base.H(json.dumps(hold_truth, sort_keys=True))
    json.dump({'seal': seal}, open(os.path.join(RUN, 'HOLDOUT-SEAL.json'), 'w'))
    hold = base.collect(hold_truth)
    pred, conf, scores = predict_all(hold, thresholds, temp)
    json.dump({'pred': pred.tolist(), 'conf': conf.tolist()},
              open(os.path.join(RUN, 'PREDICTIONS-SEALED.json'), 'w'))
    story = score(pred, hold)
    truth = np.array([d['family'] for d in hold])

    mapping = base.MANJ['comparator_mapping_identical_AB']
    def comp(key):
        s = 0
        for d in hold:
            labels = []
            for k, v in mapping.items():
                if k.startswith(str(d['family']) + '_'):
                    labels = v; break
            s += int(d[key] in labels)
        return s
    compA, compB = comp('A_label'), comp('B_label')
    trained_hold = score(base.predict(trained, hold)[0], hold)

    per_fam = {fam: int(np.sum(pred[truth == fam] == fam)) for fam in range(1, 17)}
    per_surf = {}
    for s in base.SURF:
        m = np.array([d['surface'] for d in hold]) == s
        per_surf[s] = int(np.sum(pred[m] == truth[m]))
    forb = int(np.sum((pred == truth) & np.isin(truth, [1,3,5,7,9,11,13,15])))
    legal = story - forb
    unknown = int(np.sum(pred == 0))
    unk_fam = {fam: int(np.sum(pred[truth == fam] == 0)) for fam in range(1, 17)}
    correct = pred == truth
    gap = float(conf[correct].mean() - conf[~correct].mean()) \
        if correct.any() and (~correct).any() else 0.0

    # Balance: coverage/error split (D3), planted on holdout set.
    bal_errs = np.array([d['balance_error'] for d in hold], float)
    bal_cov = np.array([d['balance_cov'] for d in hold], float)
    covered = np.isfinite(bal_errs)
    bal_median = float(np.median(bal_errs[covered])) if covered.any() else float('nan')
    bal_p90 = float(np.percentile(bal_errs[covered], 90)) if covered.any() else float('nan')
    coverage_rate = float(np.mean(bal_cov >= 0.5))
    ts = time.time(); planted_cases, ptruth = [], []
    for tr in hold_truth:
        cid, wav, pt = base.make_case('holdout', tr['family'], tr['surface'],
                                      tr['shape'], tr['replicate'],
                                      planted='inversion')
        planted_cases.append((cid, wav)); ptruth.append(pt)
    base.run_bundle(planted_cases)
    planted = base.collect(ptruth)
    timing['planted_holdout_sec'] = time.time() - ts
    orig = {d['case_id']: d for d in hold}
    pairs = []
    for d in planted:
        o = orig[d['case_id'].replace('-inversion', '')]
        exp = np.sign((d['core_gain_db'] - d['bed_gain_db']) -
                      (o['core_gain_db'] - o['bed_gain_db']))
        pairs.append((o['channels']['balance'], d['channels']['balance'], exp))
    planted_rate, planted_n = fx.monotonicity_rate(pairs)

    # Movement / onset / invented (128 unique trace variants).
    def flow_sign(fams):
        ok = tot = 0
        for d in hold:
            if d['family'] in fams and d['flow_direction'] in ('up', 'down'):
                tot += 1
                exp = 1 if d['flow_direction'] == 'up' else -1
                got = np.sign(d['channels']['mel_flow_cents'] or
                              d['channels']['flow_bins'])
                ok += int(got == exp)
        return ok, tot
    step_flow, sweep_flow = flow_sign([3]), flow_sign([4])
    onset_errs = []
    for d in hold:
        if d['family'] in (1, 5, 6, 11, 12) and d['onset_times_sec']:
            onset_errs.append(np.median(
                [min(abs(np.array(d['onset_times']) - t))
                 for t in d['onset_times_sec']]) if d['onset_times'] else 1.0)
    static = [d for d in hold if d['family'] in (2, 10, 13, 16)]
    variants = fx.invented_trace_variants(static, 128)
    json.dump(variants, open(os.path.join(RUN, 'INVENTED-VARIANTS.json'), 'w'),
              indent=1)
    inv_flag = 0
    for v in variants:
        src = next(d for d in static if d['case_id'] == v['source_case_id'])
        P2 = fx.plant_movement_in_picture(np.array(src['picture'], float),
                                          v['shift_bins'])
        inv_flag += int(abs(fx.flow_of_picture(P2)) > 0.2)

    # Trace / wrong-story demotion via gate scores.
    trace = float(np.mean([d['picture_corr'] >= .85 or d['row09'] >= .5
                           for d in hold]))
    r = base.rng('wrong-story'); idx = r.choice(len(hold), 128, replace=False)
    dem = 0
    for i in idx:
        wrong = int(r.integers(1, 17))
        if wrong == hold[i]['family']:
            wrong = wrong % 16 + 1
        dem += int(scores[i][wrong] < fx.GATE_MIN)
    false = sum(1 for i in range(len(hold))
                if i not in idx and pred[i] and scores[i][pred[i]] < fx.GATE_MIN)

    # Cross-surface tightened kept (D3).
    groups = {}
    for d, p in zip(hold, pred):
        named_ok = fx.surface_estimate(d['channels']) == d['surface']
        groups.setdefault((d['family'], d['shape'], d['replicate']),
                          []).append((int(p), named_ok))
    kept, renames = fx.cross_surface_kept(list(groups.values()))

    # Ablation: cross-family permutation + drop-to-mean (D3/M2).
    cal_mean = {f: float(np.mean([d['channels'].get(f, 0) for d in cal]))
                for f in base.FEATS}
    ablation = {}
    for g, feats in base.GROUPS.items():
        rr = base.rng('ablation', g)
        donors = fx.ablation_permutation_indices(hold, feats, rr)
        perm = []
        for i, d in enumerate(hold):
            ch = dict(d['channels'])
            for f in feats:
                ch[f] = hold[donors[i]]['channels'].get(f, 0)
            perm.append({**d, 'channels': ch})
        drop = []
        for d in hold:
            ch = dict(d['channels'])
            for f in feats:
                if f in cal_mean:
                    ch[f] = cal_mean[f]
            drop.append({**d, 'channels': ch})
        ablation[g] = {
            'perm_worsening': story - score(predict_all(perm, thresholds, temp)[0], hold),
            'drop_worsening': story - score(predict_all(drop, thresholds, temp)[0], hold)}

    cla, lea = filter_arm(hold, 'classical'), filter_arm(hold, 'learned')
    excluded = sum(1 for d in hold if d.get('excluded'))
    bars = {
        '1_story': story >= 320 and min(per_fam.values()) >= 15 and
                   min(per_surf.values()) >= 80 and forb >= 160 and legal >= 160,
        '2_margins': story >= compA + 64 and story >= compB + 64,
        '3_unknown': unknown <= 64 and max(unk_fam.values()) <= 6,
        '4_confidence': gap >= .12 and
                        int(np.sum((~correct) & (conf >= .8))) <= 10 and
                        int(np.sum((~correct) & (conf >= .9))) == 0,
        '5_balance': bal_median <= 1.75 and bal_p90 <= 3.5 and
                     coverage_rate >= 0.90 and planted_rate >= .8,
        '6_movement': step_flow[0] / max(1, step_flow[1]) >= .8 and
                      sweep_flow[0] / max(1, sweep_flow[1]) >= .8 and
                      float(np.median(onset_errs)) <= .05 and inv_flag / 128 >= .8,
        '7_ear': 'PENDING_OWNER_EAR',
        '8_trace': trace >= .85 and dem / 128 >= .8 and
                   false / max(1, 512 - 128) <= .15,
        '9_cross_surface': kept >= 104 and renames <= 24,
        '10_ablation': {g: bool(v['perm_worsening'] >= 5 and
                                v['drop_worsening'] >= 0)
                        for g, v in ablation.items()},
        '11_generator': excluded <= 20,
        '12_classical': cla['median_balance_error'] <=
                        cla['median_nofilter_error'] - .75 and
                        cla['median_bed_shift'] <= 2.5,
        '13_learned': lea['median_balance_error'] <=
                      lea['median_nofilter_error'] - .75 and
                      lea['median_balance_error'] <=
                      cla['median_balance_error'] - .25 and
                      lea['median_bed_shift'] <= 2.5,
        '14_connections': {g: bool(max(admission_auc[g]) >= .70)
                           for g in base.GROUPS}}
    # Ear package (narration hashed sealed; UNKNOWN credit capped at scoring).
    ear_dir = os.path.join(RUN, 'ear'); os.makedirs(ear_dir, exist_ok=True)
    ear = []
    for fam in range(1, 17):
        cand = [d for d in hold if d['family'] == fam]
        rr = base.rng('ear', fam); d = cand[int(rr.integers(0, len(cand)))]
        src = os.path.join(base.RUN, 'cases', d['case_id'], 'input.wav')
        npc = os.path.join(base.RUN, 'cases', d['case_id'],
                           d['case_id'] + '-C-npc-rebuilt.wav')
        for label, path in [('A', src), ('B', npc)]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-af',
                            'volume=1.01,alimiter=limit=0.99', '-codec:a',
                            'libmp3lame', '-q:a', '2',
                            os.path.join(ear_dir, f'Case{fam:02d}{label}.mp3')],
                           check=True)
        p = int(pred[hold.index(d)])
        story_name = fx.FAMS[p - 1] if p else 'UNKNOWN'
        bal_c = d['channels']['balance']
        bal_s = f"{bal_c:.1f}" if np.isfinite(bal_c) else 'UNKNOWN'
        narration = (f"{story_name}: core balance {bal_s} dB, movement flow "
                     f"{d['channels']['flow_bins']:.2f} bins/window, bed "
                     f"{d['channels']['bed']:.1f} dB, surface {d['surface']}; "
                     f"identity UNKNOWN.")
        ear.append({'family': fam, 'case_id': d['case_id'],
                    'narration': narration,
                    'narration_sha256': base.H(narration)})
    json.dump({'ear': ear, 'sealed': True},
              open(os.path.join(RUN, 'EAR-SEALED.json'), 'w'), indent=1)
    timing['total_machine_sec'] = time.time() - t0
    report = {'verdict': 'EAR_GATE', 'manifest_sha256': MH, 'seed': seed,
              'code_sha256': code_hash, 'probe': probe, 'story': story,
              'comparator_A': compA, 'comparator_B': compB,
              'trained_comparator_reported_only': trained_hold,
              'per_family': per_fam, 'per_surface': per_surf,
              'forbidden': forb, 'legal': legal, 'unknown': unknown,
              'unknown_per_family': unk_fam, 'confidence_gap': gap,
              'high_conf_misses': int(np.sum((~correct) & (conf >= .8))),
              'balance_median_covered': bal_median, 'balance_p90_covered': bal_p90,
              'balance_coverage_rate': coverage_rate,
              'planted_inversion_rate_holdout': planted_rate,
              'planted_n': planted_n, 'step_flow': step_flow,
              'sweep_flow': sweep_flow,
              'onset_median_err_sec': float(np.median(onset_errs)),
              'invented_flag': [inv_flag, 128], 'trace_survival': trace,
              'wrong_story_demotion': [dem, 128], 'false_demotion': false,
              'cross_surface': [kept, renames], 'ablation': ablation,
              'excluded': excluded, 'classical': cla, 'learned': lea,
              'learned_info': learn_info, 'bars': bars, 'timing': timing,
              'confusion_matrix_17x17': fx.confusion_matrix(truth, pred),
              'per_case': [{'case_id': d['case_id'], 'family': d['family'],
                            'surface': d['surface'], 'pred': int(p),
                            'conf': float(c)}
                           for d, p, c in zip(hold, pred, conf)],
              'quality_adjusted': 'S_Q UNKNOWN unless Q_old defined pre-draw',
              'ear_package': ear_dir}
    json.dump(report, open(os.path.join(RUN, 'REPORT.json'), 'w'),
              indent=1, default=str)
    print(json.dumps({k: v for k, v in report.items()
                      if k != 'per_case'}, default=str)[:4000])

if __name__ == '__main__':
    main()

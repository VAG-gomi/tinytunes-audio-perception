#!/usr/bin/env python3
"""Fast 0a development evaluator: mix counts, no-target false events,
buried second, SNR detection. Development only, never a verdict."""
import collections, sys
import numpy as np
from cfar_ledger import analyze, DEFAULT_PARAMS
from cfar_ledger import generator as G
from cfar_ledger.metrics import match_events

def build(seed=20261218, per_count=32):
    rng = np.random.default_rng(seed)
    clips = []
    for count in range(5):
        for k in range(per_count):
            x, gt = G.scene_mix(rng, count, hard=k >= per_count * 3 // 4)
            clips.append((x, gt))
    for kind in ['silence', 'rain', 'wash', 'babble', 'pad_bg']:
        for k in range(8):
            x, gt = G.scene_notarget(rng, kind)
            clips.append((x, gt))
    for level in [-6, -12]:
        for k in range(25):
            x, gt = G.scene_buried(rng, level)
            clips.append((x, gt))
    for k in range(25):
        x, gt = G.scene_buried(rng, 0, control=True)
        clips.append((x, gt))
    for snr in [6, 10, 15]:
        for k in range(15):
            x, gt = G.scene_snr(rng, snr)
            clips.append((x, gt))
    return clips

def main():
    params = dict(DEFAULT_PARAMS)
    for a in sys.argv[1:]:
        k, v = a.split('=')
        params[k] = float(v) if '.' in v or 'e' in v else int(v)
    clips = build()
    per_count = collections.defaultdict(list)
    det_g = det_m = 0
    false_min = collections.Counter(); minutes = collections.Counter()
    buried = collections.defaultdict(list); coda = []
    snr_det = collections.defaultdict(lambda: [0, 0])
    label_tp = collections.Counter(); label_fp = collections.Counter(); label_fn = collections.Counter()
    for x, gt in clips:
        p = analyze(x, params=params)
        fam = gt['family']
        if fam == 'mix':
            per_count[gt['count']].append(p['count'] == gt['count'])
            for lab in set(gt['labels']) | set(p['labels']):
                if lab in gt['labels'] and lab in p['labels']: label_tp[lab] += 1
                elif lab in p['labels']: label_fp[lab] += 1
                else: label_fn[lab] += 1
        if fam in ('mix', 'buried', 'coda', 'snr'):
            used, _, _ = match_events(gt['events'], p['events'])
            det_g += len(gt['events']); det_m += len(used)
            if fam == 'snr':
                snr_det[gt['snr_db']][0] += len(used)
                snr_det[gt['snr_db']][1] += len(gt['events'])
        if fam == 'notarget':
            false_min[gt['background']] += len(p['events'])
            minutes[gt['background']] += gt['dur'] / 60
        if fam == 'buried':
            t2 = gt['second_onset']
            buried[gt['level_db']].append(
                any(abs(e['onset'] - t2) <= 0.125 for e in p['events'])
                and p['count'] >= 2)
        if fam == 'coda':
            coda.append(p['count'] >= 2)
    acc = {c: round(float(np.mean(v)), 3) for c, v in sorted(per_count.items())}
    overall = float(np.mean([v for vs in per_count.values() for v in vs]))
    print('count overall', round(overall, 3), acc)
    print('detection', round(det_m / max(det_g, 1), 3), det_m, '/', det_g)
    print('snr', {k: round(a / max(b, 1), 3) for k, (a, b) in sorted(snr_det.items())})
    print('false/min', {k: round(false_min[k] / minutes[k], 2) for k in minutes})
    print('buried', {k: round(float(np.mean(v)), 3) for k, v in sorted(buried.items())},
          'false_second', round(float(np.mean(coda)), 3))
    for lab in ['voice', 'pad', 'percussive', 'tonal']:
        tp, fp, fn = label_tp[lab], label_fp[lab], label_fn[lab]
        prec = tp / max(tp + fp, 1); rec = tp / max(tp + fn, 1)
        print(lab, 'P', round(prec, 3), 'R', round(rec, 3), tp, fp, fn)

if __name__ == '__main__':
    main()

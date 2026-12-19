"""Strong baselines for the anti-stealing bar (card M8). None of these
has stream identity / soft ownership / the formant ministry; they are
the best cheap alternatives, fitted on stage 0a only:
- incumbent_cascade: whole-clip ordered cascade, single label (stealing)
- oracle_order_cascade: best cascade order chosen on 0a
- fitted_thresholds: whole-clip multi-label thresholds fitted on 0a
- onsets_lattice: rhythm onsets + harmonicity heuristic, multi-label
- per_segment_cascade: cascade per onset segment, union of labels
Comparators also reported: rhythm_onsets_alone, single_stream_ablation
(in run_stage), sham_ablation (label permutation, in run_stage).
"""
import itertools
import numpy as np
from .ministries import (slice_spectrogram, per_band_slice_energies,
                         nucleus_candidates)
from .metrics import macro_f1, LABELS


def clip_features(x):
    power, freqs = slice_spectrogram(np.asarray(x, dtype=float).ravel())
    bp = per_band_slice_energies(power, freqs)
    total = bp.sum(axis=1) + 1e-16
    shares = bp.sum(axis=0) / max(bp.sum(), 1e-16)
    logbp = 10 * np.log10(np.maximum(bp, 1e-16))
    rise = np.clip(np.diff(logbp, axis=0), 0, 14)
    onset_strength = rise.sum(axis=1)
    hf_rise_share = float(rise[:, 5:].sum() / max(rise.sum(), 1e-16))
    nuc, _ = nucleus_candidates(bp, prom_db=4.5)
    env = total
    env_db = 10 * np.log10(np.maximum(env, 1e-16))
    mod_depth = float(np.percentile(env_db, 90) - np.percentile(env_db, 10))
    # harmonicity: peakiness of mean spectrum
    mean_spec = power.mean(axis=0)
    log_spec = 10 * np.log10(np.maximum(mean_spec, 1e-16))
    harmonicity = float(np.percentile(log_spec, 99) - np.median(log_spec))
    centroid_band = float(np.sum(np.arange(8) * shares))
    return dict(
        low_share=float(shares[:2].sum()), mid_share=float(shares[2:5].sum()),
        hf_share=float(shares[5:].sum()), centroid_band=centroid_band,
        onset_max=float(onset_strength.max()) if len(onset_strength) else 0,
        onset_count=int((onset_strength > 8).sum()),
        hf_rise_share=hf_rise_share, nuclei=len(nuc),
        mod_depth=mod_depth, harmonicity=harmonicity,
        env_cv=float(np.std(env) / (np.mean(env) + 1e-16)),
        level_db=float(10 * np.log10(np.mean(np.asarray(x, dtype=float) ** 2) + 1e-16)),
    )


def _cascade_label(f, order):
    """Single-label ordered cascade over whole-clip features."""
    evidence = {
        'percussive': f['hf_rise_share'] > 0.38 and f['onset_count'] >= 3,
        'voice': f['nuclei'] >= 3 and f['mod_depth'] > 12,
        'pad': f['low_share'] > 0.45 and f['mod_depth'] < 16,
        'tonal': f['harmonicity'] > 18,
    }
    for lab in order:
        if evidence.get(lab):
            return {lab}
    return set()


def _scores(f):
    return {
        'voice': f['nuclei'] / 5 + f['mod_depth'] / 40 + f['mid_share'],
        'pad': f['low_share'] * 1.6 + (1 - min(f['mod_depth'] / 25, 1)),
        'percussive': f['hf_rise_share'] * 1.6 + f['onset_count'] / 12,
        'tonal': f['harmonicity'] / 30 + f['centroid_band'] / 6,
    }


def fit_baselines(clips):
    """clips: list of {x, gt} from stage 0a mix+linguistics."""
    feats = [clip_features(c['x']) for c in clips]
    gt_sets = [set(c['gt']['labels']) for c in clips]
    # oracle cascade order
    best_order, best_f1 = None, -1
    for order in itertools.permutations(LABELS):
        pred = [_cascade_label(f, order) for f in feats]
        f1, _ = macro_f1(gt_sets, pred)
        if f1 > best_f1:
            best_f1, best_order = f1, order
    # fitted multi-label thresholds per label (grid on 0a)
    thresholds = {}
    all_scores = [_scores(f) for f in feats]
    for lab in LABELS:
        vals = sorted(set(round(s[lab], 3) for s in all_scores))
        best_t, best_lab_f1 = vals[len(vals) // 2], -1
        for t in vals[::max(1, len(vals) // 60)]:
            tp = sum(1 for s, g in zip(all_scores, gt_sets)
                     if s[lab] >= t and lab in g)
            fp = sum(1 for s, g in zip(all_scores, gt_sets)
                     if s[lab] >= t and lab not in g)
            fn = sum(1 for s, g in zip(all_scores, gt_sets)
                     if s[lab] < t and lab in g)
            prec = tp / (tp + fp) if tp + fp else 1
            rec = tp / (tp + fn) if tp + fn else 1
            f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0
            if f1 > best_lab_f1:
                best_lab_f1, best_t = f1, t
        thresholds[lab] = float(best_t)
    return dict(oracle_order=list(best_order), thresholds=thresholds)


def predict_baselines(clips, fitted):
    feats = [clip_features(c['x']) for c in clips]
    gt_sets = [set(c['gt']['labels']) for c in clips]
    out = {}
    def record(name, pred_sets):
        f1, per = macro_f1(gt_sets, pred_sets)
        out[name] = dict(macro_f1=f1, per_label_f1=per)
    record('incumbent_cascade',
           [_cascade_label(f, ['percussive', 'voice', 'pad', 'tonal'])
            for f in feats])
    record('oracle_order_cascade',
           [_cascade_label(f, fitted['oracle_order']) for f in feats])
    record('fitted_thresholds',
           [{lab for lab in LABELS if _scores(f)[lab] >= fitted['thresholds'][lab]}
            for f in feats])
    def onsets_lattice(f):
        labs = set()
        if f['onset_count'] >= 4 and f['hf_rise_share'] > 0.3:
            labs.add('percussive')
        if f['nuclei'] >= 3:
            labs.add('voice')
        if f['low_share'] > 0.5 and f['mod_depth'] < 18:
            labs.add('pad')
        if f['harmonicity'] > 22 and 'voice' not in labs:
            labs.add('tonal')
        return labs
    record('onsets_lattice', [onsets_lattice(f) for f in feats])
    record('rhythm_onsets_alone',
           [{'percussive'} if f['onset_count'] >= 4 else set() for f in feats])
    # per-segment cascade: split clip in 0.5 s segments, cascade each
    seg_preds = []
    for c in clips:
        x = np.asarray(c['x'], dtype=float).ravel()
        labs = set()
        seg = 8000
        for s in range(0, max(1, len(x) - seg + 1), seg):
            labs |= _cascade_label(clip_features(x[s:s + seg]),
                                   fitted['oracle_order'])
        seg_preds.append(labs)
    record('per_segment_cascade', seg_preds)
    return out

#!/usr/bin/env python3
"""TinyTunes mini-AI hybrid programme (symbolic laws A-F + mini AI).

CODE ONLY stage: this file was built and smoke-tested with synthetic
fixtures only. No seed draw, no training, no holdout has been run.

When later run it executes MINI-MANIFEST.json
(baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18,
owner-approved with interpretations M-I1..M-I10) exactly:

  dependency gate (run9 admission evidence) -> disjoint calibration 2048 /
  admission 512 (half1 laws, half2 selection) / law pairs 384 / holdout 512
  sealed / ear 16 -> laws A-F admission (pooled + split-half, cap <=4,
  worst-half lexicographic margin, tie-at-cutoff disables all tied) ->
  logistic floor + MLP(32-8-16) masked training on known generator truth ->
  single-global NLL temperature, confidence cap 0.55+0.34*coverage ->
  channel selection <=32 -> admission locks (STOP, holdout unspent) ->
  holdout scored once -> ablation arms (rules / YAMNet / laws-only /
  mini-only, separate margins) -> gain/padding stability -> ear package
  (owner names first, sealed narration) -> REPORT.json / REPORT.md.

Seed: Muse-picked seed 91 was declared by delegation (owner delegated seed
picking). DEVIATION: owner-independent seed proof is weakened; do not claim
owner-seed independence. FREEZE.json pins the declared seed; any other seed
stops. Manifest-hash-before-seed, sealed holdout, no tuning after scoring,
burned material excluded still hold.

Reuse, not copy: generator/bundle/channels from displacement/run9/base.py
(incl. its mechanical SR=44100 repair) + run9/programme.py make_channels +
run9/fixlib.py gate; shadow features from shadow-ai/shadow.py via a
subprocess worker (shadow venv has onnxruntime, system python has scipy;
neither has both). Echo is excluded everywhere (unvalidated detector);
identity is forced UNKNOWN (D2 story-only); Law G is the run9 gate rule,
Law H deferred.

Run (later, only with run9 admission evidence):
  python3 programme.py --seed 91 \
    --approved-manifest-sha256 baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18 \
    --run9-evidence /path/to/run9-admission-evidence.json
"""
import argparse, hashlib, json, math, os, resource, shutil, subprocess
import sys, time, wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SHADOW_DIR = HERE.parent
ROOT = SHADOW_DIR.parent                     # tinytunes-symbolic/
RUN9 = ROOT / "displacement" / "run9"
MANIFEST_PATH = SHADOW_DIR / "MINI-MANIFEST.json"
APPROVED_MANIFEST_SHA256 = (
    "baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18")
RUN9_MANIFEST_SHA256 = (
    "66a83b08e5ea828bc3ba10a0da88aaf1ed921f7964e090f7cfe4421fbdb5f064")
DECLARED_SEED = "91"          # Muse-picked by owner delegation (deviation)
SHADOW_PYTHON = Path.home() / "workspace" / "venvs" / "shadow-ai" / "bin" / "python3"
FAMS = ['machine-cycle', 'sustained-pad', 'stepped', 'swept', 'bark one-body',
        'layered two-body', 'sparse-silence', 'sparse-padded/event-bed',
        'voice-glide', 'static-hum', 'clap/drum percussive',
        'pitched bass-rhythmic', 'noise bed', 'tonal-high chirp',
        'true mixed many-body', 'single dense body']
SURF = ['clean', 'room', 'padded-codec', 'lossy']
WORKERS = 2
PER_CASE_WALL_SEC = 10
TOTAL_WALL_SEC = 4 * 3600
MEMORY_MB_PER_PROCESS = 2048
INPUT_DIM, HIDDEN, CLASSES = 32, 8, 16
MLP_PARAMS = INPUT_DIM * HIDDEN + HIDDEN + HIDDEN * CLASSES + CLASSES  # 408
UNKNOWN = 0

# ---------------------------------------------------------------- utilities
def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def sha256_file(p): return sha256_bytes(Path(p).read_bytes())
def canonical(obj): return json.dumps(obj, sort_keys=True, default=str)
def subseed(manifest_sha, seed, label):
    """Manifest seed_gate: sha256(manifest_sha256 || owner_seed || label)."""
    return sha256_bytes(f"{manifest_sha}||{seed}||{label}".encode())
def rng_from(material):
    return np.random.default_rng(int(sha256_bytes(str(material).encode())[:16], 16))
def dump(obj, path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=1, default=str))
def load(path, default=None):
    try: return json.loads(Path(path).read_text())
    except Exception: return default
def finite(x, default=float('nan')):
    try:
        v = float(x); return v if math.isfinite(v) else default
    except Exception: return default

class StopProgramme(Exception):
    """Manifest STOP: report and exit, holdout unspent, no redraw."""

# ------------------------------------------------------------- law layer
# Witness rules frozen here, before any draw (parameters hashed with code in
# FREEZE.json). Thresholds are structural channel semantics carried from
# run9 fixlib vetoes / shadow fix anchors, never fitted to admission pairs.
# A law strikes only its forbidden target story/stories; UNKNOWN witness
# (coverage below theta 0.5) is silent and never vetoes.
LAWS = {
 'A': dict(name='one-body-one-resonance', target=[6], jurisdiction=[5, 6],
           forb_family=5, legal_family=6, pair='AB',
           witness='clusters_max<1.5 and lat2<0.15 and env_cv>0.30 '
                   '(one coherent decaying resonance, independence absent)'),
 'B': dict(name='layered-needs-independence', target=[6],
           jurisdiction=[5, 6, 15], forb_family=5, legal_family=6, pair='AB',
           witness='clusters<1.5 and lat2<0.15 (no positive independence; '
                   'bed presence alone does not count)'),
 'C': dict(name='voice-needs-breath-phrase-formant', target=[9],
           jurisdiction=[2, 9, 10], forb_family=10, legal_family=9, pair='CD',
           witness='formant_cov>=0.5 and formant_move<0.03 and mel_cv<0.05 '
                   '(formant-static, cycle-locked)'),
 'D': dict(name='machine-cycle-stability', target=[1],
           jurisdiction=[1, 9, 11], forb_family=11, legal_family=1, pair='CD',
           witness='onset_rate>=0.5 and onset_reg<0.70 '
                   '(irregular phrase-grouped train)'),
 'E': dict(name='bed-taxonomy', target=[7, 13], jurisdiction=[7, 8, 13],
           forb_family=8, legal_family=7, pair=None,
           witness='strike 7 if pad_frac_est>=0.08 or bed_present>=0.5; '
                   'strike 13 if bed_present<0.2 and onset_rate>0.3'),
 'F': dict(name='trajectory-vs-strike', target=[11],
           jurisdiction=[3, 4, 11, 14], forb_family=4, legal_family=11,
           pair=None,
           witness='mel_cov>=0.5 and abs_mel_flow>=200 cents and flat<0.30 '
                   '(trajectory continuity strong, strike weak)'),
}
# Law-pair boundary mechanism ranges: the gap between sweep and holdout
# ranges (disjoint from calibration), per family. Family 8/10 have no gap;
# their sweep range is reused and that bound is reported.
LAW_BOUNDARY_RANGES = {1: [1.2, 1.8], 4: [0.9, 1.1], 5: [0.4, 0.5],
                       6: [-22, -20], 7: [-50, -47], 9: [1.22, 1.3],
                       11: [2.8, 3.4]}

def law_witness(law_id, ch):
    """Return (state, struck_set): state in measured/silent. ch is the
    derived channel dict (fixlib.derived_channels applied by caller)."""
    def g(k, d=float('nan')): return finite(ch.get(k), d)
    if law_id == 'A':
        if g('ind_cov', 0) < 0.5: return 'silent', set()
        fire = g('clusters_max', 99) < 1.5 and g('lat2', 99) < 0.15 \
            and g('env_cv', 0) > 0.30
        return 'measured', ({6} if fire else set())
    if law_id == 'B':
        if g('ind_cov', 0) < 0.5: return 'silent', set()
        fire = g('clusters', 99) < 1.5 and g('lat2', 99) < 0.15
        return 'measured', ({6} if fire else set())
    if law_id == 'C':
        if g('formant_cov', 0) < 0.5: return 'silent', set()
        fire = g('formant_move', 99) < 0.03 and g('mel_cv', 99) < 0.05
        return 'measured', ({9} if fire else set())
    if law_id == 'D':
        if not (g('onset_rate', 0) >= 0.5): return 'silent', set()
        return 'measured', ({1} if g('onset_reg', 99) < 0.70 else set())
    if law_id == 'E':
        struck = set()
        if g('pad_frac_est', 0) >= 0.08 or g('bed_present', 0) >= 0.5:
            struck.add(7)
        if g('bed_present', 99) < 0.2 and g('onset_rate', 0) > 0.3:
            struck.add(13)
        return 'measured', struck
    if law_id == 'F':
        if g('mel_cov', 0) < 0.5: return 'silent', set()
        fire = abs(g('mel_flow_cents', 0)) >= 200 and g('flat', 99) < 0.30
        return 'measured', ({11} if fire else set())
    raise ValueError(f'unknown law {law_id}')

def allowed_set(ch, active_laws):
    """Union of strikes; returns (allowed list, strike log, coverage).
    Coverage = measured applicable witnesses / applicable laws (1.0 if
    none applicable), applicable = jurisdiction contains a struck-or-not
    target question; here: every active law is applicable to the case
    question, silent laws lower coverage. Report-only log (V2-M4): the
    strike record is never a mini input."""
    struck, log, measured = set(), {}, 0
    for law_id in active_laws:
        state, s = law_witness(law_id, ch)
        log[law_id] = {'state': state, 'struck': sorted(s)}
        struck |= s
        measured += int(state == 'measured')
    coverage = measured / len(active_laws) if active_laws else 1.0
    return [f for f in range(1, 17) if f not in struck], log, coverage

def law_admission_stats(law_id, pair_cases, admission_half1, scorer):
    """pair_cases: 64 dicts with truth/side( forb|legal)/half(0|1)/channels.
    scorer(cases, active_laws) -> predictions list (rules gate restricted
    to allowed set) for the inference-masking ablation margin.
    Pooled + split-half bars from manifest; returns stats + eligible."""
    target = set(LAWS[law_id]['target'])
    def side_stats(cases):
        forb = [c for c in cases if c['side'] == 'forbidden']
        legal = [c for c in cases if c['side'] == 'legal']
        refusal = legal_keep = truth_struck = empty = 0
        breadth = []
        for c in cases:
            allowed, log, _ = allowed_set(c['channels'], [law_id])
            struck = set(range(1, 17)) - set(allowed)
            breadth.append(len(struck & set(LAWS[law_id]['jurisdiction'])))
            if c['truth'] in struck: truth_struck += 1
            if not allowed: empty += 1
            if c['side'] == 'forbidden' and target & struck: refusal += 1
            if c['side'] == 'legal' and c['truth'] not in struck:
                legal_keep += 1
        return dict(n_forbidden=len(forb), n_legal=len(legal),
                    refusal=refusal, legal_keep=legal_keep,
                    truth_struck=truth_struck, empty_allowed=empty,
                    strike_breadth_mean=float(np.mean(breadth)) if breadth else 0.0)
    pooled = side_stats(pair_cases)
    halves = [side_stats([c for c in pair_cases if c['half'] == h])
              for h in (0, 1)]
    # Ablation margin on jurisdiction cases (pairs + admission half1),
    # inference-masking this law, mini not retrained (one test, V2-M5).
    jur = [c for c in pair_cases + admission_half1
           if c['truth'] in LAWS[law_id]['jurisdiction']]
    with_law = scorer(jur, [law_id]); without = scorer(jur, [])
    ablation = int(sum(int(p == c['truth']) for p, c in zip(with_law, jur))
                   - sum(int(p == c['truth']) for p, c in zip(without, jur)))
    # Other-jurisdiction degradation: truth struck outside jurisdiction on
    # admission half1, as a rate scaled to /32 (declared interpretation).
    other = [c for c in admission_half1
             if c['truth'] not in LAWS[law_id]['jurisdiction']]
    other_struck = sum(1 for c in other
                       if c['truth'] not in allowed_set(c['channels'],
                                                         [law_id])[0])
    degradation_per32 = (32.0 * other_struck / len(other)) if other else 0.0
    eligible = (
        pooled['refusal'] >= 24 and pooled['legal_keep'] >= 28
        and pooled['truth_struck'] <= 3 and pooled['empty_allowed'] <= 2
        and pooled['strike_breadth_mean'] <= 2.0 and ablation >= 4
        and degradation_per32 <= 2.0
        and all(h['refusal'] >= 12 and h['legal_keep'] >= 14 for h in halves))
    margin = (min(h['legal_keep'] for h in halves) - 14,
              min(h['refusal'] for h in halves) - 12,
              ablation - 4, -pooled['truth_struck'],
              -pooled['strike_breadth_mean'])
    return dict(law=law_id, pooled=pooled, halves=halves,
                ablation_margin_jurisdiction_cases=ablation,
                jurisdiction_n=len(jur),
                other_jurisdiction_degradation_per32=degradation_per32,
                false_veto_rate=(pooled['n_legal'] - pooled['legal_keep'])
                / max(1, pooled['n_legal']),
                naming_by_elimination_rate=_elimination_rate(pair_cases,
                                                             law_id),
                eligible=bool(eligible), margin_tuple=list(margin))

def _elimination_rate(cases, law_id):
    jur = set(LAWS[law_id]['jurisdiction']); n = 0
    for c in cases:
        allowed, _, _ = allowed_set(c['channels'], [law_id])
        if len([f for f in allowed if f in jur]) == 1: n += 1
    return n / max(1, len(cases))

def select_active_laws(stats, pair_ablation):
    """Cap <=4, mirrored pairs {A,B}/{C,D}, worst-half lexicographic
    margin, tie at rank-4 cutoff disables all tied (slot stays empty).
    pair_ablation(law_id, other_id) -> non-redundant gain with other
    present (inference-masking). Returns (active, disabled_with_reason)."""
    eligible = [l for l in 'ABCDEF' if stats[l]['eligible']]
    disabled = {l: 'failed admission' for l in 'ABCDEF' if l not in eligible}
    candidates = []
    for pair in ('AB', 'CD'):
        both = [l for l in pair if l in eligible]
        if len(both) == 2:
            gains = {l: pair_ablation(l, both[1] if l == both[0] else both[0])
                     for l in both}
            if all(g >= 4 for g in gains.values()):
                candidates += both            # both rank, each takes a slot
            else:
                ranked = sorted(both, key=lambda l: stats[l]['margin_tuple'],
                                reverse=True)
                if stats[ranked[0]]['margin_tuple'] == \
                        stats[ranked[1]]['margin_tuple']:
                    for l in both:
                        disabled[l] = 'mirrored-pair margin tie; both disabled'
                else:
                    candidates.append(ranked[0])
                    disabled[ranked[1]] = ('mirrored pair: not non-redundant '
                                           f'(gain {gains[ranked[1]]} < 4)')
        elif both:
            candidates.append(both[0])
    candidates += [l for l in 'EF' if l in eligible]
    if len(candidates) <= 4:
        return sorted(candidates), disabled
    ranked = sorted(candidates, key=lambda l: stats[l]['margin_tuple'],
                    reverse=True)
    cutoff = stats[ranked[3]]['margin_tuple']
    active = [l for l in ranked if stats[l]['margin_tuple'] > cutoff]
    tied = [l for l in ranked if stats[l]['margin_tuple'] == cutoff]
    # Fill remaining slots only if the tied group fits entirely.
    if len(active) + len(tied) <= 4:
        active += tied
    else:
        for l in tied:
            disabled[l] = 'tie at rank-4 cutoff; slot stays empty'
    for l in ranked:
        if l not in active and l not in disabled:
            disabled[l] = 'cap <=4: ranked below cutoff'
    return sorted(active), disabled

# ---------------------------------------------------------- feature pool
# Candidate pool from manifest mini.candidate_input_pool, expanded to named
# scalars. Forbidden inputs are absent by construction: no raw audio, no
# comparator labels, no truth-derived features, no per-patch targets, no
# raw Music/generic vote (generic group excluded entirely), no raw sigmoid
# confidence, no law strike/silence record, no gate veto record, no
# residue, no echo channel. Body candidates name their run9 channel so the
# dependency gate can exclude non-admitted channels (never substituted).
# group: ablation group. source: ('body', channel) | ('shadow', key) |
# ('surface', name) | ('gate', stat) | ('emb', idx) | ('meta', key)
def _pool():
    body = [
        ('flow_sign', 'movement', 'flow_bins'), ('flow_magnitude', 'movement', 'abs_flow'),
        ('mel_flow_cents', 'movement', 'mel_flow_cents'),
        ('onset_rate', 'onset', 'onset_rate'), ('onset_regularity', 'onset', 'onset_reg'),
        ('independence_score', 'independence', 'clusters'),
        ('independence_max', 'independence', 'clusters_max'),
        ('independence_coverage', 'independence', 'ind_cov'),
        ('balance_v2_db', 'balance', 'balance'),
        ('balance_coverage', 'balance', 'balance_cov'),
        ('bed_level', 'balance', 'bed'), ('bed_present', 'balance', 'bed_present'),
        ('padding_fraction', 'surface', 'pad_frac_est'),
        ('formant_movement', 'formant', 'formant_move'),
        ('formant_coverage', 'formant', 'formant_cov'),
        ('lattice_second_body', 'independence', 'lat2'),
        ('split_holding_fraction', 'split', 'holding'),
        ('stereo_width', 'stereo', 'stereo_width'),
        ('cycle_stability', 'phase', 'phase_coh'),
        ('trajectory_continuity', 'movement', 'mel_cov'),
        ('attack_sharpness', 'spectral', 'crest'),
        ('spectral_flatness', 'spectral', 'flat'),
        ('low_partial_energy', 'spectral', 'bass'),
        ('pitch_track_presence', 'spectral', 'pitch_conf'),
        ('harmonic_fraction', 'spectral', 'harm'),
        ('centroid_hz', 'spectral', 'centroid'),
        ('envelope_cv', 'spectral', 'env_cv'),
        ('quiet_fraction', 'surface', 'quiet_frac'),
    ]
    pool = [dict(name=n, group=g, source=('body', c)) for n, g, c in body]
    # flow_sign is sign(flow_bins); handled in feature_value.
    for surf in SURF:
        pool.append(dict(name=f'surface_{surf}', group='surface',
                         source=('surface', surf)))
    pool.append(dict(name='gate_score_max', group='gate', source=('gate', 'max')))
    pool.append(dict(name='gate_score_margin', group='gate',
                     source=('gate', 'margin')))
    pool.append(dict(name='artefact_tick', group='artefact',
                     source=('shadow', 'tick')))
    pool.append(dict(name='artefact_zizz', group='artefact',
                     source=('shadow', 'zizz')))
    for grp in ('resemblance', 'voice-supporting', 'identity'):
        for stat in ('mean', 'max', 'patch_fraction'):
            pool.append(dict(name=f'shadow_{grp}_{stat}', group='shadow',
                             source=('shadow', f'group_{grp}_{stat}')))
    pool.append(dict(name='shadow_churn', group='shadow',
                     source=('shadow', 'churn_rate')))
    pool.append(dict(name='original_loudness_db', group='meta',
                     source=('meta', 'original_loudness_db')))
    pool.append(dict(name='duration_sec', group='meta',
                     source=('meta', 'duration_sec')))
    for i in range(8):   # embedding projected to 8 by calibration PCA
        pool.append(dict(name=f'embedding_pc{i}', group='embedding',
                         source=('emb', i)))
    return pool
POOL = _pool()
POOL_BY_NAME = {p['name']: p for p in POOL}

def feature_value(case, cand, emb_pcs=None):
    kind, key = cand['source']
    if kind == 'body':
        v = finite(case['channels'].get(key))
        if cand['name'] == 'flow_sign':
            return float(np.sign(v)) if math.isfinite(v) else float('nan')
        return v
    if kind == 'surface':
        est = case.get('surface_estimate')
        return 1.0 if est == key else (0.0 if est else float('nan'))
    if kind == 'gate':
        scores = sorted(case.get('gate_scores', {}).values(), reverse=True)
        if not scores: return float('nan')
        return scores[0] if key == 'max' else scores[0] - (scores[1]
                                                            if len(scores) > 1 else 0.0)
    if kind == 'shadow':
        return finite(case.get('shadow', {}).get(key))
    if kind == 'meta':
        return finite(case.get(key))
    if kind == 'emb':
        pcs = emb_pcs if emb_pcs is not None else case.get('embedding_pcs')
        return finite(pcs[key]) if pcs is not None and len(pcs) > key \
            else float('nan')
    return float('nan')

def feature_matrix(cases, names):
    X = np.array([[feature_value(c, POOL_BY_NAME[n]) for n in names]
                  for c in cases], float)
    return X.reshape(len(cases), len(names))

def auc(scores, labels):
    pos = scores[labels == 1]; neg = scores[labels == 0]
    pos = pos[np.isfinite(pos)]; neg = neg[np.isfinite(neg)]
    if not len(pos) or not len(neg): return 0.5
    return float(np.mean([(p > neg).mean() + 0.5 * (p == neg).mean()
                          for p in pos]))

def select_channels(cases_half2, eligible_names, train_eval, max_inputs=32):
    """Frozen selection rule (admission half2 only): rank by best
    family-vs-rest AUC (either direction), keep AUC>=0.70 and coverage
    >=0.5, greedy add while story accuracy with >= without (train_eval
    trains on calibration and scores half2), cap 32. Deterministic ties
    by name. Returns (selected, audit rows, n_selection_decisions)."""
    y = np.array([c['truth'] for c in cases_half2])
    rows = []
    for name in eligible_names:
        x = feature_matrix(cases_half2, [name])[:, 0]
        coverage = float(np.mean(np.isfinite(x)))
        best = max(max(auc(x, (y == f).astype(int)),
                       1 - auc(x, (y == f).astype(int)))
                   for f in range(1, 17))
        rows.append(dict(name=name, auc=best, coverage=coverage))
    ranked = sorted([r for r in rows if r['auc'] >= 0.70
                     and r['coverage'] >= 0.5],
                    key=lambda r: (-r['auc'], r['name']))
    selected, decisions, current = [], 0, None
    for r in ranked:
        if len(selected) >= max_inputs: break
        trial = selected + [r['name']]
        score = train_eval(trial); decisions += 1
        if current is None or score >= current:
            selected, current = trial, score
            r['selected'] = True
        else:
            r['selected'] = False
    # Pad to exactly INPUT_DIM only with already-admitted ranked channels;
    # if fewer than 32 admitted, remaining inputs are constant-zero and
    # named as such (input_dim stays 32, params stay 408).
    return selected, rows, decisions

# --------------------------------------------------------------- mini AI
class MiniModel:
    """Logistic floor (A) or MLP 32-8-16 (B), masked softmax training.
    Standardisation + median imputation from calibration only. Missing is
    imputed for the numeric input but coverage features stay visible;
    missing never becomes a veto witness (laws handle that separately)."""
    def __init__(self, arch, seed_material, epochs=300, lr=0.01,
                 weight_decay=1e-4, batch=256):
        assert arch in ('logistic', 'mlp')
        self.arch, self.epochs, self.lr = arch, epochs, lr
        self.weight_decay, self.batch = weight_decay, batch
        self.seed_material = str(seed_material)
    def _init(self, dim):
        r = rng_from(self.seed_material + '|' + self.arch)
        if self.arch == 'logistic':
            self.params = [np.zeros((dim, CLASSES)), np.zeros(CLASSES)]
        else:
            self.params = [r.normal(0, math.sqrt(2 / dim), (dim, HIDDEN)),
                           np.zeros(HIDDEN),
                           r.normal(0, math.sqrt(2 / HIDDEN), (HIDDEN, CLASSES)),
                           np.zeros(CLASSES)]
    def _forward(self, Z):
        if self.arch == 'logistic':
            return Z @ self.params[0] + self.params[1], None
        h = np.tanh(Z @ self.params[0] + self.params[1])
        return h @ self.params[2] + self.params[3], h
    @staticmethod
    def _masked_softmax(logits, mask):
        L = np.where(mask, logits, -1e9)
        L = L - L.max(1, keepdims=True)
        P = np.exp(L) * mask
        s = P.sum(1, keepdims=True)
        return np.where(s > 0, P / np.maximum(s, 1e-12), 0.0)
    def fit(self, X, y, masks):
        """y 0-based truth; masks bool (n,16) law-allowed. Cases whose
        truth is struck are excluded from gradient and counted."""
        X = np.asarray(X, float); y = np.asarray(y, int)
        masks = np.asarray(masks, bool)
        self.median = np.nanmedian(np.where(np.isfinite(X), X, np.nan), axis=0)
        self.median = np.where(np.isfinite(self.median), self.median, 0.0)
        Xi = np.where(np.isfinite(X), X, self.median)
        self.mu, self.sd = Xi.mean(0), Xi.std(0) + 1e-9
        Z = (Xi - self.mu) / self.sd
        keep = masks[np.arange(len(y)), y] & (masks.sum(1) > 0)
        self.truth_struck_training = int((~keep).sum())
        Z, y, masks = Z[keep], y[keep], masks[keep]
        self._init(X.shape[1])
        r = rng_from(self.seed_material + '|shuffle')
        m = [np.zeros_like(p) for p in self.params]
        v = [np.zeros_like(p) for p in self.params]; step = 0
        for _ in range(self.epochs):
            order = r.permutation(len(Z))
            for s in range(0, len(order), self.batch):
                idx = order[s:s + self.batch]
                logits, h = self._forward(Z[idx])
                P = self._masked_softmax(logits, masks[idx])
                G = P.copy(); G[np.arange(len(idx)), y[idx]] -= 1
                G /= len(idx)
                if self.arch == 'logistic':
                    grads = [Z[idx].T @ G + self.weight_decay * self.params[0],
                             G.sum(0)]
                else:
                    dh = (G @ self.params[2].T) * (1 - h * h)
                    grads = [Z[idx].T @ dh + self.weight_decay * self.params[0],
                             dh.sum(0),
                             h.T @ G + self.weight_decay * self.params[2],
                             G.sum(0)]
                step += 1
                for i in range(len(self.params)):
                    m[i] = 0.9 * m[i] + 0.1 * grads[i]
                    v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
                    self.params[i] -= self.lr * (m[i] / (1 - 0.9 ** step)) / \
                        (np.sqrt(v[i] / (1 - 0.999 ** step)) + 1e-8)
        return self
    def logits(self, X):
        X = np.asarray(X, float)
        Xi = np.where(np.isfinite(X), X, self.median)
        return self._forward((Xi - self.mu) / self.sd)[0]
    def weights_sha256(self):
        return sha256_bytes(b''.join(p.tobytes() for p in self.params)
                            + self.median.tobytes() + self.mu.tobytes()
                            + self.sd.tobytes())
    def n_params(self):
        return int(sum(p.size for p in self.params))

def fit_temperature_nll(logits, y, masks, grid=None):
    """Single global temperature, true-label NLL, post-masking, on the
    calibration split only. Truth-struck cases excluded and counted."""
    grid = grid if grid is not None else np.concatenate(
        [[0.25, 0.5, 0.75], np.arange(1.0, 4.01, 0.25)])
    keep = masks[np.arange(len(y)), y] & (masks.sum(1) > 0)
    best = (float('inf'), 1.0)
    for T in grid:
        P = MiniModel._masked_softmax(logits[keep] / T, masks[keep])
        nll = -float(np.mean(np.log(np.clip(
            P[np.arange(keep.sum()), y[keep]], 1e-12, 1))))
        if nll < best[0]: best = (nll, float(T))
    return best[1], best[0], int((~keep).sum())

def confidence_cap(coverage):
    return min(0.55 + 0.34 * min(max(coverage, 0.0), 1.0), 0.89)

def arbiter_predict(case, probs, allowed, coverage, gate_scores):
    """Order: jurisdiction/min-gate + UNKNOWN arbiter wins. UNKNOWN on
    excluded, empty allowed set, top prob <0.18 (carried base threshold),
    margin <0.05 (run9 gate margin), or defining gate score <0.5.
    Identity always UNKNOWN-identity (D2)."""
    identity = 'UNKNOWN-identity'
    if case.get('excluded') or not allowed:
        return UNKNOWN, None, identity
    ranked = sorted(allowed, key=lambda f: -probs[f - 1])
    top = ranked[0]
    margin = probs[top - 1] - (probs[ranked[1] - 1] if len(ranked) > 1 else 0.0)
    conf = float(min(probs[top - 1], confidence_cap(coverage)))
    if probs[top - 1] < 0.18 or margin < 0.05 \
            or gate_scores.get(top, 0.0) < 0.5:
        return UNKNOWN, conf, identity
    return top, conf, identity

def story_score(rows): return int(sum(r['pred'] == r['truth'] for r in rows))
def discordant(rows_a, rows_b):
    a_only = sum(1 for a, b in zip(rows_a, rows_b)
                 if a['pred'] == a['truth'] and b['pred'] != b['truth'])
    b_only = sum(1 for a, b in zip(rows_a, rows_b)
                 if b['pred'] == b['truth'] and a['pred'] != a['truth'])
    return dict(hybrid_only_correct=a_only, arm_only_correct=b_only)

# YAMNet story arm: frozen label->family keyword map authored pre-draw.
# Generic/voice-supporting/unmapped = abstain-as-miss (denominator 512).
YAMNET_FAMILY_MAP = [
    (5, ('dog', 'bark', 'yelp')), (12, ('bass guitar', 'double bass')),
    (11, ('clapping', 'percussion', 'drum', 'cymbal', 'hi-hat')),
    (13, ('rain', 'waterfall', 'stream', 'ocean', 'wind noise')),
    (14, ('whistle', 'siren', 'alarm', 'beep', 'chirp')),
    (1, ('engine', 'motor', 'machine', 'fan', 'air conditioning')),
    (10, ('hum', 'buzz', 'mains hum')), (2, ('synthesizer', 'organ', 'pad')),
    (9, ('singing', 'choir', 'humming')), (7, ('silence',)),
    (15, ('crowd', 'hubbub')), (4, ('siren', 'whoosh')),
]
def yamnet_family_proposal(top_labels):
    for entry in top_labels or []:
        if entry.get('class') in ('generic', 'voice-supporting'):
            continue
        label = entry.get('label', '').lower()
        for fam, keys in YAMNET_FAMILY_MAP:
            if any(k in label for k in keys): return fam
    return UNKNOWN

# ------------------------------------------------------- dependency gate
def check_dependency(evidence_path):
    """Run9 dependency branch, checked BEFORE any draw (conservative:
    nothing is generated, seed unused, holdout unspent if it triggers).
    Evidence file format (JSON, produced from the run9 programme report):
    {
      "run9_manifest_sha256": "66a83b08...",
      "run9_seed": "19",
      "admission": {"score": int, "denominator": 256,
                    "per_family": {"5": int, "12": int, ...},
                    "padded_codec": int, "inseparable_families": int,
                    "balance_monotonicity_rate": float,
                    "locks_pass": true},
      "admitted_channels": ["balance", "movement", ...]  // run9 channel
                    // names and/or GROUPS names; anything not listed is
                    // excluded by rule, never substituted
      "admitted_gate": true,
      "gate_thresholds": {"1:onset_reg": {"thr":..,"scale":..}, ...},
      "gate_temperature": float,
      "hunt_fix_regression": {"pass": true, "evidence": "path-or-note"},
      "report_sha256": "hex of run9 REPORT.json"
    }
    Absent file / failed locks / manifest mismatch / no admitted gate /
    hunt regression not passing => STOP. No channel substitution."""
    if not evidence_path or not Path(evidence_path).exists():
        raise StopProgramme(
            'run9 dependency gate: admission evidence file absent; mini '
            'training/admission STOP, no draw, holdout unspent. Channels '
            'excluded by rule are never substituted.')
    ev = load(evidence_path)
    if not isinstance(ev, dict):
        raise StopProgramme('run9 dependency gate: evidence not JSON object')
    if ev.get('run9_manifest_sha256') != RUN9_MANIFEST_SHA256:
        raise StopProgramme('run9 dependency gate: run9 manifest hash '
                            'mismatch; STOP, holdout unspent')
    adm = ev.get('admission') or {}
    per_fam = adm.get('per_family') or {}
    locks = (adm.get('locks_pass') is True
             and finite(adm.get('score'), 0) >= 144
             and finite(per_fam.get('5', per_fam.get(5)), 0) >= 8
             and finite(per_fam.get('12', per_fam.get(12)), 0) >= 8
             and finite(adm.get('padded_codec'), 0) >= 40
             and finite(adm.get('inseparable_families'), 99) < 7
             and finite(adm.get('balance_monotonicity_rate'), 0) >= 0.80)
    if not locks:
        raise StopProgramme('run9 dependency gate: run9 admission locks '
                            'failed or incomplete; hybrid training STOP, '
                            'holdout unspent, no channel substitution')
    if ev.get('admitted_gate') is not True or not ev.get('gate_thresholds'):
        raise StopProgramme('run9 dependency gate: no admitted run9 gate; '
                            'rules-only/laws-only arms NOT ESTABLISHED and '
                            'hybrid cannot claim beating them; STOP')
    hunt = ev.get('hunt_fix_regression') or {}
    if hunt.get('pass') is not True:
        raise StopProgramme('hunt-fix regression not evidenced as passing; '
                            'STOP (admission lock), holdout unspent')
    admitted = set(ev.get('admitted_channels') or [])
    return ev, admitted

def eligible_pool_names(admitted_channels, base_groups):
    """Body candidates need their run9 channel (or its group) admitted.
    Surface/meta/shadow/artefact/embedding/gate candidates are not run9
    body channels; gate scores need the admitted gate (checked earlier)."""
    chan_to_group = {c: g for g, cs in base_groups.items() for c in cs}
    # Derived/surface channels inherit their parent channel's admission.
    chan_to_group.update({'abs_flow': 'movement', 'abs_mel_flow': 'movement',
                          'bed_present': 'balance',
                          'pad_frac_est': 'balance', 'quiet_frac': 'onset'})
    names, excluded = [], []
    for cand in POOL:
        kind, key = cand['source']
        if kind == 'body' and key not in admitted_channels \
                and chan_to_group.get(key) not in admitted_channels:
            excluded.append(cand['name']); continue
        names.append(cand['name'])
    return names, excluded

# ------------------------------------------------------- burned registry
BURNED_RECORD_FILES = [
    'shadow-ai/recon-manifest.json', 'shadow-ai/shadow-results-v0.json',
    'shadow-ai/shadow-results-v1.json', 'shadow-ai/artefact-probe-results.json',
    'shadow-ai/fix-probe-results.json', 'shadow-ai/hunt2/probe-results.json',
    'displacement/run8/REPORT.json', 'displacement/run8/PROBE.json',
    'displacement/run8/EAR-SEALED.json', 'displacement/run9/REPORT.json',
    'displacement/run9/PROBE.json', 'displacement/run9/FREEZE.json',
    'displacement/run9/EAR-SEALED.json',
]
def build_burned_registry():
    """Assemble hash registry from named records before draw (M-I6).
    Every 64-hex string in those records is registered; a generated case
    colliding on audio SHA-256 or generator-parameter hash is excluded
    and scored a miss. Registry file + hash reported at draw time."""
    import re
    hashes, sources = set(), {}
    for rel in BURNED_RECORD_FILES:
        p = ROOT / rel
        if not p.exists(): continue
        found = set(re.findall(r'\b[0-9a-f]{64}\b', p.read_text(errors='ignore')))
        hashes |= found; sources[rel] = len(found)
    registry = dict(hashes=sorted(hashes), sources=sources,
                    mechanism='audio sha256 or parameter-hash collision '
                              '=> excluded, scored miss')
    registry['registry_sha256'] = sha256_bytes(canonical(hashes).encode())
    return registry

def parameter_hash(truth):
    keys = ('family', 'surface', 'shape', 'mechanism_value', 'core_gain_db',
            'bed_gain_db', 'surface_params', 'f0', 'stereo_balance')
    return sha256_bytes(canonical({k: truth.get(k) for k in keys}).encode())

# ------------------------------------------------- production + caching
class Programme:
    def __init__(self, args):
        self.args = args
        self.t0 = time.time()
        self.timing = {}
        self.manifest = load(MANIFEST_PATH)
        self.manifest_sha = sha256_file(MANIFEST_PATH)
        self.state_path = HERE / 'STATE.json'
        self.state = load(self.state_path, {}) if args.resume else {}
        self.cache_dir = HERE / 'cache'; self.cache_dir.mkdir(exist_ok=True)
        self.base = None; self.fx = None
    def check_deadline(self, stage):
        if time.time() - self.t0 > TOTAL_WALL_SEC:
            raise StopProgramme(f'runtime cap: total wall >4h at {stage}; '
                                'stop-and-report incomplete, denominators '
                                'not shrunk, arms not dropped silently')
    def save_state(self):
        self.state['manifest_sha256'] = self.manifest_sha
        self.state['seed'] = self.args.seed
        dump(self.state, self.state_path)
    def import_body(self):
        """Import run9 generator/channels/gate (reuse, do not copy).
        base.py mechanical repair noted: SR=44100 restored after comment
        swallow; code hash differs from run9 manifest by that repair."""
        if self.base is not None: return
        sys.path.insert(0, str(RUN9))
        import base, fixlib
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'run9_programme', RUN9 / 'programme.py')
        run9_prog = importlib.util.module_from_spec(spec); spec.loader.exec_module(run9_prog)
        # Families/surfaces must match mini manifest verbatim copy.
        assert base.MANJ['families'] == self.manifest['families']
        assert base.MANJ['surfaces'] == self.manifest['surfaces']
        base.channels = run9_prog.make_channels(base)
        self.base, self.fx = base, fixlib
    def produce_split(self, split, label, specs, half='sweep',
                      boundary_families=()):
        """specs: [(family, surface, shape, replicate)]. Checkpoint per
        case: existing truth.json + bundle outputs are reused on resume
        without redraw (same sub-seed => same material)."""
        self.import_body(); base = self.base
        base.SEED = subseed(self.manifest_sha, self.args.seed, label)
        run_dir = HERE / f'run-{split}'; (run_dir / 'cases').mkdir(
            parents=True, exist_ok=True)
        base.RUN = str(run_dir)
        saved_ranges = {}
        for fam in boundary_families:
            if fam in LAW_BOUNDARY_RANGES:
                saved_ranges[fam] = base.MANJ['families'][fam - 1]['sweep']
                base.MANJ['families'][fam - 1]['sweep'] = \
                    LAW_BOUNDARY_RANGES[fam]
        truths, bundle_jobs = [], []
        try:
            for fam, surf, shape, rep in specs:
                self.check_deadline(f'produce {split}')
                cid = f"{half}-f{fam:02d}-{surf}-s{shape}r{rep}"
                truth_path = run_dir / 'cases' / cid / 'truth.json'
                npc = run_dir / 'cases' / cid / f'{cid}-C-npc-rebuilt.wav'
                core_json = run_dir / 'cases' / cid / f'{cid}-C-core.json'
                if self.args.resume and truth_path.exists() and npc.exists() \
                        and core_json.exists():
                    truths.append(load(truth_path)); continue
                t_case = time.time()
                cid2, wav, truth = base.make_case(half, fam, surf, shape, rep)
                assert cid2 == cid
                if time.time() - t_case > PER_CASE_WALL_SEC:
                    truth['excluded'] = truth.get('excluded') or \
                        'per-case wall cap exceeded in generation'
                truths.append(truth); bundle_jobs.append((cid, wav))
            if bundle_jobs:
                t = time.time(); base.run_bundle(bundle_jobs)  # 2 workers
                self.timing[f'{split}_bundle_sec'] = round(time.time() - t, 1)
                per_case = (time.time() - t) / max(1, len(bundle_jobs))
                if per_case > PER_CASE_WALL_SEC:
                    raise StopProgramme(f'runtime cap: bundle {per_case:.1f}s'
                                        f'/case > {PER_CASE_WALL_SEC}s')
        finally:
            for fam, rng_saved in saved_ranges.items():
                base.MANJ['families'][fam - 1]['sweep'] = rng_saved
        return run_dir, truths
    def collect_cases(self, split, run_dir, truths, registry,
                      gate_thresholds):
        """Channel extraction cached per case (cache key = input hashes +
        code hashes); shadow features via subprocess worker, cached."""
        self.import_body(); base, fx = self.base, self.fx
        base.RUN = str(run_dir)
        cases, shadow_jobs = [], []
        for truth in truths:
            cid = truth['case_id']
            cache_path = self.cache_dir / split / f'{cid}.json'
            case_dir = run_dir / 'cases' / cid
            npc = case_dir / f'{cid}-C-npc-rebuilt.wav'
            wav = case_dir / 'input.wav'
            audio_sha = sha256_file(wav) if wav.exists() else None
            param_sha = parameter_hash(truth)
            excluded = truth.get('excluded')
            if audio_sha in registry['hashes'] or param_sha in registry['hashes']:
                excluded = 'burned registry collision (scored miss)'
            cached = load(cache_path) if self.args.resume else None
            if cached and cached.get('audio_sha256') == audio_sha \
                    and cached.get('shadow') is not None:
                case = cached
            else:
                extracted = base.channels(cid)
                ch = fx.derived_channels(extracted['channels'])
                case = dict(case_id=cid, truth=truth['family'],
                            surface=truth['surface'], shape=truth['shape'],
                            replicate=truth['replicate'],
                            duration_sec=truth['duration_sec'],
                            channels={k: finite(v) for k, v in ch.items()},
                            coverage=extracted.get('coverage', {}),
                            balance_error=finite(extracted.get('balance_error')),
                            surface_estimate=fx.surface_estimate(ch),
                            audio_sha256=audio_sha, parameter_sha256=param_sha,
                            npc_path=str(npc),
                            npc_sha256=sha256_file(npc) if npc.exists() else None,
                            shadow=None)
                shadow_jobs.append(case)
            case['excluded'] = excluded
            case['gate_scores'] = {int(k): v for k, v in
                                   fx.gate_scores(case['channels'],
                                                  gate_thresholds).items()}
            cases.append(case)
        if shadow_jobs:
            self.run_shadow_worker(shadow_jobs)
            for case in shadow_jobs:
                dump(case, self.cache_dir / split / f"{case['case_id']}.json")
        for case in cases:
            sh = case.get('shadow') or {}
            case['original_loudness_db'] = sh.get('original_loudness_db')
        return cases
    def run_shadow_worker(self, cases):
        """Batch shadow extraction in the shadow venv (onnxruntime),
        2 worker processes, results cached by caller per case."""
        jobs = [dict(case_id=c['case_id'], wav=c['npc_path'],
                     sha256=c['npc_sha256']) for c in cases]
        chunks = [jobs[i::WORKERS] for i in range(WORKERS) if jobs[i::WORKERS]]
        procs, outs = [], []
        for i, chunk in enumerate(chunks):
            job_path = HERE / f'shadow-jobs-{i}.json'
            out_path = HERE / f'shadow-out-{i}.json'
            dump(chunk, job_path); outs.append(out_path)
            procs.append(subprocess.Popen(
                [str(SHADOW_PYTHON), str(Path(__file__).resolve()),
                 '--shadow-worker', str(job_path), str(out_path)]))
        for p in procs:
            if p.wait() != 0:
                raise StopProgramme('shadow worker failed; stop-and-report')
        by_id = {}
        for out_path in outs:
            for row in load(out_path, []): by_id[row['case_id']] = row
        for case in cases:
            row = by_id.get(case['case_id'])
            if row is None or row.get('error'):
                case['excluded'] = case.get('excluded') or \
                    f"shadow extraction failed: {(row or {}).get('error')}"
                case['shadow'] = {}
            else:
                case['shadow'] = row['shadow']
                case['embedding_mean'] = row['embedding_mean']

def shadow_worker(job_path, out_path):
    """Runs under shadow venv python. Reuses shadow.py prepare/artefact/
    aggregation/decide; patch loop extended to also return embeddings
    (1024-d, stated from model output). Echo computed by shadow.py is
    dropped here and never enters features/training/veto."""
    sys.path.insert(0, str(SHADOW_DIR))
    import shadow as S
    import onnxruntime as ort
    labels, classmap_hash = S.load_labels()
    mapping = load(SHADOW_DIR / 'label-mapping.json')
    assert mapping['counts'] == {'voice-supporting': 22, 'resemblance': 31,
                                 'identity': 448, 'generic': 20}
    assert mapping['class_map_sha256'] == classmap_hash
    sess = ort.InferenceSession(str(S.MODEL), providers=['CPUExecutionProvider'])
    emb_dim = sess.get_outputs()[0].shape[1]
    rows = []
    for job in load(job_path, []):
        try:
            digest = sha256_file(job['wav'])
            if job.get('sha256') and digest != job['sha256']:
                raise ValueError('NPC hash mismatch; refused')
            x = S.decode_recon(job['wav'])
            y, prep = S.prepare(x)
            artefact = S.artefact_channels(y)
            starts = list(range(0, len(y) - S.PATCH + 1, S.HOP)) or [0]
            scores, embs = [], []
            for s in starts:
                p = y[s:s + S.PATCH]
                if len(p) < S.PATCH: p = np.pad(p, (0, S.PATCH - len(p)))
                out = sess.run(['scores', 'embeddings'],
                               {'waveform': p.astype(np.float32)})
                scores.append(out[0][0]); embs.append(out[1][0])
            arr = np.stack(scores)
            mean, mx, frac, churn = S.aggregation(arr, labels)
            dec = S.decide(mean, mx, frac, labels, artefact)
            shadow = dict(tick=artefact['tick'], zizz=artefact['zizz'],
                          artefact_demote=artefact['demote'],
                          padded_fraction=prep['padded_fraction'],
                          original_rms=prep['original_rms'],
                          original_loudness_db=round(
                              20 * math.log10(prep['original_rms'] + 1e-12), 3),
                          churn_rate=churn['distinct_patch_top1']
                          / max(1, churn['patches']),
                          patches=churn['patches'],
                          top_labels=dec['top5'],
                          shadow_proposal=dec['proposal'],
                          shadow_accounting=dec['accounting'],
                          class_map_sha256=classmap_hash,
                          embedding_dim=int(emb_dim),
                          resampler=S._resampler)
            for grp in ('generic', 'resemblance', 'voice-supporting',
                        'identity'):
                idx = [i for i, lab in enumerate(labels)
                       if mapping['mapping'].get(lab) == grp]
                shadow[f'group_{grp}_mean'] = float(mean[idx].mean())
                shadow[f'group_{grp}_max'] = float(mx[idx].max())
                shadow[f'group_{grp}_patch_fraction'] = float(frac[idx].mean())
            rows.append(dict(case_id=job['case_id'], shadow=shadow,
                             embedding_mean=[round(float(v), 6) for v in
                                             np.mean(embs, axis=0)]))
        except Exception as e:  # scored miss upstream, never silent
            rows.append(dict(case_id=job['case_id'], error=str(e)))
    dump(rows, out_path)

def fit_embedding_pca(cal_cases, n_pc=8):
    """Calibration-only PCA projection 1024->8 so embedding fits the
    32-input budget (M-I3) or architecture B is disallowed by rule."""
    E = np.array([c.get('embedding_mean') or [0.0] * 1024
                  for c in cal_cases], float)
    mu = E.mean(0); X = E - mu
    _, _, vt = np.linalg.svd(X, full_matrices=False)
    comps = vt[:n_pc]
    return mu, comps

def apply_embedding_pca(cases, mu, comps):
    for c in cases:
        e = np.array(c.get('embedding_mean') or [0.0] * len(mu), float)
        c['embedding_pcs'] = [float(v) for v in (e - mu) @ comps.T]

def masks_for(cases, active_laws):
    masks = np.zeros((len(cases), CLASSES), bool)
    for i, c in enumerate(cases):
        allowed, _, _ = allowed_set(c['channels'], active_laws)
        for f in allowed: masks[i, f - 1] = True
    return masks

def train_model(arch, cal_cases, names, active_laws, seed_material,
                extra_cases=()):
    cases = list(cal_cases) + list(extra_cases)
    X = feature_matrix(cases, names)
    if X.shape[1] < INPUT_DIM:   # constant-zero padding inputs, named
        X = np.hstack([X, np.zeros((len(cases), INPUT_DIM - X.shape[1]))])
    y = np.array([c['truth'] - 1 for c in cases])
    model = MiniModel(arch, seed_material).fit(X, y, masks_for(cases,
                                                               active_laws))
    return model

def predict_with_model(cases, model, names, active_laws, temperature):
    # predict_cases builds matrix from names; pad handled inside model dim
    rows = []
    X = feature_matrix(cases, names)
    if X.shape[1] < INPUT_DIM:
        X = np.hstack([X, np.zeros((len(cases), INPUT_DIM - X.shape[1]))])
    logits = model.logits(X) / temperature
    for i, c in enumerate(cases):
        allowed, log, coverage = allowed_set(c['channels'], active_laws)
        mask = np.zeros(CLASSES, bool)
        for f in allowed: mask[f - 1] = True
        probs = MiniModel._masked_softmax(logits[i:i + 1], mask[None])[0] \
            if allowed else np.zeros(CLASSES)
        pred, conf, identity = arbiter_predict(
            c, probs, allowed, coverage, c.get('gate_scores', {}))
        rows.append(dict(case_id=c['case_id'], truth=c['truth'],
                         surface=c['surface'], pred=pred, confidence=conf,
                         identity=identity, allowed=allowed, strike_log=log,
                         coverage=coverage,
                         truth_struck=c['truth'] not in allowed,
                         empty_allowed=not allowed,
                         excluded=bool(c.get('excluded'))))
    return rows

def rules_rows(cases, gate_thresholds, gate_temperature, active_laws, fx):
    """Rules-only (active_laws=[]) or laws-only arm: run9 min-gate
    restricted to law-allowed set, UNKNOWN wins ties/conflicts."""
    rows = []
    for c in cases:
        allowed, log, coverage = allowed_set(c['channels'], active_laws)
        pred, conf, scores = fx.predict_one(
            c['channels'], gate_thresholds, gate_temperature,
            excluded=bool(c.get('excluded')))
        if pred and pred not in allowed:
            ranked = sorted(allowed, key=lambda f: -scores[f])
            pred = ranked[0] if ranked and scores[ranked[0]] >= fx.GATE_MIN \
                else UNKNOWN
        if not allowed: pred = UNKNOWN
        rows.append(dict(case_id=c['case_id'], truth=c['truth'],
                         surface=c['surface'], pred=int(pred),
                         confidence=float(min(conf, confidence_cap(coverage))),
                         identity='UNKNOWN-identity', allowed=allowed,
                         strike_log=log, coverage=coverage,
                         truth_struck=c['truth'] not in allowed,
                         empty_allowed=not allowed,
                         excluded=bool(c.get('excluded'))))
    return rows

def sensor_spread(cal_cases):
    """Re-measure formant/independence sensors on calibration with n/spread
    before law admission scoring (sensor evidence bound)."""
    out = {}
    for fam, chan in [(9, 'formant_move'), (10, 'formant_move'),
                      (6, 'clusters'), (5, 'clusters'), (12, 'clusters')]:
        vals = np.array([finite(c['channels'].get(chan)) for c in cal_cases
                         if c['truth'] == fam], float)
        vals = vals[np.isfinite(vals)]
        out[f'family{fam}_{chan}'] = dict(
            n=int(len(vals)), mean=float(vals.mean()) if len(vals) else None,
            sd=float(vals.std()) if len(vals) else None)
    return out


def specs_for(reps):
    return [(fam, surf, shape, rep) for fam in range(1, 17)
            for surf in SURF for shape in range(4) for rep in reps]

def law_pair_specs(law_id):
    """64 cases: 32 forbidden (truth=forb family) + 32 legal
    (truth=legal family), 4 surfaces x 4 shapes x 2 reps per side,
    pre-split halves by replicate (rep16=half0, rep17=half1).
    Law F forbidden side splits swept/tonal-high 16+16."""
    law = LAWS[law_id]; specs = []
    for side, fam in (('forbidden', law['forb_family']),
                      ('legal', law['legal_family'])):
        fams = [4, 14] if (law_id == 'F' and side == 'forbidden') else [fam]
        for f in fams:
            reps = [16] if len(fams) == 2 else [16, 17]
            for surf in SURF:
                for shape in range(4):
                    for rep in reps:
                        specs.append((f, surf, shape, rep, side,
                                      0 if rep == 16 else 1))
        if law_id == 'F' and side == 'forbidden':
            # second replicate half for each forbidden family
            extra = []
            for f in fams:
                for surf in SURF:
                    for shape in range(2):
                        extra.append((f, surf, shape, 17, side, 1))
            # 16 (rep16) + 16 (rep17 subset) = 32; shapes 0-1 only in
            # half1 is a declared design bound, reported in freeze.
            specs = [s for s in specs if not (s[4] == 'forbidden'
                                              and s[3] == 16 and s[2] >= 2)] \
                + extra
    assert len(specs) == 64, (law_id, len(specs))
    return specs

def ear_package(prog, hold_cases, hold_rows):
    """16 cases, one per family, ear sub-seed; narration hashed sealed
    before listening; owner names in own words first (sheet has blank
    name field, narration NOT on sheet); 101%+limiter, no EQ."""
    ear_dir = HERE / 'ear'; ear_dir.mkdir(exist_ok=True)
    r = rng_from(subseed(prog.manifest_sha, prog.args.seed, 'ear'))
    by_id = {row['case_id']: row for row in hold_rows}
    ear = []
    for fam in range(1, 17):
        cand = [c for c in hold_cases if c['truth'] == fam]
        case = cand[int(r.integers(0, len(cand)))]
        row = by_id[case['case_id']]
        story = FAMS[row['pred'] - 1] if row['pred'] else 'UNKNOWN'
        bal = finite(case['channels'].get('balance'))
        narration = (f"{story}: core balance "
                     f"{bal:.1f} dB, movement flow "
                     f"{finite(case['channels'].get('flow_bins'), 0):.2f} "
                     f"bins/window, bed "
                     f"{finite(case['channels'].get('bed'), 0):.1f} dB, "
                     f"surface {case['surface']}; identity UNKNOWN.") \
            if math.isfinite(bal) else \
            (f"{story}: core balance UNKNOWN, surface {case['surface']}; "
             f"identity UNKNOWN.")
        src_dir = HERE / 'run-holdout' / 'cases' / case['case_id']
        for label, path in [('A', src_dir / 'input.wav'),
                            ('B', src_dir / f"{case['case_id']}-C-npc-rebuilt.wav")]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path),
                            '-af', 'volume=1.01,alimiter=limit=0.99',
                            '-codec:a', 'libmp3lame', '-q:a', '2',
                            str(ear_dir / f'Case{fam:02d}{label}.mp3')],
                           check=True)
        ear.append(dict(family=fam, case_id=case['case_id'],
                        narration=narration,
                        narration_sha256=sha256_bytes(narration.encode()),
                        narration_story=story))
    dump(dict(ear=ear, sealed=True,
              protocol='owner names in own words before reveal; UNKNOWN '
                       'narration <=0.5 credit; ear judges narration vs '
                       'owner hearing only, never story truth'),
         HERE / 'EAR-SEALED.json')
    sheet = ['# Ear cases — owner names first',
             'For each case: listen A then B. FIRST write what you hear in '
             'your own words. Only after all 16 names are written is the '
             'sealed narration revealed for agree/partial/disagree.', '']
    for fam in range(1, 17):
        sheet.append(f'Case{fam:02d}A.mp3 / Case{fam:02d}B.mp3 — '
                     f'my name for this sound: ____  movement/balance: ____')
    (ear_dir / 'LISTENING-SHEET.md').write_text('\n'.join(sheet) + '\n')
    return ear

def score_ear(judgments_path):
    sealed = load(HERE / 'EAR-SEALED.json')
    judgments = load(judgments_path)  # {"1":"agree",...} after reveal
    total = 0.0
    for entry in sealed['ear']:
        j = judgments[str(entry['family'])]
        credit = {'agree': 1.0, 'partial': 0.5, 'disagree': 0.0}[j]
        if entry['narration_story'] == 'UNKNOWN':
            credit = min(credit, 0.5)
        total += credit
    return total

def holdout_bars(rows, arms, law_stats, active_laws, stability, ear_total,
                 excluded_count):
    truth = np.array([r['truth'] for r in rows])
    pred = np.array([r['pred'] for r in rows])
    story = story_score(rows)
    per_fam = {f: int(np.sum(pred[truth == f] == f)) for f in range(1, 17)}
    per_surf = {s: int(sum(1 for r in rows if r['surface'] == s
                           and r['pred'] == r['truth'])) for s in SURF}
    forb = int(sum(1 for r in rows if r['pred'] == r['truth']
                   and r['truth'] in (1, 3, 5, 7, 9, 11, 13, 15)))
    unknown = int(np.sum(pred == UNKNOWN))
    unk_fam = {f: int(np.sum(pred[truth == f] == UNKNOWN))
               for f in range(1, 17)}
    conf_rows = [r for r in rows if r['pred'] != UNKNOWN
                 and r['confidence'] is not None]
    correct = [r['confidence'] for r in conf_rows if r['pred'] == r['truth']]
    wrong = [r['confidence'] for r in conf_rows if r['pred'] != r['truth']]
    gap = float(np.mean(correct) - np.mean(wrong)) if correct and wrong else 0.0
    high_conf_misses = int(sum(1 for r in rows if r['pred'] != r['truth']
                               and (r['confidence'] or 0) >= 0.8))
    margins = {}
    for arm, need in [('rules', 32), ('yamnet', 32), ('laws_only', 16),
                      ('mini_only', 16)]:
        margins[arm] = dict(arm_score=story_score(arms[arm]),
                            margin=story - story_score(arms[arm]),
                            required=need,
                            discordant=discordant(rows, arms[arm]),
                            pass_=story - story_score(arms[arm]) >= need)
    bars = {
        '1_story': story >= 320 and min(per_fam.values()) >= 15
                   and min(per_surf.values()) >= 80 and forb >= 160
                   and story - forb >= 160,
        '2_hard_pairs': per_fam[5] >= 15 and per_fam[12] >= 15,
        '3_unknown': unknown <= 64 and max(unk_fam.values()) <= 6,
        '4_confidence': gap >= 0.12 and high_conf_misses <= 10,
        '5_identity': 'SUSPENDED under D2 story-only; identity forced '
                      'UNKNOWN-identity, zero identity claims OBSERVED',
        '6_gain_padding_stability': stability['changed_fraction'] <= 0.05,
        '7_ear': (ear_total >= 13.0) if ear_total is not None
                 else 'PENDING_OWNER_EAR',
        '8_law_admission': all(law_stats[l]['eligible'] for l in active_laws),
        '9_ablation_margins': all(m['pass_'] for m in margins.values()),
        '10_ablation_decoration': 'see ablation section',
        '11_truth_struck_empty': (
            sum(r['truth_struck'] for r in rows) <= 25
            and sum(r['empty_allowed'] for r in rows) <= 16
            and all(sum(1 for r in rows if r['truth'] == f
                        and r['truth_struck']) <= 3 for f in range(1, 17))
            and all(sum(1 for r in rows if r['truth'] == f
                        and r['empty_allowed']) <= 2 for f in range(1, 17))),
        '12_generator': excluded_count <= 20,
    }
    detail = dict(story=story, per_family=per_fam, per_surface=per_surf,
                  forbidden=forb, legal=story - forb, unknown=unknown,
                  unknown_per_family=unk_fam, confidence_gap=gap,
                  unknown_rate_beside_gap=unknown / len(rows),
                  high_conf_misses=high_conf_misses, margins=margins,
                  truth_struck=int(sum(r['truth_struck'] for r in rows)),
                  empty_allowed=int(sum(r['empty_allowed'] for r in rows)),
                  excluded=excluded_count)
    return bars, detail

def run(args):
    prog = Programme(args)
    report = dict(suite='tinytunes-mini-ai-hybrid-v2',
                  manifest_sha256=prog.manifest_sha, seed=args.seed,
                  seed_provenance='Muse-picked seed 91 by owner delegation; '
                                  'DEVIATION owner-independent seed proof '
                                  'weakened',
                  proof_state='tuned-on-known', identity='UNKNOWN-identity',
                  deviations_bounds=[
                      'dependency gate checked before any draw (stronger '
                      'stop; seed unused if it triggers)',
                      'law witness thresholds frozen in code from structural '
                      'channel semantics, hashed in FREEZE.json',
                      'law-pair boundary ranges = sweep/holdout gap where '
                      'one exists; families 8/10 reuse sweep range',
                      'NLL temperature fitted on calibration split '
                      'post-masking (in-sample bound)',
                      'gate-score summary features (max/margin) instead of '
                      '16 per-family gate scores, to fit input budget',
                      'generic shadow group excluded entirely, never a vote',
                      'echo excluded from veto/demotion/training/inputs',
                  ])
    try:
        # --- gates before any draw -------------------------------------
        if prog.manifest_sha != APPROVED_MANIFEST_SHA256:
            raise StopProgramme('manifest on disk != approved hash; STOP')
        if args.approved_manifest_sha256 != APPROVED_MANIFEST_SHA256:
            raise StopProgramme('approved hash argument mismatch; STOP')
        if str(args.seed) != DECLARED_SEED:
            raise StopProgramme(f'seed {args.seed} != declared seed '
                                f'{DECLARED_SEED}; seed searching destroys '
                                'the proof; STOP')
        evidence, admitted_channels = check_dependency(args.run9_evidence)
        report['run9_evidence'] = {k: evidence.get(k) for k in
                                   ('run9_seed', 'admission',
                                    'admitted_channels', 'report_sha256')}
        prog.import_body(); base, fx = prog.base, prog.fx
        gate_thresholds = evidence['gate_thresholds']
        gate_temp = finite(evidence.get('gate_temperature'), 1.0)
        eligible_names, excluded_channels = eligible_pool_names(
            admitted_channels, base.GROUPS)
        report['excluded_non_admitted_channels'] = excluded_channels
        registry = build_burned_registry()
        dump(registry, HERE / 'BURNED-REGISTRY.json')
        report['burned_registry_sha256'] = registry['registry_sha256']
        dump(dict(manifest_sha256=prog.manifest_sha, seed=args.seed,
                  code_sha256=sha256_file(Path(__file__).resolve()),
                  law_witnesses={l: LAWS[l]['witness'] for l in LAWS},
                  law_boundary_ranges=LAW_BOUNDARY_RANGES,
                  eligible_pool=eligible_names,
                  frozen_before_draw=True), HERE / 'FREEZE-RUN.json')

        # --- disjoint splits -------------------------------------------
        splits = {}
        plan = [('calibration', 'calibration', specs_for(range(0, 8)),
                 'sweep', ()),
                ('admission', 'admission-half1', specs_for([8]), 'sweep', ())]
        # admission half2 uses its own sub-seed label; produce separately
        for split, label, specs, half, boundary in plan:
            run_dir, truths = prog.produce_split(split, label, specs, half,
                                                 boundary)
            splits[split] = prog.collect_cases(split, run_dir, truths,
                                               registry, gate_thresholds)
        run_dir, truths = prog.produce_split(
            'admission2', 'admission-half2', specs_for([9]), 'sweep')
        adm2 = prog.collect_cases('admission2', run_dir, truths, registry,
                                  gate_thresholds)
        cal, adm1 = splits['calibration'], splits['admission']
        assert (len(cal), len(adm1), len(adm2)) == (2048, 256, 256)
        report['sensor_spread_calibration'] = sensor_spread(cal)
        mu, comps = fit_embedding_pca(cal)
        for cases in (cal, adm1, adm2): apply_embedding_pca(cases, mu, comps)

        # balance monotonicity on calibration pictures (run9 probe form)
        base.RUN = str(HERE / 'run-calibration')
        mono_pairs = []
        for c in cal[:64]:
            P = np.array(base.channels(c['case_id'])['picture'], float)
            bal0, _, _, _ = fx.balance_series_v2(P)
            floor = np.percentile(P, 10, axis=0)
            P2 = np.where(P <= floor + 6, P + 6, P)
            bal1, _, _, _ = fx.balance_series_v2(P2)
            mono_pairs.append((float(np.nanmedian(bal0)),
                               float(np.nanmedian(bal1)), -1))
        mono_rate, mono_n = fx.monotonicity_rate(mono_pairs)

        # --- law pairs + admission -------------------------------------
        law_cases = {}
        for law_id in 'ABCDEF':
            specs = law_pair_specs(law_id)
            boundary = tuple({s[0] for s in specs})
            run_dir, truths = prog.produce_split(
                f'law-{law_id}', f'law-pairs-{law_id}',
                [(f, s, sh, r) for f, s, sh, r, _, _ in specs],
                'sweep', boundary)
            cases = prog.collect_cases(f'law-{law_id}', run_dir, truths,
                                       registry, gate_thresholds)
            apply_embedding_pca(cases, mu, comps)
            for case, spec in zip(cases, specs):
                case['side'], case['half'] = spec[4], spec[5]
            law_cases[law_id] = cases
        def scorer(cases, laws):
            return [r['pred'] for r in rules_rows(cases, gate_thresholds,
                                                  gate_temp, laws, fx)]
        law_stats = {l: law_admission_stats(l, law_cases[l], adm1, scorer)
                     for l in 'ABCDEF'}
        def pair_ablation(law_id, other):
            jur = [c for c in law_cases[law_id] + adm1
                   if c['truth'] in LAWS[law_id]['jurisdiction']]
            both = scorer(jur, [law_id, other]); only_other = scorer(jur,
                                                                     [other])
            return int(sum(p == c['truth'] for p, c in zip(both, jur))
                       - sum(p == c['truth'] for p, c in zip(only_other, jur)))
        active_laws, disabled_laws = select_active_laws(law_stats,
                                                        pair_ablation)
        report['law_admission'] = dict(
            laws_tested=6, stats=law_stats, active=active_laws,
            disabled=disabled_laws,
            family_wise_bound='6 laws tested; split-half guard reduces but '
                              'does not eliminate false admission')
        if not active_laws:
            raise StopProgramme('all laws fail admission; hybrid claim '
                                'withdrawn, STOP, holdout not spent as '
                                'mini-only under this card')

        # --- artefact augmentation (calibration reconstructions) --------
        aug_cases = artefact_augmentation(prog, cal, registry,
                                          gate_thresholds, mu, comps)
        report['artefact_augmentation_cases'] = len(aug_cases)

        # --- channel + architecture selection on admission half2 -------
        init_material = subseed(prog.manifest_sha, args.seed, 'mini-init')
        def train_eval(names):
            model = train_model('logistic', cal, names, active_laws,
                                init_material, aug_cases)
            rows = predict_with_model(adm2, model, names, active_laws, 1.0)
            return story_score(rows)
        selected, channel_audit, n_decisions = select_channels(
            adm2, eligible_names, train_eval)
        if len(selected) < 4:
            raise StopProgramme('fewer than 4 channels admitted on half2; '
                                'STOP, holdout unspent')
        report['channel_selection'] = dict(selected=selected,
                                           audit=channel_audit,
                                           selection_decisions=n_decisions,
                                           admission_overfit_bound=
                                           'selection on half2 only; '
                                           'holdout is first honest test')
        candidates = {}
        for arch in ('logistic', 'mlp'):
            model = train_model(arch, cal, selected, active_laws,
                                init_material, aug_cases)
            # determinism double-run
            model2 = train_model(arch, cal, selected, active_laws,
                                 init_material, aug_cases)
            assert model.weights_sha256() == model2.weights_sha256()
            X = feature_matrix(cal, selected)
            if X.shape[1] < INPUT_DIM:
                X = np.hstack([X, np.zeros((len(cal),
                                            INPUT_DIM - X.shape[1]))])
            temp, nll, struck = fit_temperature_nll(
                model.logits(X), np.array([c['truth'] - 1 for c in cal]),
                masks_for(cal, active_laws))
            rows2 = predict_with_model(adm2, model, selected, active_laws,
                                       temp)
            high_miss = sum(1 for r in rows2 if r['pred'] != r['truth']
                            and (r['confidence'] or 0) >= 0.8)
            candidates[arch] = dict(model=model, temperature=temp, nll=nll,
                                    calibration_truth_struck=struck,
                                    admission_half2_score=story_score(rows2),
                                    admission_half2_high_conf_misses=high_miss,
                                    weights_sha256=model.weights_sha256(),
                                    params=model.n_params())
        assert candidates['mlp']['params'] == MLP_PARAMS <= 2048 // 4
        arch = max(candidates, key=lambda a: (
            candidates[a]['admission_half2_score'],
            -candidates[a]['admission_half2_high_conf_misses']))
        chosen = candidates[arch]
        report['architecture_selection'] = dict(
            chosen=arch,
            candidates={a: {k: v for k, v in c.items() if k != 'model'}
                        for a, c in candidates.items()})
        dump(dict(selected_channels=selected, active_laws=active_laws,
                  architecture=arch, temperature=chosen['temperature'],
                  weights_sha256=chosen['weights_sha256'],
                  freeze_sha256=sha256_bytes(canonical(
                      [selected, active_laws, arch]).encode())),
             HERE / 'SELECTION-FREEZE.json')

        # --- admission locks -------------------------------------------
        hybrid_adm1 = predict_with_model(adm1, chosen['model'], selected,
                                         active_laws, chosen['temperature'])
        hybrid_adm2 = predict_with_model(adm2, chosen['model'], selected,
                                         active_laws, chosen['temperature'])
        arms_adm2 = admission_arms(prog, adm2, selected, active_laws, arch,
                                   init_material, cal, aug_cases,
                                   gate_thresholds, gate_temp, fx)
        inseparable = inseparable_count(adm2, eligible_names)
        locks = admission_locks(hybrid_adm1, hybrid_adm2, arms_adm2,
                                inseparable, mono_rate)
        report['admission_locks'] = locks
        report['balance_monotonicity'] = dict(rate=mono_rate, n=mono_n)
        if not locks['pass']:
            raise StopProgramme('admission locks failed: '
                                + '; '.join(locks['failures'])
                                + '; STOP holdout unspent, admission '
                                  'material burned for selection')

        # --- holdout sealed, scored once -------------------------------
        if prog.state.get('holdout_scored') and not args.resume:
            raise StopProgramme('holdout already scored under this state; '
                                'no rescore/redraw')
        run_dir, truths = prog.produce_split('holdout', 'holdout',
                                             specs_for([0, 1]), 'holdout')
        seal = sha256_bytes(canonical(truths).encode())
        dump(dict(seal=seal), HERE / 'HOLDOUT-SEAL.json')
        hold = prog.collect_cases('holdout', run_dir, truths, registry,
                                  gate_thresholds)
        apply_embedding_pca(hold, mu, comps)
        rows = predict_with_model(hold, chosen['model'], selected,
                                  active_laws, chosen['temperature'])
        dump(dict(pred=[r['pred'] for r in rows],
                  conf=[r['confidence'] for r in rows]),
             HERE / 'PREDICTIONS-SEALED.json')
        prog.state['holdout_scored'] = True; prog.save_state()

        arms = dict(arms_adm2)  # placeholder replaced below
        arms = holdout_arms(prog, hold, selected, active_laws, arch,
                            init_material, cal, aug_cases, gate_thresholds,
                            gate_temp, fx)
        ablation = ablation_report(prog, hold, rows, chosen, selected,
                                   active_laws)
        stability = gain_padding_stability(prog, hold, rows, chosen,
                                           selected, active_laws, registry,
                                           gate_thresholds, mu, comps)
        ear = ear_package(prog, hold, rows)
        ear_total = score_ear(args.ear_judgments) if args.ear_judgments \
            else None
        excluded_count = int(sum(1 for c in hold if c.get('excluded')))
        bars, detail = holdout_bars(rows, arms, law_stats, active_laws,
                                    stability, ear_total, excluded_count)
        bars['10_ablation_decoration'] = ablation['pass']
        report.update(verdict='EAR_GATE' if ear_total is None else 'SCORED',
                      bars=bars, holdout=detail, ablation=ablation,
                      stability=stability, ear_cases=len(ear),
                      ear_total=ear_total,
                      confusion_matrix_17x17=fx.confusion_matrix(
                          [r['truth'] for r in rows],
                          [r['pred'] for r in rows]),
                      per_case=rows, timing=prog.timing,
                      total_wall_sec=round(time.time() - prog.t0, 1),
                      peak_rss_mb=resource.getrusage(
                          resource.RUSAGE_SELF).ru_maxrss / 1024)
        report['attribution'] = attribution(detail, law_stats, active_laws)
    except StopProgramme as e:
        report['verdict'] = 'STOP'
        report['stop_reason'] = str(e)
        report['holdout'] = 'unspent'
    dump(report, HERE / 'REPORT.json')
    (HERE / 'REPORT.md').write_text(render_report_md(report))
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ('per_case', 'law_admission')},
                     default=str)[:4000])
    return 0 if report['verdict'] != 'STOP' else 2

def artefact_augmentation(prog, cal, registry, gate_thresholds, mu, comps):
    """Planted tick/zizz graded levels on every 4th calibration NPC
    reconstruction (512 copies), story target unchanged, design frozen
    pre-draw. Body channels unchanged; shadow/artefact features
    re-extracted. Echo never planted as a training signal."""
    r = rng_from(subseed(prog.manifest_sha, prog.args.seed,
                         'artefact-probes'))
    aug_dir = HERE / 'augmentation'; aug_dir.mkdir(exist_ok=True)
    aug = []
    for i, case in enumerate(cal[::4]):
        kind = 'tick' if i % 2 == 0 else 'zizz'
        level = [0.5, 1.0, 2.0][i % 3]
        src = Path(case['npc_path'])
        dst = aug_dir / f"{case['case_id']}-{kind}{level}.wav"
        if not dst.exists():
            with wave.open(str(src)) as w:
                sr, nch = w.getframerate(), w.getnchannels()
                data = np.frombuffer(w.readframes(w.getnframes()),
                                     dtype='<i2').reshape(-1, nch) / 32768
            x = data.copy()
            if kind == 'tick':
                for t in np.arange(0.25, len(x) / sr, 0.5):
                    idx = int(t * sr)
                    x[idx:idx + 20] += level * 0.5 * np.hanning(20)[:, None]
            else:
                noise = r.standard_normal(len(x))
                spec = np.fft.rfft(noise)
                spec[np.fft.rfftfreq(len(x), 1 / sr) < 6000] = 0
                hf = np.fft.irfft(spec, len(x))
                hf /= (np.std(hf) + 1e-9)
                x += (level * 0.15 * hf)[:, None]
            pcm = (np.clip(x, -0.999, 0.999) * 32767).astype('<i2')
            with wave.open(str(dst), 'wb') as w:
                w.setnchannels(nch); w.setsampwidth(2); w.setframerate(sr)
                w.writeframes(pcm.tobytes())
        copy = dict(case)
        copy['case_id'] = f"{case['case_id']}-aug-{kind}{level}"
        copy['npc_path'] = str(dst); copy['npc_sha256'] = sha256_file(dst)
        copy['shadow'] = None; copy['augmentation'] = kind
        aug.append(copy)
    prog.run_shadow_worker(aug)
    for case in aug:
        case['original_loudness_db'] = (case.get('shadow') or {}).get(
            'original_loudness_db')
    apply_embedding_pca(aug, mu, comps)
    return aug

def _arms(prog, cases, selected, active_laws, arch, init_material, cal,
          aug_cases, gate_thresholds, gate_temp, fx):
    mini_only_model = train_model(arch, cal, selected, [], init_material,
                                  aug_cases)
    X = feature_matrix(cal, selected)
    if X.shape[1] < INPUT_DIM:
        X = np.hstack([X, np.zeros((len(cal), INPUT_DIM - X.shape[1]))])
    temp, _, _ = fit_temperature_nll(
        mini_only_model.logits(X), np.array([c['truth'] - 1 for c in cal]),
        masks_for(cal, []))
    yamnet_rows = [dict(case_id=c['case_id'], truth=c['truth'],
                        surface=c['surface'],
                        pred=yamnet_family_proposal(
                            (c.get('shadow') or {}).get('top_labels')),
                        confidence=None, identity='UNKNOWN-identity',
                        allowed=list(range(1, 17)), strike_log={},
                        coverage=1.0, truth_struck=False,
                        empty_allowed=False,
                        excluded=bool(c.get('excluded')))
                   for c in cases]
    return dict(
        rules=rules_rows(cases, gate_thresholds, gate_temp, [], fx),
        laws_only=rules_rows(cases, gate_thresholds, gate_temp,
                             active_laws, fx),
        mini_only=predict_with_model(cases, mini_only_model, selected, [],
                                     temp),
        yamnet=yamnet_rows)
def admission_arms(*a): return _arms(*a)
def holdout_arms(*a): return _arms(*a)

def inseparable_count(cases, eligible_names):
    y = np.array([c['truth'] for c in cases])
    count = 0
    for fam in range(1, 17):
        best = 0.0
        for name in eligible_names:
            x = feature_matrix(cases, [name])[:, 0]
            best = max(best, auc(x, (y == fam).astype(int)),
                       1 - auc(x, (y == fam).astype(int)))
        if best < 0.70: count += 1
    return count

def admission_locks(rows1, rows2, arms2, inseparable, mono_rate):
    failures = []
    for label, rows in [('half1', rows1), ('half2', rows2)]:
        if story_score(rows) < 144:
            failures.append(f'admission {label} story {story_score(rows)}/256 <144')
        for fam, name in [(5, 'bark'), (12, 'bass')]:
            n = sum(1 for r in rows if r['truth'] == fam
                    and r['pred'] == fam)
            if n < 8: failures.append(f'admission {label} {name} {n}/16 <8')
        padded = sum(1 for r in rows if r['surface'] == 'padded-codec'
                     and r['pred'] == r['truth'])
        if padded < 40:
            failures.append(f'admission {label} padded {padded}/64 <40')
    if inseparable >= 7:
        failures.append(f'inseparable families {inseparable} >=7')
    if not (math.isfinite(mono_rate) and mono_rate >= 0.80):
        failures.append(f'balance monotonicity {mono_rate} <80%')
    hybrid2 = story_score(rows2)
    for arm, rows in arms2.items():
        if hybrid2 <= story_score(rows):
            failures.append(f'hybrid direction not shown vs {arm} on '
                            f'admission half2 ({hybrid2} vs '
                            f'{story_score(rows)})')
    return dict(pass_=not failures, failures=failures,
                **{'pass': not failures})

def ablation_report(prog, hold, rows, chosen, selected, active_laws):
    """Per-law inference-masking + per-channel-group drop-to-calibration-
    median (embedding group included). Worsening >=4 jurisdiction cases
    or the law/group is decoration and leaves (reported, no rescue)."""
    base_score = story_score(rows)
    per_law = {}
    for law_id in active_laws:
        masked = predict_with_model(hold, chosen['model'], selected,
                                    [l for l in active_laws if l != law_id],
                                    chosen['temperature'])
        jur = [i for i, c in enumerate(hold)
               if c['truth'] in LAWS[law_id]['jurisdiction']]
        worsening = int(sum(rows[i]['pred'] == rows[i]['truth'] for i in jur)
                        - sum(masked[i]['pred'] == masked[i]['truth']
                              for i in jur))
        per_law[law_id] = dict(worsening_jurisdiction_cases=worsening,
                               jurisdiction_n=len(jur),
                               decoration=worsening < 4)
    groups = {}
    for name in selected:
        groups.setdefault(POOL_BY_NAME[name]['group'], []).append(name)
    per_group = {}
    for group, names in groups.items():
        masked_cases = []
        for c in hold:
            copy = dict(c); copy['channels'] = dict(c['channels'])
            copy['shadow'] = dict(c.get('shadow') or {})
            copy['embedding_pcs'] = list(c.get('embedding_pcs') or [])
            for name in names:
                kind, key = POOL_BY_NAME[name]['source']
                if kind == 'body': copy['channels'][key] = float('nan')
                elif kind == 'shadow': copy['shadow'][key] = float('nan')
                elif kind == 'emb' and len(copy['embedding_pcs']) > key:
                    copy['embedding_pcs'][key] = float('nan')
                elif kind == 'surface': copy['surface_estimate'] = None
                elif kind == 'gate': copy['gate_scores'] = {}
                elif kind == 'meta': copy[key] = float('nan')
            masked_cases.append(copy)
        masked = predict_with_model(masked_cases, chosen['model'], selected,
                                    active_laws, chosen['temperature'])
        worsening = base_score - story_score(masked)
        per_group[group] = dict(worsening=worsening, channels=names,
                                decoration=worsening < 4)
    return dict(per_law=per_law, per_channel_group=per_group,
                pass_=all(not v['decoration'] for v in per_law.values())
                and all(not v['decoration'] for v in per_group.values()),
                **{'pass': all(not v['decoration'] for v in per_law.values())
                   and all(not v['decoration']
                           for v in per_group.values())})

def gain_padding_stability(prog, hold, rows, chosen, selected, active_laws,
                           registry, gate_thresholds, mu, comps):
    """+-6 dB and 2 s silence-append probes: transformed wavs through
    bundle + shadow (cached under probe splits), story proposal change
    <=5% of original non-UNKNOWN proposals."""
    prog.import_body(); base = prog.base
    changed = proposals = 0; detail = {}
    for probe, af in [('gain+6', 'volume=1.995'), ('gain-6', 'volume=0.501'),
                      ('pad2s', 'apad=pad_dur=2')]:
        run_dir = HERE / f'run-probe-{probe}'
        (run_dir / 'cases').mkdir(parents=True, exist_ok=True)
        base.RUN = str(run_dir)
        truths, jobs = [], []
        for c in hold:
            cid = c['case_id']
            case_dir = run_dir / 'cases' / cid
            case_dir.mkdir(parents=True, exist_ok=True)
            wav = case_dir / 'input.wav'
            if not wav.exists() or not (case_dir / f'{cid}-C-npc-rebuilt.wav').exists():
                src = HERE / 'run-holdout' / 'cases' / cid / 'input.wav'
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src),
                                '-af', af, str(wav)], check=True)
                jobs.append((cid, str(wav)))
            truths.append(dict(case_id=cid, family=c['truth'],
                               surface=c['surface'], shape=c['shape'],
                               replicate=c['replicate'],
                               duration_sec=c['duration_sec']
                               + (2 if probe == 'pad2s' else 0),
                               excluded=None))
        if jobs: base.run_bundle(jobs)
        cases = prog.collect_cases(f'probe-{probe}', run_dir, truths,
                                   registry, gate_thresholds)
        apply_embedding_pca(cases, mu, comps)
        probe_rows = predict_with_model(cases, chosen['model'], selected,
                                        active_laws, chosen['temperature'])
        n_changed = sum(1 for a, b in zip(rows, probe_rows)
                        if a['pred'] != UNKNOWN and a['pred'] != b['pred'])
        detail[probe] = n_changed
        changed += n_changed
        proposals += sum(1 for r in rows if r['pred'] != UNKNOWN)
    return dict(changed=changed, proposals=proposals, detail=detail,
                changed_fraction=changed / max(1, proposals))

def attribution(detail, law_stats, active_laws):
    margins = detail['margins']
    rows = []
    if abs(margins['laws_only']['margin']) <= 8 \
            and margins['mini_only']['margin'] > 8:
        rows.append('laws-only ~= hybrid > mini-only: laws carry, mini '
                    'unearned, bound mini out')
    if abs(margins['mini_only']['margin']) <= 8 \
            and margins['laws_only']['margin'] > 8:
        rows.append('mini-only ~= hybrid > laws-only: laws decoration/weak '
                    'witnesses, bound to Law A only or remove')
    if margins['laws_only']['margin'] > 8 \
            and margins['mini_only']['margin'] > 8:
        rows.append('hybrid > both arms (bars judged separately; if bars '
                    'fail, evidence insufficient at edges)')
    if margins['laws_only']['margin'] < 0 or margins['mini_only']['margin'] < 0:
        rows.append('hybrid < an arm: interaction defect, mechanism hunt '
                    'before new version')
    rows.append('strike/silence/truth-struck rates are in law_admission '
                'and holdout detail beside this attribution')
    return rows

def render_report_md(report):
    lines = ['# TinyTunes mini-AI hybrid programme report', '',
             f"Verdict: **{report.get('verdict')}**",
             f"Manifest: `{report.get('manifest_sha256')}`",
             f"Seed: {report.get('seed')} ({report.get('seed_provenance')})",
             f"Proof state: {report.get('proof_state')}; identity "
             f"{report.get('identity')}", '', '## Deviations / bounds']
    lines += [f"- {d}" for d in report.get('deviations_bounds', [])]
    if report.get('stop_reason'):
        lines += ['', '## STOP', report['stop_reason'],
                  'Holdout unspent.']
    if 'bars' in report:
        lines += ['', '## Bars']
        lines += [f"- {k}: {v}" for k, v in report['bars'].items()]
        lines += ['', '## Holdout detail',
                  '```json',
                  json.dumps(report['holdout'], indent=1, default=str),
                  '```', '', '## Attribution']
        lines += [f"- {a}" for a in report.get('attribution', [])]
    lines += ['', 'Full machine record: REPORT.json beside this file.']
    return '\n'.join(lines) + '\n'

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--seed', default=None)
    ap.add_argument('--approved-manifest-sha256', default=None)
    ap.add_argument('--run9-evidence', default=None)
    ap.add_argument('--ear-judgments', default=None)
    ap.add_argument('--resume', action='store_true', default=True)
    ap.add_argument('--no-resume', dest='resume', action='store_false')
    ap.add_argument('--shadow-worker', nargs=2, default=None,
                    help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    if args.shadow_worker:
        shadow_worker(*args.shadow_worker); return 0
    if not args.seed or not args.approved_manifest_sha256:
        print('STOP at manifest gate: owner-approved manifest hash + '
              'declared seed required. No draw made. Manifest hash: '
              + sha256_file(MANIFEST_PATH))
        return 2
    if args.ear_judgments and (HERE / 'EAR-SEALED.json').exists() \
            and (HERE / 'REPORT.json').exists():
        # Owner ear scoring after reveal: no redraw, no holdout rescore.
        report = load(HERE / 'REPORT.json')
        if report.get('verdict') == 'EAR_GATE':
            total = score_ear(args.ear_judgments)
            report['ear_total'] = total
            report['bars']['7_ear'] = total >= 13.0
            report['verdict'] = 'SCORED'
            dump(report, HERE / 'REPORT.json')
            (HERE / 'REPORT.md').write_text(render_report_md(report))
            print(f'ear total {total}/16; verdict SCORED')
            return 0
    return run(args)

if __name__ == '__main__':
    raise SystemExit(main())

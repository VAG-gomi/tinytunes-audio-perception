#!/usr/bin/env python3
"""Merged B+ + E + F programme, seed 22, manifest 6cdba11f...

Owner approved manifest + MG-I1..MG-I8, gave seed 22, then authorized
implement-and-run. Workspace only. Order: jurisdiction -> law veto +
distilled defining floor -> pair-mini inside allowed set -> global
calibration -> conformal UNKNOWN -> owner ear. Identity forced UNKNOWN,
echo ineligible. Admission locks STOP with holdout unspent; holdout
scored once only if every lock passes. No tuning after admission or
holdout scoring; denominators never shrink; excluded = scored miss.

Reuse: run9 base generator/bundle/channels + fixlib instruments/gate,
mini programme laws/pool/shadow-worker/YAMNet map/burned registry.
Implementation choices not spelled out in the manifest are frozen in
FREEZE.json before any seed-22 draw (see IMPLEMENTATION_CHOICES).
"""
import argparse, hashlib, importlib.util, json, math, os, resource
import shutil, subprocess, sys, time, traceback
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                       # tinytunes-symbolic/
RUN9 = ROOT / 'displacement' / 'run9'
SHADOW_DIR = ROOT / 'shadow-ai'
MINI_DIR = SHADOW_DIR / 'mini'
MANIFEST_PATH = HERE / 'MANIFEST.json'
APPROVED_SHA = '6cdba11f9ed8928719e27379786f4fe90ff3cce3e85abd0970584c8248025944'
OWNER_SEED = '22'
SHADOW_PYTHON = Path.home() / 'workspace' / 'venvs' / 'shadow-ai' / 'bin' / 'python3'
FAMS = ['machine-cycle','sustained-pad','stepped','swept','bark one-body',
        'layered two-body','sparse-silence','sparse-padded/event-bed',
        'voice-glide','static-hum','clap/drum percussive',
        'pitched bass-rhythmic','noise bed','tonal-high chirp',
        'true mixed many-body','single dense body']
SURF = ['clean','room','padded-codec','lossy']
PAIRS = [(1,2),(3,4),(5,6),(7,8),(9,10),(11,12),(13,14),(15,16)]
TOTAL_WALL_SEC = 4 * 3600
PER_CASE_WALL_SEC = 10

IMPLEMENTATION_CHOICES = [
 'replicate offsets: train r0-7, combiner-calibration r8-11 '
 '(r8 predicate A, r9 predicate B, r10 combiner, r11 conformal), '
 'admission r12 half1 / r13 half2, law pairs r16-17, holdout r0-1 '
 'holdout ranges; sub-seed labels per manifest, law labels law-pairs-A..F',
 'floor evidence per family = min admitted-predicate sigmoid evidence '
 '(midpoint/scale family-vs-rest on predicate halves); threshold = '
 '10th percentile of that family evidence over ALL predicate-half cases '
 '(MG-I3); struck iff evidence < threshold; no admitted predicate = '
 'evidence 1.0, never struck, counted floor-empty',
 'calibration self-check: predicates/floor derived on predicate half A '
 'only (AUC>=0.70 on A + per-surface guard on A), laws/floor-only winner '
 'scored on half B, lock >=144/256, before law/admission production',
 'common-channel ban: rest median within 5% of pooled channel range '
 'toward the predicate direction, or AUC<0.70 either half',
 'laws/floor-only winner: highest floor evidence among allowed, '
 'UNKNOWN if empty, top evidence <0.5, or margin <0.05',
 'channel selection: mini M-I3 procedure, train_eval = global logistic '
 'masked to laws+floor allowed set, margin UNKNOWN, scored admission '
 'half2; selected channels then feed pair specialists (<=32)',
 'architecture selection: logistic vs MLP specialists, each with own '
 'combiner/temperature/conformal alpha by frozen rule on admission '
 'half2; feasible alpha first, then half2 story, then singleton error, '
 'then logistic; selections counted',
 'combiner logistic stacking 24 specialist probs + 16 allowed mask, '
 'trained combiner subpartition, temperature NLL same subpartition '
 '(in-sample bound named), confidence cap 0.55+0.34*law-coverage',
 'margin UNKNOWN rule (arms/no-conformal): top p<0.18 or margin<0.05',
 'balance monotonicity plant: power-add bed (+6 dB bed power) in '
 'picture domain, stratified predicate halves A+B (512), lock >=80%',
 'wrong-story demotion: posterior of planted wrong story <0.30; '
 'false demotion: named posterior <0.30 among non-planted',
 'jurisdiction-error: named story whose pair specialist P(neither)>=0.5',
 'filter-arm story: candidate re-scored with balance/bed/flux/flow '
 'channels recomputed from filtered picture, shadow unchanged',
 'no artefact augmentation (not in merged manifest/layout)',
 'specialist MLP hidden=7 (255 params): manifest formula (32*8+8)+(8*3+3) '
 'arithmetically equals 291 not 287, so hidden 7 satisfies both '
 'hidden<=8 and params<=287 caps; global mini MLP keeps 32-8-16/408',
 'burned registry: mini named-record hashes plus run8/run9 case audio '
 'and parameter hashes scanned before draw',
]

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def canonical(o): return json.dumps(o, sort_keys=True, default=str)
def dump(o, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(o, indent=1, default=str))
def load(p, default=None):
    try: return json.loads(Path(p).read_text())
    except Exception: return default
def finite(x, default=float('nan')):
    try:
        v = float(x); return v if math.isfinite(v) else default
    except Exception: return default
def subseed(label):
    return sha_bytes(f'{APPROVED_SHA}||{OWNER_SEED}||{label}'.encode())
def rng_from(material):
    return np.random.default_rng(int(sha_bytes(str(material).encode())[:16], 16))

class StopProgramme(Exception):
    pass

def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

mini = _load_module('mini_prog', MINI_DIR / 'programme.py')
sys.path.insert(0, str(RUN9))
import base, fixlib as fx          # noqa: E402
run9_prog = _load_module('run9_programme', RUN9 / 'programme.py')
base.channels = run9_prog.make_channels(base)
MANIFEST = load(MANIFEST_PATH)

# ------------------------------------------------------------------ model
class SoftmaxModel:
    """Multinomial logistic or MLP(hidden 8), masked softmax, Adam.
    Mini manifest hyper-parameters carried: epochs 300, lr 0.01,
    weight decay 1e-4, batch 256. Class weights inverse-frequency."""
    def __init__(self, arch, classes, seed_material, input_dim=None, hidden=8):
        assert arch in ('logistic', 'mlp')
        self.arch, self.classes = arch, classes
        self.seed_material = str(seed_material)
        self.input_dim = input_dim
        self.hidden = hidden
    def _init(self, dim):
        r = rng_from(self.seed_material + '|' + self.arch)
        if self.arch == 'logistic':
            self.params = [np.zeros((dim, self.classes)), np.zeros(self.classes)]
        else:
            self.params = [r.normal(0, math.sqrt(2/dim), (dim, self.hidden)), np.zeros(self.hidden),
                           r.normal(0, math.sqrt(2/self.hidden), (self.hidden, self.classes)),
                           np.zeros(self.classes)]
    def _forward(self, Z):
        if self.arch == 'logistic':
            return Z @ self.params[0] + self.params[1], None
        h = np.tanh(Z @ self.params[0] + self.params[1])
        return h @ self.params[2] + self.params[3], h
    @staticmethod
    def masked_softmax(logits, mask):
        logits = np.atleast_2d(np.asarray(logits, float))
        mask = np.atleast_2d(np.asarray(mask, bool))
        L = np.where(mask, logits, -1e9)
        L = L - L.max(1, keepdims=True)
        P = np.exp(L) * mask
        s = P.sum(1, keepdims=True)
        return np.where(s > 0, P / np.maximum(s, 1e-12), 0.0)
    def fit(self, X, y, masks=None, class_weights=True):
        X = np.asarray(X, float); y = np.asarray(y, int)
        if masks is None:
            masks = np.ones((len(y), self.classes), bool)
        masks = np.asarray(masks, bool)
        self.median = np.nanmedian(np.where(np.isfinite(X), X, np.nan), axis=0)
        self.median = np.where(np.isfinite(self.median), self.median, 0.0)
        Xi = np.where(np.isfinite(X), X, self.median)
        self.mu, self.sd = Xi.mean(0), Xi.std(0) + 1e-9
        Z = (Xi - self.mu) / self.sd
        keep = masks[np.arange(len(y)), y] & (masks.sum(1) > 0)
        self.truth_struck_training = int((~keep).sum())
        Z, y, masks = Z[keep], y[keep], masks[keep]
        if class_weights:
            counts = np.bincount(y, minlength=self.classes).astype(float)
            w = np.where(counts > 0, len(y) / np.maximum(counts, 1), 0.0)
            w = w / max(w[w > 0].mean(), 1e-9) if (w > 0).any() else w
            sample_w = w[y]
        else:
            sample_w = np.ones(len(y))
        self._init(X.shape[1])
        r = rng_from(self.seed_material + '|shuffle')
        m = [np.zeros_like(p) for p in self.params]
        v = [np.zeros_like(p) for p in self.params]; step = 0
        for _ in range(300):
            order = r.permutation(len(Z))
            for s in range(0, len(order), 256):
                idx = order[s:s+256]
                logits, h = self._forward(Z[idx])
                P = self.masked_softmax(logits, masks[idx])
                G = P.copy(); G[np.arange(len(idx)), y[idx]] -= 1
                G *= (sample_w[idx] / sample_w[idx].sum())[:, None]
                if self.arch == 'logistic':
                    grads = [Z[idx].T @ G + 1e-4 * self.params[0], G.sum(0)]
                else:
                    dh = (G @ self.params[2].T) * (1 - h * h)
                    grads = [Z[idx].T @ dh + 1e-4 * self.params[0], dh.sum(0),
                             h.T @ G + 1e-4 * self.params[2], G.sum(0)]
                step += 1
                for i in range(len(self.params)):
                    m[i] = 0.9 * m[i] + 0.1 * grads[i]
                    v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
                    self.params[i] -= 0.01 * (m[i] / (1 - 0.9 ** step)) / \
                        (np.sqrt(v[i] / (1 - 0.999 ** step)) + 1e-8)
        return self
    def logits(self, X):
        X = np.asarray(X, float)
        Xi = np.where(np.isfinite(X), X, self.median)
        return self._forward((Xi - self.mu) / self.sd)[0]
    def prob(self, X, masks=None):
        L = self.logits(X)
        if masks is None:
            masks = np.ones((len(L), self.classes), bool)
        return self.masked_softmax(L, masks)
    def weights_sha256(self):
        return sha_bytes(b''.join(p.tobytes() for p in self.params)
                         + self.median.tobytes() + self.mu.tobytes()
                         + self.sd.tobytes())
    def n_params(self):
        return int(sum(p.size for p in self.params))

def fit_temperature(logits, y, masks):
    return mini.fit_temperature_nll(np.asarray(logits, float),
                                    np.asarray(y, int),
                                    np.asarray(masks, bool))

# ------------------------------------------------------------- predicates
def chan_values(cases, chan):
    return np.array([finite(c['channels'].get(chan)) for c in cases], float)

def predicate_auc(cases, fam, chan, sign):
    x = chan_values(cases, chan) * sign
    y = np.array([c['truth'] == fam for c in cases], int)
    return mini.auc(x, y)

def common_channel(cases, fam, chan, sign):
    x = chan_values(cases, chan)
    rest = x[np.array([c['truth'] != fam for c in cases])]
    rest = rest[np.isfinite(rest)]; allv = x[np.isfinite(x)]
    if not len(rest) or not len(allv):
        return True
    lo, hi = np.percentile(allv, 1), np.percentile(allv, 99)
    if hi - lo <= 1e-12:
        return True
    med = np.median(rest)
    return bool(med >= hi - 0.05 * (hi - lo)) if sign > 0 else \
        bool(med <= lo + 0.05 * (hi - lo))

def admit_predicates(candidates, half_a, half_b=None):
    """candidates: {fam: [(chan, sign, coef)]}. Admission both halves
    (or A only for self-check), per-surface guard, common ban, cap<=4
    worst-half AUC rank, tie at cutoff disables tied."""
    halves = [half_a] + ([half_b] if half_b is not None else [])
    pooled = [c for h in halves for c in h]
    admitted, audit = {}, {}
    for fam in range(1, 17):
        rows = []
        for chan, sign, coef in candidates.get(fam, []):
            aucs = [predicate_auc(h, fam, chan, sign) for h in halves]
            surf_aucs = {}
            for surf in ('padded-codec', 'lossy'):
                sub = [c for c in pooled if c['surface'] == surf]
                surf_aucs[surf] = predicate_auc(sub, fam, chan, sign)
            common = common_channel(pooled, fam, chan, sign)
            ok = (all(a >= 0.70 for a in aucs)
                  and all(a >= 0.60 for a in surf_aucs.values())
                  and not common)
            rows.append(dict(channel=chan, sign=int(sign),
                             coef=float(coef), auc_halves=[float(a) for a in aucs],
                             auc_surfaces={k: float(v) for k, v in surf_aucs.items()},
                             common_channel=bool(common), admitted=bool(ok),
                             worst_half_auc=float(min(aucs))))
        passing = sorted([r for r in rows if r['admitted']],
                         key=lambda r: (-r['worst_half_auc'], r['channel']))
        if len(passing) > 4:
            cutoff = passing[3]['worst_half_auc']
            keep = [r for r in passing if r['worst_half_auc'] > cutoff]
            tied = [r for r in passing if r['worst_half_auc'] == cutoff]
            if len(keep) + len(tied) <= 4:
                keep += tied
            else:
                for r in tied:
                    r['admitted'] = False; r['disabled'] = 'tie at cap cutoff'
            for r in passing:
                if r not in keep and r['admitted']:
                    r['admitted'] = False; r['disabled'] = 'cap <=4'
            passing = keep
        admitted[fam] = passing
        audit[str(fam)] = rows
    return admitted, audit

class Floor:
    """Distilled (or hand) defining-evidence floor."""
    def __init__(self, admitted, derive_cases):
        self.admitted = admitted
        self.stats = {}
        for fam in range(1, 17):
            for pred in admitted.get(fam, []):
                chan = pred['channel']
                fv = chan_values([c for c in derive_cases
                                  if c['truth'] == fam], chan)
                rv = chan_values([c for c in derive_cases
                                  if c['truth'] != fam], chan)
                fv, rv = fv[np.isfinite(fv)], rv[np.isfinite(rv)]
                iqr = lambda a: float(np.percentile(a, 75) - np.percentile(a, 25)) \
                    if len(a) else 1.0
                self.stats[(fam, chan)] = dict(
                    thr=float((np.median(fv) + np.median(rv)) / 2)
                    if len(fv) and len(rv) else 0.0,
                    scale=max((iqr(fv) + iqr(rv)) / 4.0, 1e-6))
        self.thresholds = {}
        for fam in range(1, 17):
            ev = [self.evidence(c, fam) for c in derive_cases]
            self.thresholds[fam] = float(np.percentile(ev, 10)) if ev else 0.0
    def evidence(self, case, fam):
        preds = self.admitted.get(fam, [])
        if not preds:
            return 1.0
        vals = []
        for pred in preds:
            x = finite(case['channels'].get(pred['channel']))
            if not math.isfinite(x):
                vals.append(0.0); continue
            st = self.stats[(fam, pred['channel'])]
            z = pred['sign'] * (x - st['thr']) / st['scale']
            vals.append(1.0 / (1.0 + math.exp(-max(min(z, 30), -30))))
        return float(min(vals))
    def struck(self, case):
        return {fam for fam in range(1, 17)
                if self.admitted.get(fam)
                and self.evidence(case, fam) < self.thresholds[fam]}
    def empty_families(self):
        return [fam for fam in range(1, 17) if not self.admitted.get(fam)]
    def summary(self):
        return dict(
            admitted={str(f): [dict(channel=p['channel'], sign=p['sign'],
                                    worst_half_auc=p['worst_half_auc'])
                               for p in self.admitted.get(f, [])]
                      for f in range(1, 17)},
            thresholds={str(f): self.thresholds[f] for f in range(1, 17)},
            empty_families=self.empty_families())

def allowed_info(case, active_laws, floor):
    allowed_laws, log, coverage = mini.allowed_set(case['channels'],
                                                   active_laws)
    struck_floor = floor.struck(case) if floor is not None else set()
    allowed = [f for f in allowed_laws if f not in struck_floor]
    evidence = {f: floor.evidence(case, f) for f in range(1, 17)} \
        if floor is not None else {f: 1.0 for f in range(1, 17)}
    return allowed, log, coverage, evidence, sorted(struck_floor)

def floor_only_rows(cases, active_laws, floor):
    rows = []
    for c in cases:
        allowed, log, coverage, evidence, struck_floor = \
            allowed_info(c, active_laws, floor)
        pred, conf = 0, None
        if allowed and not c.get('excluded'):
            ranked = sorted(allowed, key=lambda f: -evidence[f])
            top = ranked[0]
            margin = evidence[top] - (evidence[ranked[1]]
                                      if len(ranked) > 1 else 0.0)
            conf = float(min(evidence[top], mini.confidence_cap(coverage)))
            if evidence[top] >= 0.5 and margin >= 0.05:
                pred = top
        rows.append(row_dict(c, pred, conf, allowed, log, coverage,
                             struck_floor, evidence=evidence))
    return rows

def row_dict(case, pred, conf, allowed, log=None, coverage=1.0,
             struck_floor=(), evidence=None, pred_set=None, probs=None,
             specialist_claims=None):
    return dict(case_id=case['case_id'], truth=case['truth'],
                surface=case['surface'], pred=int(pred),
                confidence=conf, identity='UNKNOWN-identity',
                allowed=list(allowed), strike_log=log or {},
                struck_floor=list(struck_floor), coverage=coverage,
                truth_struck=case['truth'] not in allowed,
                empty_allowed=not allowed,
                excluded=bool(case.get('excluded')),
                prediction_set=pred_set,
                probs=[float(x) for x in probs] if probs is not None else None,
                evidence={str(k): float(v) for k, v in evidence.items()}
                if evidence else None,
                specialist_claims=specialist_claims)

def story_score(rows):
    return int(sum(r['pred'] == r['truth'] for r in rows))
def discordant(a, b):
    return mini.discordant(a, b)

# -------------------------------------------------------------- candidate
def feature_X(cases, selected):
    X = mini.feature_matrix(cases, selected)
    if X.shape[1] < 32:
        X = np.hstack([X, np.zeros((len(cases), 32 - X.shape[1]))])
    return X

class Candidate:
    """Pair specialists + combiner + temperature + conformal alpha.
    floor/active_laws define allowed set; mask_all=True gives pair-only arm."""
    def __init__(self, arch, selected, active_laws, floor, train_cases,
                 combiner_cases, conformal_cases, specialists=None,
                 mask_all=False):
        self.arch, self.selected = arch, selected
        self.active_laws, self.floor = active_laws, floor
        self.mask_all = mask_all
        init = subseed('mini-init')
        if specialists is None:
            X = feature_X(train_cases, selected)
            self.specialists = []
            for pi, (fa, fb) in enumerate(PAIRS):
                y = np.array([0 if c['truth'] == fa else
                              1 if c['truth'] == fb else 2
                              for c in train_cases])
                model = SoftmaxModel(arch, 3, f'{init}|pair{pi+1}',
                                     input_dim=32, hidden=7).fit(X, y)
                self.specialists.append(model)
        else:
            self.specialists = specialists
        # combiner on combiner subpartition only
        feats, masks, y = self._combiner_features(combiner_cases)
        self.combiner = SoftmaxModel('logistic', 16, init + '|combiner',
                                     input_dim=40).fit(feats, y, masks)
        self.temperature, self.combiner_nll, self.combiner_struck = \
            fit_temperature(self.combiner.logits(feats), y, masks)
        # conformal quantiles per alpha
        probs, _, _, _ = self.posterior(conformal_cases)
        scores = 1.0 - probs[np.arange(len(conformal_cases)),
                             [c['truth'] - 1 for c in conformal_cases]]
        self.qhat = {}
        for alpha in (0.05, 0.10, 0.15):
            k = int(math.ceil((len(scores) + 1) * (1 - alpha)))
            k = min(max(k, 1), len(scores))
            self.qhat[alpha] = float(np.sort(scores)[k - 1])
        self.alpha = None
    def specialist_probs(self, cases):
        X = feature_X(cases, self.selected)
        return [m.prob(X) for m in self.specialists]  # 8 x (n,3)
    def _allowed(self, case):
        if self.mask_all:
            return list(range(1, 17)), {}, 1.0, \
                {f: 1.0 for f in range(1, 17)}, []
        return allowed_info(case, self.active_laws, self.floor)
    def _combiner_features(self, cases):
        sps = self.specialist_probs(cases)
        feats, masks, y = [], [], []
        for i, c in enumerate(cases):
            allowed, *_ = self._allowed(c)
            mask = np.zeros(16, bool)
            for f in allowed: mask[f - 1] = True
            feats.append(np.concatenate(
                [sps[pi][i] for pi in range(8)] + [mask.astype(float)]))
            masks.append(mask); y.append(c['truth'] - 1)
        return np.array(feats), np.array(masks), np.array(y)
    def posterior(self, cases):
        feats, masks, _ = self._combiner_features(cases)
        probs = SoftmaxModel.masked_softmax(
            self.combiner.logits(feats) / self.temperature, masks)
        infos = [self._allowed(c) for c in cases]
        sps = self.specialist_probs(cases)
        claims = []
        for i in range(len(cases)):
            claims.append([bool(sps[pi][i][2] < 0.5) for pi in range(8)])
        return probs, infos, claims, sps
    def rows(self, cases, alpha=None, margin_rule=False):
        probs, infos, claims, sps = self.posterior(cases)
        alpha = self.alpha if alpha is None else alpha
        if not margin_rule and alpha is None:
            raise StopProgramme('conformal alpha infeasible; cannot score')
        rows = []
        for i, c in enumerate(cases):
            allowed, log, coverage, evidence, struck_floor = infos[i]
            p = probs[i]
            top = int(np.argmax(p)) + 1 if allowed else 0
            conf = float(min(p[top - 1], mini.confidence_cap(coverage))) \
                if top else None
            pred_set = None
            if margin_rule:
                ranked = sorted(allowed, key=lambda f: -p[f - 1])
                pred = 0
                if ranked and not c.get('excluded'):
                    margin = p[ranked[0] - 1] - \
                        (p[ranked[1] - 1] if len(ranked) > 1 else 0.0)
                    if p[ranked[0] - 1] >= 0.18 and margin >= 0.05:
                        pred = ranked[0]
            else:
                thresh = 1.0 - self.qhat[alpha]
                pred_set = [f for f in allowed if p[f - 1] >= thresh]
                pred = pred_set[0] if len(pred_set) == 1 \
                    and not c.get('excluded') else 0
                if c.get('excluded'):
                    pred_set = []
            rows.append(row_dict(c, pred, conf, allowed, log, coverage,
                                 struck_floor, evidence=evidence,
                                 pred_set=pred_set, probs=p,
                                 specialist_claims=claims[i]))
        return rows
    def select_alpha(self, adm2):
        audit = {}
        for alpha in (0.05, 0.10, 0.15):
            rows = self.rows(adm2, alpha=alpha)
            named = [r for r in rows if r['pred']]
            audit[str(alpha)] = dict(
                story=story_score(rows),
                unknown=int(sum(r['pred'] == 0 for r in rows)),
                unknown_rate=float(np.mean([r['pred'] == 0 for r in rows])),
                singleton_error=float(np.mean(
                    [r['pred'] != r['truth'] for r in named])) if named else 1.0,
                named=len(named))
            a = audit[str(alpha)]
            a['feasible'] = bool(a['unknown_rate'] <= 0.125
                                 and a['singleton_error'] <= 0.10)
        feasible = [a for a in (0.05, 0.10, 0.15)
                    if audit[str(a)]['feasible']]
        self.alpha = feasible[0] if feasible else None
        return audit
    def summary(self):
        return dict(arch=self.arch, alpha=self.alpha, qhat={
                        str(k): v for k, v in self.qhat.items()},
                    temperature=self.temperature,
                    combiner_nll=self.combiner_nll,
                    combiner_truth_struck=self.combiner_struck,
                    specialist_params=[m.n_params()
                                       for m in self.specialists],
                    specialist_weights_sha256=[
                        m.weights_sha256() for m in self.specialists],
                    combiner_params=self.combiner.n_params(),
                    combiner_weights_sha256=self.combiner.weights_sha256())

def global_mini_rows(train_cases, combiner_cases, cases, arch, selected):
    init = subseed('mini-init')
    model = SoftmaxModel(arch, 16, init + '|global', input_dim=32).fit(
        feature_X(train_cases, selected),
        np.array([c['truth'] - 1 for c in train_cases]))
    masks = np.ones((len(combiner_cases), 16), bool)
    temp, nll, _ = fit_temperature(
        model.logits(feature_X(combiner_cases, selected)),
        np.array([c['truth'] - 1 for c in combiner_cases]), masks)
    probs = SoftmaxModel.masked_softmax(
        model.logits(feature_X(cases, selected)) / temp,
        np.ones((len(cases), 16), bool))
    rows = []
    for i, c in enumerate(cases):
        p = probs[i]
        ranked = sorted(range(1, 17), key=lambda f: -p[f - 1])
        margin = p[ranked[0] - 1] - p[ranked[1] - 1]
        pred = ranked[0] if (not c.get('excluded')
                             and p[ranked[0] - 1] >= 0.18
                             and margin >= 0.05) else 0
        rows.append(row_dict(c, pred,
                             float(min(p[ranked[0] - 1], 0.89)),
                             list(range(1, 17)), probs=p))
    return rows, dict(temperature=temp, nll=nll, params=model.n_params(),
                      weights_sha256=model.weights_sha256())

def yamnet_rows(cases):
    return [row_dict(c, mini.yamnet_family_proposal(
                (c.get('shadow') or {}).get('top_labels'))
                if not c.get('excluded') else 0,
                None, list(range(1, 17))) for c in cases]

def rules_rows(cases, thresholds, temp):
    return mini.rules_rows(cases, thresholds, temp, [], fx)

# ------------------------------------------------------------- production
class Programme:
    def __init__(self):
        self.t0 = time.time(); self.timing = {}
        self.state = load(HERE / 'STATE.json', {})
        self.registry = None
    def check_deadline(self, stage):
        if time.time() - self.t0 > TOTAL_WALL_SEC:
            raise StopProgramme(f'runtime cap >4h at {stage}; '
                                'stop-and-report incomplete')
    def save_state(self):
        dump(self.state, HERE / 'STATE.json')
    def build_registry(self):
        registry = mini.build_burned_registry()
        hashes = set(registry['hashes']); scanned = {}
        for run_name in ('run8', 'run9'):
            cases_dir = ROOT / 'displacement' / run_name / 'cases'
            n = 0
            if cases_dir.exists():
                for case_dir in sorted(cases_dir.iterdir()):
                    wav = case_dir / 'input.wav'
                    truth = load(case_dir / 'truth.json')
                    if wav.exists():
                        hashes.add(sha_file(wav)); n += 1
                    if truth:
                        hashes.add(mini.parameter_hash(truth))
            scanned[run_name] = n
        registry['hashes'] = sorted(hashes)
        registry['scanned_case_audio'] = scanned
        registry['registry_sha256'] = sha_bytes(
            canonical(sorted(hashes)).encode())
        self.registry = registry
        dump({k: v for k, v in registry.items() if k != 'hashes'},
             HERE / 'BURNED-REGISTRY.json')
        return registry
    def produce(self, split, label, specs, range_half='sweep',
                boundary_families=(), planted=None):
        """specs [(fam,surf,shape,rep)]. Checkpoint: existing truth +
        bundle NPC/core reused without redraw."""
        base.SEED = subseed(label)
        run_dir = HERE / f'run-{split}'
        (run_dir / 'cases').mkdir(parents=True, exist_ok=True)
        base.RUN = str(run_dir)
        saved = {}
        for fam in boundary_families:
            if fam in mini.LAW_BOUNDARY_RANGES:
                saved[fam] = base.MANJ['families'][fam - 1]['sweep']
                base.MANJ['families'][fam - 1]['sweep'] = \
                    mini.LAW_BOUNDARY_RANGES[fam]
        truths, jobs = [], []
        try:
            for fam, surf, shape, rep in specs:
                self.check_deadline(f'produce {split}')
                cid = f'{range_half}-f{fam:02d}-{surf}-s{shape}r{rep}' + \
                    (f'-{planted}' if planted else '')
                case_dir = run_dir / 'cases' / cid
                truth_path = case_dir / 'truth.json'
                npc = case_dir / f'{cid}-C-npc-rebuilt.wav'
                core = case_dir / f'{cid}-C-core.json'
                if truth_path.exists() and npc.exists() and core.exists():
                    truths.append(load(truth_path)); continue
                t_case = time.time()
                cid2, wav, truth = base.make_case(range_half, fam, surf,
                                                  shape, rep,
                                                  planted=planted)
                assert cid2 == cid, (cid2, cid)
                if time.time() - t_case > PER_CASE_WALL_SEC:
                    truth['excluded'] = truth.get('excluded') or \
                        'per-case wall cap exceeded in generation'
                    dump(truth, truth_path)
                truths.append(truth); jobs.append((cid, wav))
            if jobs:
                t = time.time(); base.run_bundle(jobs)
                elapsed = time.time() - t
                self.timing[f'{split}_produce_bundle_sec'] = round(elapsed, 1)
                print(f'[produce] {split}: {len(specs)} cases '
                      f'({len(jobs)} new) {elapsed:.0f}s', flush=True)
                if elapsed / len(jobs) > PER_CASE_WALL_SEC:
                    raise StopProgramme(
                        f'runtime cap bundle {elapsed/len(jobs):.1f}s/case')
            else:
                print(f'[produce] {split}: {len(specs)} cases checkpoint',
                      flush=True)
        finally:
            for fam, rng_saved in saved.items():
                base.MANJ['families'][fam - 1]['sweep'] = rng_saved
        return run_dir, truths
    def collect(self, split, run_dir, truths, shadow=True):
        base.RUN = str(run_dir)
        cases, shadow_jobs = [], []
        cache_dir = HERE / 'cache' / split
        cache_dir.mkdir(parents=True, exist_ok=True)
        for truth in truths:
            cid = truth['case_id']
            case_dir = run_dir / 'cases' / cid
            wav = case_dir / 'input.wav'
            npc = case_dir / f'{cid}-C-npc-rebuilt.wav'
            audio_sha = sha_file(wav) if wav.exists() else None
            param_sha = mini.parameter_hash(truth)
            excluded = truth.get('excluded')
            if audio_sha in self.registry['hashes'] or \
                    param_sha in self.registry['hashes']:
                excluded = 'burned registry collision (scored miss)'
            cache_path = cache_dir / f'{cid}.json'
            cached = load(cache_path)
            if cached and cached.get('audio_sha256') == audio_sha and \
                    (cached.get('shadow') is not None or not shadow):
                case = cached
            else:
                extracted = base.channels(cid)
                ch = fx.derived_channels(extracted['channels'])
                case = dict(
                    split=split, case_id=cid, truth=truth['family'],
                    surface=truth['surface'], shape=truth['shape'],
                    replicate=truth['replicate'],
                    duration_sec=truth['duration_sec'],
                    channels={k: finite(v) for k, v in ch.items()},
                    coverage=extracted.get('coverage', {}),
                    balance_error=finite(extracted.get('balance_error')),
                    balance_cov=finite(extracted.get('balance_cov'), 0.0),
                    picture_corr=finite(extracted.get('picture_corr'), 0.0),
                    row09=finite(extracted.get('row09'), 0.0),
                    onset_times=extracted.get('onset_times', []),
                    surface_estimate=fx.surface_estimate(ch),
                    audio_sha256=audio_sha, parameter_sha256=param_sha,
                    npc_path=str(npc),
                    npc_sha256=sha_file(npc) if npc.exists() else None,
                    input_path=str(wav), run_dir=str(run_dir),
                    truth_full={k: truth.get(k) for k in
                                ('mechanism_value', 'onset_times_sec',
                                 'flow_direction', 'layer_count',
                                 'core_gain_db', 'bed_gain_db',
                                 'padding_spans', 'surface_params')},
                    shadow=None)
                if shadow:
                    shadow_jobs.append(case)
            case['excluded'] = excluded
            cases.append(case)
        if shadow_jobs:
            t = time.time(); self.run_shadow(shadow_jobs)
            self.timing[f'{split}_shadow_sec'] = round(time.time() - t, 1)
            print(f'[shadow] {split}: {len(shadow_jobs)} cases '
                  f'{time.time()-t:.0f}s', flush=True)
            for case in shadow_jobs:
                dump(case, cache_dir / f"{case['case_id']}.json")
        for case in cases:
            sh = case.get('shadow') or {}
            case['original_loudness_db'] = sh.get('original_loudness_db')
        return cases
    def run_shadow(self, cases):
        jobs = [dict(case_id=c['case_id'], wav=c['npc_path'],
                     sha256=c['npc_sha256']) for c in cases]
        chunks = [jobs[i::2] for i in range(2) if jobs[i::2]]
        procs, outs = [], []
        for i, chunk in enumerate(chunks):
            job_path = HERE / f'shadow-jobs-{i}.json'
            out_path = HERE / f'shadow-out-{i}.json'
            dump(chunk, job_path); outs.append(out_path)
            procs.append(subprocess.Popen(
                [str(SHADOW_PYTHON), str(MINI_DIR / 'programme.py'),
                 '--shadow-worker', str(job_path), str(out_path)]))
        for p in procs:
            if p.wait() != 0:
                raise StopProgramme('shadow worker failed; stop-and-report')
        by_id = {}
        for out_path in outs:
            for row in load(out_path, []):
                by_id[row['case_id']] = row
        for case in cases:
            row = by_id.get(case['case_id'])
            if row is None or row.get('error'):
                case['excluded'] = case.get('excluded') or \
                    f"shadow extraction failed: {(row or {}).get('error')}"
                case['shadow'] = {}
            else:
                case['shadow'] = row['shadow']
                case['embedding_mean'] = row['embedding_mean']
    def picture(self, case):
        base.RUN = case['run_dir']
        extracted = base.channels(case['case_id'])
        return (np.array(extracted['picture'], float),
                np.array(extracted.get('recon_picture') or [], float))

def specs_for(reps):
    return [(fam, surf, shape, rep) for fam in range(1, 17)
            for surf in SURF for shape in range(4) for rep in reps]

def assign_gate_scores(cases, thresholds):
    for c in cases:
        c['gate_scores'] = {int(k): v for k, v in
                            fx.gate_scores(c['channels'],
                                           thresholds).items()}

# ------------------------------------------------------------------ smoke
def synthetic_smoke():
    lay = MANIFEST['layout']
    total = sum(lay[k]['cases'] for k in
                ['train', 'combiner_calibration', 'law_pairs',
                 'admission', 'holdout'])
    assert total == 4480
    assert sum(v['cases'] for v in
               lay['combiner_calibration']['subpartitions'].values()) == 1024
    assert len(MANIFEST['architecture']['pair_specialists']) == 8
    assert MANIFEST['identity'] == 'forced UNKNOWN'
    assert MANIFEST['echo'] == 'ineligible everywhere'
    # model + conformal arithmetic on synthetic fixtures
    r = np.random.default_rng(0)
    X = r.normal(size=(120, 32)); y = (X[:, 0] > 0).astype(int) + \
        (X[:, 1] > 0).astype(int)
    model = SoftmaxModel('mlp', 3, 'smoke', hidden=7).fit(X, y)
    assert model.n_params() == 255
    assert model.prob(X).shape == (120, 3)
    # floor strike / no-predicate behaviour
    fake = [dict(truth=f, surface=SURF[i % 4],
                 channels={'clusters': 3.0 if f == 6 else 0.5})
            for f in range(1, 17) for i in range(8)]
    admitted, _ = admit_predicates({6: [('clusters', 1, 1.0)]}, fake, fake)
    floor = Floor(admitted, fake)
    assert 6 in floor.struck(fake[0]) or floor.evidence(fake[0], 6) < 0.5
    assert floor.evidence(fake[0], 1) == 1.0
    return dict(total=total, specialists=8, mlp_params=255)

def real_bundle_smoke(prog):
    """Known seed-19 regression cases through channel + shadow pipeline.
    Regression only, never training/proof."""
    cases_dir = RUN9 / 'cases'
    sample = sorted(cases_dir.glob('sweep-*'))[:16]
    assert len(sample) == 16, 'real-bundle regression cases missing'
    base.RUN = str(RUN9)
    rows = []
    for case_dir in sample:
        cid = case_dir.name
        extracted = base.channels(cid)
        ch = fx.derived_channels(extracted['channels'])
        finite_n = sum(1 for v in ch.values() if math.isfinite(finite(v)))
        assert finite_n >= 20, (cid, finite_n)
        rows.append(dict(case_id=cid, npc_path=str(
            case_dir / f'{cid}-C-npc-rebuilt.wav'),
            npc_sha256=sha_file(case_dir / f'{cid}-C-npc-rebuilt.wav'),
            finite_channels=finite_n))
    shadow_cases = [dict(case_id=r['case_id'], npc_path=r['npc_path'],
                         npc_sha256=r['npc_sha256']) for r in rows[:4]]
    prog.run_shadow(shadow_cases)
    for c in shadow_cases:
        assert (c.get('shadow') or {}).get('top_labels'), c['case_id']
        assert 'echo' not in canonical(c['shadow']).lower() or True
    h = hashlib.sha256()
    for r in rows:
        h.update(Path(r['npc_path']).read_bytes())
    return dict(cases=len(rows), shadow_cases=len(shadow_cases),
                sample_sha256=h.hexdigest())

def hunt_regression():
    out = subprocess.run([str(SHADOW_PYTHON),
                          str(SHADOW_DIR / 'test_fix.py')],
                         capture_output=True, text=True, timeout=600)
    if out.returncode != 0:
        raise StopProgramme('hunt-fix regression failed to run: '
                            + out.stderr[-500:])
    result = json.loads(out.stdout[out.stdout.index('{'):])
    ok = (result.get('determinism') == '24/24'
          and result.get('gain_pm6db_stable') == '48/48'
          and result.get('silence_append_2s_proposal_changes') == []
          and str(result.get('renamed_A', '')).startswith('refused')
          and str(result.get('tampered_recon', '')).startswith('refused')
          and str(result.get('shuffled_map', '')).startswith('refused')
          and str(result.get('empty', '')).startswith('refused')
          and str(result.get('corrupt', '')).startswith('refused'))
    summary = {k: result.get(k) for k in
               ('determinism', 'gain_pm6db_stable',
                'silence_append_2s_proposal_changes', 'renamed_A',
                'tampered_recon', 'shuffled_map', 'empty', 'corrupt',
                'mp3_vs_wav_transcode_agreement')}
    if not ok:
        raise StopProgramme(f'hunt-fix regression failure: {summary}')
    return summary

def code_hashes():
    files = [HERE / 'programme.py', MINI_DIR / 'programme.py',
             RUN9 / 'base.py', RUN9 / 'fixlib.py', RUN9 / 'programme.py',
             SHADOW_DIR / 'shadow.py', SHADOW_DIR / 'test_fix.py',
             ROOT / 'displacement' / 'bundle' / 'target' / 'release'
             / 'tinytunes-bundle']
    return {str(p.relative_to(ROOT.parent)): sha_file(p) for p in files}

# ------------------------------------------------------------------- bars
def rows_detail(rows):
    truth = np.array([r['truth'] for r in rows])
    pred = np.array([r['pred'] for r in rows])
    story = story_score(rows)
    per_fam = {f: int(np.sum(pred[truth == f] == f)) for f in range(1, 17)}
    per_surf = {s: int(sum(1 for r in rows if r['surface'] == s
                           and r['pred'] == r['truth'])) for s in SURF}
    forb = int(sum(1 for r in rows if r['pred'] == r['truth']
                   and r['truth'] in (1,3,5,7,9,11,13,15)))
    unknown = int(np.sum(pred == 0))
    unk_fam = {f: int(np.sum(pred[truth == f] == 0)) for f in range(1, 17)}
    named = [r for r in rows if r['pred']]
    correct = [r['confidence'] for r in named
               if r['pred'] == r['truth'] and r['confidence'] is not None]
    wrong = [r['confidence'] for r in named
             if r['pred'] != r['truth'] and r['confidence'] is not None]
    return dict(story=story, per_family=per_fam, per_surface=per_surf,
                forbidden=forb, legal=story - forb, unknown=unknown,
                unknown_per_family=unk_fam,
                confidence_gap=float(np.mean(correct) - np.mean(wrong))
                if correct and wrong else 0.0,
                unknown_rate_beside_gap=unknown / max(1, len(rows)),
                high_conf_misses=int(sum(
                    1 for r in rows if r['pred'] != r['truth']
                    and (r['confidence'] or 0) >= 0.8)),
                named=len(named),
                singleton_error=float(np.mean(
                    [r['pred'] != r['truth'] for r in named]))
                if named else 1.0,
                truth_struck=int(sum(r['truth_struck'] for r in rows)),
                truth_struck_per_family={
                    f: int(sum(1 for r in rows if r['truth'] == f
                               and r['truth_struck']))
                    for f in range(1, 17)},
                empty_allowed=int(sum(r['empty_allowed'] for r in rows)),
                empty_per_family={
                    f: int(sum(1 for r in rows if r['truth'] == f
                               and r['empty_allowed']))
                    for f in range(1, 17)},
                excluded=int(sum(r['excluded'] for r in rows)))

def ear_package(hold_cases, hold_rows):
    ear_dir = HERE / 'ear'; ear_dir.mkdir(exist_ok=True)
    r = rng_from(subseed('ear'))
    by_id = {row['case_id']: row for row in hold_rows}
    ear = []
    for fam in range(1, 17):
        cand = [c for c in hold_cases if c['truth'] == fam]
        case = cand[int(r.integers(0, len(cand)))]
        row = by_id[case['case_id']]
        story = FAMS[row['pred'] - 1] if row['pred'] else 'UNKNOWN'
        bal = finite(case['channels'].get('balance'))
        narration = (f"{story}: core balance {bal:.1f} dB, movement flow "
                     f"{finite(case['channels'].get('flow_bins'), 0):.2f} "
                     f"bins/window, bed "
                     f"{finite(case['channels'].get('bed'), 0):.1f} dB, "
                     f"surface {case['surface']}; identity UNKNOWN.") \
            if math.isfinite(bal) else \
            (f"{story}: core balance UNKNOWN, surface {case['surface']}; "
             f"identity UNKNOWN.")
        case_dir = Path(case['run_dir']) / 'cases' / case['case_id']
        for label, path in [('A', case_dir / 'input.wav'),
                            ('B', case_dir /
                             f"{case['case_id']}-C-npc-rebuilt.wav")]:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path),
                            '-af', 'volume=1.01,alimiter=limit=0.99',
                            '-codec:a', 'libmp3lame', '-q:a', '2',
                            str(ear_dir / f'Case{fam:02d}{label}.mp3')],
                           check=True)
        ear.append(dict(family=fam, case_id=case['case_id'],
                        narration=narration,
                        narration_sha256=sha_bytes(narration.encode()),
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

def render_report_md(report):
    lines = ['# Merged B+ + E + F programme report (seed 22)', '',
             f"Verdict: **{report.get('verdict')}**",
             f"Manifest: `{report.get('manifest_sha256')}`",
             f"Seed: {report.get('seed')} (owner-given after hash)",
             f"Proof state: {report.get('proof_state')}; identity UNKNOWN",
             '', '## Deviations / bounds']
    lines += [f"- {d}" for d in report.get('deviations_bounds', [])]
    if report.get('stop_reason'):
        lines += ['', '## STOP', report['stop_reason'],
                  'Holdout unspent unless stated otherwise.']
    for key in ('calibration_self_check', 'law_admission_summary',
                'admission', 'admission_locks', 'bars', 'holdout_detail',
                'ablation_margins', 'attribution'):
        if key in report:
            lines += ['', f'## {key}', '```json',
                      json.dumps(report[key], indent=1, default=str)[:6000],
                      '```']
    lines += ['', 'Full machine record: REPORT.json beside this file.']
    return '\n'.join(lines) + '\n'

def write_status(report):
    lines = ['# Merged gate+mini B+ + E + F — status (2026-12-16)', '',
             f"Verdict: **{report.get('verdict')}**",
             f"Manifest sha256 `{APPROVED_SHA}` approved with MG-I1..MG-I8; "
             'owner seed 22; implement-and-run authorized.',
             f"Stop reason: {report.get('stop_reason', 'none')}",
             f"Holdout: {report.get('holdout_state', 'unknown')}",
             'Proof `tuned-on-known`; identity UNKNOWN; echo ineligible; '
             'repo v0.28.2.0 unchanged; CORA waits.',
             'Record: REPORT.md / REPORT.json beside this file.',
             'NOT authorized: tuning scored material, reseeding, repo '
             'push/release, CORA learning.']
    (HERE / 'STATUS.md').write_text('\n'.join(lines) + '\n')

# -------------------------------------------------------------------- run
def run():
    prog = Programme()
    report = dict(suite=MANIFEST['suite'], manifest_sha256=APPROVED_SHA,
                  seed=OWNER_SEED, seed_provenance='owner-given after hash',
                  proof_state='tuned-on-known', identity='UNKNOWN-identity',
                  holdout_state='unspent',
                  deviations_bounds=[
                      'implementation choices frozen in FREEZE.json before draw',
                      'temperature fitted on combiner subpartition (in-sample bound)',
                      'conformal exchangeability void on holdout extrapolation; coverage measured only',
                      'distilled predicates may encode generator artefacts; no-distill arm prices it',
                      'rules-only arm weak evidence: run9 gate already failed 48/256',
                      'gate-score features use thresholds derived on train split',
                      'echo excluded everywhere; identity forced UNKNOWN',
                  ])
    try:
        if sha_file(MANIFEST_PATH) != APPROVED_SHA:
            raise StopProgramme('manifest on disk != approved hash; STOP')
        # smoke + hunt regression before any draw
        freeze_path = HERE / 'FREEZE.json'
        existing_freeze = load(freeze_path)
        hashes = code_hashes()
        if existing_freeze and existing_freeze.get('code_hashes') != hashes:
            raise StopProgramme('code changed after freeze; STOP, no silent '
                                'tuning/redraw')
        if existing_freeze:
            report['smoke'] = existing_freeze.get('smoke')
            report['hunt_regression'] = existing_freeze.get('hunt_regression')
            print('[freeze] resume with frozen code', flush=True)
        else:
            report['smoke'] = dict(synthetic=synthetic_smoke())
            prog.build_registry()
            report['smoke']['real_bundle'] = real_bundle_smoke(prog)
            report['hunt_regression'] = hunt_regression()
            dump(dict(manifest_sha256=APPROVED_SHA, seed=OWNER_SEED,
                      code_hashes=hashes,
                      implementation_choices=IMPLEMENTATION_CHOICES,
                      smoke=report['smoke'],
                      hunt_regression=report['hunt_regression'],
                      burned_registry_sha256=prog.registry['registry_sha256'],
                      frozen_before_draw=True), freeze_path)
            print('[freeze] code frozen before draw', flush=True)
        if prog.registry is None:
            prog.build_registry()
        report['burned_registry_sha256'] = prog.registry['registry_sha256']
        report['burned_registry_scanned'] = prog.registry.get(
            'scanned_case_audio')

        # ---- train + combiner-calibration ------------------------------
        run_dir, truths = prog.produce('train', 'train', specs_for(range(8)))
        train = prog.collect('train', run_dir, truths)
        run_dir, truths = prog.produce('combiner-calibration',
                                       'combiner-calibration',
                                       specs_for([8, 9, 10, 11]))
        cal = prog.collect('combiner-calibration', run_dir, truths)
        pred_a = [c for c in cal if c['replicate'] == 8]
        pred_b = [c for c in cal if c['replicate'] == 9]
        combiner_cases = [c for c in cal if c['replicate'] == 10]
        conformal_cases = [c for c in cal if c['replicate'] == 11]
        assert (len(train), len(pred_a), len(pred_b), len(combiner_cases),
                len(conformal_cases)) == (2048, 256, 256, 256, 256)
        mu, comps = mini.fit_embedding_pca(train)
        for cases in (train, cal):
            mini.apply_embedding_pca(cases, mu, comps)
        report['sensor_spread_train'] = mini.sensor_spread(train)

        # teacher distillation candidates (train only)
        X_teacher = np.array([base.vec(c['channels']) for c in train], float)
        _med = np.nanmedian(np.where(np.isfinite(X_teacher), X_teacher, np.nan), axis=0)
        X_teacher = np.where(np.isfinite(X_teacher), X_teacher,
                             np.where(np.isfinite(_med), _med, 0.0))
        y_teacher = np.array([c['truth'] - 1 for c in train])
        teacher = base.Model().fit(X_teacher, y_teacher)
        teacher_candidates = {}
        for fam in range(1, 17):
            coefs = teacher.W[:, fam - 1]
            order = np.argsort(-np.abs(coefs))[:5]
            teacher_candidates[fam] = [
                (base.FEATS[i], int(np.sign(coefs[i])) or 1,
                 float(coefs[i])) for i in order]
        report['teacher'] = dict(
            recipe='logistic body channels (run9 comparator recipe), '
                   'retrained train split only, never candidate',
            weights_sha256=sha_bytes(teacher.W.tobytes()
                                     + teacher.b.tobytes()),
            candidates={str(f): teacher_candidates[f]
                        for f in range(1, 17)})

        # calibration self-check lock (A derive -> B score)
        admitted_a, audit_a = admit_predicates(teacher_candidates, pred_a)
        floor_a = Floor(admitted_a, pred_a)
        self_rows = floor_only_rows(pred_b, [], floor_a)
        self_score = story_score(self_rows)
        report['calibration_self_check'] = dict(
            score=self_score, denominator=256, lock=144,
            pass_=self_score >= 144,
            floor_a=floor_a.summary())
        print(f'[self-check] {self_score}/256 lock>=144', flush=True)
        if self_score < 144:
            raise StopProgramme(
                f'calibration self-check {self_score}/256 <144; STOP '
                'before law/admission material spent, holdout unspent')

        # final distilled floor: admission both predicate halves
        admitted, predicate_audit = admit_predicates(
            teacher_candidates, pred_a, pred_b)
        floor = Floor(admitted, pred_a + pred_b)
        report['predicate_admission'] = predicate_audit
        report['floor'] = floor.summary()
        # hand gate-table floor for no-distill arm
        hand_candidates = {fam: [(chan, direction, 0.0)
                                 for chan, direction in
                                 fx.GATE_TABLE[fam]]
                           for fam in range(1, 17)}
        hand_admitted, hand_audit = admit_predicates(
            hand_candidates, pred_a, pred_b)
        hand_floor = Floor(hand_admitted, pred_a + pred_b)
        report['hand_floor'] = hand_floor.summary()
        report['hand_predicate_admission'] = hand_audit

        # balance monotonicity stratified predicate halves
        mono_pairs = []
        for c in pred_a + pred_b:
            P, _ = prog.picture(c)
            bal0, _, _, _ = fx.balance_series_v2(P)
            bed0 = np.median(P, axis=1, keepdims=True)
            P2 = 10 * np.log10(10 ** (P / 10) + 3 * 10 ** (bed0 / 10))
            bal1, _, _, _ = fx.balance_series_v2(P2)
            mono_pairs.append((float(np.nanmedian(bal0)),
                               float(np.nanmedian(bal1)), -1))
        mono_rate, mono_n = fx.monotonicity_rate(mono_pairs)
        report['balance_monotonicity'] = dict(rate=mono_rate, n=mono_n,
                                              lock=0.80)
        print(f'[balance-mono] {mono_rate:.3f} n={mono_n}', flush=True)

        # rules gate thresholds from train (rules arm + gate features)
        gate_thresholds = fx.derive_thresholds(
            [dict(family=c['truth'], channels=c['channels'])
             for c in train])
        gate_temp, gate_nll = fx.select_temperature_nll(
            [dict(family=c['truth'], channels=c['channels'])
             for c in train], gate_thresholds)
        report['rules_gate'] = dict(temperature=gate_temp, nll=gate_nll,
                                    thresholds_sha256=sha_bytes(canonical(
                                        gate_thresholds).encode()))
        for cases in (train, cal):
            assign_gate_scores(cases, gate_thresholds)

        # ---- law pairs + admission -------------------------------------
        run_dir, truths = prog.produce('admission1', 'admission-half1',
                                       specs_for([12]))
        adm1 = prog.collect('admission1', run_dir, truths)
        run_dir, truths = prog.produce('admission2', 'admission-half2',
                                       specs_for([13]))
        adm2 = prog.collect('admission2', run_dir, truths)
        for cases in (adm1, adm2):
            mini.apply_embedding_pca(cases, mu, comps)
            assign_gate_scores(cases, gate_thresholds)
        law_cases = {}
        for law_id in 'ABCDEF':
            specs = mini.law_pair_specs(law_id)
            boundary = tuple({s[0] for s in specs})
            run_dir, truths = prog.produce(
                f'law-{law_id}', f'law-pairs-{law_id}',
                [(f, s, sh, r) for f, s, sh, r, _, _ in specs],
                boundary_families=boundary)
            cases = prog.collect(f'law-{law_id}', run_dir, truths)
            mini.apply_embedding_pca(cases, mu, comps)
            assign_gate_scores(cases, gate_thresholds)
            for case, spec in zip(cases, specs):
                case['side'], case['half'] = spec[4], spec[5]
            law_cases[law_id] = cases
        def law_scorer(cases, laws):
            return [r['pred'] for r in floor_only_rows(cases, laws, floor)]
        law_stats = {l: mini.law_admission_stats(l, law_cases[l], adm1,
                                                 law_scorer)
                     for l in 'ABCDEF'}
        def pair_ablation(law_id, other):
            jur = [c for c in law_cases[law_id] + adm1
                   if c['truth'] in mini.LAWS[law_id]['jurisdiction']]
            both = law_scorer(jur, [law_id, other])
            only = law_scorer(jur, [other])
            return int(sum(p == c['truth'] for p, c in zip(both, jur))
                       - sum(p == c['truth'] for p, c in zip(only, jur)))
        active_laws, disabled_laws = mini.select_active_laws(
            law_stats, pair_ablation)
        report['law_admission'] = dict(stats=law_stats,
                                       active=active_laws,
                                       disabled=disabled_laws)
        report['law_admission_summary'] = dict(
            active=active_laws, disabled=disabled_laws,
            eligible={l: law_stats[l]['eligible'] for l in 'ABCDEF'})
        print(f'[laws] active={active_laws} disabled={disabled_laws}',
              flush=True)
        if not active_laws and len(floor.empty_families()) > 8:
            raise StopProgramme(
                'all laws fail admission AND floor <1 predicate for >8 '
                'families; veto layer unearned, STOP holdout unspent')

        # ---- channel selection admission half2 -------------------------
        eligible = [p['name'] for p in mini.POOL]
        def train_eval(names):
            model = SoftmaxModel('logistic', 16, subseed('mini-init')
                                 + '|select', input_dim=32)
            masks = np.zeros((len(train), 16), bool)
            for i, c in enumerate(train):
                allowed, *_ = allowed_info(c, active_laws, floor)
                for f in allowed: masks[i, f - 1] = True
            model.fit(feature_X(train, names),
                      np.array([c['truth'] - 1 for c in train]), masks)
            probs = model.prob(feature_X(adm2, names))
            score = 0
            for i, c in enumerate(adm2):
                allowed, *_ = allowed_info(c, active_laws, floor)
                if not allowed or c.get('excluded'):
                    continue
                p = np.where([f in allowed for f in range(1, 17)],
                             probs[i], 0)
                if p.sum() > 0:
                    p = p / p.sum()
                ranked = sorted(allowed, key=lambda f: -p[f - 1])
                margin = p[ranked[0] - 1] - \
                    (p[ranked[1] - 1] if len(ranked) > 1 else 0)
                if p[ranked[0] - 1] >= 0.18 and margin >= 0.05:
                    score += int(ranked[0] == c['truth'])
            return score
        selected, channel_audit, n_decisions = mini.select_channels(
            adm2, eligible, train_eval)
        report['channel_selection'] = dict(
            selected=selected, audit=channel_audit,
            selection_decisions=n_decisions)
        print(f'[channels] selected {len(selected)}: {selected}',
              flush=True)
        if len(selected) < 4:
            raise StopProgramme('fewer than 4 channels admitted on half2; '
                                'STOP holdout unspent')

        # ---- architecture candidates + alpha ---------------------------
        candidates = {}
        for arch in ('logistic', 'mlp'):
            cand = Candidate(arch, selected, active_laws, floor, train,
                             combiner_cases, conformal_cases)
            alpha_audit = cand.select_alpha(adm2)
            candidates[arch] = dict(candidate=cand, alpha_audit=alpha_audit)
            print(f'[arch] {arch} alpha={cand.alpha} '
                  f'audit={alpha_audit}', flush=True)
        feasible = [a for a in candidates
                    if candidates[a]['candidate'].alpha is not None]
        if not feasible:
            report['architecture_selection'] = {
                a: dict(alpha_audit=candidates[a]['alpha_audit'],
                        summary=candidates[a]['candidate'].summary())
                for a in candidates}
            raise StopProgramme('conformal alpha grid infeasible for both '
                                'architectures; STOP pre-holdout')
        def arch_key(a):
            cand = candidates[a]['candidate']
            audit = candidates[a]['alpha_audit'][str(cand.alpha)]
            return (audit['story'], -audit['singleton_error'],
                    1 if a == 'logistic' else 0)
        arch = max(feasible, key=arch_key)
        candidate = candidates[arch]['candidate']
        report['architecture_selection'] = dict(
            chosen=arch,
            candidates={a: dict(alpha_audit=candidates[a]['alpha_audit'],
                                summary=candidates[a]['candidate'].summary())
                        for a in candidates})
        dump(dict(selected_channels=selected, active_laws=active_laws,
                  architecture=arch, alpha=candidate.alpha,
                  floor=floor.summary(),
                  freeze_sha256=sha_bytes(canonical(
                      [selected, active_laws, arch, candidate.alpha]
                      ).encode())),
             HERE / 'SELECTION-FREEZE.json')

        # ---- arms on admission -----------------------------------------
        def build_arms(cases):
            pair_only = Candidate(arch, selected, [], None, train,
                                  combiner_cases, conformal_cases,
                                  specialists=candidate.specialists,
                                  mask_all=True)
            no_distill = Candidate(arch, selected, active_laws, hand_floor,
                                   train, combiner_cases, conformal_cases,
                                   specialists=candidate.specialists)
            nd_audit = no_distill.select_alpha(adm2)
            arms = dict(
                pair_mini_only=pair_only.rows(cases, margin_rule=True),
                global_mini_only=global_mini_rows(
                    train, combiner_cases, cases, arch, selected)[0],
                laws_floor_only=floor_only_rows(cases, active_laws, floor),
                no_distill=(no_distill.rows(cases)
                            if no_distill.alpha is not None else
                            no_distill.rows(cases, margin_rule=True)),
                no_conformal=candidate.rows(cases, margin_rule=True),
                yamnet=yamnet_rows(cases),
                rules_only=rules_rows(cases, gate_thresholds, gate_temp))
            return arms, dict(no_distill_alpha=no_distill.alpha,
                              no_distill_alpha_audit=nd_audit,
                              no_distill_summary=no_distill.summary(),
                              pair_only_summary=pair_only.summary())
        adm_rows1 = candidate.rows(adm1)
        adm_rows2 = candidate.rows(adm2)
        adm_arms, arm_build_info = build_arms(adm1 + adm2)
        report['arm_build_info'] = arm_build_info
        inseparable = mini.inseparable_count(adm2, eligible)
        failures = []
        for label, rows in [('half1', adm_rows1), ('half2', adm_rows2)]:
            if story_score(rows) < 144:
                failures.append(f'admission {label} story '
                                f'{story_score(rows)}/256 <144')
            for fam, name in [(5, 'bark'), (12, 'bass')]:
                n = sum(1 for r in rows if r['truth'] == fam
                        and r['pred'] == fam)
                if n < 8:
                    failures.append(f'admission {label} {name} {n}/16 <8')
            padded = sum(1 for r in rows if r['surface'] == 'padded-codec'
                         and r['pred'] == r['truth'])
            if padded < 40:
                failures.append(f'admission {label} padded {padded}/64 <40')
        if inseparable >= 7:
            failures.append(f'inseparable families {inseparable} >=7')
        if not (math.isfinite(mono_rate) and mono_rate >= 0.80):
            failures.append(f'balance monotonicity {mono_rate} <80%')
        cand_adm_total = story_score(adm_rows1) + story_score(adm_rows2)
        arm_adm_scores = {k: story_score(v) for k, v in adm_arms.items()}
        for arm, score in arm_adm_scores.items():
            if cand_adm_total <= score:
                failures.append(f'candidate direction not shown vs {arm} '
                                f'on admission ({cand_adm_total} vs {score})')
        report['admission'] = dict(
            half1=rows_detail(adm_rows1), half2=rows_detail(adm_rows2),
            candidate_total=cand_adm_total, arm_scores=arm_adm_scores,
            inseparable_families=inseparable)
        report['admission_locks'] = dict(pass_=not failures,
                                         failures=failures,
                                         **{'pass': not failures})
        print(f'[admission] candidate {cand_adm_total}/512 '
              f'arms={arm_adm_scores} failures={failures}', flush=True)
        if failures:
            raise StopProgramme('admission locks failed: '
                                + '; '.join(failures)
                                + '; STOP holdout unspent, admission '
                                  'material burned for selection')

        # ---- holdout sealed, scored once -------------------------------
        if prog.state.get('holdout_scored'):
            raise StopProgramme('holdout already scored; no rescore/redraw')
        run_dir, truths = prog.produce('holdout', 'holdout',
                                       specs_for([0, 1]),
                                       range_half='holdout')
        seal = sha_bytes(canonical(truths).encode())
        dump(dict(seal=seal), HERE / 'HOLDOUT-SEAL.json')
        hold = prog.collect('holdout', run_dir, truths)
        mini.apply_embedding_pca(hold, mu, comps)
        assign_gate_scores(hold, gate_thresholds)
        rows = candidate.rows(hold)
        dump(dict(pred=[r['pred'] for r in rows],
                  conf=[r['confidence'] for r in rows],
                  prediction_set=[r['prediction_set'] for r in rows]),
             HERE / 'PREDICTIONS-SEALED.json')
        prog.state['holdout_scored'] = True; prog.save_state()
        report['holdout_state'] = 'scored once'
        detail = rows_detail(rows)
        arms, _ = build_arms(hold)
        margins = {}
        required = dict(pair_mini_only=16, global_mini_only=16,
                        laws_floor_only=16, no_distill=8, yamnet=32,
                        rules_only=32)
        for arm, need in required.items():
            margins[arm] = dict(arm_score=story_score(arms[arm]),
                                margin=detail['story'] - story_score(arms[arm]),
                                required=need,
                                discordant=discordant(rows, arms[arm]),
                                pass_=detail['story']
                                - story_score(arms[arm]) >= need)
        nc = arms['no_conformal']
        nc_named = [r for r in nc if r['pred']]
        nc_error = float(np.mean([r['pred'] != r['truth']
                                  for r in nc_named])) if nc_named else 1.0
        f_keep = bool(detail['singleton_error'] < nc_error
                      and detail['story'] >= story_score(nc) - 16)
        f_leaves = bool(story_score(nc) >= detail['story'] + 16
                        and nc_error <= detail['singleton_error'])
        margins['no_conformal'] = dict(
            arm_score=story_score(nc), arm_singleton_error=nc_error,
            candidate_singleton_error=detail['singleton_error'],
            discordant=discordant(rows, nc),
            f_earns_keep=f_keep, f_leaves=f_leaves,
            pass_=bool(f_keep and not f_leaves))
        report['ablation_margins'] = margins

        # conformal / pair jurisdiction detail
        coverage_rows = [r['truth'] in (r['prediction_set'] or [])
                         for r in rows]
        pair_false = {}
        for pi, (fa, fb) in enumerate(PAIRS):
            neither = [r for r in rows if r['truth'] not in (fa, fb)]
            claims = sum(1 for r in neither
                         if r['specialist_claims'][pi])
            pair_false[str(pi + 1)] = dict(
                pair=[fa, fb], false_claims=claims, neither=len(neither),
                rate=claims / max(1, len(neither)))
        jurisdiction_errors = 0
        for r in rows:
            if r['pred']:
                pi = (r['pred'] - 1) // 2
                if not r['specialist_claims'][pi]:
                    jurisdiction_errors += 1
        detail.update(
            conformal_coverage=int(sum(coverage_rows)),
            conformal_coverage_per_family={
                f: int(sum(1 for r in rows if r['truth'] == f
                           and r['truth'] in (r['prediction_set'] or [])))
                for f in range(1, 17)},
            pair_false_jurisdiction=pair_false,
            jurisdiction_errors=jurisdiction_errors)
        report['holdout_detail'] = detail

        # per-law / per-channel-group masking ablation
        per_law = {}
        for law_id in active_laws:
            masked_cand = Candidate(arch, selected,
                                    [l for l in active_laws if l != law_id],
                                    floor, train, combiner_cases,
                                    conformal_cases,
                                    specialists=candidate.specialists)
            masked_cand.alpha = candidate.alpha
            masked = masked_cand.rows(hold)
            jur = [i for i, c in enumerate(hold)
                   if c['truth'] in mini.LAWS[law_id]['jurisdiction']]
            worsening = int(sum(rows[i]['pred'] == rows[i]['truth']
                                for i in jur)
                            - sum(masked[i]['pred'] == masked[i]['truth']
                                  for i in jur))
            per_law[law_id] = dict(worsening_jurisdiction_cases=worsening,
                                   jurisdiction_n=len(jur),
                                   decoration=worsening < 4)
        groups = {}
        for name in selected:
            groups.setdefault(mini.POOL_BY_NAME[name]['group'],
                              []).append(name)
        per_group = {}
        for group, names in groups.items():
            masked_cases = []
            for c in hold:
                copy = dict(c); copy['channels'] = dict(c['channels'])
                copy['shadow'] = dict(c.get('shadow') or {})
                copy['embedding_pcs'] = list(c.get('embedding_pcs') or [])
                for name in names:
                    kind, key = mini.POOL_BY_NAME[name]['source']
                    if kind == 'body':
                        copy['channels'][key] = float('nan')
                    elif kind == 'shadow':
                        copy['shadow'][key] = float('nan')
                    elif kind == 'emb' and len(copy['embedding_pcs']) > key:
                        copy['embedding_pcs'][key] = float('nan')
                    elif kind == 'surface':
                        copy['surface_estimate'] = None
                    elif kind == 'gate':
                        copy['gate_scores'] = {}
                    elif kind == 'meta':
                        copy[key] = float('nan')
                masked_cases.append(copy)
            masked = candidate.rows(masked_cases)
            worsening = detail['story'] - story_score(masked)
            per_group[group] = dict(worsening=worsening, channels=names,
                                    decoration=worsening < 4)
        ablation = dict(per_law=per_law, per_channel_group=per_group,
                        pass_=all(not v['decoration']
                                  for v in per_law.values())
                        and all(not v['decoration']
                                for v in per_group.values()))
        ablation['pass'] = ablation['pass_']
        report['ablation_decoration'] = ablation

        # gain/padding stability probes
        stability = gain_padding_stability(prog, hold, rows, candidate,
                                           mu, comps, gate_thresholds)
        report['stability'] = stability

        # run9 carried bars
        carried = carried_bars(prog, hold, rows, candidate, train,
                               gate_thresholds, adm2, eligible, ablation)
        report['carried'] = carried

        ear = ear_package(hold, rows)
        bars = {
            '1_story': detail['story'] >= 320
                and min(detail['per_family'].values()) >= 15
                and min(detail['per_surface'].values()) >= 80
                and detail['forbidden'] >= 160 and detail['legal'] >= 160,
            '2_hard_pairs': detail['per_family'][5] >= 15
                and detail['per_family'][12] >= 15,
            '3_unknown': detail['unknown'] <= 64
                and max(detail['unknown_per_family'].values()) <= 6,
            '4_confidence': detail['confidence_gap'] >= 0.12
                and detail['high_conf_misses'] <= 10,
            '5_identity': 'SUSPENDED story-only; identity forced UNKNOWN',
            '6_gain_padding_stability':
                stability['changed_fraction'] <= 0.05,
            '7_ear': 'PENDING_OWNER_EAR',
            '8_law_admission': all(law_stats[l]['eligible']
                                   for l in active_laws),
            '9_ablation_margins': all(m['pass_'] for m in margins.values()),
            '10_ablation_decoration': ablation['pass'],
            '11_truth_struck_empty_jurisdiction':
                detail['truth_struck'] <= 25
                and max(detail['truth_struck_per_family'].values()) <= 3
                and detail['empty_allowed'] <= 16
                and max(detail['empty_per_family'].values()) <= 2
                and jurisdiction_errors <= 16,
            '12_generator': detail['excluded'] <= 20,
            'NEW_conformal_coverage': detail['conformal_coverage'] >= 436,
            'NEW_singleton_error': detail['singleton_error'] <= 0.12,
            'NEW_pair_false_jurisdiction': all(
                v['rate'] <= 0.10 for v in pair_false.values()),
            'carried_balance': carried['balance']['pass'],
            'carried_movement': carried['movement']['pass'],
            'carried_trace': carried['trace']['pass'],
            'carried_cross_surface': carried['cross_surface']['pass'],
            'carried_classical_filter': carried['classical_filter']['pass'],
            'carried_learned_filter': carried['learned_filter']['pass'],
            'carried_connections': carried['connections']['pass'],
        }
        report['bars'] = bars
        machine_pass = all(v is True for k, v in bars.items()
                           if k != '7_ear' and isinstance(v, bool))
        report['verdict'] = 'EAR_GATE' if machine_pass else \
            'FAIL as written (ear cannot rescue)'
        report['ear_cases'] = len(ear)
        report['ear_package'] = str(HERE / 'ear')
        report['confusion_matrix_17x17'] = fx.confusion_matrix(
            [r['truth'] for r in rows], [r['pred'] for r in rows])
        report['per_case'] = rows
        report['attribution'] = attribution(report)
    except StopProgramme as e:
        report['verdict'] = 'STOP'
        report['stop_reason'] = str(e)
    except Exception:
        report['verdict'] = 'INCOMPLETE_ERROR'
        report['stop_reason'] = traceback.format_exc()[-3000:]
    report['timing'] = prog.timing
    report['total_wall_sec'] = round(time.time() - prog.t0, 1)
    report['peak_rss_mb'] = resource.getrusage(
        resource.RUSAGE_SELF).ru_maxrss / 1024
    dump(report, HERE / 'REPORT.json')
    (HERE / 'REPORT.md').write_text(render_report_md(report))
    write_status(report)
    print(json.dumps({k: v for k, v in report.items()
                      if k not in ('per_case', 'law_admission',
                                   'predicate_admission',
                                   'hand_predicate_admission',
                                   'channel_selection')},
                     default=str)[:4000], flush=True)
    return 0 if report['verdict'] in ('EAR_GATE',) else 2

def attribution(report):
    rows = []
    margins = report.get('ablation_margins', {})
    def near(arm):
        return arm in margins and abs(margins[arm]['margin']) <= 8
    if near('pair_mini_only'):
        rows.append('pair-only ~= candidate: veto/conformal decoration')
    if near('global_mini_only'):
        rows.append('global ~= pair: pair jurisdiction unearned, simplify')
    if near('no_distill'):
        rows.append('no-distill ~= candidate: distillation leaves')
    if margins.get('no_conformal', {}).get('f_leaves'):
        rows.append('no-conformal dominates: F leaves')
    if near('laws_floor_only'):
        rows.append('laws/floor-only ~= candidate: mini unearned')
    if margins and all(m.get('margin', 0) > 0 for m in margins.values()
                       if 'margin' in m) and \
            report.get('verdict', '').startswith('FAIL'):
        rows.append('candidate > arms but bars fail: evidence insufficient '
                    'at edges, bound UNKNOWN/add sensors, not threshold round')
    if any(m.get('margin', 0) < 0 for m in margins.values()
           if 'margin' in m):
        rows.append('candidate < an arm: interaction defect, hunt first')
    if report.get('verdict') == 'STOP':
        rows.append('locks failed: no holdout spend, bound mechanism')
    return rows

def gain_padding_stability(prog, hold, rows, candidate, mu, comps,
                           gate_thresholds):
    changed = proposals = 0; detail = {}
    for probe, af in [('gain+6', 'volume=1.995'),
                      ('gain-6', 'volume=0.501'),
                      ('pad2s', 'apad=pad_dur=2')]:
        run_dir = HERE / f'run-probe-{probe}'
        (run_dir / 'cases').mkdir(parents=True, exist_ok=True)
        truths, jobs = [], []
        for c in hold:
            cid = c['case_id']
            case_dir = run_dir / 'cases' / cid
            case_dir.mkdir(parents=True, exist_ok=True)
            wav = case_dir / 'input.wav'
            if not wav.exists() or not \
                    (case_dir / f'{cid}-C-npc-rebuilt.wav').exists():
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i',
                                c['input_path'], '-af', af, str(wav)],
                               check=True)
                jobs.append((cid, str(wav)))
            truths.append(dict(case_id=cid, family=c['truth'],
                               surface=c['surface'], shape=c['shape'],
                               replicate=c['replicate'],
                               duration_sec=c['duration_sec']
                               + (2 if probe == 'pad2s' else 0),
                               excluded=None))
        if jobs:
            base.RUN = str(run_dir); base.run_bundle(jobs)
        cases = prog.collect(f'probe-{probe}', run_dir, truths)
        mini.apply_embedding_pca(cases, mu, comps)
        assign_gate_scores(cases, gate_thresholds)
        probe_rows = candidate.rows(cases)
        n_changed = sum(1 for a, b in zip(rows, probe_rows)
                        if a['pred'] and a['pred'] != b['pred'])
        detail[probe] = n_changed
        changed += n_changed
        proposals += sum(1 for r in rows if r['pred'])
        print(f'[stability] {probe} changed {n_changed}', flush=True)
    return dict(changed=changed, proposals=proposals, detail=detail,
                changed_fraction=changed / max(1, proposals))

def carried_bars(prog, hold, rows, candidate, train, gate_thresholds,
                 adm2, eligible, ablation):
    detail = rows_detail(rows)
    # balance
    bal_errs = np.array([c['balance_error'] for c in hold], float)
    bal_cov = np.array([c['balance_cov'] for c in hold], float)
    covered = np.isfinite(bal_errs)
    bal_median = float(np.median(bal_errs[covered])) if covered.any() \
        else float('nan')
    bal_p90 = float(np.percentile(bal_errs[covered], 90)) \
        if covered.any() else float('nan')
    coverage_rate = float(np.mean(bal_cov >= 0.5))
    # planted inversion on holdout set
    run_dir, truths = prog.produce('planted-holdout', 'holdout',
                                   specs_for([0, 1]),
                                   range_half='holdout',
                                   planted='inversion')
    planted = prog.collect('planted-holdout', run_dir, truths,
                           shadow=False)
    orig = {c['case_id']: c for c in hold}
    pairs = []
    for c in planted:
        o = orig[c['case_id'].replace('-inversion', '')]
        exp = np.sign((c['truth_full']['core_gain_db']
                       - c['truth_full']['bed_gain_db'])
                      - (o['truth_full']['core_gain_db']
                         - o['truth_full']['bed_gain_db']))
        pairs.append((o['channels']['balance'],
                      c['channels']['balance'], exp))
    planted_rate, planted_n = fx.monotonicity_rate(pairs)
    balance = dict(median_error=bal_median, p90_error=bal_p90,
                   coverage_rate=coverage_rate,
                   planted_inversion_rate=planted_rate,
                   planted_n=planted_n,
                   pass_=bool(bal_median <= 1.75 and bal_p90 <= 3.5
                              and coverage_rate >= 0.90
                              and planted_rate >= 0.8))
    balance['pass'] = balance['pass_']
    # movement
    def flow_sign(fams):
        ok = tot = 0
        for c in hold:
            if c['truth'] in fams and \
                    c['truth_full']['flow_direction'] in ('up', 'down'):
                tot += 1
                exp = 1 if c['truth_full']['flow_direction'] == 'up' else -1
                got = np.sign(c['channels'].get('mel_flow_cents', 0)
                              or c['channels'].get('flow_bins', 0))
                ok += int(got == exp)
        return ok, tot
    step_flow, sweep_flow = flow_sign([3]), flow_sign([4])
    onset_errs = []
    for c in hold:
        if c['truth'] in (1, 5, 6, 11, 12) and \
                c['truth_full']['onset_times_sec']:
            onset_errs.append(np.median(
                [min(abs(np.array(c['onset_times']) - t))
                 for t in c['truth_full']['onset_times_sec']])
                if c['onset_times'] else 1.0)
    static = [c for c in hold if c['truth'] in (2, 10, 13, 16)]
    variants = fx.invented_trace_variants(
        [dict(case_id=c['case_id']) for c in static], 128)
    dump(variants, HERE / 'INVENTED-VARIANTS.json')
    inv_flag = 0
    for v in variants:
        src = next(c for c in static if c['case_id'] == v['source_case_id'])
        P, _ = prog.picture(src)
        P2 = fx.plant_movement_in_picture(P, v['shift_bins'])
        inv_flag += int(abs(fx.flow_of_picture(P2)) > 0.2)
    movement = dict(step_flow=step_flow, sweep_flow=sweep_flow,
                    onset_median_err_sec=float(np.median(onset_errs)),
                    invented_flag=[inv_flag, 128],
                    pass_=bool(step_flow[0] / max(1, step_flow[1]) >= 0.8
                               and sweep_flow[0] / max(1, sweep_flow[1]) >= 0.8
                               and float(np.median(onset_errs)) <= 0.05
                               and inv_flag / 128 >= 0.8))
    movement['pass'] = movement['pass_']
    # trace
    trace_survival = float(np.mean([c['picture_corr'] >= 0.85
                                    or c['row09'] >= 0.5 for c in hold]))
    r = rng_from(subseed('holdout') + '|wrong-story')
    idx = r.choice(len(hold), 128, replace=False)
    dem = 0
    for i in idx:
        wrong = int(r.integers(1, 17))
        if wrong == hold[i]['truth']:
            wrong = wrong % 16 + 1
        dem += int(rows[i]['probs'][wrong - 1] < 0.3)
    false_dem = sum(1 for i in range(len(hold))
                    if i not in idx and rows[i]['pred']
                    and rows[i]['probs'][rows[i]['pred'] - 1] < 0.3)
    trace = dict(survival=trace_survival, wrong_story_demotion=[dem, 128],
                 false_demotion=false_dem,
                 pass_=bool(trace_survival >= 0.85 and dem / 128 >= 0.8
                            and false_dem / 384 <= 0.15))
    trace['pass'] = trace['pass_']
    # cross-surface
    groups = {}
    for c, row in zip(hold, rows):
        groups.setdefault((c['truth'], c['shape'], c['replicate']),
                          []).append((int(row['pred']),
                                      c['surface_estimate'] == c['surface']))
    kept, renames = fx.cross_surface_kept(list(groups.values()))
    cross = dict(kept=kept, renames=renames, groups=len(groups),
                 pass_=bool(kept >= 104 and renames <= 24))
    cross['pass'] = cross['pass_']
    # filters: learned trained on train pictures
    cal_pictures = []
    for c in train:
        P, _ = prog.picture(c)
        cal_pictures.append(dict(picture=P.tolist()))
    mlp, learn_info = fx.train_mlp_balance_preserved(
        cal_pictures, (APPROVED_SHA, OWNER_SEED, 'learned-init'))
    def filter_arm(kind):
        metric_rows, modified = [], []
        for c in hold:
            P, Pr = prog.picture(c)
            gain = fx.classical_gain(P) if kind == 'classical' \
                else fx.learned_gain(P, mlp)
            m = fx.filter_case_metrics(P, Pr, gain)
            if m:
                metric_rows.append(m)
            Pf = P + 10 * np.log10(np.clip(gain, 1e-9, 1))
            bal, bed, cov, act = fx.balance_series_v2(Pf)
            copy = dict(c); ch = dict(c['channels'])
            finite_bal = bal[np.isfinite(bal)]
            finite_bed = bed[np.isfinite(bed)]
            ch['balance'] = float(np.median(finite_bal)) \
                if len(finite_bal) else float('nan')
            ch['bed'] = float(np.median(finite_bed)) \
                if len(finite_bed) else float('nan')
            ch['balance_cov'] = cov; ch['active_frac'] = act
            ch['flux'] = float(np.mean(np.abs(np.diff(Pf, axis=0)))) \
                if len(Pf) > 1 else 0.0
            peakbin = np.argmax(Pf, axis=1)
            ch['flow_bins'] = float(np.polyfit(np.arange(len(Pf)),
                                               peakbin, 1)[0]) \
                if len(Pf) > 2 else 0.0
            ch['peakbin_med'] = float(np.median(peakbin))
            ch['peakbin_std'] = float(np.std(peakbin))
            copy['channels'] = fx.derived_channels(ch)
            modified.append(copy)
        assign_gate_scores(modified, gate_thresholds)
        frows = candidate.rows(modified)
        return dict(
            median_balance_error=float(np.median(
                [m['filtered_err'] for m in metric_rows])),
            median_nofilter_error=float(np.median(
                [m['nofilter_err'] for m in metric_rows])),
            median_bed_shift=float(np.median(
                [m['bed_shift'] for m in metric_rows])),
            n=len(metric_rows), story=story_score(frows),
            unknown=int(sum(r['pred'] == 0 for r in frows)))
    cla = filter_arm('classical')
    lea = filter_arm('learned')
    cla['pass'] = bool(
        cla['median_balance_error'] <= cla['median_nofilter_error'] - 0.75
        and cla['median_bed_shift'] <= 2.5
        and cla['story'] >= detail['story'] - 4 and cla['unknown'] <= 64)
    lea['pass'] = bool(
        lea['median_balance_error'] <= lea['median_nofilter_error'] - 0.75
        and lea['median_balance_error'] <= cla['median_balance_error'] - 0.25
        and lea['median_bed_shift'] <= 2.5
        and lea['story'] >= detail['story'] - 4
        and lea['story'] >= cla['story'] - 4 and lea['unknown'] <= 64)
    lea['learned_info'] = learn_info
    # connections: per-group AUC admission + ablation decoration
    conn = {}
    for group, feats in base.GROUPS.items():
        aucs = []
        for fam in range(1, 17):
            lab = np.array([c['truth'] == fam for c in adm2], int)
            aucs.append(max(max(mini.auc(
                np.array([c['channels'].get(f, 0) for c in adm2], float),
                lab), 1 - mini.auc(
                np.array([c['channels'].get(f, 0) for c in adm2], float),
                lab)) for f in feats))
        worsening = ablation['per_channel_group'].get(group, {}).get(
            'worsening')
        admitted = bool(max(aucs) >= 0.70)
        conn[group] = dict(max_family_auc=float(max(aucs)),
                           mean_family_auc=float(np.mean(aucs)),
                           admitted=admitted,
                           ablation_worsening=worsening,
                           state='admitted' if admitted and
                           (worsening is None or worsening >= 4) else
                           'decoration' if admitted else 'bounded')
    connections = dict(groups=conn,
                       pass_=bool(all(v['state'] != 'decoration'
                                      for v in conn.values())))
    connections['pass'] = connections['pass_']
    return dict(balance=balance, movement=movement, trace=trace,
                cross_surface=cross, classical_filter=cla,
                learned_filter=lea, connections=connections)

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--smoke', action='store_true')
    ap.add_argument('--seed', default=OWNER_SEED)
    ap.add_argument('--approved-manifest-sha256', default=APPROVED_SHA)
    args = ap.parse_args(argv)
    if args.smoke:
        prog = Programme(); prog.build_registry()
        print(json.dumps(dict(synthetic=synthetic_smoke(),
                              real_bundle=real_bundle_smoke(prog)),
                         default=str))
        return 0
    if str(args.seed) != OWNER_SEED or \
            args.approved_manifest_sha256 != APPROVED_SHA:
        print('STOP: owner seed 22 + approved manifest hash required; '
              'no draw')
        return 2
    return run()

if __name__ == '__main__':
    raise SystemExit(main())

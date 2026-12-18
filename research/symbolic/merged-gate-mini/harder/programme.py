#!/usr/bin/env python3
"""Harder exam seed 62, manifest 051e58a6..., HE-I1..HE-I11 approved,
owner seed 62, implement-and-run authorized. Workspace only.

Sequenced story -> music -> words. Admission locks STOP track with
holdout unspent. Verdict vector, no rescue. Real music/words strata:
licence/disjoint gate (HE-I5) checked before draw; candidate corpora
(NSynth ~30GB families keyboard/string/vocal != taught piano/violin/
singing classes, no drums; VocalSet vowels not song words, 2.1-8.1GB;
MusicNet/MedleyDB/MUSDB/DSD100 licence+size+stem mismatch) cannot fill
manifested disjoint sizes owner-free within runtime, so real strata
are NOT ESTABLISHED per manifest branch, never filled synthetic.
Rendered music + synthetic song words run admission->holdout.
Implementation choices frozen in FREEZE.json before any seed-62 draw.
"""
import hashlib, importlib.util, json, math, os, shutil, subprocess
import sys, time, traceback
from pathlib import Path
import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
APPROVED_SHA = '051e58a61a445ef5c41bd4168a0b2750f7b5c167f59b00e9e82dd1d5f3d2a82d'
OWNER_SEED = '62'
MANIFEST = json.loads((HERE / 'MANIFEST.json').read_text())
SURF = ['clean', 'room', 'padded-codec', 'lossy']
PAIRS = [(1,2),(3,4),(5,6),(7,8),(9,10),(11,12),(13,14),(15,16)]
SHADOW_PYTHON = Path.home()/'workspace'/'venvs'/'shadow-ai'/'bin'/'python3'
MINI_DIR = ROOT/'shadow-ai'/'mini'
TRACK_WALL_SEC = 4*3600

CHOICES = [
 'story splits: train base reps0-3 all fam/surf/shape (1024) + hard '
 'extra families2,4,7,12 reps4-7 (256); calibration 5 subpartitions '
 'x128 fam/surf/shape0-1 rep=subpartition; admission halves shape0-1/'
 '2-3 (128 each); holdout fam/surf/shape4 rep0 (256); ear 16 from holdout',
 'story ranges/surfaces per manifest split band; calibration uses '
 'train band; mixtures 25% admission+holdout deterministic '
 '(fam+surf_index+shape)%4==0, secondary family != primary drawn '
 'subseed, level -18..-10dB rel primary core+bed RMS, dominance fail '
 '(secondary RMS > primary-10dB) excluded scored miss',
 'channel selection on combiner split only (never admission): POOL '
 'rank best family AUC on train, greedy train_eval scoring combiner '
 'split, cap32 (mini select_channels rule, split substituted)',
 'ensemble arch: global+pair same arch, logistic vs MLP selected by '
 'Brier on confidence split; stacker combiner128, temperature '
 'confidence128, conformal quantiles conformal128, dominance threshold '
 'grid {0.5,0.6,0.7,0.8} fitted conformal split (max story, tie lower)',
 'extreme floor: strike fam iff >=2 admitted predicates (channel-group '
 'dedup by base.FEATS group) signed value below family q05 on predicate '
 'halves, or 1 below q005; seed22-strength arm = old 10th-pct evidence floor',
 'conformal alpha grid {0.02,0.05,0.10} smallest feasible admission '
 'half2 UNKNOWN<=12.5% singleton error<=10% (manifest rule)',
 'music rendered synth per class + OOV rendered; real strata NOT '
 'ESTABLISHED licence gate; UNKNOWN taught as extra class from OOV '
 'train renders; mixture presence multi-label threshold 0.5 logistic heads',
 'words synthetic sung formant-pattern renders per word/language + OOV; '
 'real strata NOT ESTABLISHED; spoken diagnostic admission only; '
 'ASR comparator unavailable -> lock not shown, words track STOP after '
 'admission actuals, holdout unspent',
 'music/words features body FEATS + shadow embedding PCA8 fitted train; '
 'arch logistic vs MLP by train-internal deterministic 80/20 Brier',
 'ear: story 16 holdout cases, music/words 12+12 admission-passed '
 'tracks only; MP3 A/B volume1.01 alimiter no EQ; sealed truth hashed',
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

class StopTrack(Exception): pass

def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

# seed22 programme module for SoftmaxModel/predicates/Floor/rows reuse;
# its globals point at seed22 manifest, functions used are generic.
s22 = _load('s22_prog', HERE.parent/'programme.py')
mini, base, fx = s22.mini, s22.base, s22.fx
SoftmaxModel = s22.SoftmaxModel
# generic functions use s22.subseed for init; rebind to seed62
s22.subseed = subseed
base.MH = APPROVED_SHA

# ------------------------------------------------------------ production
class Producer:
    def __init__(self):
        self.t0 = time.time(); self.timing = {}; self.registry = None
    def build_registry(self):
        registry = mini.build_burned_registry()
        hashes = set(registry['hashes']); scanned = {}
        for run_name in ('run8', 'run9'):
            cases_dir = ROOT/'displacement'/run_name/'cases'; n = 0
            if cases_dir.exists():
                for cd in sorted(cases_dir.iterdir()):
                    wav = cd/'input.wav'; truth = load(cd/'truth.json')
                    if wav.exists(): hashes.add(sha_file(wav)); n += 1
                    if truth: hashes.add(mini.parameter_hash(truth))
            scanned[run_name] = n
        # seed22 admission burned
        for split in ('admission1', 'admission2'):
            cd0 = HERE.parent/f'run-{split}'/'cases'; n = 0
            if cd0.exists():
                for cd in sorted(cd0.iterdir()):
                    wav = cd/'input.wav'
                    if wav.exists(): hashes.add(sha_file(wav)); n += 1
            scanned[f'seed22-{split}'] = n
        registry['hashes'] = sorted(hashes)
        registry['scanned_case_audio'] = scanned
        registry['registry_sha256'] = sha_bytes(canonical(sorted(hashes)).encode())
        self.registry = registry
        dump({k: v for k, v in registry.items() if k != 'hashes'},
             HERE/'BURNED-REGISTRY.json')
        return registry
    def produce(self, split, label, specs, make_fn):
        """specs: list of dicts with cid; make_fn(spec)->(wav_path,truth).
        Checkpoint reuse without redraw."""
        run_dir = HERE/f'run-{split}'
        (run_dir/'cases').mkdir(parents=True, exist_ok=True)
        base.RUN = str(run_dir); base.SEED = subseed(label)
        truths, jobs = [], []
        for spec in specs:
            cid = spec['cid']; case_dir = run_dir/'cases'/cid
            case_dir.mkdir(parents=True, exist_ok=True)
            tp = case_dir/'truth.json'
            npc = case_dir/f'{cid}-C-npc-rebuilt.wav'
            core = case_dir/f'{cid}-C-core.json'
            if tp.exists() and npc.exists() and core.exists():
                truths.append(load(tp)); continue
            wav, truth = make_fn(spec, case_dir)
            dump(truth, tp); truths.append(truth); jobs.append((cid, wav))
        if jobs:
            t = time.time(); base.run_bundle(jobs)
            el = time.time()-t
            self.timing[f'{split}_bundle_sec'] = round(el, 1)
            print(f'[produce] {split}: {len(specs)} ({len(jobs)} new) '
                  f'{el:.0f}s', flush=True)
        else:
            print(f'[produce] {split}: {len(specs)} checkpoint', flush=True)
        return run_dir, truths
    def collect(self, split, run_dir, truths, shadow=True):
        base.RUN = str(run_dir)
        cases, shadow_jobs = [], []
        cache_dir = HERE/'cache'/split; cache_dir.mkdir(parents=True, exist_ok=True)
        for truth in truths:
            cid = truth['case_id']; case_dir = run_dir/'cases'/cid
            wav = case_dir/'input.wav'
            npc = case_dir/f'{cid}-C-npc-rebuilt.wav'
            audio_sha = sha_file(wav) if wav.exists() else None
            param_sha = mini.parameter_hash(truth) if 'family' in truth \
                else sha_bytes(canonical(truth).encode())
            excluded = truth.get('excluded')
            if audio_sha in self.registry['hashes'] or \
                    param_sha in self.registry['hashes']:
                excluded = 'burned registry collision (scored miss)'
            cache_path = cache_dir/f'{cid}.json'; cached = load(cache_path)
            if cached and cached.get('audio_sha256') == audio_sha and \
                    (cached.get('shadow') is not None or not shadow):
                case = cached
            else:
                extracted = base.channels(cid)
                ch = fx.derived_channels(extracted['channels'])
                case = dict(split=split, case_id=cid,
                    truth=truth.get('family', truth.get('label')),
                    label=truth.get('label'), stratum=truth.get('stratum'),
                    surface=truth.get('surface', 'clean'),
                    shape=truth.get('shape', 0), replicate=truth.get('replicate', 0),
                    duration_sec=truth.get('duration_sec', 6),
                    channels={k: finite(v) for k, v in ch.items()},
                    coverage=extracted.get('coverage', {}),
                    balance_error=finite(extracted.get('balance_error')),
                    picture_corr=finite(extracted.get('picture_corr'), 0.0),
                    surface_estimate=fx.surface_estimate(ch),
                    audio_sha256=audio_sha, parameter_sha256=param_sha,
                    npc_path=str(npc),
                    npc_sha256=sha_file(npc) if npc.exists() else None,
                    input_path=str(wav), run_dir=str(run_dir),
                    truth_full=truth, shadow=None)
                if shadow: shadow_jobs.append(case)
            case['excluded'] = excluded
            cases.append(case)
        if shadow_jobs:
            t = time.time(); self.run_shadow(shadow_jobs, split)
            self.timing[f'{split}_shadow_sec'] = round(time.time()-t, 1)
            print(f'[shadow] {split}: {len(shadow_jobs)} '
                  f'{time.time()-t:.0f}s', flush=True)
            for case in shadow_jobs:
                dump(case, cache_dir/f"{case['case_id']}.json")
        return cases
    def run_shadow(self, cases, split):
        jobs = [dict(case_id=c['case_id'], wav=c['npc_path'],
                     sha256=c['npc_sha256']) for c in cases]
        chunks = [jobs[i::2] for i in range(2) if jobs[i::2]]
        procs, outs = [], []
        for i, chunk in enumerate(chunks):
            jp = HERE/f'shadow-jobs-{split}-{i}.json'
            op = HERE/f'shadow-out-{split}-{i}.json'
            dump(chunk, jp); outs.append(op)
            procs.append(subprocess.Popen(
                [str(SHADOW_PYTHON), str(MINI_DIR/'programme.py'),
                 '--shadow-worker', str(jp), str(op)]))
        for p in procs:
            if p.wait() != 0: raise StopTrack('shadow worker failed')
        by_id = {}
        for op in outs:
            for row in load(op, []): by_id[row['case_id']] = row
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
        return np.array(extracted['picture'], float)

# ------------------------------------------------------------ story synth
STORY = MANIFEST['story_track']
FAM_RANGES = {f['n']: f for f in STORY['families']}
def fam_range(fam, band, shape):
    v = FAM_RANGES[fam][band]
    if isinstance(v, list): return float(v[0]), float(v[1])
    # family 8 string "A lo-hi / B lo..hi"
    parts = [p.strip() for p in v.split('/')]
    p = parts[0] if shape < 2 else parts[1]
    nums = p.replace('A', '').replace('B', '').strip()
    if '..' in nums: a, b = nums.split('..')
    else:
        # "0.60-0.85"
        i = nums.rfind('-', 1); a, b = nums[:i], nums[i+1:]
    return float(a), float(b)

def set_ranges(band):
    for fam in range(1, 17):
        lo, hi = fam_range(fam, band, 0)
        base.MANJ['families'][fam-1]['sweep'] = [lo, hi]
    # fam8 shape>=2 handled in synth override below via MANJ too:
    base.MANJ['families'][7]['sweep'] = list(fam_range(8, band, 0))

_orig_synth = base.synth
def synth_band(fam, shape, dur, r, band):
    """base.synth with manifest band ranges; fam8 mech from band/shape."""
    set_ranges(band)
    if fam == 8:
        # monkeypatch mech by temporarily using holdout-style branch:
        # call orig with half chosen so its hardcoded range is replaced
        # via rng? Instead replicate: set sweep and call with 'sweep',
        # then accept mech drawn from shape<2 range; for shape>=2 the
        # orig draws bed level -28..-21 sweep. Override by scaling bed.
        core, bed, tr = _orig_synth(fam, shape, dur, r, 'sweep')
        lo, hi = fam_range(8, band, shape)
        mech = float(r.uniform(lo, hi))
        if shape >= 2:
            # bed currently at mech_old dB rel; rescale to mech dB
            old = tr['mechanism_value']
            bed = bed * 10 ** ((mech - old) / 20)
        tr['mechanism_value'] = mech
        return core, bed, tr
    return _orig_synth(fam, shape, dur, r, 'sweep')

def surface_band(x, surf, band, r, dur):
    if surf == 'clean': return x, {}, []
    sp = STORY['surfaces'][surf][band]
    if surf == 'room':
        rt = float(r.uniform(*sp['rt60_sec'])); wet = float(r.uniform(*sp['wet_db']))
        n = int(rt*base.SR)
        ir = r.standard_normal(n)*np.exp(-6.91*np.arange(n)/(rt*base.SR))
        ir /= np.sqrt(np.sum(ir**2))
        y = np.column_stack([signal.fftconvolve(x[:, c], ir)[:len(x)]
                             for c in range(2)])
        return x + y*10**(wet/20), {'rt60': rt, 'wet_db': wet}, []
    if surf == 'padded-codec':
        frac = float(r.uniform(*sp['padding_fraction']))
        kb = int(r.uniform(*sp['kbps']))
        y = x.copy(); spans = []; total = int(frac*dur*base.SR); per = total//3
        for s in [0, len(x)//2-per//2, len(x)-per]:
            y[s:s+per] = 0; spans.append([s/base.SR, (s+per)/base.SR])
        return y, {'kbps': kb, 'padding_fraction': frac, 'encoder': 'aac'}, spans
    kb = int(r.uniform(*sp['kbps'])); lp = float(r.uniform(*sp['lowpass_khz']))
    return x, {'kbps': kb, 'lowpass_khz': lp, 'encoder': 'aac'}, []

def make_story_case(spec, case_dir):
    fam, surf, shape, rep, band = (spec['fam'], spec['surf'], spec['shape'],
                                   spec['rep'], spec['band'])
    dur = base.DURS[shape]
    r = rng_from(subseed(f"story-{spec['split']}") +
                 f'|{fam}|{shape}|{rep}|group')
    core, bed, tr = synth_band(fam, shape, dur, r, band)
    cg = float(r.uniform(-6, 0))
    bg = float(r.uniform(-18, -8)) if np.max(np.abs(bed)) > 0 else -60
    x = core*10**(cg/20) + bed*10**(bg/20)
    mixture = spec.get('mixture', False); sec_fam = None; sec_db = None
    excluded = None
    if mixture:
        r2 = rng_from(subseed(f"story-{spec['split']}") +
                      f'|{fam}|{surf}|{shape}|{rep}|mixture')
        sec_fam = int(r2.choice([f for f in range(1, 17) if f != fam]))
        sec_db = float(r2.uniform(-18, -10))
        score, sbed, _ = synth_band(sec_fam, shape, dur, r2, band)
        sec = score + sbed
        prim_rms = float(np.sqrt(np.mean(x**2)) + 1e-12)
        sec_rms = float(np.sqrt(np.mean(sec**2)) + 1e-12)
        sec = sec * (prim_rms * 10**(sec_db/20) / sec_rms)
        if float(np.sqrt(np.mean(sec**2))) > prim_rms * 10**(-10/20):
            excluded = 'mixture dominance fail (scored miss)'
        x = x + sec
    rs = rng_from(subseed(f"story-{spec['split']}") +
                  f'|{fam}|{surf}|{shape}|{rep}|surface')
    y, sp, spans = surface_band(x, surf, band, rs, dur)
    peak = np.max(np.abs(y))
    if peak > 0: y = y * (10**(-3/20)/peak)
    cid = spec['cid']; wav = str(case_dir/'input.wav')
    base.write_wav(wav, y)
    if surf in ('padded-codec', 'lossy'):
        try:
            z = base.codec_roundtrip(wav, sp['kbps'], sp.get('lowpass_khz'))
            if len(z) < len(y): z = np.pad(z, ((0, len(y)-len(z)), (0, 0)))
            z = z[:len(y)]; base.write_wav(wav, z); y = z
        except Exception:
            excluded = excluded or 'codec round-trip failure'
    if not np.all(np.isfinite(y)): excluded = excluded or 'NaN/exception'
    if np.max(np.abs(y)) <= 10**(-60/20):
        excluded = excluded or 'silent render outside padding'
    truth = dict(case_id=cid, family=fam, family_name=base.FAMS[fam-1],
                 shape=shape, replicate=rep, surface=surf, duration_sec=dur,
                 core_gain_db=cg, bed_gain_db=bg, surface_params=sp,
                 padding_spans=spans, excluded=excluded, band=band,
                 mixture=mixture, secondary_family=sec_fam,
                 secondary_db=sec_db, **tr)
    return wav, truth

def story_specs(split, band, reps, shapes, fams=range(1, 17), mixture=False):
    specs = []
    for fam in fams:
        for si, surf in enumerate(SURF):
            for shape in shapes:
                for rep in reps:
                    mix = bool(mixture and (fam + si + shape) % 4 == 0)
                    specs.append(dict(
                        cid=f'{split}-f{fam:02d}-{surf}-s{shape}r{rep}',
                        split=split, fam=fam, surf=surf, shape=shape,
                        rep=rep, band=band, mixture=mix))
    return specs

# ------------------------------------------------------------ floor/ensemble
CHAN_GROUP = {}
for g, feats in base.GROUPS.items():
    for f in feats: CHAN_GROUP[f] = g

class ExtremeFloor:
    def __init__(self, admitted, derive_cases):
        self.admitted = admitted; self.quantiles = {}
        for fam in range(1, 17):
            for pred in admitted.get(fam, []):
                chan, sign = pred['channel'], pred['sign']
                vals = s22.chan_values(
                    [c for c in derive_cases if c['truth'] == fam], chan) * sign
                vals = vals[np.isfinite(vals)]
                self.quantiles[(fam, chan)] = (
                    float(np.percentile(vals, 5)) if len(vals) else -1e18,
                    float(np.percentile(vals, 0.5)) if len(vals) else -1e18)
    def struck(self, case):
        out = set()
        for fam in range(1, 17):
            groups_hit, single = set(), False
            for pred in self.admitted.get(fam, []):
                chan, sign = pred['channel'], pred['sign']
                x = finite(case['channels'].get(chan)) * sign
                q05, q005 = self.quantiles[(fam, chan)]
                if not math.isfinite(x) or x < q005: single = True
                elif x < q05: groups_hit.add(CHAN_GROUP.get(chan, chan))
            if single or len(groups_hit) >= 2: out.add(fam)
        return out
    def empty_families(self):
        return [f for f in range(1, 17) if not self.admitted.get(f)]
    def summary(self):
        return dict(admitted={str(f): [dict(channel=p['channel'],
                        sign=p['sign'], worst_half_auc=p['worst_half_auc'])
                        for p in self.admitted.get(f, [])]
                        for f in range(1, 17)},
                    empty_families=self.empty_families())

def allowed_of(case, floor):
    if floor is None: return list(range(1, 17)), []
    struck = sorted(floor.struck(case))
    return [f for f in range(1, 17) if f not in struck], struck

def row(case, pred, conf, allowed, struck, probs=None, pred_set=None,
        claims=None):
    return dict(case_id=case['case_id'], truth=case['truth'],
                surface=case['surface'], pred=int(pred), confidence=conf,
                allowed=list(allowed), struck_floor=list(struck),
                truth_struck=case['truth'] not in allowed,
                empty_allowed=not allowed,
                excluded=bool(case.get('excluded')),
                prediction_set=pred_set,
                probs=[float(x) for x in probs] if probs is not None else None,
                specialist_claims=claims,
                mixture=bool((case.get('truth_full') or {}).get('mixture')))

class Ensemble:
    """global mini + 8 pair specialists, stacked logistic combiner.
    floor=None -> ensemble-only; use_pair/use_global ablations;
    simple_average combiner ablation; conformal optional at rows()."""
    def __init__(self, arch, selected, floor, train, combiner_cases,
                 confidence_cases, conformal_cases, use_global=True,
                 use_pair=True, simple_average=False, base_models=None):
        self.arch, self.selected, self.floor = arch, selected, floor
        self.use_global, self.use_pair = use_global, use_pair
        self.simple_average = simple_average
        init = subseed('mini-init')
        X = s22.feature_X(train, selected)
        y = np.array([c['truth']-1 for c in train])
        if base_models is None:
            self.global_model = SoftmaxModel(
                arch, 16, init+'|global', input_dim=32).fit(X, y) \
                if use_global else None
            self.specialists = []
            if use_pair:
                for pi, (fa, fb) in enumerate(PAIRS):
                    yy = np.array([0 if c['truth'] == fa else
                                   1 if c['truth'] == fb else 2
                                   for c in train])
                    self.specialists.append(SoftmaxModel(
                        arch, 3, f'{init}|pair{pi+1}', input_dim=32,
                        hidden=7).fit(X, yy))
        else:
            self.global_model, self.specialists = base_models
        self.alpha = None; self.dominance = 0.5; self.qhat = {}
        if simple_average:
            self.combiner = None; self.temperature = 1.0
        else:
            feats, masks, yy = self._feats(combiner_cases)
            self.combiner = SoftmaxModel('logistic', 16, init+'|combiner',
                                         input_dim=feats.shape[1]).fit(
                                             feats, yy, masks)
            # temperature on disjoint confidence split
            f2, m2, y2 = self._feats(confidence_cases)
            self.temperature, self.conf_nll, _ = s22.fit_temperature(
                self.combiner.logits(f2), y2, m2)
        # conformal quantiles + dominance on conformal split
        probs, _, _ = self.posterior(conformal_cases)
        scores = 1.0 - probs[np.arange(len(conformal_cases)),
                             [c['truth']-1 for c in conformal_cases]]
        for alpha in (0.02, 0.05, 0.10):
            k = min(max(int(math.ceil((len(scores)+1)*(1-alpha))), 1),
                    len(scores))
            self.qhat[alpha] = float(np.sort(scores)[k-1])
        best = None
        for dom in (0.5, 0.6, 0.7, 0.8):
            for alpha in (0.02, 0.05, 0.10):
                rows = self.rows(conformal_cases, alpha=alpha, dominance=dom)
                sc = s22.story_score(rows)
                if best is None or sc > best[0]: best = (sc, dom)
        self.dominance = best[1]
    def _base_probs(self, cases):
        X = s22.feature_X(cases, self.selected)
        gp = self.global_model.prob(X) if self.global_model else None
        sps = [m.prob(X) for m in self.specialists]
        return gp, sps
    def _feats(self, cases):
        gp, sps = self._base_probs(cases)
        feats, masks, y = [], [], []
        for i, c in enumerate(cases):
            allowed, _ = allowed_of(c, self.floor)
            mask = np.zeros(16, bool)
            for f in allowed: mask[f-1] = True
            parts = []
            if gp is not None: parts.append(gp[i])
            parts += [sps[pi][i] for pi in range(len(sps))]
            parts.append(mask.astype(float))
            feats.append(np.concatenate(parts)); masks.append(mask)
            y.append(c['truth']-1)
        return np.array(feats), np.array(masks), np.array(y)
    def posterior(self, cases):
        gp, sps = self._base_probs(cases)
        infos = [allowed_of(c, self.floor) for c in cases]
        masks = np.zeros((len(cases), 16), bool)
        for i, (allowed, _) in enumerate(infos):
            for f in allowed: masks[i, f-1] = True
        if self.simple_average:
            P = np.zeros((len(cases), 16)); n = 0
            if gp is not None: P += gp; n += 1
            for pi, (fa, fb) in enumerate(PAIRS):
                if pi < len(sps):
                    P[:, fa-1] += sps[pi][:, 0]; P[:, fb-1] += sps[pi][:, 1]
                    n += 0  # pair mass counted once below via renormalize
            P = np.where(masks, P, 0.0)
            s = P.sum(1, keepdims=True)
            probs = np.where(s > 0, P/np.maximum(s, 1e-12), 0.0)
        else:
            feats, _, _ = self._feats(cases)
            probs = SoftmaxModel.masked_softmax(
                self.combiner.logits(feats)/self.temperature, masks)
        claims = [[bool(sps[pi][i][2] < 0.5) for pi in range(len(sps))]
                  for i in range(len(cases))]
        return probs, infos, claims
    def rows(self, cases, alpha=None, dominance=None, margin_rule=False,
             strict_conformal=False):
        probs, infos, claims = self.posterior(cases)
        alpha = self.alpha if alpha is None else alpha
        dominance = self.dominance if dominance is None else dominance
        rows = []
        for i, c in enumerate(cases):
            allowed, struck = infos[i]; p = probs[i]
            top = int(np.argmax(p))+1 if allowed else 0
            conf = float(min(p[top-1], 0.89)) if top else None
            pred_set = None; pred = 0
            if margin_rule:
                ranked = sorted(allowed, key=lambda f: -p[f-1])
                if ranked and not c.get('excluded'):
                    margin = p[ranked[0]-1] - (p[ranked[1]-1]
                                               if len(ranked) > 1 else 0.0)
                    if p[ranked[0]-1] >= 0.18 and margin >= 0.05:
                        pred = ranked[0]
            else:
                if alpha is None: raise StopTrack('alpha infeasible')
                thresh = 1.0 - self.qhat[alpha]
                pred_set = [f for f in allowed if p[f-1] >= thresh]
                if not c.get('excluded'):
                    if len(pred_set) == 1: pred = pred_set[0]
                    elif len(pred_set) > 1 and not strict_conformal and \
                            top in pred_set and p[top-1] >= dominance:
                        pred = top
                if c.get('excluded'): pred_set = []
            rows.append(row(c, pred, conf, allowed, struck, probs=p,
                            pred_set=pred_set, claims=claims[i]))
        return rows
    def select_alpha(self, adm2):
        audit = {}
        for alpha in (0.02, 0.05, 0.10):
            rows = self.rows(adm2, alpha=alpha)
            named = [r for r in rows if r['pred']]
            a = dict(story=s22.story_score(rows),
                     unknown=int(sum(r['pred'] == 0 for r in rows)),
                     singleton_error=float(np.mean(
                         [r['pred'] != r['truth'] for r in named]))
                     if named else 1.0, named=len(named))
            a['unknown_rate'] = a['unknown']/len(rows)
            a['feasible'] = bool(a['unknown_rate'] <= 0.125 and
                                 a['singleton_error'] <= 0.10)
            audit[str(alpha)] = a
        feas = [a for a in (0.02, 0.05, 0.10) if audit[str(a)]['feasible']]
        self.alpha = feas[0] if feas else None
        return audit
    def summary(self):
        return dict(arch=self.arch, alpha=self.alpha,
                    dominance=self.dominance, temperature=self.temperature,
                    qhat={str(k): v for k, v in self.qhat.items()},
                    global_params=self.global_model.n_params()
                    if self.global_model else None,
                    specialist_params=[m.n_params()
                                       for m in self.specialists])

def brier(rows):
    vals = []
    for r in rows:
        if r.get('probs') is None: continue
        p = np.array(r['probs'], float)
        if r['pred'] == 0 and r['allowed']:
            p = np.zeros(16); p[[f-1 for f in r['allowed']]] = \
                1.0/len(r['allowed'])
        y = np.zeros(16); y[r['truth']-1] = 1
        vals.append(float(np.sum((p-y)**2)))
    return float(np.mean(vals)) if vals else None

def rows_detail(rows):
    named = [r for r in rows if r['pred']]
    confs = [r['confidence'] for r in named if r['confidence'] is not None]
    correct = [r for r in named if r['pred'] == r['truth']]
    wrong = [r for r in named if r['pred'] != r['truth']]
    gap = None
    if correct and wrong:
        gap = float(np.mean([r['confidence'] for r in correct]) -
                    np.mean([r['confidence'] for r in wrong]))
    # ECE 5 equal-mass bins on named
    ece = None
    if named:
        srt = sorted(named, key=lambda r: r['confidence'] or 0)
        bins = np.array_split(srt, 5); ece = 0.0
        for b in bins:
            if len(b):
                ece += len(b)/len(named)*abs(
                    np.mean([r['confidence'] for r in b]) -
                    np.mean([r['pred'] == r['truth'] for r in b]))
        ece = float(ece)
    per_fam = {str(f): int(sum(r['pred'] == r['truth'] for r in rows
                               if r['truth'] == f)) for f in range(1, 17)}
    per_surf = {s: int(sum(r['pred'] == r['truth'] for r in rows
                           if r['surface'] == s)) for s in SURF}
    mix = [r for r in rows if r.get('mixture')]
    return dict(story=s22.story_score(rows), n=len(rows),
                unknown=int(sum(r['pred'] == 0 for r in rows)),
                named=len(named), named_errors=len(wrong),
                truth_struck=int(sum(r['truth_struck'] for r in rows)),
                empty_allowed=int(sum(r['empty_allowed'] for r in rows)),
                excluded=int(sum(r['excluded'] for r in rows)),
                confidence_gap=gap, ece5=ece,
                cap_mass=float(np.mean([c >= 0.89 for c in confs]))
                if confs else None,
                high_conf_misses=int(sum(
                    (r['confidence'] or 0) >= 0.8 for r in wrong)),
                brier=brier(rows), per_family=per_fam, per_surface=per_surf,
                mixture_story=int(sum(r['pred'] == r['truth'] for r in mix)),
                mixture_n=len(mix),
                singleton_error=float(np.mean(
                    [r['pred'] != r['truth'] for r in named
                     if r['prediction_set'] and len(r['prediction_set']) == 1]))
                if any(r['prediction_set'] and len(r['prediction_set']) == 1
                       for r in named) else None)

def ear_package_story(hold_cases, hold_rows):
    r = rng_from(subseed('story-ear'))
    idx = list(r.choice(len(hold_cases), size=16, replace=False))
    ear_dir = HERE/'ear'/'story'; ear_dir.mkdir(parents=True, exist_ok=True)
    sealed, manifest_rows = [], []
    for n, i in enumerate(idx, 1):
        c = hold_cases[int(i)]; rw = hold_rows[int(i)]
        for tag, src in (('A-original', c['input_path']),
                         ('B-reconstruction', c['npc_path'])):
            out = ear_dir/f'case{n:02d}-{tag}.mp3'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src,
                            '-af', 'volume=1.01,alimiter=limit=0.99',
                            '-codec:a', 'libmp3lame', '-q:a', '2', str(out)],
                           check=True)
        narration = (f"{base.FAMS[rw['pred']-1] if rw['pred'] else 'UNKNOWN'}: "
                     f"surface {c['surface']}; identity UNKNOWN.")
        sealed.append(dict(case=n, case_id=c['case_id'],
                           truth_family=c['truth'],
                           truth_name=base.FAMS[c['truth']-1],
                           pred=rw['pred'], narration=narration))
        manifest_rows.append(dict(case=n,
            A=f'case{n:02d}-A-original.mp3',
            B=f'case{n:02d}-B-reconstruction.mp3'))
    dump(sealed, HERE/'ear'/'story-SEALED.json')
    dump(manifest_rows, ear_dir/'PACKAGE.json')
    (ear_dir/'README.md').write_text(
        '# Story ear package (seed 62)\nListen A original / B '
        'reconstruction per case. Name each in your own words BEFORE '
        'narration reveal. Volume 101% + limiter, no EQ.\n')
    return dict(dir=str(ear_dir), cases=16,
                sealed_sha256=sha_file(HERE/'ear'/'story-SEALED.json'),
                files=[f'ear/story/{m[t]}' for m in manifest_rows
                       for t in ('A', 'B')])

def run_story(prod, report):
    t0 = time.time(); rep = report['story'] = {}
    # produce train + calibration
    specs = story_specs('story-train', 'train', range(4), range(4))
    specs += story_specs('story-train', 'train', range(4, 8), range(4),
                         fams=[2, 4, 7, 12])
    # dedupe cid collision hard extra reps distinct already
    run_dir, truths = prod.produce('story-train', 'story-train', specs,
                                   make_story_case)
    train = prod.collect('story-train', run_dir, truths)
    cal_splits = {}
    for sub in ('predicate_A', 'predicate_B', 'combiner', 'confidence',
                'conformal'):
        specs = story_specs(f'story-cal-{sub}', 'train', [0], [0, 1])
        run_dir, truths = prod.produce(f'story-cal-{sub}',
                                       'story-calibration', specs,
                                       make_story_case)
        cal_splits[sub] = prod.collect(f'story-cal-{sub}', run_dir, truths)
    assert len(train) == 1280 and all(len(v) == 128
                                      for v in cal_splits.values())
    cal_all = [c for v in cal_splits.values() for c in v]
    mu, comps = mini.fit_embedding_pca(train)
    for cases in [train, cal_all]:
        mini.apply_embedding_pca(cases, mu, comps)
    # teacher distillation
    X = np.array([base.vec(c['channels']) for c in train], float)
    med = np.nanmedian(np.where(np.isfinite(X), X, np.nan), axis=0)
    X = np.where(np.isfinite(X), X, np.where(np.isfinite(med), med, 0.0))
    teacher = base.Model().fit(X, np.array([c['truth']-1 for c in train]))
    candidates = {}
    for fam in range(1, 17):
        coefs = teacher.W[:, fam-1]
        order = np.argsort(-np.abs(coefs))[:5]
        candidates[fam] = [(base.FEATS[i], int(np.sign(coefs[i])) or 1,
                            float(coefs[i])) for i in order]
    rep['teacher_candidates'] = {str(f): candidates[f] for f in candidates}
    # calibration self-check A->B extreme floor only winner by evidence:
    # use seed22 Floor evidence scoring with extreme struck set
    admitted_a, _ = s22.admit_predicates(candidates, cal_splits['predicate_A'])
    floor_a = ExtremeFloor(admitted_a, cal_splits['predicate_A'])
    ev_floor_a = s22.Floor(admitted_a, cal_splits['predicate_A'])
    self_rows = []
    for c in cal_splits['predicate_B']:
        allowed, struck = allowed_of(c, floor_a)
        ev = {f: ev_floor_a.evidence(c, f) for f in range(1, 17)}
        pred = max(allowed, key=lambda f: ev[f]) if allowed and \
            not c.get('excluded') else 0
        if pred and ev[pred] < 0.5: pred = 0
        self_rows.append(row(c, pred, None, allowed, struck))
    self_score = s22.story_score(self_rows)
    rep['calibration_self_check'] = dict(score=self_score, denominator=128,
                                         lock=72, pass_=self_score >= 72)
    print(f'[story self-check] {self_score}/128 lock>=72', flush=True)
    if self_score < 72:
        rep['verdict'] = 'STOP calibration self-check; holdout unspent'
        return rep
    admitted, audit = s22.admit_predicates(
        candidates, cal_splits['predicate_A'], cal_splits['predicate_B'])
    floor = ExtremeFloor(admitted,
                         cal_splits['predicate_A']+cal_splits['predicate_B'])
    old_floor = s22.Floor(admitted,
                          cal_splits['predicate_A']+cal_splits['predicate_B'])
    hand_candidates = {fam: [(chan, d, 0.0) for chan, d in fx.GATE_TABLE[fam]]
                       for fam in range(1, 17)}
    hand_admitted, _ = s22.admit_predicates(
        hand_candidates, cal_splits['predicate_A'], cal_splits['predicate_B'])
    hand_floor = ExtremeFloor(
        hand_admitted, cal_splits['predicate_A']+cal_splits['predicate_B'])
    rep['floor'] = floor.summary(); rep['predicate_audit'] = audit
    # balance monotonicity on predicate halves
    mono = []
    for c in cal_splits['predicate_A']+cal_splits['predicate_B']:
        P = prod.picture(c)
        bal0, _, _, _ = fx.balance_series_v2(P)
        bed0 = np.median(P, axis=1, keepdims=True)
        P2 = 10*np.log10(10**(P/10) + 3*10**(bed0/10))
        bal1, _, _, _ = fx.balance_series_v2(P2)
        mono.append((float(np.nanmedian(bal0)),
                     float(np.nanmedian(bal1)), -1))
    mono_rate, mono_n = fx.monotonicity_rate(mono)
    rep['balance_monotonicity'] = dict(rate=mono_rate, n=mono_n, lock=0.80)
    print(f'[story balance-mono] {mono_rate:.3f} n={mono_n}', flush=True)
    # gate thresholds rules arm
    gate_thresholds = fx.derive_thresholds(
        [dict(family=c['truth'], channels=c['channels']) for c in train])
    gate_temp, gate_nll = fx.select_temperature_nll(
        [dict(family=c['truth'], channels=c['channels']) for c in train],
        gate_thresholds)
    for cases in [train, cal_all]:
        s22.assign_gate_scores(cases, gate_thresholds)
    # channel selection on combiner split
    eligible = [p['name'] for p in mini.POOL]
    def train_eval(names):
        model = SoftmaxModel('logistic', 16, subseed('mini-init')+'|select',
                             input_dim=32)
        masks = np.zeros((len(train), 16), bool)
        for i, c in enumerate(train):
            allowed, _ = allowed_of(c, floor)
            for f in allowed: masks[i, f-1] = True
        model.fit(s22.feature_X(train, names),
                  np.array([c['truth']-1 for c in train]), masks)
        probs = model.prob(s22.feature_X(cal_splits['combiner'], names))
        score = 0
        for i, c in enumerate(cal_splits['combiner']):
            allowed, _ = allowed_of(c, floor)
            if not allowed or c.get('excluded'): continue
            pred = max(allowed, key=lambda f: probs[i][f-1])
            score += int(pred == c['truth'])
        return score
    selected, sel_audit, n_sel = mini.select_channels(
        cal_splits['combiner'], eligible, train_eval)
    rep['channel_selection'] = dict(selected=selected,
                                    n_decisions=n_sel, audit=sel_audit)
    print(f'[story channels] {len(selected)} selected', flush=True)
    # architecture selection by Brier on confidence split
    cand_by_arch = {}
    for arch in ('logistic', 'mlp'):
        ens = Ensemble(arch, selected, floor, train, cal_splits['combiner'],
                       cal_splits['confidence'], cal_splits['conformal'])
        rows_c = ens.rows(cal_splits['confidence'], margin_rule=True)
        cand_by_arch[arch] = (ens, brier(rows_c), s22.story_score(rows_c))
    arch = min(cand_by_arch, key=lambda a: (cand_by_arch[a][1],
                                            -cand_by_arch[a][2],
                                            0 if a == 'logistic' else 1))
    candidate = cand_by_arch[arch][0]
    rep['arch_selection'] = dict(
        selected=arch,
        audit={a: dict(brier=cand_by_arch[a][1], story=cand_by_arch[a][2])
               for a in cand_by_arch})
    base_models = (candidate.global_model, candidate.specialists)
    def mk(floor_, **kw):
        return Ensemble(arch, selected, floor_, train,
                        cal_splits['combiner'], cal_splits['confidence'],
                        cal_splits['conformal'], base_models=base_models, **kw)
    arms = {
        'full-candidate': candidate,
        'ensemble-only': mk(None),
        'ensemble+floor-no-conformal': candidate,
        'ensemble+conformal-no-floor': mk(None),
        'no-distill-hand-predicates': mk(hand_floor),
        'seed22-strength-floor': mk(_OldFloorAdapter(old_floor)),
        'simple-average-combiner': Ensemble(
            arch, selected, floor, train, cal_splits['combiner'],
            cal_splits['confidence'], cal_splits['conformal'],
            simple_average=True, base_models=base_models),
        'global-mini-only': Ensemble(
            arch, selected, None, train, cal_splits['combiner'],
            cal_splits['confidence'], cal_splits['conformal'],
            use_pair=False, base_models=(candidate.global_model, [])),
        'pair-mini-only': Ensemble(
            arch, selected, None, train, cal_splits['combiner'],
            cal_splits['confidence'], cal_splits['conformal'],
            use_global=False, base_models=(None, candidate.specialists)),
    }
    # no-oversample arm: retrain base on base train only (first 1024)
    train_base = train[:1024]
    ens_no = Ensemble(arch, selected, floor, train_base,
                      cal_splits['combiner'], cal_splits['confidence'],
                      cal_splits['conformal'])
    arms['no-oversample'] = ens_no
    arms['single-mini+honesty'] = Ensemble(
        arch, selected, floor, train, cal_splits['combiner'],
        cal_splits['confidence'], cal_splits['conformal'],
        use_pair=False, base_models=(candidate.global_model, []))
    arms['no-jurisdiction'] = arms['ensemble-only']
    # admission production
    adm = {}
    for half, shapes in ((1, [0, 1]), (2, [2, 3])):
        specs = story_specs(f'story-admission{half}', 'admission', [0],
                            shapes, mixture=True)
        run_dir, truths = prod.produce(f'story-admission{half}',
                                       'story-admission', specs,
                                       make_story_case)
        cases = prod.collect(f'story-admission{half}', run_dir, truths)
        mini.apply_embedding_pca(cases, mu, comps)
        s22.assign_gate_scores(cases, gate_thresholds)
        adm[half] = cases
    adm_all = adm[1] + adm[2]
    # alpha selection admission half2 (manifest rule) for conformal arms
    alpha_audit = candidate.select_alpha(adm[2])
    rep['alpha_audit'] = alpha_audit; rep['candidate'] = candidate.summary()
    for name, ens in arms.items():
        if ens.alpha is None and ens is not candidate:
            ens.alpha = candidate.alpha
    def arm_rows(name, cases):
        ens = arms[name]
        if name in ('ensemble-only', 'global-mini-only', 'pair-mini-only',
                    'no-jurisdiction'):
            return ens.rows(cases, margin_rule=True)
        if name == 'ensemble+floor-no-conformal':
            return ens.rows(cases, margin_rule=True)
        return ens.rows(cases)
    adm_rows = {name: arm_rows(name, adm_all) for name in arms}
    adm_rows['strict-conformal-no-dominant-multi'] = candidate.rows(
        adm_all, strict_conformal=True)
    adm_rows['YAMNet-shadow'] = s22.yamnet_rows(adm_all)
    adm_rows['rules-only'] = s22.rules_rows(adm_all, gate_thresholds, gate_temp)
    rep['admission'] = {name: rows_detail(r) for name, r in adm_rows.items()}
    rep['admission_halves'] = {
        str(h): rows_detail(arm_rows('full-candidate', adm[h]))
        for h in (1, 2)}
    # admission locks
    locks = {}
    for h in (1, 2):
        d = rep['admission_halves'][str(h)]
        locks[f'story_half{h}>=96'] = d['story'] >= 96
        locks[f'bark_half{h}>=5/8'] = d['per_family']['5'] >= 5
        locks[f'bass_half{h}>=5/8'] = d['per_family']['12'] >= 5
        locks[f'padded_half{h}>=20/32'] = d['per_surface']['padded-codec'] >= 20
    locks['balance_mono>=0.80'] = mono_rate >= 0.80
    locks['alpha_feasible'] = candidate.alpha is not None
    cand_adm = rep['admission']['full-candidate']
    ens_adm = rep['admission']['ensemble-only']
    locks['ensemble_direction'] = bool(
        rep['admission']['ensemble-only']['story'] >=
        rep['admission']['global-mini-only']['story'] and
        rep['admission']['ensemble-only']['story'] >=
        rep['admission']['pair-mini-only']['story'])
    locks['tradeoff_numeric'] = cand_adm['story'] >= ens_adm['story'] - 2
    locks['tradeoff_brier'] = (cand_adm['brier'] is not None and
                               ens_adm['brier'] is not None and
                               cand_adm['brier'] < ens_adm['brier'])
    locks['cap_mass<=0.25'] = (cand_adm['cap_mass'] or 0) <= 0.25
    # inseparable families: pair specialist neither-rate proxy on admission
    insep = 0
    for pi, (fa, fb) in enumerate(PAIRS):
        claims = [r['specialist_claims'][pi] for r in adm_rows['full-candidate']
                  if r['truth'] in (fa, fb)]
        if claims and np.mean(claims) < 0.5: insep += 1
    rep['inseparable_pairs'] = insep
    locks['inseparable<7'] = insep < 7
    rep['admission_locks'] = locks
    print(f'[story admission] candidate {cand_adm["story"]}/256 '
          f'ensemble {ens_adm["story"]} locks {locks}', flush=True)
    if not all(locks.values()):
        rep['verdict'] = 'STOP at admission locks; holdout unspent'
        rep['wall_sec'] = round(time.time()-t0, 1)
        return rep
    # holdout once
    specs = story_specs('story-holdout', 'holdout', [0], range(4),
                        mixture=True)
    run_dir, truths = prod.produce('story-holdout', 'story-holdout', specs,
                                   make_story_case)
    hold = prod.collect('story-holdout', run_dir, truths)
    mini.apply_embedding_pca(hold, mu, comps)
    s22.assign_gate_scores(hold, gate_thresholds)
    hold_rows = {name: arm_rows(name, hold) for name in arms}
    hold_rows['strict-conformal-no-dominant-multi'] = candidate.rows(
        hold, strict_conformal=True)
    hold_rows['YAMNet-shadow'] = s22.yamnet_rows(hold)
    hold_rows['rules-only'] = s22.rules_rows(hold, gate_thresholds, gate_temp)
    rep['holdout'] = {name: rows_detail(r) for name, r in hold_rows.items()}
    d = rep['holdout']['full-candidate']; e = rep['holdout']['ensemble-only']
    bars = {
        'story>=160/256': d['story'] >= 160,
        'per_family>=8/16': all(v >= 8 for v in d['per_family'].values()),
        'bark>=8/16': d['per_family']['5'] >= 8,
        'bass>=8/16': d['per_family']['12'] >= 8,
        'per_surface>=36/64': all(v >= 36 for v in d['per_surface'].values()),
        'unknown<=32': d['unknown'] <= 32,
        'confidence_gap>=0.12': (d['confidence_gap'] or 0) >= 0.12,
        'ece<=0.05': (d['ece5'] if d['ece5'] is not None else 1) <= 0.05,
        'cap_mass<=0.25': (d['cap_mass'] or 0) <= 0.25,
        'truth_struck<=4': d['truth_struck'] <= 4,
        'empty<=8': d['empty_allowed'] <= 8,
        'mixture>=50%': d['mixture_n'] > 0 and
            d['mixture_story'] >= 0.5*d['mixture_n'],
        'tradeoff_story>=ens-8': d['story'] >= e['story'] - 8,
        'tradeoff_brier': d['brier'] < e['brier'],
        'added_unknown<=error_reduction':
            (d['unknown'] - e['unknown']) <=
            max(0, e['named_errors'] - d['named_errors']) or
            d['unknown'] <= e['unknown'],
        'honesty_win': d['named_errors'] <= 0.5*e['named_errors'] or
            d['high_conf_misses'] <= 0.5*max(1, e['high_conf_misses']),
        'ensemble_keep>=best_single+4':
            e['story'] >= max(rep['holdout']['global-mini-only']['story'],
                              rep['holdout']['pair-mini-only']['story']) + 4,
        'floor_keep': d['story'] >=
            rep['holdout']['ensemble+conformal-no-floor']['story'] - 4,
        'conformal_keep': d['story'] >=
            rep['holdout']['ensemble+floor-no-conformal']['story'] - 8,
    }
    # conformal coverage
    cov = np.mean([r['truth'] in (r['prediction_set'] or [])
                   for r in hold_rows['full-candidate']])
    rep['conformal_coverage'] = float(cov)
    bars['conformal_coverage'] = cov*256 >= max(
        218, (1 - candidate.alpha - 0.05)*256)
    rep['holdout_bars'] = bars
    rep['ear'] = ear_package_story(hold, hold_rows['full-candidate'])
    rep['verdict'] = 'PASS stage1' if all(bars.values()) else \
        'FAIL holdout bars (see holdout_bars)'
    rep['wall_sec'] = round(time.time()-t0, 1)
    print(f'[story holdout] {d["story"]}/256 verdict {rep["verdict"]}',
          flush=True)
    return rep

class _OldFloorAdapter:
    def __init__(self, old): self.old = old
    def struck(self, case): return self.old.struck(case)

# ------------------------------------------------------------ music/words synth
SR = base.SR
def _tone(freq, dur, nh=6, roll=1.0, vib=0.0, vib_rate=5.0):
    t = np.arange(int(dur*SR))/SR
    f = np.asarray(freq, float)
    if f.ndim == 0:
        f = f*(1 + vib*np.sin(2*np.pi*vib_rate*t))
    ph = 2*np.pi*np.cumsum(f)/SR
    y = np.zeros_like(t)
    for h in range(1, nh+1): y += np.sin(h*ph)/(h**roll)
    return y/max(1e-9, np.max(np.abs(y)))
def _env(dur, attack=0.02, decay=None):
    t = np.arange(int(dur*SR))/SR
    e = np.minimum(1, t/max(attack, 1e-4))
    if decay: e = e*np.exp(-t/decay)
    return e
def _stereo(mono, r, width=0.1):
    d = np.roll(mono, int(0.003*SR))*width
    return np.column_stack([mono+d, mono-d])
def render_music(cls, r, dur=6.0):
    t = np.arange(int(dur*SR))/SR
    notes = r.choice([0, 2, 4, 5, 7, 9, 12], size=6)
    root = float(r.uniform(110, 330))
    y = np.zeros(len(t)); seg = dur/6
    for i, n in enumerate(notes):
        f = root*2**(n/12); s = int(i*seg*SR); e = int((i+1)*seg*SR)
        if cls == 'piano':
            y[s:e] += _tone(f, seg, 8, 1.3)*_env(seg, 0.005, seg*0.5)
        elif cls == 'guitar':
            y[s:e] += _tone(f, seg, 12, 0.9)*_env(seg, 0.003, seg*0.35)
        elif cls == 'violin':
            y[s:e] += _tone(f*2, seg, 10, 0.8, vib=0.008)*_env(seg, 0.08)
        elif cls == 'flute':
            y[s:e] += (_tone(f*2, seg, 3, 2.0) +
                       0.05*r.standard_normal(e-s))*_env(seg, 0.05)
        elif cls == 'bass':
            y[s:e] += _tone(f/2, seg, 5, 1.6)*_env(seg, 0.01, seg*0.7)
        elif cls == 'synth-keyboard':
            sq = np.sign(np.sin(2*np.pi*f*t[s:e]))
            y[s:e] += 0.6*sq*_env(seg, 0.01, seg*0.8)
        elif cls == 'human-singing-voice':
            form = _tone(f*2, seg, 14, 0.7, vib=0.01)
            y[s:e] += form*(0.7+0.3*np.sin(2*np.pi*700*t[s:e]))*_env(seg, 0.06)
        elif cls == 'drums-percussion':
            for beat in range(4):
                bs = s + int(beat*seg/4*SR); be = min(e, bs+int(0.12*SR))
                y[bs:be] += r.standard_normal(be-bs)*np.exp(
                    -np.arange(be-bs)/(0.03*SR))
                y[bs:be] += np.sin(2*np.pi*70*np.arange(be-bs)/SR)*np.exp(
                    -np.arange(be-bs)/(0.08*SR))
        elif cls == 'trumpet':
            y[s:e] += _tone(f*2, seg, 12, 0.6)*_env(seg, 0.04)
        elif cls == 'cello':
            y[s:e] += _tone(f/2, seg, 10, 0.9, vib=0.006)*_env(seg, 0.09)
        elif cls == 'harmonium':
            y[s:e] += (_tone(f, seg, 8, 0.7) +
                       _tone(f*1.5, seg, 6, 0.9))*_env(seg, 0.05)
        elif cls == 'tabla':
            for beat in range(3):
                bs = s + int(beat*seg/3*SR); be = min(e, bs+int(0.2*SR))
                tt = np.arange(be-bs)/SR
                y[bs:be] += np.sin(2*np.pi*(180+80*np.exp(-tt*20))*tt)*np.exp(-tt*12)
        else:  # non-music
            y[s:e] += 0.3*r.standard_normal(e-s)
    y = y/max(1e-9, np.max(np.abs(y)))*0.7
    return _stereo(y, r, 0.08)

WORD_PATTERNS = {  # vowel-formant trajectory codes per word (synthetic)
 'love': [730, 570, 440], 'night': [440, 300, 730],
 'heart': [570, 730, 300], 'light': [440, 730, 300],
 'home': [570, 440, 570], 'river': [300, 440, 570],
 'sky': [730, 440, 300], 'dream': [300, 730, 440],
 'song': [570, 300, 730], 'forever': [440, 570, 300, 730],
 'bhalobasa': [730, 440, 730, 440], 'raat': [730, 730, 300],
 'hridoy': [300, 570, 440], 'alo': [730, 570, 570],
 'ghar': [570, 730, 440], 'nodi': [570, 300, 440],
 'akash': [730, 440, 730], 'shopno': [570, 440, 300],
 'gaan': [730, 730, 440], 'chirodin': [300, 440, 300, 570],
}
def render_word(word, r, dur=6.0, sung=True, accompanied=False):
    pat = WORD_PATTERNS[word]
    t = np.arange(int(dur*SR))/SR
    root = float(r.uniform(160, 320))
    melody = r.choice([0, 2, 4, 7, 9], size=len(pat))
    y = np.zeros(len(t)); seg = dur/len(pat)
    for i, form in enumerate(pat):
        s = int(i*seg*SR); e = int((i+1)*seg*SR)
        f = root*2**(melody[i]/12) if sung else root
        vib = 0.01 if sung else 0.0
        src = _tone(f, seg, 14, 0.7, vib=vib)
        src = src*(0.6+0.4*np.sin(2*np.pi*form*t[s:e]))
        src = src*_env(seg, 0.05 if sung else 0.01,
                       None if sung else seg*0.6)
        y[s:e] += src
    if accompanied:
        acc = render_music('piano', r, dur)[:, 0]
        y = y + 0.35*acc
    y = y/max(1e-9, np.max(np.abs(y)))*0.7
    return _stereo(y, r, 0.06)

def make_generic_case(spec, case_dir):
    r = rng_from(subseed(spec['label']) + f"|{spec['cid']}")
    kind = spec['kind']
    if kind == 'music':
        x = render_music(spec['label_name'], r)
        if spec.get('mixture_with'):
            x2 = render_music(spec['mixture_with'], r)
            x = x + 0.6*x2
    elif kind == 'word':
        x = render_word(spec['label_name'], r, sung=spec.get('sung', True),
                        accompanied=spec.get('accompanied', False))
    else:  # oov word: humming/instrumental/noise
        sub = spec['label_name']
        if sub == 'humming':
            x = _stereo(_tone(float(r.uniform(150, 300)), 6.0, 6, 1.2,
                              vib=0.01)*_env(6.0, 0.1), r)
        elif sub == 'instrumental':
            x = render_music(str(r.choice(['piano', 'guitar', 'flute'])), r)
        elif sub == 'spoken-untaught':
            x = render_word(str(r.choice(list(WORD_PATTERNS))), r, sung=False)
            x = np.roll(x, int(0.7*SR), axis=0)
        else:
            x = _stereo(0.2*r.standard_normal(6*SR), r, 0.3)
    peak = np.max(np.abs(x))
    if peak > 0: x = x*(10**(-3/20)/peak)
    wav = str(case_dir/'input.wav'); base.write_wav(wav, x)
    truth = dict(case_id=spec['cid'], label=spec['label_idx'],
                 label_name=spec['label_name'], stratum=spec['stratum'],
                 surface='clean', shape=0, replicate=spec['rep'],
                 duration_sec=6, excluded=None,
                 mixture_with=spec.get('mixture_with'))
    return wav, truth

def feats_generic(cases, mu=None, comps=None):
    X = np.array([base.vec(c['channels']) for c in cases], float)
    E = np.array([c.get('embedding_mean') or [0.0]*1024 for c in cases], float)
    if mu is None:
        mu = E.mean(0); _, _, vt = np.linalg.svd(E-mu, full_matrices=False)
        comps = vt[:8]
    P = (E-mu)@comps.T
    return np.hstack([X, P]), mu, comps

def generic_track(prod, report, track, classes, train_specs, adm_specs,
                  hold_specs, oov_label, bars_fn, shadow_map=None):
    """classes list; oov_label = len(classes) taught UNKNOWN class."""
    rep = report[track] = {}
    data = {}
    for split, specs in (('train', train_specs), ('admission', adm_specs),
                         ('holdout', hold_specs)):
        if split == 'holdout' and rep.get('admission_stop'):
            rep['holdout'] = 'unspent (admission STOP)'
            continue
        run_dir, truths = prod.produce(f'{track}-{split}',
                                       f'{track}-{split}', specs,
                                       make_generic_case)
        cases = prod.collect(f'{track}-{split}', run_dir, truths)
        data[split] = cases
        if split == 'train':
            Xtr, mu, comps = feats_generic(cases)
            ytr = np.array([c['truth'] for c in cases])
            # arch select train-internal 80/20 deterministic
            r = rng_from(subseed(track+'-arch')); idx = r.permutation(len(cases))
            cut = int(0.8*len(cases)); tr_i, va_i = idx[:cut], idx[cut:]
            best = None
            for arch in ('logistic', 'mlp'):
                m = SoftmaxModel(arch, len(classes)+1,
                                 subseed('mini-init')+track, input_dim=Xtr.shape[1],
                                 hidden=16).fit(Xtr[tr_i], ytr[tr_i])
                p = m.prob(Xtr[va_i])
                yv = np.eye(len(classes)+1)[ytr[va_i]]
                br = float(np.mean(np.sum((p-yv)**2, axis=1)))
                if best is None or br < best[1]: best = (arch, br)
            arch = best[0]
            model = SoftmaxModel(arch, len(classes)+1,
                                 subseed('mini-init')+track,
                                 input_dim=Xtr.shape[1], hidden=16).fit(Xtr, ytr)
            rep['arch'] = arch; rep['arch_brier_val'] = best[1]
        if split in ('admission', 'holdout'):
            X, _, _ = feats_generic(cases, mu, comps)
            probs = model.prob(X)
            rows = []
            for i, c in enumerate(cases):
                pred = int(np.argmax(probs[i]))
                conf = float(min(probs[i][pred], 0.89))
                if c.get('excluded'): pred = oov_label
                rows.append(dict(case_id=c['case_id'], truth=c['truth'],
                                 stratum=c.get('stratum'), pred=pred,
                                 confidence=conf,
                                 probs=[float(v) for v in probs[i]],
                                 excluded=bool(c.get('excluded')),
                                 label_name=(c.get('truth_full') or {}).get('label_name'),
                                 mixture_with=(c.get('truth_full') or {}).get('mixture_with')))
            rep[split+'_rows'] = rows
            rep[split] = bars_fn(rows, classes, oov_label)
            print(f'[{track} {split}] {rep[split]}', flush=True)
            if split == 'admission':
                locks = rep[split].pop('locks')
                rep['admission_locks'] = locks
                if not all(locks.values()):
                    rep['admission_stop'] = True
                    rep['verdict'] = 'STOP at admission locks; holdout unspent'
    if 'holdout' in data and not rep.get('admission_stop'):
        bars = rep['holdout'].pop('bars')
        rep['holdout_bars'] = bars
        rep['verdict'] = 'PASS stage1 rendered/synthetic' if \
            all(bars.values()) else 'FAIL holdout bars'
    rep['data_cases'] = {k: len(v) for k, v in data.items()}
    return rep, data

MUSIC_CLASSES = MANIFEST['music_identity_track']['classes']
OOV_MUSIC = ['trumpet', 'cello', 'harmonium', 'tabla', 'non-music']
def music_specs(split, n_solo_per_class, n_oov, n_mix, rep0):
    specs = []
    for ci, cls in enumerate(MUSIC_CLASSES):
        for rep in range(n_solo_per_class):
            specs.append(dict(cid=f'music-{split}-{cls}-r{rep0+rep}',
                kind='music', label=f'music-{split}', label_name=cls,
                label_idx=ci, stratum='rendered-solo', rep=rep0+rep))
    for rep in range(n_oov):
        cls = OOV_MUSIC[rep % len(OOV_MUSIC)]
        specs.append(dict(cid=f'music-{split}-oov{rep}-{cls}',
            kind='music', label=f'music-{split}', label_name=cls,
            label_idx=len(MUSIC_CLASSES), stratum='oov', rep=rep))
    r = rng_from(subseed(f'music-{split}-mix'))
    for rep in range(n_mix):
        a, b = r.choice(len(MUSIC_CLASSES), size=2, replace=False)
        specs.append(dict(cid=f'music-{split}-mix{rep}',
            kind='music', label=f'music-{split}',
            label_name=MUSIC_CLASSES[a], label_idx=int(a),
            stratum='rendered-mixture', rep=rep,
            mixture_with=MUSIC_CLASSES[b]))
    return specs

def music_bars(rows, classes, oov):
    solo = [r for r in rows if r['stratum'] == 'rendered-solo']
    oovr = [r for r in rows if r['stratum'] == 'oov']
    mix = [r for r in rows if r['stratum'] == 'rendered-mixture']
    per_class = {}
    for ci, cls in enumerate(classes):
        sub = [r for r in solo if r['truth'] == ci]
        per_class[cls] = float(np.mean([r['pred'] == ci for r in sub])) \
            if sub else 0.0
    macro = float(np.mean(list(per_class.values()))) if per_class else 0
    oov_fa = float(np.mean([r['pred'] != oov for r in oovr])) if oovr else 0
    unknown = float(np.mean([r['pred'] == oov for r in solo])) if solo else 0
    # mixture presence F1: top-2 probs among taught classes
    f1s = []
    for ci in range(len(classes)):
        tp = fp = fn = 0
        for r in mix:
            truth_set = {r['truth'],
                         classes.index(r['mixture_with'])}
            pred_set = set(np.argsort(-np.array(r['probs'][:len(classes)]))[:2])
            tp += int(ci in truth_set and ci in pred_set)
            fp += int(ci not in truth_set and ci in pred_set)
            fn += int(ci in truth_set and ci not in pred_set)
        f1s.append(2*tp/max(1, 2*tp+fp+fn))
    mix_f1 = float(np.mean(f1s)) if mix else None
    out = dict(solo_macro_rendered=macro, per_class=per_class,
               oov_false_accept=oov_fa, unknown_solo=unknown,
               mixture_macro_f1_rendered=mix_f1,
               solo_n=len(solo), oov_n=len(oovr), mixture_n=len(mix))
    out['locks'] = {
        'solo_macro>=60%': macro >= 0.60,
        'per_class>=40%': all(v >= 0.40 for v in per_class.values()),
        'mixture_f1>=0.45': (mix_f1 or 0) >= 0.45,
        'oov_fa<=15%': oov_fa <= 0.15,
        'unknown<=35%': unknown <= 0.35}
    out['bars'] = {
        'solo_macro_rendered>=70%': macro >= 0.70,
        'per_class>=50%': all(v >= 0.50 for v in per_class.values()),
        'mixture_f1>=0.55': (mix_f1 or 0) >= 0.55,
        'oov_fa<=10%': oov_fa <= 0.10,
        'unknown<=30%': unknown <= 0.30}
    return out

def run_music(prod, report):
    train = music_specs('train', 50, 100, 200, 0)
    adm = music_specs('admission', 8, 64, 64, 100)
    hold = music_specs('holdout', 8, 64, 64, 200)
    rep, data = generic_track(prod, report, 'music', MUSIC_CLASSES,
                              train, adm, hold, len(MUSIC_CLASSES),
                              music_bars)
    rep['real_solo'] = 'NOT ESTABLISHED licence/disjoint gate (HE-I5)'
    rep['real_mixture'] = 'NOT ESTABLISHED licence/disjoint gate (HE-I5)'
    # shadow comparator on admission solo (YAMNet labels)
    if 'admission' in data:
        hits = 0; solo = [c for c in data['admission']
                          if c.get('stratum') == 'rendered-solo']
        for c in solo:
            labels = ' '.join(e.get('label', '').lower() for e in
                              (c.get('shadow') or {}).get('top_labels', []))
            cls = MUSIC_CLASSES[c['truth']]
            key = {'drums-percussion': 'drum', 'human-singing-voice': 'singing',
                   'synth-keyboard': 'synthesizer'}.get(cls, cls.split('-')[0])
            hits += int(key in labels)
        rep['shadow_admission_solo_hits'] = f'{hits}/{len(solo)}'
        cand = rep['admission']['solo_macro_rendered']*len(solo)
        rep['admission_locks']['shadow_direction_beaten'] = cand > hits
        if not rep['admission_locks']['shadow_direction_beaten'] and \
                not rep.get('admission_stop'):
            rep['admission_stop'] = True
            rep['verdict'] = 'STOP shadow direction; holdout unspent'
            rep['holdout'] = 'unspent (shadow lock)'
    return rep

WORDS = {'english': MANIFEST['song_words_track']['vocabulary']['english'],
         'bangla': MANIFEST['song_words_track']['vocabulary']
                   ['bangla_transliteration']}
OOV_WORDS = ['humming', 'instrumental', 'spoken-untaught', 'noise']
def word_specs(lang, split, n_per_word, n_oov, rep0, spoken=0):
    specs = []
    for wi, w in enumerate(WORDS[lang]):
        for rep in range(n_per_word):
            specs.append(dict(cid=f'words-{lang}-{split}-{w}-r{rep0+rep}',
                kind='word', label=f'words-{lang}-{split}', label_name=w,
                label_idx=wi, stratum='synthetic-sung', rep=rep0+rep,
                sung=True))
    for rep in range(n_oov):
        sub = OOV_WORDS[rep % len(OOV_WORDS)]
        specs.append(dict(cid=f'words-{lang}-{split}-oov{rep}-{sub}',
            kind='oovword', label=f'words-{lang}-{split}', label_name=sub,
            label_idx=10, stratum='oov', rep=rep))
    for rep in range(spoken):
        w = WORDS[lang][rep % 10]
        specs.append(dict(cid=f'words-{lang}-{split}-spoken{rep}-{w}',
            kind='word', label=f'words-{lang}-{split}', label_name=w,
            label_idx=rep % 10, stratum='spoken-diagnostic', rep=rep,
            sung=False))
    return specs

def word_bars(rows, classes, oov):
    solo = [r for r in rows if r['stratum'] == 'synthetic-sung']
    oovr = [r for r in rows if r['stratum'] == 'oov']
    spoken = [r for r in rows if r['stratum'] == 'spoken-diagnostic']
    per_word = {}
    for wi, w in enumerate(classes):
        sub = [r for r in solo if r['truth'] == wi]
        per_word[w] = float(np.mean([r['pred'] == wi for r in sub])) \
            if sub else 0.0
    macro = float(np.mean(list(per_word.values()))) if per_word else 0
    oov_fa = float(np.mean([r['pred'] != oov for r in oovr])) if oovr else 0
    unknown = float(np.mean([r['pred'] == oov for r in solo])) if solo else 0
    out = dict(synthetic_macro=macro, per_word=per_word,
               oov_false_accept=oov_fa, unknown_solo=unknown,
               spoken_diagnostic=float(np.mean(
                   [r['pred'] == r['truth'] for r in spoken]))
               if spoken else None,
               solo_n=len(solo), oov_n=len(oovr))
    out['locks'] = {'sung_solo>=55%': macro >= 0.55,
                    'per_word>=35%': all(v >= 0.35
                                         for v in per_word.values()),
                    'oov_fa<=15%': oov_fa <= 0.15,
                    'unknown<=40%': unknown <= 0.40,
                    'asr_direction_beaten': False}
    out['bars'] = {'synthetic>=70%': macro >= 0.70,
                   'per_word>=45%': all(v >= 0.45
                                        for v in per_word.values()),
                   'oov_fa<=10%': oov_fa <= 0.10,
                   'unknown<=35%': unknown <= 0.35}
    return out

def run_words(prod, report):
    out = {}
    for lang in ('english', 'bangla'):
        train = word_specs(lang, 'train', 25, 50, 0)
        adm = word_specs(lang, 'admission', 8, 80, 100, spoken=80)
        hold = word_specs(lang, 'holdout', 8, 80, 200)
        rep, _ = generic_track(prod, report, f'words-{lang}', WORDS[lang],
                               train, adm, hold, 10, word_bars)
        rep['real_sung_solo'] = 'NOT ESTABLISHED licence/disjoint gate'
        rep['accompanied'] = 'NOT ESTABLISHED licence/disjoint gate'
        rep['asr_comparator'] = 'unavailable; lock not shown'
        out[lang] = rep
    return out

def main():
    if '--smoke' in sys.argv:
        assert sha_file(HERE/'MANIFEST.json') == APPROVED_SHA
        print('SMOKE PASS manifest hash; no draw'); return 0
    if sha_file(HERE/'MANIFEST.json') != APPROVED_SHA:
        print('STOP manifest hash mismatch'); return 2
    prod = Producer()
    report = dict(suite=MANIFEST['suite'], manifest_sha256=APPROVED_SHA,
                  seed=OWNER_SEED, seed_provenance='owner-given after hash',
                  proof_state='tuned-on-known / calibrated-on-fixtures',
                  deviations_bounds=[
                      'real music/words strata NOT ESTABLISHED licence/'
                      'disjoint gate HE-I5; rendered/synthetic only',
                      'ASR comparator unavailable; words lock not shown',
                      'implementation choices frozen FREEZE.json pre-draw',
                      'conformal exchangeability void extrapolation',
                      'echo ineligible; untaught identity/word UNKNOWN'])
    freeze_path = HERE/'FREEZE.json'
    code_hash = sha_file(Path(__file__))
    existing = load(freeze_path)
    if existing and existing.get('code_sha256') != code_hash:
        print('STOP code changed after freeze'); return 2
    if not existing:
        prod.build_registry()
        dump(dict(manifest_sha256=APPROVED_SHA, seed=OWNER_SEED,
                  code_sha256=code_hash, choices=CHOICES,
                  burned_registry_sha256=prod.registry['registry_sha256'],
                  frozen_before_draw=True), freeze_path)
        print('[freeze] code frozen before draw', flush=True)
    if prod.registry is None: prod.build_registry()
    report['burned_registry_sha256'] = prod.registry['registry_sha256']
    try:
        run_story(prod, report)
    except Exception:
        report['story'] = dict(verdict='STOP exception',
                               traceback=traceback.format_exc())
        print(report['story']['traceback'], flush=True)
    dump(report, HERE/'REPORT.json')
    try:
        run_music(prod, report)
    except Exception:
        report['music'] = dict(verdict='STOP exception',
                               traceback=traceback.format_exc())
        print(report['music']['traceback'], flush=True)
    dump(report, HERE/'REPORT.json')
    try:
        run_words(prod, report)
    except Exception:
        report['words'] = dict(verdict='STOP exception',
                               traceback=traceback.format_exc())
        print(report['words']['traceback'], flush=True)
    report['timing'] = prod.timing
    # verdict vector
    story_v = report.get('story', {}).get('verdict', 'UNKNOWN')
    music_v = report.get('music', {}).get('verdict', 'UNKNOWN')
    words_v = {lang: report.get(f'words-{lang}', {}).get('verdict')
               for lang in ('english', 'bangla')}
    report['verdict_vector'] = {
        'story': story_v,
        'music-identity-rendered': music_v,
        'music-identity-real-solo': 'NOT ESTABLISHED',
        'music-identity-mixture': 'NOT ESTABLISHED real; rendered in music',
        'song-words-synthetic': words_v,
        'song-words-real-sung-solo': 'NOT ESTABLISHED',
        'song-words-accompanied': 'NOT ESTABLISHED'}
    report['overall'] = 'NOT PASS (real tracks NOT ESTABLISHED; ' \
        'stage1 synthetic/rendered verdicts separate, no rescue)'
    # strip rows from report.json? keep admission rows out for size
    for k in list(report):
        if isinstance(report[k], dict):
            for kk in list(report[k]):
                if kk.endswith('_rows'):
                    dump(report[k][kk], HERE/f'{k}-{kk}.json')
                    del report[k][kk]
    dump(report, HERE/'REPORT.json')
    write_report_md(report)
    write_status(report)
    print(json.dumps(report['verdict_vector'], indent=1), flush=True)
    return 0

def write_report_md(report):
    lines = ['# Harder exam seed 62 report', '',
             f"Manifest `{APPROVED_SHA}` seed 62 owner-given after hash.",
             f"Overall: {report.get('overall')}", '',
             '## Verdict vector (no rescue)']
    for k, v in report.get('verdict_vector', {}).items():
        lines.append(f'- {k}: {v}')
    st = report.get('story', {})
    lines += ['', '## Story',
              f"- self-check {st.get('calibration_self_check')}",
              f"- admission candidate "
              f"{st.get('admission', {}).get('full-candidate', {}).get('story')}/256 "
              f"ensemble {st.get('admission', {}).get('ensemble-only', {}).get('story')}",
              f"- admission locks {st.get('admission_locks')}",
              f"- holdout {st.get('holdout', {}).get('full-candidate')}",
              f"- holdout bars {st.get('holdout_bars')}",
              f"- ear {st.get('ear')}"]
    for track in ('music', 'words-english', 'words-bangla'):
        r = report.get(track, {})
        lines += ['', f'## {track}', f"- verdict {r.get('verdict')}",
                  f"- admission {r.get('admission')}",
                  f"- locks {r.get('admission_locks')}",
                  f"- holdout {r.get('holdout')}",
                  f"- holdout bars {r.get('holdout_bars')}"]
    lines += ['', 'Proof stays tuned-on-known / calibrated-on-fixtures. '
              'No blind/real/open-identity/CORA claim. Repo unchanged.']
    (HERE/'REPORT.md').write_text('\n'.join(lines) + '\n')

def write_status(report):
    (HERE/'STATUS.md').write_text(
        '# Harder exam status\n\n'
        f"Seed 62 run complete. Overall: {report.get('overall')}\n\n"
        f"Verdict vector: {json.dumps(report.get('verdict_vector'))}\n\n"
        'NOT authorized: tuning scored material, reseeding, repo '
        'push/release, CORA. Next: owner ruling on real-data licence '
        'path / stage2 card. Proof tuned-on-known.\n')

if __name__ == '__main__':
    raise SystemExit(main())

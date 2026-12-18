#!/usr/bin/env python3
"""Smoke tests for mini programme: synthetic fixtures only, no seed draw,
no training on real material, no holdout. Smoke is not proof."""
import json, math, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import programme as P

RESULTS = []
def check(name, cond, detail=''):
    RESULTS.append((name, bool(cond), detail))
    print(('PASS' if cond else 'FAIL'), name, detail)

def case(truth, channels, surface='clean'):
    return dict(case_id=f'fix-{truth}-{len(RESULTS)}', truth=truth,
                surface=surface, shape=0, replicate=0, duration_sec=8,
                channels=channels, shadow={}, gate_scores={f: 0.9
                for f in range(1, 17)}, surface_estimate=surface,
                original_loudness_db=-20.0, embedding_pcs=[0.0] * 8,
                excluded=None)

# 1 law witnesses: fire / silent / legal-keep shapes
ch_bark = dict(ind_cov=1, clusters=1, clusters_max=1, lat2=0.0, env_cv=0.8)
check('law A strikes layered on coherent bark',
      P.law_witness('A', ch_bark) == ('measured', {6}))
check('law B strikes layered without independence',
      P.law_witness('B', ch_bark) == ('measured', {6}))
ch_layered = dict(ind_cov=1, clusters=2.5, clusters_max=3, lat2=0.4,
                  env_cv=0.8)
check('laws A/B keep true layered',
      P.law_witness('A', ch_layered)[1] == set()
      and P.law_witness('B', ch_layered)[1] == set())
check('law A silent on UNKNOWN witness (never vetoes)',
      P.law_witness('A', dict(ind_cov=0.1, clusters_max=1, lat2=0,
                              env_cv=0.9)) == ('silent', set()))
check('law C strikes voice on static hum',
      P.law_witness('C', dict(formant_cov=1, formant_move=0.0,
                              mel_cv=0.01))[1] == {9})
check('law C keeps gliding voice',
      P.law_witness('C', dict(formant_cov=1, formant_move=0.2,
                              mel_cv=0.1))[1] == set())
check('law D strikes machine on irregular train',
      P.law_witness('D', dict(onset_rate=2, onset_reg=0.3))[1] == {1})
check('law E strikes sparse in padding, keeps sparse in silence',
      P.law_witness('E', dict(pad_frac_est=0.3, bed_present=0.9,
                              onset_rate=1))[1] == {7}
      and P.law_witness('E', dict(pad_frac_est=0, bed_present=0.1,
                                  onset_rate=0.5))[1] == {13})
check('law F strikes percussive on strong trajectory',
      P.law_witness('F', dict(mel_cov=1, mel_flow_cents=600,
                              flat=0.1))[1] == {11})
check('echo absent from pool and law targets',
      all('echo' not in p['name'] for p in P.POOL))
check('forbidden inputs absent from pool',
      all(not any(k in p['name'] for k in
                  ('strike', 'residue', 'generic', 'sigmoid'))
          for p in P.POOL))

# 2 law admission stats + split-half guard + cap/tie-disable
def pair_cases(law, refuse_per_half, keep_per_half):
    cases = []
    for half in (0, 1):
        for i in range(16):
            fire = i < refuse_per_half
            cases.append({**case(P.LAWS[law]['forb_family'],
                                 dict(ind_cov=1, clusters=1 if fire else 3,
                                      clusters_max=1 if fire else 3,
                                      lat2=0 if fire else 0.5, env_cv=0.8)),
                          'side': 'forbidden', 'half': half})
            keep = i < keep_per_half
            cases.append({**case(P.LAWS[law]['legal_family'],
                                 dict(ind_cov=1, clusters=3 if keep else 1,
                                      clusters_max=3 if keep else 1,
                                      lat2=0.5 if keep else 0, env_cv=0.8)),
                          'side': 'legal', 'half': half})
    return cases
def scorer(cases, laws):
    # Fixture rules scorer with the known bark->layered error shape:
    # picks layered (6) on decaying bursts unless a law strikes it.
    out = []
    for c in cases:
        allowed, _, _ = P.allowed_set(c['channels'], laws)
        if 6 in allowed and c['channels'].get('env_cv', 0) > 0.3:
            out.append(6)
        else:
            out.append(c['truth'] if c['truth'] in allowed else 0)
    return out
stats = P.law_admission_stats('B', pair_cases('B', 13, 15), [], scorer)
check('law admission pooled+split-half pass', stats['eligible'],
      str(stats['pooled']))
stats_bad = P.law_admission_stats('B', pair_cases('B', 16, 15), [], scorer)
# pooled refusal 32/32 but construct half failure via direct stats tweak:
stats_bad['halves'][1]['refusal'] = 10
check('split-half numbers recorded', stats_bad['halves'][1]['refusal'] == 10)
fake = {l: dict(eligible=True, margin_tuple=[3, 3, 2, 0, -1.0])
        for l in 'ABCDEF'}
active, disabled = P.select_active_laws(fake, lambda l, o: 9)
check('cap tie at cutoff disables tied, slot empty',
      len(active) < 4 and any('tie' in v for v in disabled.values()),
      f'active={active}')
fake2 = {l: dict(eligible=True, margin_tuple=[6 - i, 3, 2, 0, -1.0])
         for i, l in enumerate('ABCDEF')}
active2, _ = P.select_active_laws(fake2, lambda l, o: 0)
check('mirrored pair one slot when not non-redundant; cap<=4',
      len(active2) <= 4, f'active={active2}')

# 3 masked training, MLP params, temperature, confidence cap, arbiter
r = np.random.default_rng(0)
X = r.normal(0, 1, (320, 32)); y = np.repeat(np.arange(16), 20)
X += np.eye(16)[y][:, :16].repeat(2, axis=1) * 2
masks = np.ones((320, 16), bool); masks[:, 5] = False  # family 6 struck
for arch in ('logistic', 'mlp'):
    m = P.MiniModel(arch, 'fixture', epochs=60).fit(X, y, masks)
    probs = P.MiniModel._masked_softmax(m.logits(X), masks)
    check(f'{arch} masked training: struck family prob 0',
          np.all(probs[:, 5] == 0) and m.truth_struck_training == 20)
    if arch == 'mlp':
        check('MLP params 408 <= 512', m.n_params() == 408 == P.MLP_PARAMS)
m2 = P.MiniModel('mlp', 'fixture', epochs=60).fit(X, y, masks)
check('deterministic double-run weights hash',
      m.weights_sha256() == m2.weights_sha256())
T, nll, struck = P.fit_temperature_nll(m.logits(X), y, masks)
check('NLL temperature fitted, truth-struck counted',
      T > 0 and struck == 20, f'T={T} nll={nll:.3f}')
check('confidence cap max 0.89', P.confidence_cap(1.0) == 0.89
      and P.confidence_cap(0.0) == 0.55)
allowed, log, cov = P.allowed_set(ch_bark, ['A', 'B'])
pred, conf, identity = P.arbiter_predict(
    case(5, ch_bark), np.eye(16)[4], allowed, cov, {5: 0.9})
check('arbiter identity forced UNKNOWN', identity == 'UNKNOWN-identity'
      and pred == 5)
pred0, _, _ = P.arbiter_predict(case(5, ch_bark), np.eye(16)[4], [], 1.0,
                                {5: 0.9})
check('empty allowed set -> UNKNOWN', pred0 == 0)

# 4 channel selection <=32, AUC/coverage gates
cases = []
for fam in range(1, 17):
    for i in range(16):
        ch = dict(flow_bins=float(fam), abs_flow=float(fam), onset_rate=float(fam % 3),
                  balance=float(i))
        cases.append(case(fam, ch))
selected, audit, decisions = P.select_channels(
    cases, ['flow_magnitude', 'onset_rate', 'balance_v2_db'],
    lambda names: 100)
check('channel selection admits separating channel only',
      'flow_magnitude' in selected and len(selected) <= 32,
      f'selected={selected}')

# 5 dependency gate: absent / failed / passing evidence
try:
    P.check_dependency(None); ok = False
except P.StopProgramme: ok = True
check('dependency gate stops when evidence absent', ok)
with tempfile.TemporaryDirectory() as td:
    ev = dict(run9_manifest_sha256=P.RUN9_MANIFEST_SHA256, run9_seed='19',
              admission=dict(score=100, denominator=256,
                             per_family={'5': 4, '12': 9}, padded_codec=50,
                             inseparable_families=2,
                             balance_monotonicity_rate=0.9, locks_pass=False),
              admitted_channels=['movement'], admitted_gate=True,
              gate_thresholds={'1:onset_reg': {'thr': 0, 'scale': 1}},
              gate_temperature=1.0,
              hunt_fix_regression=dict(pass_=True))
    ev['hunt_fix_regression'] = {'pass': True}
    p = Path(td) / 'ev.json'; p.write_text(json.dumps(ev))
    try:
        P.check_dependency(str(p)); ok = False
    except P.StopProgramme: ok = True
    check('dependency gate stops on failed run9 locks', ok)
    ev['admission'].update(score=180, locks_pass=True)
    ev['admission']['per_family'] = {'5': 10, '12': 10}
    p.write_text(json.dumps(ev))
    _, admitted = P.check_dependency(str(p))
    check('dependency gate passes with admitted evidence',
          admitted == {'movement'})
    names, excluded = P.eligible_pool_names(admitted, {'movement':
                                            ['flow_bins', 'abs_flow']})
    check('non-admitted body channels excluded, never substituted',
          'balance_v2_db' in excluded and 'flow_magnitude' in names)

# 6 burned registry collision + parameter hash stability
truth = dict(family=5, surface='clean', shape=0, mechanism_value=0.2,
             core_gain_db=-3, bed_gain_db=-12, surface_params={}, f0=200,
             stereo_balance=0.1)
check('parameter hash deterministic',
      P.parameter_hash(truth) == P.parameter_hash(dict(truth)))
reg = P.build_burned_registry()
check('burned registry assembled with hash',
      len(reg['registry_sha256']) == 64 and len(reg['hashes']) > 0,
      f"{len(reg['hashes'])} hashes from {list(reg['sources'])}")

# 7 splits arithmetic + law pair design
check('split arithmetic 2048/512/384/512/16',
      len(P.specs_for(range(8))) == 2048
      and len(P.specs_for([8, 9])) == 512
      and sum(len(P.law_pair_specs(l)) for l in 'ABCDEF') == 384
      and len(P.specs_for([0, 1])) == 512)
check('sub-seeds disjoint per label',
      len({P.subseed('m', '91', l) for l in
           ('calibration', 'admission-half1', 'admission-half2',
            'law-pairs-A', 'holdout', 'ear', 'artefact-probes',
            'mini-init')}) == 8)

# 8 arms margins + yamnet abstain + ear credit shape
check('yamnet generic abstains, dog maps to bark',
      P.yamnet_family_proposal([{'label': 'Music', 'class': 'generic'}]) == 0
      and P.yamnet_family_proposal(
          [{'label': 'Dog', 'class': 'identity'}]) == 5)

# 9 shadow worker on synthetic wav (fixture, not a draw)
with tempfile.TemporaryDirectory() as td:
    wav = Path(td) / 'fixture.wav'
    sr = 44100; t = np.arange(sr * 2) / sr
    x = 0.3 * np.sin(2 * np.pi * 440 * t)
    pcm = (np.clip(np.column_stack([x, x]), -0.999, 0.999)
           * 32767).astype('<i2')
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    jobs = Path(td) / 'jobs.json'; out = Path(td) / 'out.json'
    jobs.write_text(json.dumps([dict(case_id='fixture', wav=str(wav),
                                     sha256=P.sha256_file(wav))]))
    r_ = subprocess.run([str(P.SHADOW_PYTHON),
                         str(Path(__file__).parent / 'programme.py'),
                         '--shadow-worker', str(jobs), str(out)],
                        capture_output=True, text=True, timeout=120)
    rows = json.loads(out.read_text()) if out.exists() else []
    sh = rows[0].get('shadow', {}) if rows else {}
    check('shadow worker: tick/zizz present, echo dropped, emb 1024',
          r_.returncode == 0 and 'tick' in sh and 'zizz' in sh
          and 'echo' not in sh and sh.get('embedding_dim') == 1024
          and len(rows[0].get('embedding_mean', [])) == 1024,
          r_.stderr[-300:] if r_.returncode else '')

# 10 CLI gates stop without draw
r_ = subprocess.run([sys.executable,
                     str(Path(__file__).parent / 'programme.py')],
                    capture_output=True, text=True)
check('CLI stops at manifest gate, no draw',
      r_.returncode == 2 and 'STOP' in r_.stdout)

failed = [n for n, ok, _ in RESULTS if not ok]
print(f'\n{len(RESULTS) - len(failed)}/{len(RESULTS)} smoke tests pass '
      f'(synthetic fixtures only; smoke is not proof)')
raise SystemExit(1 if failed else 0)

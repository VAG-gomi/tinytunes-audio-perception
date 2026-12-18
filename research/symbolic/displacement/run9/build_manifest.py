#!/usr/bin/env python3
"""Build MANIFEST-v5.json from v4 + confirmed fix card. No seed, no draw."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fixlib as fx

RUN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(RUN)
def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

m = json.load(open(os.path.join(ROOT, 'MANIFEST.json')))
assert m['version'] == 4
m['version'] = 5
m['date'] = '2026-12-16'
m['stage'] = ('run9 fix implementation complete to manifest gate; STOP: '
              'owner approves this hash, then gives seed; no draw yet')
m['previous_manifest_sha256'] = sha(os.path.join(ROOT, 'MANIFEST.json'))
m['fix_card'] = '../run8/DIAGNOSIS-AND-FIX-CARD.md'
m['fix_card_sha256'] = sha(os.path.join(ROOT, 'run8/DIAGNOSIS-AND-FIX-CARD.md'))
m['fix_card_stress_sha256'] = sha(
    os.path.join(ROOT, 'run8/DIAGNOSIS-AND-FIX-CARD-STRESS-TEST.md'))
m['owner_rulings'] = {
    'D1': 'restore min-gate jurisdiction (trained model reported comparator only)',
    'D2': 'filters fixed as separate arm in gate, neither rescues candidate',
    'D3': 'instrument corrections + tightenings approved, bar values unchanged',
    'D4': 'card confirmed 2026-12-16, implementation inside card scope only'}
m['burned_excluded'] = list(m['burned_excluded']) + [
    'seed-8 displacement holdout (run8, burned, no tuning)',
    'run8 ear cases narration/truth']
m['arbiter'] = {
    'form': 'jurisdiction -> veto -> min-gate over defining channels -> '
            'tie/UNKNOWN; trained model reported comparator only, never candidate',
    'gate_table': {str(fam): [{'channel': c, 'direction': d} for c, d in gates]
                   for fam, gates in fx.GATE_TABLE.items()},
    'surface_only_channels_never_story': sorted(fx.SURFACE_ONLY),
    'vetoes': ['layered requires independent second body (clusters>=1.5 or '
               'lat2>=0.15 or bed_present>=0.5)',
               'bark vetoed if bed_present>=0.8 and clusters>=2',
               'bass vetoed if flat>=0.6',
               'clap vetoed if flat<=0.05 and harm>=0.8'],
    'gate_min': fx.GATE_MIN, 'gate_margin': fx.GATE_MARGIN,
    'confidence': 'single global temperature, true-label NLL on calibration '
                  'half only, frozen in GATE-FREEZE.json before admission/'
                  'holdout scoring; confidence capped at 0.89',
    'threshold_derivation': 'per gate predicate: threshold=midpoint of '
        'family vs rest calibration medians, scale=pooled IQR/2 floored; '
        'gate structure + derivation frozen in this manifest pre-seed; '
        'numeric thresholds computed from calibration half after draw, '
        'frozen+hashed before admission/holdout (interpretation I9)'}
m['instrument_corrections_D3'] = [
    'ablation permutes across families within surface + drop-to-mean beside it; bar perm>=5 and drop>=0',
    'cross-surface kept: >=1 story, <=1 distinct, abstentions name surface; all-UNKNOWN not kept',
    'filter metric: gain from original picture applied to reconstruction picture, error vs original balance on covered windows, no error-sum; gain floor 0.75',
    'confidence temperature by true-label NLL, single global, never per-family, never by confidence itself',
    'planted inversion measured on holdout planted set (full-bundle form declared, costed in runtime caps)',
    'invented movement: 128 unique trace variants, movement planted in trace of static truth, hash-listed, no different-family render',
    'confusion matrix 17x17 + per-case records emitted by design',
    'balance estimator v2: absolute core-bed, cap [-40,60] dB, bed sentinel => coverage loss, coverage/error split',
    'onset v2: interpolated log-energy crossing, 62.5ms min separation',
    'inseparable families counted per family properly']
m['tightenings_D3'] = [
    'ear UNKNOWN narration earns at most 0.5 credit (bar 7)',
    'balance coverage >=90% of cases at >=50% covered windows (bar 5 addition)',
    'admission locks: bark>=8/16, bass>=8/16, padded-codec>=40/64 else STOP holdout unspent']
m['bars_holdout_512'] = {
    '1_story': '>=320/512; per-family >=15/32; per-surface >=80/128; forbidden >=160/256; legal >=160/256',
    '2_texture_margins': 'candidate >= A+64 AND >= B+64 separately',
    '3_unknown': '<=64/512 and <=6/32 per family; zero identity',
    '4_confidence': 'gap >=0.12 incl UNKNOWN; misses >=0.80 conf <=10; zero misses >=0.90',
    '5_balance': 'median error <=1.75dB, p90 <=3.5dB on covered; coverage >=90% (D3 addition); planted inversion >=80% measured on holdout planted set',
    '6_movement': 'flow-sign >=80% stepped and swept separately; onset median |err| <=50ms; invented-movement flag >=80% on 128 unique trace variants',
    '7_ear': 'narration >=13.0/16, UNKNOWN narration <=0.5 credit (D3 tightening), hashed before listening, 101%+limiter no EQ; owner names in own words before reveal (protocol repair)',
    '8_trace': 'trace-survival >=85%; planted wrong-story demotion >=80%; false demotion <=15%',
    '9_cross_surface': 'kept (tightened definition) >=104/128; silent renames <=24/128',
    '10_ablation': 'cross-family permutation worsening >=5 AND drop-to-mean worsening >=0 per admitted channel group',
    '11_generator': 'excluded <=20/512 scored misses',
    '12_classical_filter': 'separate arm in gate: balance improvement >=0.75dB vs no-filter by corrected metric, bed shift <=2.5dB, story >=candidate-4, UNKNOWN <=64',
    '13_learned_filter': 'separate arm in gate: as classical plus <=classical-0.25dB; calibration-only training, balance-preserved target',
    '14_connections': 'per-connection admitted/bounded/decoration; no connection rescues failed bar'}
m['probe_stop'] = ('admission <144/256 OR inseparable >=7 OR bark<8/16 OR '
                   'bass<8/16 OR padded-codec admission <40/64 OR balance '
                   'monotonicity <80% => STOP, holdout unspent, new manifest '
                   'required, no threshold tweak + rerun')
m['seed_gate'] = ('Owner approves this manifest hash first, then gives one '
                  'seed. Plain why: your number comes after the manifest '
                  'hash so the draw cannot be chosen to suit the method; '
                  'no seed is luckier than another, and searching for a '
                  'seed that passes would destroy the proof.')
m['interpretations_for_owner_approval'] = [
    'I9 gate numeric thresholds derived from calibration half after draw '
    '(gate structure + derivation rule frozen pre-seed in this manifest); '
    'thresholds frozen+hashed in GATE-FREEZE.json before admission/holdout',
    'I10 confidence cap 0.89 frozen (bar 4 zero >=0.9 misses by construction; '
    'gap + high-conf<=10 bars still bind)',
    'I11 balance coverage bar read as >=90% of 512 cases each with >=50% '
    'covered windows; error bars on covered cases',
    'I12 planted inversion production form = full bundle (run8 fallback '
    'declared; core-only form not built), cost inside 4h cap',
    'I13 invented movement planted in trace picture (bin-roll), not rendered '
    'audio; flag = |flow|>0.2 bins/window',
    'I14 ear protocol repair: owner names sound in own words before narration '
    'reveal (hearing-judgment finding), A/B verdicts before reveal as before']
m['code_files'] = {f: sha(os.path.join(RUN, f)) for f in
                   ['programme.py', 'fixlib.py', 'base.py', 'test_fix.py',
                    'build_manifest.py']}
m['pass_meaning'] = ('pass earns replacement-candidate card only; no repo '
                     'ministry, blind, real-world, identity, or CORA claim; '
                     'proof stays tuned-on-known until fresh blind truth')
out = os.path.join(RUN, 'MANIFEST-v5.json')
with open(out, 'w') as f:
    json.dump(m, f, indent=1, sort_keys=True)
    f.write('\n')
print(out, sha(out))
# mechanical bar arithmetic check
assert 16 * 15 == 240 and 320 - 240 == 80
assert 4 * 80 == 320 and 160 + 160 == 320
assert 16 * 6 == 96 and 96 > 64
assert len(fx.GATE_TABLE) == 16
print('arithmetic OK: floors slack 80; surface/forbidden-legal zero slack; '
      'UNKNOWN total binds; gate table 16 families')

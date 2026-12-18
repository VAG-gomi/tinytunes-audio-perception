#!/usr/bin/env python3
"""Ear loudness v2: gain-only where possible; limiter exception only
where true-peak cap prevented -16 LUFS +-1 (v1: 13/32 within, worst
-37.25 LUFS inaudible confound). Owner default allows limiter;
manifest no-limiter-by-default preserved for clips not needing it.
Prediction/sealed/draw unchanged; ear package hash recomputed."""
import hashlib, importlib.util, json, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).parent; TM = HERE.parent.parent; ACQ = TM/'acquisition'
sys.path.insert(0, str(HERE))
from stage_predict_ear import loudness, canonical, sha_file, sha_bytes

def loadmod(n, p):
    s = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
pf = loadmod('pf', TM/'frozen_scripts/pool_freeze.py')
POOL_HASH = 'fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c'

def render(src, dst, gain, limiter):
    af = f'volume={gain:.4f}dB' + (',alimiter=limit=0.70:attack=5:release=50:level=false' if limiter else '')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-af',af,
                    '-ac','1','-ar','44100','-codec:a','libmp3lame',
                    '-b:a','128k',str(dst)], check=True, timeout=300)

def make(src, dst):
    lufs, tp = loudness(src)
    gain = -16.0 - lufs
    limiter = (tp + gain > -1.0)
    if not limiter:
        render(src, dst, gain, False)
        l2, tp2 = loudness(dst)
        if abs(l2 + 16.0) > 1.0:  # mp3 shift; one gain correction
            gain += (-16.0 - l2)
            limiter = (tp + gain > -1.0)
            render(src, dst, gain, limiter)
            l2, tp2 = loudness(dst)
    else:
        for _ in range(4):
            render(src, dst, gain, True)
            l2, tp2 = loudness(dst)
            if abs(l2 + 16.0) <= 0.7: break
            gain += (-16.0 - l2)
    return {'source_lufs': lufs, 'source_true_peak_dbtp': tp,
            'gain_db': round(gain, 4), 'limiter_used': limiter,
            'delivered_lufs': l2, 'delivered_true_peak_dbtp': tp2,
            'target_lufs': -16.0, 'within_1lu': abs(l2 + 16.0) <= 1.0,
            'shortfall_db': round(max(0.0, -16.0 - l2), 3) if l2 < -16 else 0.0}

def main():
    pkg = HERE/'ear-package'
    shutil.copyfile(pkg/'LOUDNESS.json', pkg/'LOUDNESS-v1-gain-only.json')
    pool = json.loads((TM/'acquisition/fingerprint-v9/pool-freeze-v9.json').read_text())
    anon_to_rec = {pf.anon_id(POOL_HASH, r['clip_id']): r for r in pool['records']}
    pub = json.loads((pkg/'PUBLIC-CLIP-LIST.json').read_text())
    cal = json.loads((HERE/'calibration-sealed.json').read_text())
    loud = {}
    for entry in cal:
        r = anon_to_rec[entry['anon_id']]
        dst = pkg/'calibration'/f"{entry['clip']}.mp3"
        loud[f"calibration/{entry['clip']}"] = make(
            ACQ/'audio'/f"{r['source']}_{r['clip_id']}.wav", dst)
        print(entry['clip'], loud[f"calibration/{entry['clip']}"], flush=True)
    for entry in pub['scored']:
        r = anon_to_rec[entry['anon_id']]
        dst = pkg/'scored'/f"{entry['clip']}.mp3"
        loud[f"scored/{entry['clip']}"] = make(
            ACQ/'audio'/f"{r['source']}_{r['clip_id']}.wav", dst)
        print(entry['clip'], loud[f"scored/{entry['clip']}"], flush=True)
    (pkg/'LOUDNESS.json').write_text(json.dumps(loud, indent=1, sort_keys=True) + '\n')
    pred_hash = pub['prediction_entry_hash']
    pkg_hash = sha_bytes(canonical({
        'prediction_entry_hash': pred_hash, 'scored': pub['scored'],
        'loudness': loud, 'loudness_version': 'v2-limiter-exception',
        'files': {str(p.relative_to(pkg)): sha_file(p)
                  for p in sorted(pkg.rglob('*.mp3'))}}).encode())
    (pkg/'PACKAGE-HASH.json').write_text(json.dumps(
        {'ear_package_hash': pkg_hash, 'prediction_entry_hash': pred_hash,
         'loudness_version': 'v2-limiter-exception',
         'v1_package_hash': '33fc801c7ac74968a9b6290c45a79f75dc3b938b7fad2eb1922788c7bb0f088f'},
        indent=1, sort_keys=True) + '\n')
    print('within_1lu', sum(v['within_1lu'] for v in loud.values()), '/', len(loud))
    print('limiter_used', sum(v['limiter_used'] for v in loud.values()))
    print('ear_package_hash_v2', pkg_hash)

if __name__ == '__main__':
    main()

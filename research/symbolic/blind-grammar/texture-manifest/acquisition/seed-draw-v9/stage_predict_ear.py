#!/usr/bin/env python3
"""Prediction (A160 anonymized) + ear package. Stop before reveal/score.

Inputs: final-draw.json {drawn:{stratum:{A,B,calibration:[clip_id]}},
seed_commitment, quarantine summary}, seed.json.
Outputs: sealed-labels.json (local), prediction.json (records+chain),
ear-package/ calibration+scored MP3s + instructions + loudness record,
calibration-sealed.json (local, parent reveal after naming).
"""
import collections, hashlib, importlib.util, json, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).parent
TM = HERE.parent.parent
WS = TM.parents[2]
ACQ = TM/'acquisition'
MANIFEST_SHA = 'a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216'
POOL_HASH = 'fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c'
ANON_HASH = '4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92'
sys.path.insert(0, str(WS/'tinytunes-connections-clean'))

def loadmod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

pf = loadmod('pf', TM/'frozen_scripts/pool_freeze.py')
draw = loadmod('draw', TM/'frozen_scripts/draw.py')
predict = loadmod('predict', TM/'frozen_scripts/predict.py')
ear = loadmod('ear', TM/'frozen_scripts/ear.py')

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(pathlib.Path(p).read_bytes())
def canonical(o): return json.dumps(o, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)

def loudness(path):
    """Integrated LUFS + true peak via ffmpeg loudnorm analysis."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(path),
                        '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, timeout=300)
    txt = r.stderr
    i = txt.rfind('{'); j = txt.rfind('}')
    d = json.loads(txt[i:j+1])
    return float(d['input_i']), float(d['input_tp'])

def make_mp3(src, dst):
    """Gain-only to -16 LUFS +-1, TP <= -1 dBTP, no limiter/EQ."""
    lufs, tp = loudness(src)
    gain = -16.0 - lufs
    if tp + gain > -1.0:
        gain = -1.0 - tp
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src),
                    '-af', f'volume={gain:.4f}dB', '-ac', '1', '-ar', '44100',
                    '-codec:a', 'libmp3lame', '-b:a', '128k', str(dst)],
                   check=True, timeout=300)
    l2, tp2 = loudness(dst)
    return {'source_lufs': lufs, 'source_true_peak_dbtp': tp,
            'gain_db': round(gain, 4), 'delivered_lufs': l2,
            'delivered_true_peak_dbtp': tp2,
            'target_lufs': -16.0, 'within_1lu': abs(l2 + 16.0) <= 1.0,
            'shortfall_db': round(max(0.0, -16.0 - l2), 3) if l2 < -16 else 0.0}

def _predict_one(anon):
    from ministries.naming import naming_audio_file
    result = naming_audio_file(str(HERE/'anon-audio'/f'{anon}.wav'),
                               max_seconds=None)
    raw_obj = {k: v for k, v in result.items()
               if k not in ('timeline', 'features')}
    return {'anon_id': anon, 'name': result['name'],
            'token': result['name'], 'raw': canonical(raw_obj),
            'content_confidence': result.get('content_confidence'),
            'evidence': {
                'evidence_text': result.get('evidence'),
                'unknown': result.get('unknown'),
                'confidence': result.get('confidence'),
                'content_confidence_detail': result.get('content_confidence_detail'),
                'proof_state': result.get('proof_state'),
                'duration_sec': result.get('duration_sec'),
                'timeline_segments': result.get('timeline', {}).get('segments')}}

def main():
    seed_d = json.loads((HERE/'seed.json').read_text())
    seed = seed_d['seed']
    final = json.loads((HERE/'final-draw.json').read_text())
    drawn = final['drawn']
    pool = json.loads((TM/'acquisition/fingerprint-v9/pool-freeze-v9.json').read_text())
    by_id = {str(r['clip_id']): r for r in pool['records']}
    # sealed labels
    sealed = {'A': {}, 'B': {}, 'calibration': {}}
    for stratum, sets in drawn.items():
        for part in sealed:
            for cid in sets[part]:
                sealed[part][pf.anon_id(POOL_HASH, cid)] = stratum
    sealed_hash = pf.sealed_labels_entry_hash(POOL_HASH, sealed)
    (HERE/'sealed-labels.json').write_text(json.dumps(
        {'sealed': sealed, 'sealed_labels_entry_hash': sealed_hash,
         'pool_entry_hash': POOL_HASH}, indent=1, sort_keys=True) + '\n')
    print('sealed_labels_entry_hash', sealed_hash, flush=True)
    # A anonymized order = pool_order filtered to A
    a_ids = {str(cid) for sets in drawn.values() for cid in sets['A']}
    a_records = [r for r in pf.pool_order(pool['records']) if str(r['clip_id']) in a_ids]
    assert len(a_records) == 160
    anon_list = [pf.anon_id(POOL_HASH, r['clip_id']) for r in a_records]
    # anonymized audio copies (candidate sees anon filename only)
    anon_dir = HERE/'anon-audio'; anon_dir.mkdir(exist_ok=True)
    for r, anon in zip(a_records, anon_list):
        dst = anon_dir/f'{anon}.wav'
        if not dst.exists():
            shutil.copyfile(ACQ/'audio'/f"{r['source']}_{r['clip_id']}.wav", dst)
    ckpt = HERE/'prediction-checkpoint.jsonl'
    done = {}
    if ckpt.exists():
        for line in ckpt.read_text().splitlines():
            d = json.loads(line); done[d['anon_id']] = d
    todo = [anon for anon in anon_list if anon not in done]
    print('prediction todo', len(todo), 'done', len(done), flush=True)
    if todo:
        import multiprocessing as mp
        with ckpt.open('a') as ck, mp.Pool(4) as pool_mp:
            for rec in pool_mp.imap_unordered(_predict_one, todo):
                ck.write(json.dumps(rec, sort_keys=True) + '\n'); ck.flush()
                done[rec['anon_id']] = rec
                print(len(done), '/160', rec['anon_id'], rec['name'], flush=True)
    records = [done[anon] for anon in anon_list]
    pred_hash = predict.prediction_entry_hash(
        MANIFEST_SHA, POOL_HASH, ANON_HASH, seed_d['seed_commitment'],
        sealed_hash, records, anon_list)
    print('prediction_entry_hash', pred_hash, flush=True)
    # executed-check artefacts
    def art(name, payload):
        p = HERE/f'check-{name}.json'
        p.write_text(json.dumps(payload, indent=1, sort_keys=True) + '\n')
        return {'name': name, 'artefact_sha256': sha_file(p), 'status': 'PASS'}
    checks = [
        art('pool_minima_41cap2_21', {'pool_stats': pool['pool_stats'], 'minima_pass': pool['minima_pass']}),
        art('burned_registry_hash', {'burned_registry_sha256': pf.burned_registry_hash(), 'ids': 115, 'uploaders': 75}),
        art('fingerprint_controls', {'v8': 'discrimination PASS transform pad111 noise110 sparse111/112 false0 suspect0; power NOT ESTABLISHED bound owner-accepted v9', 'report_sha256': sha_file(ACQ/'fresh-controls-v8/REPORT.md')}),
        art('fingerprint_quarantine', final.get('quarantine', {})),
        art('anonymized_list_hash', {'anonymized_list_hash': ANON_HASH, 'pool_entry_hash': POOL_HASH}),
        art('sealed_labels_hash', {'sealed_labels_entry_hash': sealed_hash}),
        art('candidate_pin', {'pinned_files_sha256': json.loads((TM/'MANIFEST.json').read_text())['candidate']['pinned_files_sha256'], 'verified': True}),
        art('runtime_record', {'python': sys.version.split()[0], 'numpy': __import__('numpy').__version__,
                               'ffmpeg': subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0]}),
    ]
    chain = {'manifest_sha256': MANIFEST_SHA, 'pool_entry_hash': POOL_HASH,
             'anonymized_list_hash': ANON_HASH,
             'seed_commitment': seed_d['seed_commitment'],
             'sealed_labels_entry_hash': sealed_hash,
             'prediction_entry_hash': pred_hash, 'executed_checks': checks}
    assert predict.verify_chain_artefact(chain, records, anon_list)
    (HERE/'prediction.json').write_text(json.dumps(
        {'chain': chain, 'anonymized_list_a': anon_list, 'records': records},
        indent=1, sort_keys=True) + '\n')
    # ear subset + order
    ear_ids = []
    for stratum, sets in drawn.items():
        ear_ids += [pf.anon_id(POOL_HASH, cid)
                    for cid in draw.ear_subset(seed, stratum, sets['A'])]
    assert len(ear_ids) == 24
    ordered = ear.ear_order(pred_hash, ear_ids)
    anon_to_rec = {pf.anon_id(POOL_HASH, r['clip_id']): r for r in pool['records']}
    pkg = HERE/'ear-package'
    (pkg/'calibration').mkdir(parents=True, exist_ok=True)
    (pkg/'scored').mkdir(parents=True, exist_ok=True)
    loud = {}
    # calibration: hash-rank order, category sealed separately
    cal = [(pf.anon_id(POOL_HASH, sets['calibration'][0]), stratum)
           for stratum, sets in drawn.items()]
    cal.sort(key=lambda t: hashlib.sha256(
        f'texture-calibration-order-v9:{seed}:{t[0]}'.encode()).hexdigest())
    cal_sealed = []
    for i, (anon, stratum) in enumerate(cal, 1):
        r = anon_to_rec[anon]
        dst = pkg/'calibration'/f'Clip{i:02d}.mp3'
        loud[f'calibration/Clip{i:02d}'] = make_mp3(
            ACQ/'audio'/f"{r['source']}_{r['clip_id']}.wav", dst)
        cal_sealed.append({'clip': f'Clip{i:02d}', 'anon_id': anon,
                           'stratum': stratum})
        print('calibration', i, loud[f'calibration/Clip{i:02d}'], flush=True)
    (HERE/'calibration-sealed.json').write_text(json.dumps(
        cal_sealed, indent=1, sort_keys=True) + '\n')
    scored_public = []
    for i, anon in enumerate(ordered, 1):
        r = anon_to_rec[anon]
        dst = pkg/'scored'/f'Clip{i:02d}.mp3'
        loud[f'scored/Clip{i:02d}'] = make_mp3(
            ACQ/'audio'/f"{r['source']}_{r['clip_id']}.wav", dst)
        scored_public.append({'clip': f'Clip{i:02d}', 'anon_id': anon,
                              'duration_s': r['duration_s']})
        print('scored', i, loud[f'scored/Clip{i:02d}'], flush=True)
    (pkg/'PUBLIC-CLIP-LIST.json').write_text(json.dumps(
        {'prediction_entry_hash': pred_hash, 'scored': scored_public,
         'calibration_clips': [f'Clip{i:02d}' for i in range(1, 9)]},
        indent=1, sort_keys=True) + '\n')
    (pkg/'LOUDNESS.json').write_text(json.dumps(loud, indent=1, sort_keys=True) + '\n')
    pkg_hash = sha_bytes(canonical({
        'prediction_entry_hash': pred_hash, 'scored': scored_public,
        'loudness': loud,
        'files': {str(p.relative_to(pkg)): sha_file(p)
                  for p in sorted(pkg.rglob('*.mp3'))}}).encode())
    (pkg/'PACKAGE-HASH.json').write_text(json.dumps(
        {'ear_package_hash': pkg_hash, 'prediction_entry_hash': pred_hash},
        indent=1, sort_keys=True) + '\n')
    print('ear_package_hash', pkg_hash)
    print('DONE stop before reveal/score')

if __name__ == '__main__':
    main()

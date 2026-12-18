#!/usr/bin/env python3
"""Drawn quarantine rounds (max 3) with fast_verify + frozen recompute
of guard-flagged and collision rows. Resumable via shard checkpoints.
STOP conditions per EXECUTION-PLAN.md; seed burned on STOP."""
import collections, gc, importlib.util, itertools, json, os, pathlib, sys, time, wave
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')
import numpy as np

HERE = pathlib.Path(__file__).parent
TM = HERE.parent.parent
ACQ = TM/'acquisition'
MANIFEST_SHA = 'a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216'

def loadmod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

pf = loadmod('pf', TM/'frozen_scripts/pool_freeze.py')
draw = loadmod('draw', TM/'frozen_scripts/draw.py')
fp = loadmod('fp', TM/'frozen_scripts/fingerprint.py')
fv3 = loadmod('fv3', TM/'frozen_scripts/fingerprint_v3.py')
sys.path.insert(0, str(HERE))
import fast_verify as fv
from stage_seed_draw import minima, do_draw, sealed_from_drawn, POOL_HASH

def raw_i16(path):
    w = wave.open(str(path))
    n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
    raw = w.readframes(n); w.close()
    assert sr == 16000 and sw == 2, (path, sr, sw)
    x = np.frombuffer(raw, dtype=np.int16)
    if ch > 1: x = x.reshape(-1, ch).mean(1).astype(np.int16)
    return x.copy()

def main():
    t0 = time.time()
    seed_d = json.loads((HERE/'seed.json').read_text()); seed = seed_d['seed']
    pool = json.loads((TM/'acquisition/fingerprint-v9/pool-freeze-v9.json').read_text())
    records = pool['records']
    by_id = {str(r['clip_id']): r for r in records}
    burned_ids = sorted(pf.BURNED_IDS, key=lambda s: (len(s), s))
    assert len(burned_ids) == 115
    # landmarks cache + IDF (843 corpus)
    cache = json.loads((ACQ/'fingerprint-v9/landmarks-cache.json').read_text())
    assert len(cache) == 843, len(cache)
    vocab, weights, n_corpus, unseen = fv.idf_from_cache(cache)
    print('idf corpus', n_corpus, 'vocab', len(vocab), flush=True)
    feat_dir, lm_dir = HERE/'feature-store', HERE/'landmark-store'
    def ensure_stores(keys):
        have_f = set(json.loads((feat_dir/'index.json').read_text())) if (feat_dir/'index.json').exists() else set()
        have_l = set(json.loads((lm_dir/'index.json').read_text())) if (lm_dir/'index.json').exists() else set()
        missing = [k for k in keys if k not in have_f or k not in have_l]
        if not missing:
            print('stores complete for', len(keys), 'keys', flush=True); return
        print('building stores for', len(missing), 'clips', flush=True)
        fitems, litems = [], []
        for i, key in enumerate(missing):
            lm = fv.build_compact(cache[key], vocab, weights, unseen)
            feat = fv.ClipFeatures.from_audio(None, lm, raw_i16=raw_i16(ACQ/'decoded16k'/f'{key}.wav'))
            fitems.append((key, feat, {})); litems.append((key, lm))
            if (i+1) % 100 == 0: print(' built', i+1, flush=True)
        fv.write_feature_store(feat_dir, fitems)
        fv.write_landmark_store(lm_dir, litems)
        del fitems, litems; gc.collect()
    excluded = []  # cumulative quarantined drawn clip_ids
    rounds_summary = []
    # resume state
    state_path = HERE/'quarantine-state.json'
    if state_path.exists():
        st = json.loads(state_path.read_text())
        excluded = st['excluded']; rounds_summary = st['rounds']
        print('resuming state excluded', len(excluded), 'rounds done', len(rounds_summary), flush=True)
    for rnd in range(len(rounds_summary)+1, 4):
        active = [r for r in records if str(r['clip_id']) not in set(excluded)]
        ok, stats = minima(active)
        print(f'round {rnd} pool {len(active)} minima {ok}', flush=True)
        if not ok:
            print('STOP below minima; seed burned attempt not consumed'); return 2
        drawn = do_draw(seed, active)
        if drawn is None:
            print('STOP draw infeasible; seed burned attempt not consumed'); return 2
        (HERE/f'draw-round{rnd}.json').write_text(json.dumps(
            {'seed_commitment': seed_d['seed_commitment'], 'round': rnd,
             'quarantined_excluded': excluded, 'drawn': drawn},
            indent=1, sort_keys=True) + '\n')
        drawn_ids = [cid for sets in drawn.values() for part in ('A','B','calibration') for cid in sets[part]]
        assert len(drawn_ids) == 328 and len(set(drawn_ids)) == 328
        key_of = {cid: f"{by_id[cid]['source']}_{cid}" for cid in drawn_ids}
        burned_keys = [f'burned_{cid}' for cid in burned_ids]
        ensure_stores(list(key_of.values()) + burned_keys)
        pairs = []
        for a, b in itertools.combinations(sorted(drawn_ids), 2):
            pairs.append((len(pairs), key_of[a], key_of[b]))
        n_within = len(pairs)
        for a in sorted(drawn_ids):
            for bk in burned_keys:
                pairs.append((len(pairs), key_of[a], bk))
        assert len(pairs) == 91348, len(pairs)
        print(f'round {rnd} pairs {len(pairs)} within {n_within} vs-burned {len(pairs)-n_within}', flush=True)
        # Exact pair-result cache reuse across rounds: same ordered
        # pair, same manifest/IDF/verifier => identical row. Seed
        # current shard-0 with previous-round rows remapped to new
        # pair_index; only genuinely new pairs are computed.
        if rnd > 1:
            prev = {}
            for shard in sorted((HERE/f'quarantine-round{rnd-1}-shards').glob('shard-*.jsonl')):
                for line in shard.read_text().splitlines():
                    r = json.loads(line)
                    assert r['manifest_sha256'] == MANIFEST_SHA
                    prev[(r['a'], r['b'])] = r
            ckdir = HERE/f'quarantine-round{rnd}-shards'; ckdir.mkdir(exist_ok=True)
            done_idx = set()
            for shard in ckdir.glob('shard-*.jsonl'):
                for line in shard.read_text().splitlines():
                    if line.strip(): done_idx.add(json.loads(line)['pair_index'])
            # distribute reused rows to the shard run_parallel will
            # assign (a-key groups, greedy balance, workers=4), else
            # other workers recompute them and merge duplicates.
            by_a = collections.OrderedDict()
            for pair in pairs: by_a.setdefault(pair[1], []).append(pair)
            shard_of_a, loads = {}, [0]*4
            for a_key, group in by_a.items():
                t = min(range(4), key=lambda i: loads[i])
                shard_of_a[a_key] = t; loads[t] += len(group)
            reused = 0
            handles = [open(ckdir/f'shard-{i}.jsonl', 'a') for i in range(4)]
            try:
                for pair_index, a_key, b_key in pairs:
                    if pair_index in done_idx: continue
                    r = prev.get((a_key, b_key))
                    if r is None: continue
                    handles[shard_of_a[a_key]].write(json.dumps(
                        {**r, 'pair_index': pair_index,
                         'round_id': f'round{rnd}',
                         'reused_from_round': rnd-1}, sort_keys=True) + '\n')
                    reused += 1
            finally:
                for fh in handles: fh.close()
            print(f'round {rnd} exact pair cache reused {reused}, '
                  f'already done {len(done_idx)}, new pairs '
                  f'{len(pairs)-reused-len(done_idx)}', flush=True)
        # release cache dict before workers (keep for guard recompute later reload)
        del cache; gc.collect()
        rows, results = fv.run_parallel(
            pairs, feat_dir, lm_dir, HERE/f'quarantine-round{rnd}-shards',
            MANIFEST_SHA, f'round{rnd}', workers=4, chunk=256)
        print('parallel results', results, 'rows', len(rows),
              'elapsed_min', round((time.time()-t0)/60, 1), flush=True)
        # guard + collision rows recomputed with frozen verify
        need = [r for r in rows if r.get('guard') or r['verdict'] in ('verified', 'suspect')]
        print('guard/collision rows for frozen recompute', len(need),
              'guard', sum(1 for r in rows if r.get('guard')),
              'verified', sum(1 for r in rows if r['verdict']=='verified'),
              'suspect', sum(1 for r in rows if r['verdict']=='suspect'), flush=True)
        if need:
            cache2 = json.loads((ACQ/'fingerprint-v9/landmarks-cache.json').read_text())
            corpus = [{eval(k): v for k, v in lm.items()} for lm in cache2.values()]
            idf, n_idf = fv3.idf_table(corpus)
            def load_pair(row):
                ka, kb = row['a'], row['b']
                xa, _ = fp.load_wav(ACQ/'decoded16k'/f'{ka}.wav')
                xb, _ = fp.load_wav(ACQ/'decoded16k'/f'{kb}.wav')
                lma = {eval(k): v for k, v in cache2[ka].items()}
                lmb = {eval(k): v for k, v in cache2[kb].items()}
                return xa, xb, lma, lmb, idf, n_idf
            # recompute_flagged only touches guard rows; mark collisions too
            marked = [dict(r, guard=True) if (r.get('guard') or r['verdict'] in ('verified','suspect')) else r for r in rows]
            rows = fv.recompute_flagged(marked, fv3.verify, load_pair)
            del cache2, corpus; gc.collect()
        assert not any(r.get('guard') for r in rows), 'unresolved guard rows STOP'
        # disposition
        key_to_cid = {v: k for k, v in key_of.items()}
        collisions, quarantined = [], set()
        degree = collections.Counter(); suspect_pairs = 0
        for r in rows:
            if r['verdict'] not in ('verified', 'suspect'): continue
            if r['verdict'] == 'suspect': suspect_pairs += 1
            a_cid = key_to_cid[r['a']]
            if r['pair_index'] < n_within:
                b_cid = key_to_cid[r['b']]
                quarantined.update([a_cid, b_cid])
                degree[a_cid] += 1; degree[b_cid] += 1
                collisions.append({**r, 'kind': 'within_drawn', 'a_clip': a_cid, 'b_clip': b_cid})
            else:
                quarantined.add(a_cid); degree[a_cid] += 1
                collisions.append({**r, 'kind': 'vs_burned', 'a_clip': a_cid, 'b_burned': r['b']})
        hub = max(degree.values()) if degree else 0
        summary = {'round': rnd, 'pairs': len(rows), 'within_pairs': n_within,
                   'vs_burned_pairs': len(rows)-n_within,
                   'verified': sum(1 for r in rows if r['verdict']=='verified'),
                   'suspect': suspect_pairs,
                   'distinct': sum(1 for r in rows if r['verdict']=='distinct'),
                   'collisions': len(collisions),
                   'quarantined_drawn': sorted(quarantined),
                   'hub_degree_max': hub,
                   'guard_recomputed': len(need),
                   'pool_minima_before': stats}
        rounds_summary.append(summary)
        (HERE/f'quarantine-round{rnd}-collisions.json').write_text(
            json.dumps(collisions, indent=1, sort_keys=True) + '\n')
        print('round summary', json.dumps({k: summary[k] for k in
              ('round','verified','suspect','distinct','collisions','hub_degree_max')}),
              'quarantined', len(quarantined), flush=True)
        if hub > 4 or suspect_pairs > 5000:
            print('STOP hub/suspect cap; seed burned attempt not consumed')
            state_path.write_text(json.dumps({'excluded': excluded, 'rounds': rounds_summary}, indent=1) + '\n')
            return 2
        if not collisions:
            sealed = sealed_from_drawn(drawn)
            final = {'seed_commitment': seed_d['seed_commitment'],
                     'drawn': drawn, 'rounds': rnd,
                     'quarantine': {'rounds': rounds_summary,
                                    'excluded_cumulative': excluded,
                                    'optimizer': 'fast-verify-v1 equivalence 88/88 guard+collision frozen recompute',
                                    'idf_corpus': 843}}
            (HERE/'final-draw.json').write_text(json.dumps(final, indent=1, sort_keys=True) + '\n')
            print('QUARANTINE PASS round', rnd, 'final draw written', flush=True)
            return 0
        excluded = sorted(set(excluded) | quarantined)
        state_path.write_text(json.dumps({'excluded': excluded, 'rounds': rounds_summary}, indent=1) + '\n')
        # reload cache for next round store building
        cache = json.loads((ACQ/'fingerprint-v9/landmarks-cache.json').read_text())
        if rnd == 3:
            print('STOP collisions after 3 rounds; seed burned attempt not consumed')
            return 2
    return 2

if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Seed ceremony + frozen draw + sealed labels (v9 attempt).

Seed generated ONCE via secrets.token_bytes(16); seed.json created
exclusive (O_EXCL) so a rerun can never reseed. Draw per stratum via
frozen draw.assign on pool minus quarantined clip_ids (round input).
"""
import collections, hashlib, importlib.util, json, os, pathlib, secrets, sys

HERE = pathlib.Path(__file__).parent
TM = HERE.parent.parent
MANIFEST_SHA = 'a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216'
POOL_HASH = 'fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c'
ANON_HASH = '4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92'

def loadmod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

pf = loadmod('pf', TM/'frozen_scripts/pool_freeze.py')
draw = loadmod('draw', TM/'frozen_scripts/draw.py')

def sha_file(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def verify_chain():
    assert sha_file(TM/'MANIFEST.json') == MANIFEST_SHA, 'manifest hash mismatch STOP'
    pool = json.loads((TM/'acquisition/fingerprint-v9/pool-freeze-v9.json').read_text())
    assert pool['manifest_sha256'] == MANIFEST_SHA
    pe = pf.pool_entry_hash(MANIFEST_SHA, pool['records'])
    assert pe == POOL_HASH == pool['pool_entry_hash'], 'pool hash mismatch STOP'
    al = pf.anonymized_list(pe, pool['records'])
    assert al == pool['anonymized_list']
    assert pf.anonymized_list_hash(pe, al) == ANON_HASH == pool['anonymized_list_hash']
    return pool

def get_or_create_seed():
    p = HERE/'seed.json'
    if p.exists():
        d = json.loads(p.read_text())
        assert pf.seed_commitment(d['seed']) == d['seed_commitment']
        return d, False
    seed = draw.seed_from_entropy_bytes(secrets.token_bytes(16))
    d = {'schema': 'texture-seed-v9', 'manifest_sha256': MANIFEST_SHA,
         'pool_entry_hash': POOL_HASH, 'anonymized_list_hash': ANON_HASH,
         'seed': seed, 'seed_commitment': pf.seed_commitment(seed),
         'procedure': 'secrets.token_bytes(16) -> draw.seed_from_entropy_bytes (32 hex, 128 bits), generated once, owner-shown in report'}
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as f:
        f.write(json.dumps(d, indent=1, sort_keys=True) + '\n')
    return d, True

def minima(records):
    out = {}
    for stratum in pf.SCARCEST_ORDER:
        rs = [r for r in records if r['stratum'] == stratum]
        ups = collections.Counter(pf.identity_key(r['uploader']) for r in rs)
        out[stratum] = {'clips': len(rs), 'uploaders': len(ups),
                        'cap2_selectable': sum(min(c, 2) for c in ups.values())}
    ok = all(v['cap2_selectable'] >= 41 and v['uploaders'] >= 21 for v in out.values())
    return ok, out

def do_draw(seed, records):
    by_stratum = collections.defaultdict(list)
    for r in records: by_stratum[r['stratum']].append(r)
    drawn = {}
    for stratum in pf.SCARCEST_ORDER:
        clips = [(str(r['clip_id']), r['uploader']) for r in by_stratum[stratum]]
        sets = draw.assign(seed, stratum, clips)
        if sets is None:
            return None
        drawn[stratum] = sets
    return drawn

def sealed_from_drawn(drawn):
    sealed = {'A': {}, 'B': {}, 'calibration': {}}
    for stratum, sets in drawn.items():
        for part in sealed:
            for cid in sets[part]:
                sealed[part][pf.anon_id(POOL_HASH, cid)] = stratum
    return sealed

if __name__ == '__main__':
    pool = verify_chain()
    print('chain verified: manifest/pool/anon hashes recomputed match')
    seed_d, created = get_or_create_seed()
    print('seed', seed_d['seed'], 'created' if created else 'existing (no reseed)')
    print('seed_commitment', seed_d['seed_commitment'])
    ok, stats = minima(pool['records'])
    print('pool minima', ok, json.dumps(stats))
    drawn = do_draw(seed_d['seed'], pool['records'])
    if drawn is None:
        print('STOP draw infeasible; seed burned, attempt not consumed'); sys.exit(2)
    out = {'seed_commitment': seed_d['seed_commitment'], 'round': 1,
           'quarantined_excluded': [], 'drawn': drawn}
    (HERE/'draw-round1.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
    sealed = sealed_from_drawn(drawn)
    sh = pf.sealed_labels_entry_hash(POOL_HASH, sealed)
    print('draw round1 counts', {p: sum(len(drawn[s][p]) for s in drawn) for p in ('A','B','calibration')})
    print('sealed_labels_entry_hash (round1, pre-quarantine)', sh)

#!/usr/bin/env python3
import json, pathlib, collections, hashlib
TOP = pathlib.Path(__file__).parent
admitted = []
# FSD round1: other + positive only (reverb clap 160141 withdrawn)
d = json.load(open(TOP/'topup-registry-fsd50k.json'))
admitted += [a for a in d['admitted'] if a['stratum'] in ('other','positive')]
# knock/clap round1 clap + final knock
kc1 = json.load(open(TOP/'topup-registry-knock-clap-round1.json'))
admitted += [a for a in kc1['admitted'] if a['stratum'] == 'clap_drum']
kc2 = json.load(open(TOP/'topup-registry-knock-clap.json'))
admitted += [a for a in kc2['admitted'] if a['stratum'] == 'knock']
# VIS imitation
admitted += json.load(open(TOP/'topup-registry-vis.json'))['admitted']
# ARCA layered round1 + round2
admitted += json.load(open(TOP/'topup-registry-arca-round1.json'))['admitted']
admitted += json.load(open(TOP/'topup-registry-arca.json'))['admitted']
# verify files + hashes + licence
RB = TOP.parents[1]
for a in admitted:
    p = RB/a['local_file']
    assert p.exists(), p
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    assert h == a['local_sha256'], (a, h)
    assert a['licence'] in ('CC0','CC-BY'), a
    assert 1.0 <= a['duration_s'] <= 8.0, a
counts = collections.Counter(a['stratum'] for a in admitted)
minima = {'echo':4,'imitation':4,'layered':4,'knock':4,'clap_drum':3,'other':4,'positive':2}
existing_strict = {'positive':10,'echo':0,'layered':0,'imitation':1,'clap_drum':1,'knock':0,'other':0}
out = {'date':'2026-12-17','task':'M1 top-up acquisition (Task B)',
       'minima_new_admitted': minima,
       'new_admitted_counts': dict(counts),
       'existing_eligible_strict_disj_after_burned': existing_strict,
       'combined_eligible': {s: existing_strict[s] + counts.get(s,0) for s in minima},
       'one_attempt_need_per_stratum': 2,
       'verdict': 'STOP shortage echo/layered; no sealed set',
       'admitted': admitted}
(TOP/'topup-registry.json').write_text(json.dumps(out, indent=1))
attr = ['# Top-up attribution (CC0/CC-BY per clip)', '']
for a in admitted:
    attr.append(f"- {a['attribution']} — stratum {a['stratum']}, source {a['source']}")
(TOP/'ATTRIBUTION.md').write_text('\n'.join(attr) + '\n')
print(counts)
print(out['combined_eligible'])
for a in admitted:
    print(a['stratum'], a.get('freesound_id') or a.get('vis_file'), a['uploader'], a['licence'], a['duration_s'], a['input_lufs'])

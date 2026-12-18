#!/usr/bin/env python3
"""Synthetic hard-negative supplement for v9 power-gate amendment.

Predeclared before running (2026-12-18): 8 same-chord distinct
re-render pairs (same root/chord frequencies; different phase,
harmonic weights, detune, slow envelope rate/depth) + 8 excerpt
positives (middle-70% crop + -12 dB of render A). Frozen
fp-waveform-v3 verify(), no landmark/IDF (paths B/C untested here),
no threshold refit whatever the outcome. Bars stated in advance:
distinct verified 0/8; excerpt verified 8/8; wave>=0.40 distinct
pairs reported as hard-negative power evidence. Synthetic material
fills no real denominator; this bounds same-chord re-render risk
only. Failure does not refit: verified/suspect quarantine both
clips, so false identity costs pool size, not validity.
"""
import importlib.util, itertools, json, pathlib
import numpy as np
HERE=pathlib.Path(__file__).parent; TM=HERE.parent.parent
spec=importlib.util.spec_from_file_location('fv3',TM/'frozen_scripts/fingerprint_v3.py')
fv3=importlib.util.module_from_spec(spec);spec.loader.exec_module(fv3)
SR=16000; T=np.arange(6*SR)/SR
CHORDS=[(110.0,[0,3,7,12]),(130.81,[0,4,7,11]),(98.0,[0,3,7,10]),(146.83,[0,4,7,12]),
        (87.31,[0,3,7,12]),(164.81,[0,4,7,11]),(123.47,[0,3,7,10]),(103.83,[0,4,7,12])]
def render(root,semis,variant):
    rng=np.random.default_rng(1000+variant*17+int(root))
    x=np.zeros_like(T)
    for i,s in enumerate(semis):
        f=root*2**(s/12)*(1+(variant*2-1)*0.0006*(i+1))  # detune
        for h in range(1,5):
            w=(0.55** (h-1))*(1.0 if variant==0 else (0.7+0.15*((h+i)%3)))
            phase=rng.uniform(0,2*np.pi)
            x+=w*np.sin(2*np.pi*f*h*T+phase)/(i+1)
    rate=0.11 if variant==0 else 0.23; depth=0.35 if variant==0 else 0.55
    env=1-depth/2+depth/2*np.sin(2*np.pi*rate*T+(0.0 if variant==0 else 1.7))
    fade=np.minimum(1,np.minimum(T/0.5,(6-T)/0.5))
    x=x*env*fade
    return x/np.max(np.abs(x))*0.7
rows=[];distinct=[];positives=[]
for idx,(root,semis) in enumerate(CHORDS):
    a,b=render(root,semis,0),render(root,semis,1)
    r=fv3.verify(a,b);r.update(kind='distinct_same_chord_rerender',chord=idx,root=root);distinct.append(r)
    crop=a[int(0.15*len(a)):int(0.85*len(a))]*10**(-12/20)
    r2=fv3.verify(a,crop);r2.update(kind='excerpt_positive',chord=idx,root=root);positives.append(r2)
out={'bars_predeclared':{'distinct_verified_max':0,'excerpt_verified_min':8},
 'distinct':distinct,'positives':positives,
 'distinct_verified':sum(r['verdict']=='verified' for r in distinct),
 'distinct_suspect':sum(r['verdict']=='suspect' for r in distinct),
 'distinct_wave_ge_040':sum(r['wave']>=0.40 for r in distinct),
 'excerpt_verified':sum(r['verdict']=='verified' for r in positives)}
out['pass']=out['distinct_verified']==0 and out['excerpt_verified']==8
(HERE/'synthetic-hard-negative.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in('distinct','positives')},indent=1))
for r in distinct+positives:print(r['kind'],r['chord'],r['verdict'],round(r['wave'],3),round(r['spec_centered'],3),round(r['envelope'],3),round(r['coverage'],3))

import importlib.util,json,glob,collections,statistics
from pathlib import Path
import numpy as np
HERE=Path.home()/'workspace/tinytunes-symbolic/merged-gate-mini/story-fix'
spec=importlib.util.spec_from_file_location('sf',HERE/'programme.py'); sf=importlib.util.module_from_spec(spec); spec.loader.exec_module(sf)
def load(split):
 xs={json.load(open(p))['case_id']:json.load(open(p)) for p in glob.glob(str(HERE/'cache'/split/'*.json'))}
 if split=='story-train': specs=sf.story_specs(split,'train',range(4),range(4))+sf.story_specs(split,'train',range(4,8),range(4),fams=[2,4,7,12])
 elif split.startswith('story-cal-'): specs=sf.story_specs(split,'train',[0],[0,1])
 else: specs=sf.story_specs(split,'admission',[0],[0,1] if split.endswith('1') else [2,3],mixture=True)
 return [xs[x['cid']] for x in specs]
train=load('story-train'); cal={s:load('story-cal-'+s) for s in ('predicate_A','predicate_B','combiner','confidence','conformal')}
adm=load('story-admission1')+load('story-admission2')
mu,comps=sf.mini.fit_embedding_pca(train)
for xs in [train,adm]+list(cal.values()): sf.mini.apply_embedding_pca(xs,mu,comps)
# teacher/floor exact
X=np.array([sf.base.vec(c['channels']) for c in train],float); med=np.nanmedian(np.where(np.isfinite(X),X,np.nan),axis=0); X=np.where(np.isfinite(X),X,np.where(np.isfinite(med),med,0))
teacher=sf.base.Model().fit(X,np.array([c['truth']-1 for c in train]))
cand={}
for fam in range(1,17):
 co=teacher.W[:,fam-1]; cand[fam]=[(sf.base.FEATS[i],int(np.sign(co[i])) or 1,float(co[i])) for i in np.argsort(-np.abs(co))[:5]]
admitted,_=sf.s22.admit_predicates(cand,cal['predicate_A']); floor=sf.VeryWeakFloor(admitted,train); sf.floor_budget(floor,cal['predicate_B'])
gate=sf.fx.derive_thresholds([dict(family=c['truth'],channels=c['channels']) for c in train])
for xs in [train,adm]+list(cal.values()): sf.s22.assign_gate_scores(xs,gate)
rep=json.load(open(HERE/'REPORT.json'))['story']; selected=rep['channel_selection']['selected']
fit64=[c for c in cal['conformal'] if c['shape']==0]
candidate=sf.Ensemble('mlp',selected,floor,train,cal['combiner'],cal['confidence'],fit64); candidate.alpha=.02
base=(candidate.global_model,candidate.specialists)
def mk(fl,**kw): return sf.Ensemble('mlp',selected,fl,train,cal['combiner'],cal['confidence'],fit64,base_models=base,**kw)
arms={'candidate':(candidate,{}),'ensonly':(mk(None),{'margin_rule':True}),'floor-noconf':(candidate,{'margin_rule':True}),'conf-nofloor':(mk(None),{}),'global':(sf.Ensemble('mlp',selected,None,train,cal['combiner'],cal['confidence'],fit64,use_pair=False,base_models=(candidate.global_model,[])),{'margin_rule':True}),'pair':(sf.Ensemble('mlp',selected,None,train,cal['combiner'],cal['confidence'],fit64,use_global=False,base_models=(None,candidate.specialists)),{'margin_rule':True})}
for e,_ in arms.values(): e.alpha=.02
print('candidate summary',candidate.summary())
for name,(e,kw) in arms.items():
 rows=e.rows(adm,**kw); print(name,sum(r['pred']==r['truth'] for r in rows),'unk',sum(r['pred']==0 for r in rows))
 for fam in (5,12):
  sub=[r for r in rows if r['truth']==fam]; print(' fam',fam,'pred',collections.Counter(r['pred'] for r in sub),'top prob truth med',round(statistics.median(r['probs'][fam-1] for r in sub),4),'conf med',round(statistics.median(r['confidence'] or 0 for r in sub),3),'set sizes',collections.Counter(len(r['prediction_set'] or []) for r in sub))
# posterior ranks / pair specialist / global
for label,e in [('candidate',candidate),('ensonly',arms['ensonly'][0])]:
 probs,infos,claims=e.posterior(adm)
 for fam in (5,12):
  idx=[i for i,c in enumerate(adm) if c['truth']==fam]; ranks=[int(np.sum(probs[i]>probs[i][fam-1])+1) for i in idx]; tops=[int(np.argmax(probs[i]))+1 for i in idx]
  print(label,'fam',fam,'argmax',collections.Counter(tops),'truth rank',collections.Counter(ranks),'p truth median/max',round(float(np.median(probs[idx,fam-1])),4),round(float(np.max(probs[idx,fam-1])),4))
gp,sps=candidate._base_probs(adm)
for fam,pair in [(5,2),(12,5)]:
 idx=[i for i,c in enumerate(adm) if c['truth']==fam]
 print('global fam',fam,'argmax',collections.Counter(int(np.argmax(gp[i]))+1 for i in idx),'p med',round(float(np.median(gp[idx,fam-1])),4))
 print('pair fam',fam,'probs median A/B/neither',np.round(np.median(sps[pair][idx],axis=0),3),'argmax',collections.Counter(int(np.argmax(sps[pair][i])) for i in idx),'claims',sum(claims[i][pair] for i in idx) if False else '')
# strata candidate/ens
for name in ('candidate','ensonly'):
 e,kw=arms[name]; rows=e.rows(adm,**kw)
 for fam in (5,12):
  for key in ('surface','shape'):
   print(name,fam,key,{v:(sum(r['pred']==fam for r,c in zip(rows,adm) if c['truth']==fam and c[key]==v),sum(c['truth']==fam and c[key]==v for c in adm)) for v in sorted(set(c[key] for c in adm))})
  print(name,fam,'mixture',{v:(sum(r['pred']==fam for r,c in zip(rows,adm) if c['truth']==fam and bool(c['truth_full'].get('mixture'))==v),sum(c['truth']==fam and bool(c['truth_full'].get('mixture'))==v for c in adm)) for v in (False,True)})
# confidence bins candidate
rows=candidate.rows(adm)
for lo,hi in [(0,.5),(.5,.8),(.8,.89),(.89,1.01)]:
 sub=[r for r in rows if r['pred'] and lo<=(r['confidence'] or 0)<hi]; print('confbin',lo,hi,len(sub),'acc',sum(r['pred']==r['truth'] for r in sub))
print('cap exact .89 named',sum(r['pred'] and abs((r['confidence'] or 0)-.89)<1e-9 for r in rows),'named',sum(bool(r['pred']) for r in rows))
# alpha/dominance burned diagnostic only
for alpha in (.02,.05,.1):
 for dom in (.5,.6,.7,.8,.9):
  rows=candidate.rows(adm,alpha=alpha,dominance=dom); print('alpha/dom',alpha,dom,sum(r['pred']==r['truth'] for r in rows),sum(r['pred']==0 for r in rows),[sum(r['pred']==f for r in rows if r['truth']==f) for f in (5,12)])

print('\nCHANNEL SUBSET GLOBAL diagnostic burned')
subsets={
 'selected32':selected,
 'no-embedding':[x for x in selected if not x.startswith('embedding')],
 'no-abs-surface-emb':[x for x in selected if not x.startswith('embedding') and x not in ('centroid_hz','surface_clean','surface_padded-codec','surface_lossy','artefact_zizz')],
 'defining':['low_partial_energy','pitch_track_presence','harmonic_fraction','onset_regularity','independence_score','independence_max','split_holding_fraction','formant_movement','spectral_flatness','flow_magnitude','trajectory_continuity','bed_level','bed_present','balance_coverage'],
}
for name,names in subsets.items():
 for arch in ('logistic','mlp'):
  m=sf.s22.SoftmaxModel(arch,16,sf.h.subseed('mini-init')+'|global',input_dim=32).fit(sf.s22.feature_X(train,names),np.array([c['truth']-1 for c in train]))
  p=m.prob(sf.s22.feature_X(adm,names)); pred=np.argmax(p,axis=1)+1
  print(name,arch,'story',sum(pred[i]==adm[i]['truth'] for i in range(len(adm))),'bark',sum(pred[i]==5 for i in range(len(adm)) if adm[i]['truth']==5),'bass',sum(pred[i]==12 for i in range(len(adm)) if adm[i]['truth']==12),'p12med',round(float(np.median(p[[i for i,c in enumerate(adm) if c['truth']==12],11])),4))

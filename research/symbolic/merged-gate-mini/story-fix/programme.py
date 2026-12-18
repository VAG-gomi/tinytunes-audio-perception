#!/usr/bin/env python3
"""Story-fix seed 11, manifest 1f68f6de..., SF-I1..SF-I11 approved,
owner seed 11 fresh after hash, implement-and-run authorized.
Workspace only. Modder twin: v4 governs, v5 crucible shadow
(MODDER-TWIN-JOURNAL.md sealed pre-draw, overhead named).
Reuse harder architecture globals rebound; very weak floor A-only
train stats 5th-pct, freeze before B, budget/disable/AUC,
producer-sanity+ensemble-proxy locks, conformal fit64/select64,
candidate gates holdout, floor fail=overall NOT PASS, ear16 fresh.
"""
import hashlib, importlib.util, json, math, subprocess, sys, time
import traceback
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
APPROVED_SHA = '1f68f6def9dcc7905cf83faf6f2075af5e1cca2ae27b92568a4bc652a40c819e'
OWNER_SEED = '11'
MANIFEST = json.loads((HERE/'MANIFEST.json').read_text())
SURF = ['clean','room','padded-codec','lossy']
PAIRS = [(1,2),(3,4),(5,6),(7,8),(9,10),(11,12),(13,14),(15,16)]
WALL_CAP = 4*3600
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def canonical(o): return json.dumps(o, sort_keys=True, default=str)
def dump(o,p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(o, indent=1, default=str))
def load(p, default=None):
    try: return json.loads(Path(p).read_text())
    except Exception: return default
def finite(x, default=float('nan')):
    try:
        v=float(x); return v if math.isfinite(v) else default
    except Exception: return default
def _load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
h=_load('harder_prog', HERE.parent/'harder'/'programme.py')
h.HERE=HERE; h.APPROVED_SHA=APPROVED_SHA; h.OWNER_SEED=OWNER_SEED
h.MANIFEST=MANIFEST; h.STORY=MANIFEST['story_track']
h.FAM_RANGES={f['n']:f for f in h.STORY['families']}
h.s22.subseed=h.subseed; h.base.MH=APPROVED_SHA
s22,mini,base,fx=h.s22,h.mini,h.base,h.fx
Ensemble,Producer=h.Ensemble,h.Producer
rows_detail,brier=h.rows_detail,h.brier
allowed_of,story_specs,make_story_case=h.allowed_of,h.story_specs,h.make_story_case
CHOICES=[
 'reuse harder producer/synth/ensemble globals rebound; fresh dirs',
 'splits train1024+hard256 cal5x128 adm halves mixture25 holdout '
 'mixture25 ear16 fresh 1/fam surf rotate shape fam%4 rep7',
 'very weak floor A-only admission AUC.70 surf.60 common ban cap4; '
 'stats train; threshold 5th pct all-train rank64 strict<; freeze '
 'hash before B scored',
 'budget B pre truth<=1/128 disable trigger>1/8 or zero cap2 order '
 'truth desc family; post<=1; AUC mean>=.60 median>=.75',
 'producer teacher>=96/128 B ensemble-proxy>=96/128 B STOP pre-adm',
 'conformal shape0 fit64 shape1 select64; qhat+dominance fit64; '
 'alpha smallest feasible select64 unknown<=12.5 singleton<=10',
 'channel combiner128 arch confidence128 stacker combiner temp conf',
 'arms15 extreme diagnostic margin; stability gain+6/pad2s '
 'transforms holdout diagnostic extra flip<=5%',
 'ear MP3 101 limiter owner-names-first sealed; after adm locks',
 'hunt-fix test_fix.py pre-draw admission lock named']
class VeryWeakFloor:
    def __init__(self,admitted,train,disabled=()):
        self.admitted=admitted; self.disabled=set(disabled); self.stats={}
        for fam in range(1,17):
            for pred in admitted.get(fam,[]):
                chan=pred['channel']
                fv=s22.chan_values([c for c in train if c['truth']==fam],chan)
                rv=s22.chan_values([c for c in train if c['truth']!=fam],chan)
                fv,rv=fv[np.isfinite(fv)],rv[np.isfinite(rv)]
                iqr=lambda a: float(np.percentile(a,75)-np.percentile(a,25)) if len(a) else 1.0
                self.stats[(fam,chan)]=dict(thr=float((np.median(fv)+np.median(rv))/2) if len(fv) and len(rv) else 0.0,scale=max((iqr(fv)+iqr(rv))/4.0,1e-6))
        self.thresholds={}
        for fam in range(1,17):
            ev=sorted(self.evidence(c,fam) for c in train)
            self.thresholds[fam]=float(ev[int(math.ceil(0.05*len(ev)))-1]) if ev else 0.0
    def evidence(self,case,fam):
        preds=self.admitted.get(fam,[])
        if not preds: return 1.0
        vals=[]
        for pred in preds:
            x=finite(case['channels'].get(pred['channel']))
            if not math.isfinite(x): vals.append(0.0); continue
            st=self.stats[(fam,pred['channel'])]
            z=pred['sign']*(x-st['thr'])/st['scale']
            vals.append(1.0/(1.0+math.exp(-max(min(z,30),-30))))
        return float(min(vals))
    def struck(self,case,ignore_disabled=False):
        return {fam for fam in range(1,17) if self.admitted.get(fam) and (ignore_disabled or fam not in self.disabled) and self.evidence(case,fam)<self.thresholds[fam]}
    def summary(self):
        return dict(admitted={str(f):[dict(channel=p['channel'],sign=p['sign'],auc_A=p['worst_half_auc']) for p in self.admitted.get(f,[])] for f in range(1,17)},thresholds={str(f):self.thresholds[f] for f in range(1,17)},disabled=sorted(self.disabled),empty_families=[f for f in range(1,17) if not self.admitted.get(f)])
class ProducerSF(Producer):
    def build_registry(self):
        super().build_registry()
        hashes=set(self.registry['hashes']); scanned=dict(self.registry.get('scanned_case_audio',{}))
        for root,tag in ((HERE.parent/'harder','seed62'),(HERE.parent,'seed22')):
            n=0
            for run_dir in sorted(root.glob('run-*')):
                cd0=run_dir/'cases'
                if not cd0.exists(): continue
                for cd in sorted(cd0.iterdir()):
                    wav=cd/'input.wav'; truth=load(cd/'truth.json')
                    if wav.exists(): hashes.add(sha_file(wav)); n+=1
                    if truth and 'family' in truth: hashes.add(mini.parameter_hash(truth))
            scanned[tag+'-all']=n
        self.registry['hashes']=sorted(hashes); self.registry['scanned_case_audio']=scanned
        self.registry['registry_sha256']=sha_bytes(canonical(sorted(hashes)).encode())
        dump({k:v for k,v in self.registry.items() if k!='hashes'},HERE/'BURNED-REGISTRY.json')
        return self.registry
def floor_budget(floor,cases):
    pre_truth=pre_empty=wrong=0; per_fam={f:0 for f in range(1,17)}; per_surf={s:0 for s in SURF}; sizes=[]
    for c in cases:
        struck=floor.struck(c,ignore_disabled=True); sizes.append(16-len(struck))
        wrong+=len([f for f in struck if f!=c['truth']])
        if c['truth'] in struck: pre_truth+=1; per_fam[c['truth']]+=1; per_surf[c['surface']]+=1
        if len(struck)>=16: pre_empty+=1
    triggers=[f for f in range(1,17) if per_fam[f]>1 or not floor.admitted.get(f)]
    disabled=sorted(triggers,key=lambda f:(-per_fam[f],f))[:2]; floor.disabled=set(disabled)
    post_truth=sum(c['truth'] in floor.struck(c) for c in cases)
    post_empty=sum(len(floor.struck(c))>=16 for c in cases)
    return dict(pre_truth_struck=pre_truth,pre_empty=pre_empty,per_family_truth_struck={str(f):per_fam[f] for f in per_fam},per_surface_truth_struck=per_surf,wrong_strikes_pre=wrong,mean_allowed_pre=float(np.mean(sizes)),triggers=triggers,disabled=disabled,post_truth_struck=int(post_truth),post_empty=int(post_empty),partial=bool(disabled),pass_=bool(len(triggers)<=2 and post_truth<=1))
def floor_auc(floor,cases):
    per={}; all_aucs=[]
    for fam in range(1,17):
        if fam in floor.disabled or not floor.admitted.get(fam): continue
        aucs=[float(s22.predicate_auc(cases,fam,p['channel'],p['sign'])) for p in floor.admitted[fam]]
        per[str(fam)]=float(np.mean(aucs)); all_aucs+=aucs
    med=float(np.median(all_aucs)) if all_aucs else 0.0
    return dict(per_family_mean=per,median_admitted=med,pass_=bool(per and all(v>=0.60 for v in per.values()) and med>=0.75))
def select_alpha_sf(ens,cases):
    audit={}
    for alpha in (0.02,0.05,0.10):
        rows=ens.rows(cases,alpha=alpha)
        sing=[r for r in rows if r['prediction_set'] and len(r['prediction_set'])==1 and r['pred']]
        a=dict(story=s22.story_score(rows),unknown=int(sum(r['pred']==0 for r in rows)),singleton_n=len(sing),singleton_error=float(np.mean([r['pred']!=r['truth'] for r in sing])) if sing else 1.0)
        a['unknown_rate']=a['unknown']/len(rows); a['feasible']=bool(a['unknown_rate']<=0.125 and a['singleton_error']<=0.10); audit[str(alpha)]=a
    feas=[a for a in (0.02,0.05,0.10) if audit[str(a)]['feasible']]
    ens.alpha=feas[0] if feas else None; return audit
def detail_extra(rows):
    # mechanical repair 2026-12-17: yamnet/rules rows confidence None
    # crashed harder rows_detail gap mean; sanitize 0.0, gap/ece for
    # confidence-less arms labelled None below. No scoring change.
    rows=[{**dict(prediction_set=None,struck_floor=[],allowed=list(range(1,17)),specialist_claims=None,mixture=False,probs=None,excluded=False,truth_struck=False,empty_allowed=False),**r,'confidence':(r.get('confidence') if r.get('confidence') is not None else 0.0)} for r in rows]
    d=rows_detail(rows)
    if all(r['confidence']==0.0 for r in rows if r['pred']):
        d['confidence_gap']=None; d['ece5']=None; d['cap_mass']=None
    for name,sub in (('forbidden',[r for r in rows if r['truth']%2==1]),('legal',[r for r in rows if r['truth']%2==0])):
        d[name]=int(sum(r['pred']==r['truth'] for r in sub)); d[name+'_n']=len(sub)
    d['unknown_per_family']={str(f):int(sum(r['pred']==0 for r in rows if r['truth']==f)) for f in range(1,17)}
    d['truth_struck_per_family']={str(f):int(sum(r['truth_struck'] for r in rows if r['truth']==f)) for f in range(1,17)}
    sing=[r for r in rows if r['prediction_set'] and len(r['prediction_set'])==1 and r['pred']]
    dom=[r for r in rows if r['prediction_set'] and len(r['prediction_set'])>1 and r['pred']]
    d['singleton_named']=len(sing); d['singleton_error']=float(np.mean([r['pred']!=r['truth'] for r in sing])) if sing else None
    d['dominant_named']=len(dom); d['dominant_error']=float(np.mean([r['pred']!=r['truth'] for r in dom])) if dom else None
    d['coverage']=float(np.mean([r['truth'] in (r['prediction_set'] or []) for r in rows])) if rows else None
    d['pair_false_jurisdiction']={str(pi+1):(float(np.mean([r['specialist_claims'][pi] for r in rows if r['truth'] not in PAIRS[pi] and r.get('specialist_claims')])) if any(r['truth'] not in PAIRS[pi] for r in rows) else None) for pi in range(8)}
    d['wrong_strikes']=int(sum(len([f for f in r['struck_floor'] if f!=r['truth']]) for r in rows))
    d['mean_allowed']=float(np.mean([len(r['allowed']) for r in rows])) if rows else None
    return d

def ear_package(prod,candidate,mu,comps,gate_thresholds):
    specs=[]
    for fam in range(1,17):
        specs.append(dict(cid=f'story-ear-f{fam:02d}-{SURF[(fam-1)%4]}-s{fam%4}r7',split='story-ear',fam=fam,surf=SURF[(fam-1)%4],shape=fam%4,rep=7,band='holdout',mixture=False))
    run_dir,truths=prod.produce('story-ear','story-ear',specs,make_story_case)
    cases=prod.collect('story-ear',run_dir,truths)
    mini.apply_embedding_pca(cases,mu,comps); s22.assign_gate_scores(cases,gate_thresholds)
    rows=candidate.rows(cases)
    ear_dir=HERE/'ear'/'story'; ear_dir.mkdir(parents=True,exist_ok=True)
    sealed=[]; manifest_rows=[]
    for n,(c,rw) in enumerate(zip(cases,rows),1):
        for tag,src in (('A-original',c['input_path']),('B-reconstruction',c['npc_path'])):
            out=ear_dir/f'case{n:02d}-{tag}.mp3'
            subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-af','volume=1.01,alimiter=limit=0.99','-codec:a','libmp3lame','-q:a','2',str(out)],check=True)
        narration=f"{base.FAMS[rw['pred']-1] if rw['pred'] else 'UNKNOWN'}: surface {c['surface']}; identity UNKNOWN."
        sealed.append(dict(case=n,case_id=c['case_id'],truth_family=c['truth'],truth_name=base.FAMS[c['truth']-1],pred=rw['pred'],narration=narration))
        manifest_rows.append(dict(case=n,A=f'case{n:02d}-A-original.mp3',B=f'case{n:02d}-B-reconstruction.mp3'))
    dump(sealed,HERE/'ear'/'story-SEALED.json'); dump(manifest_rows,ear_dir/'PACKAGE.json')
    (ear_dir/'README.md').write_text('# Story ear package seed 11\nListen A original / B reconstruction. Name each in your own words BEFORE narration reveal. Volume 101% + limiter, no EQ.\n')
    return dict(dir=str(ear_dir),cases=16,story=int(sum(r['pred']==r['truth'] for r in rows)),sealed_sha256=sha_file(HERE/'ear'/'story-SEALED.json'),files=[f'ear/story/{m[t]}' for m in manifest_rows for t in ('A','B')])

def stability(prod,candidate,hold,hold_rows,mu,comps,gate_thresholds):
    out={}
    for kind in ('gain','padding'):
        specs=[]; src_by_cid={}
        for c in hold:
            cid=f"story-stab-{kind}-{c['case_id']}"
            specs.append(dict(cid=cid,split=f'story-stab-{kind}',fam=c['truth'],surf=c['surface'],shape=c['shape'],rep=c['replicate'],band='holdout',mixture=False))
            src_by_cid[cid]=c
        def make(spec,case_dir,kind=kind,src_by_cid=src_by_cid):
            src=src_by_cid[spec['cid'].replace(f'story-stab-{kind}-','',1)]
            import wave as wavemod
            with wavemod.open(src['input_path']) as w:
                sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels()
                y=np.frombuffer(w.readframes(n),dtype='<i2').reshape(-1,ch)/32768.0
                if ch==1: y=np.column_stack([y[:,0],y[:,0]])
            if kind=='gain': y=y*10**(6/20); peak=np.max(np.abs(y)); y=y*min(1.0,0.99/max(peak,1e-12))
            else: y=np.vstack([y,np.zeros((2*sr,y.shape[1]))])
            wav=str(case_dir/'input.wav'); base.write_wav(wav,y)
            truth=dict(src['truth_full']); truth['case_id']=spec['cid']; truth['duration_sec']=len(y)/sr; truth['excluded']=src.get('excluded')
            return wav,truth
        run_dir,truths=prod.produce(f'story-stab-{kind}',f'story-stab-{kind}',specs,make)
        cases=prod.collect(f'story-stab-{kind}',run_dir,truths)
        mini.apply_embedding_pca(cases,mu,comps); s22.assign_gate_scores(cases,gate_thresholds)
        rows=candidate.rows(cases)
        flips=int(sum(r['pred']!=o['pred'] for r,o in zip(rows,hold_rows)))
        out[kind]=dict(flips=flips,n=len(rows),rate=flips/len(rows),story=s22.story_score(rows))
        print(f'[stability {kind}] flips {flips}/{len(rows)}',flush=True)
    return out

def run_story(prod,report,hunt_ok):
    t0=time.time(); rep=report['story']={}
    specs=story_specs('story-train','train',range(4),range(4))
    specs+=story_specs('story-train','train',range(4,8),range(4),fams=[2,4,7,12])
    run_dir,truths=prod.produce('story-train','story-train',specs,make_story_case)
    train=prod.collect('story-train',run_dir,truths)
    cal={}
    for sub in ('predicate_A','predicate_B','combiner','confidence','conformal'):
        specs=story_specs(f'story-cal-{sub}','train',[0],[0,1])
        run_dir,truths=prod.produce(f'story-cal-{sub}','story-calibration',specs,make_story_case)
        cal[sub]=prod.collect(f'story-cal-{sub}',run_dir,truths)
    assert len(train)==1280 and all(len(v)==128 for v in cal.values())
    cal_all=[c for v in cal.values() for c in v]
    mu,comps=mini.fit_embedding_pca(train)
    for cases in [train,cal_all]: mini.apply_embedding_pca(cases,mu,comps)
    # teacher train only
    X=np.array([base.vec(c['channels']) for c in train],float)
    med=np.nanmedian(np.where(np.isfinite(X),X,np.nan),axis=0)
    X=np.where(np.isfinite(X),X,np.where(np.isfinite(med),med,0.0))
    teacher=base.Model().fit(X,np.array([c['truth']-1 for c in train]))
    candidates={}
    for fam in range(1,17):
        coefs=teacher.W[:,fam-1]; order=np.argsort(-np.abs(coefs))[:5]
        candidates[fam]=[(base.FEATS[i],int(np.sign(coefs[i])) or 1,float(coefs[i])) for i in order]
    rep['teacher_candidates']={str(f):candidates[f] for f in candidates}
    # floor A-only, train stats, freeze BEFORE B scored
    admitted,audit=s22.admit_predicates(candidates,cal['predicate_A'])
    floor=VeryWeakFloor(admitted,train)
    hand_candidates={fam:[(chan,d,0.0) for chan,d in fx.GATE_TABLE[fam]] for fam in range(1,17)}
    hand_admitted,_=s22.admit_predicates(hand_candidates,cal['predicate_A'])
    hand_floor=VeryWeakFloor(hand_admitted,train)
    freeze_floor=dict(admitted=floor.summary(),hand_admitted=hand_floor.summary(),audit=audit)
    dump(freeze_floor,HERE/'FLOOR-FREEZE.json')
    rep['floor_freeze_sha256']=sha_file(HERE/'FLOOR-FREEZE.json')
    rep['predicate_audit']=audit
    print('[floor] frozen before B',rep['floor_freeze_sha256'][:12],flush=True)
    # unseal B: budget/AUC/teacher sanity
    budget=floor_budget(floor,cal['predicate_B'])
    auc=floor_auc(floor,cal['predicate_B'])
    rep['floor_budget_B']=budget; rep['floor_auc_B']=auc; rep['floor']=floor.summary()
    floor_fail=not (budget['pass_'] and auc['pass_'])
    rep['floor_fail']=floor_fail
    Xb=np.array([base.vec(c['channels']) for c in cal['predicate_B']],float)
    Xb=np.where(np.isfinite(Xb),Xb,np.where(np.isfinite(med),med,0.0))
    teacher_pred=np.argmax(teacher.prob(Xb),axis=1)+1
    teacher_score=int(sum(int(p)==c['truth'] and not c.get('excluded') for p,c in zip(teacher_pred,cal['predicate_B'])))
    rep['producer_sanity']=dict(teacher_B=teacher_score,lock=96,pass_=teacher_score>=96)
    print(f"[self-check] teacher {teacher_score}/128 budget {budget} auc_med {auc['median_admitted']:.3f} floor_fail={floor_fail}",flush=True)
    if teacher_score<96:
        rep['verdict']='STOP producer-sanity; admission+holdout unspent'; rep['wall_sec']=round(time.time()-t0,1); return rep
    # balance/gate/channel/arch
    gate_thresholds=fx.derive_thresholds([dict(family=c['truth'],channels=c['channels']) for c in train])
    gate_temp,gate_nll=fx.select_temperature_nll([dict(family=c['truth'],channels=c['channels']) for c in train],gate_thresholds)
    for cases in [train,cal_all]: s22.assign_gate_scores(cases,gate_thresholds)
    eligible=[p['name'] for p in mini.POOL]
    def train_eval(names):
        model=s22.SoftmaxModel('logistic',16,h.subseed('mini-init')+'|select',input_dim=32)
        masks=np.zeros((len(train),16),bool)
        for i,c in enumerate(train):
            allowed,_=allowed_of(c,floor)
            for f in allowed: masks[i,f-1]=True
        model.fit(s22.feature_X(train,names),np.array([c['truth']-1 for c in train]),masks)
        probs=model.prob(s22.feature_X(cal['combiner'],names)); score=0
        for i,c in enumerate(cal['combiner']):
            allowed,_=allowed_of(c,floor)
            if allowed and not c.get('excluded'): score+=int(max(allowed,key=lambda f:probs[i][f-1])==c['truth'])
        return score
    selected,sel_audit,n_sel=mini.select_channels(cal['combiner'],eligible,train_eval)
    rep['channel_selection']=dict(selected=selected,n_decisions=n_sel,audit=sel_audit)
    fit64=[c for c in cal['conformal'] if c['shape']==0]
    select64=[c for c in cal['conformal'] if c['shape']==1]
    assert len(fit64)==64 and len(select64)==64
    cand_by_arch={}
    for arch in ('logistic','mlp'):
        ens=Ensemble(arch,selected,floor,train,cal['combiner'],cal['confidence'],fit64)
        rows_c=ens.rows(cal['confidence'],margin_rule=True)
        cand_by_arch[arch]=(ens,brier(rows_c),s22.story_score(rows_c))
    arch=min(cand_by_arch,key=lambda a:(cand_by_arch[a][1],-cand_by_arch[a][2],0 if a=='logistic' else 1))
    candidate=cand_by_arch[arch][0]
    rep['arch_selection']=dict(selected=arch,audit={a:dict(brier=cand_by_arch[a][1],story=cand_by_arch[a][2]) for a in cand_by_arch})
    base_models=(candidate.global_model,candidate.specialists)
    def mk(floor_,**kw): return Ensemble(arch,selected,floor_,train,cal['combiner'],cal['confidence'],fit64,base_models=base_models,**kw)
    ens_only=mk(None)
    # ensemble-proxy lock B argmax
    probs,infos,_=ens_only.posterior(cal['predicate_B'])
    proxy=int(sum(int(np.argmax(probs[i]))+1==c['truth'] and not c.get('excluded') for i,c in enumerate(cal['predicate_B'])))
    rep['ensemble_proxy']=dict(score_B=proxy,lock=96,pass_=proxy>=96)
    print(f'[self-check] ensemble-proxy {proxy}/128 arch={arch}',flush=True)
    if proxy<96:
        rep['verdict']='STOP ensemble-proxy; admission+holdout unspent'; rep['wall_sec']=round(time.time()-t0,1); return rep
    # alpha select64 + confidence probe
    alpha_audit=select_alpha_sf(candidate,select64)
    rep['alpha_audit_select64']=alpha_audit
    probe_rows=candidate.rows(select64) if candidate.alpha is not None else candidate.rows(select64,alpha=0.05)
    rep['confidence_probe_select64']=detail_extra(probe_rows)
    if candidate.alpha is None:
        rep['verdict']='STOP alpha infeasible pre-admission; admission+holdout unspent'; rep['wall_sec']=round(time.time()-t0,1); return rep
    extreme=h.ExtremeFloor(admitted,cal['predicate_A'])
    arms={'full-candidate':candidate,'ensemble-only':ens_only,'ensemble+floor-no-conformal':candidate,'ensemble+conformal-no-floor':mk(None),'no-distill-hand-predicates':mk(hand_floor),'simple-average-combiner':Ensemble(arch,selected,floor,train,cal['combiner'],cal['confidence'],fit64,simple_average=True,base_models=base_models),'global-mini-only':Ensemble(arch,selected,None,train,cal['combiner'],cal['confidence'],fit64,use_pair=False,base_models=(candidate.global_model,[])),'pair-mini-only':Ensemble(arch,selected,None,train,cal['combiner'],cal['confidence'],fit64,use_global=False,base_models=(None,candidate.specialists)),'extreme-floor-diagnostic':Ensemble(arch,selected,extreme,train,cal['combiner'],cal['confidence'],fit64,base_models=base_models),'single-mini+honesty':Ensemble(arch,selected,floor,train,cal['combiner'],cal['confidence'],fit64,use_pair=False,base_models=(candidate.global_model,[]))}
    arms['no-oversample']=Ensemble(arch,selected,floor,train[:1024],cal['combiner'],cal['confidence'],fit64)
    arms['no-jurisdiction']=ens_only
    for ens in arms.values():
        if ens.alpha is None: ens.alpha=candidate.alpha
    rep['candidate']=candidate.summary()
    def arm_rows(name,cases):
        ens=arms[name]
        if name in ('ensemble-only','global-mini-only','pair-mini-only','no-jurisdiction','ensemble+floor-no-conformal','extreme-floor-diagnostic'):
            return ens.rows(cases,margin_rule=True)
        return ens.rows(cases)
    # admission
    adm={}
    for half,shapes in ((1,[0,1]),(2,[2,3])):
        specs=story_specs(f'story-admission{half}','admission',[0],shapes,mixture=True)
        run_dir,truths=prod.produce(f'story-admission{half}','story-admission',specs,make_story_case)
        cases=prod.collect(f'story-admission{half}',run_dir,truths)
        mini.apply_embedding_pca(cases,mu,comps); s22.assign_gate_scores(cases,gate_thresholds); adm[half]=cases
    adm_all=adm[1]+adm[2]
    adm_rows={name:arm_rows(name,adm_all) for name in arms}
    adm_rows['strict-conformal-no-dominant-multi']=candidate.rows(adm_all,strict_conformal=True)
    adm_rows['YAMNet-shadow']=s22.yamnet_rows(adm_all)
    adm_rows['rules-only']=s22.rules_rows(adm_all,gate_thresholds,gate_temp)
    rep['admission']={name:detail_extra(r) for name,r in adm_rows.items()}
    rep['admission_halves']={str(hh):detail_extra(arm_rows('full-candidate',adm[hh])) for hh in (1,2)}
    # balance monotonicity admission n=256
    mono=[]
    for c in adm_all:
        P=prod.picture(c); bal0,_,_,_=fx.balance_series_v2(P)
        bed0=np.median(P,axis=1,keepdims=True)
        P2=10*np.log10(10**(P/10)+3*10**(bed0/10)); bal1,_,_,_=fx.balance_series_v2(P2)
        mono.append((float(np.nanmedian(bal0)),float(np.nanmedian(bal1)),-1))
    mono_rate,mono_n=fx.monotonicity_rate(mono)
    rep['balance_monotonicity_admission']=dict(rate=mono_rate,n=mono_n,lock=0.80)
    locks={}
    for hh in (1,2):
        d=rep['admission_halves'][str(hh)]
        locks[f'story_half{hh}>=96']=d['story']>=96
        locks[f'bark_half{hh}>=5/8']=d['per_family']['5']>=5
        locks[f'bass_half{hh}>=5/8']=d['per_family']['12']>=5
        locks[f'padded_half{hh}>=20/32']=d['per_surface']['padded-codec']>=20
    locks['balance_mono>=0.80']=mono_rate>=0.80
    locks['alpha_feasible']=candidate.alpha is not None
    cand_adm=rep['admission']['full-candidate']; ens_adm=rep['admission']['ensemble-only']
    locks['ensemble_direction']=bool(ens_adm['story']>=rep['admission']['global-mini-only']['story'] and ens_adm['story']>=rep['admission']['pair-mini-only']['story'])
    locks['tradeoff_numeric']=cand_adm['story']>=ens_adm['story']-2
    locks['tradeoff_brier']=bool(cand_adm['brier'] is not None and ens_adm['brier'] is not None and cand_adm['brier']<ens_adm['brier'])
    locks['cap_mass<=0.25']=(cand_adm['cap_mass'] or 0)<=0.25
    locks['hunt_fix_regression']=bool(hunt_ok)
    insep=0
    for pi,(fa,fb) in enumerate(PAIRS):
        claims=[r['specialist_claims'][pi] for r in adm_rows['full-candidate'] if r['truth'] in (fa,fb)]
        if claims and np.mean(claims)<0.5: insep+=1
    rep['inseparable_pairs']=insep; locks['inseparable<7']=insep<7
    rep['admission_locks']=locks
    print(f"[admission] cand {cand_adm['story']}/256 ens {ens_adm['story']} locks {locks} floor_fail={floor_fail}",flush=True)
    dump(rep,HERE/'REPORT-story-partial.json')
    if not all(locks.values()):
        rep['verdict']='STOP at admission locks; holdout unspent'+(' + floor FAIL overall NOT PASS' if floor_fail else '')
        rep['wall_sec']=round(time.time()-t0,1); return rep
    # holdout + ear
    specs=story_specs('story-holdout','holdout',[0],range(4),mixture=True)
    run_dir,truths=prod.produce('story-holdout','story-holdout',specs,make_story_case)
    hold=prod.collect('story-holdout',run_dir,truths)
    mini.apply_embedding_pca(hold,mu,comps); s22.assign_gate_scores(hold,gate_thresholds)
    hold_rows={name:arm_rows(name,hold) for name in arms}
    hold_rows['strict-conformal-no-dominant-multi']=candidate.rows(hold,strict_conformal=True)
    hold_rows['YAMNet-shadow']=s22.yamnet_rows(hold)
    hold_rows['rules-only']=s22.rules_rows(hold,gate_thresholds,gate_temp)
    rep['holdout']={name:detail_extra(r) for name,r in hold_rows.items()}
    d=rep['holdout']['full-candidate']; e=rep['holdout']['ensemble-only']
    nf=rep['holdout']['ensemble+conformal-no-floor']; nc=rep['holdout']['ensemble+floor-no-conformal']
    # discordant ensemble vs best single
    best_single='global-mini-only' if rep['holdout']['global-mini-only']['story']>=rep['holdout']['pair-mini-only']['story'] else 'pair-mini-only'
    wins=sum(r['pred']==r['truth'] and o['pred']!=o['truth'] for r,o in zip(hold_rows['ensemble-only'],hold_rows[best_single]))
    losses=sum(r['pred']!=r['truth'] and o['pred']==o['truth'] for r,o in zip(hold_rows['ensemble-only'],hold_rows[best_single]))
    from math import comb
    nd=wins+losses; pval=float(sum(comb(nd,k) for k in range(wins,nd+1))/2**nd) if nd else 1.0
    rep['ensemble_discordant']=dict(best_single=best_single,wins=int(wins),losses=int(losses),sign_p=pval)
    # floor keep detail
    loss=nf['story']-d['story']
    hc_red=nf['high_conf_misses']-d['high_conf_misses']; unk_inc=d['unknown']-nf['unknown']
    floor_keep=bool((d['story']>=nf['story']-2 or (loss<=4 and hc_red-unk_inc>=loss)) and d['truth_struck']<=2 and d['wrong_strikes']>=64)
    rep['floor_keep_detail']=dict(loss_vs_no_floor=loss,high_conf_reduction=hc_red,unknown_increase=unk_inc,wrong_strikes=d['wrong_strikes'],mean_allowed=d['mean_allowed'],label=('benefit' if d['story']>nf['story'] else 'floor tolerated benefit NOT ESTABLISHED') if floor_keep else 'floor FAIL')
    rep['stability']=stability(prod,candidate,hold,hold_rows['full-candidate'],mu,comps,gate_thresholds)
    bars={
     'story>=160/256':d['story']>=160,
     'per_family>=8/16':all(v>=8 for v in d['per_family'].values()),
     'bark>=8/16':d['per_family']['5']>=8,'bass>=8/16':d['per_family']['12']>=8,
     'per_surface>=36/64':all(v>=36 for v in d['per_surface'].values()),
     'forbidden>=80/128':d['forbidden']>=80,'legal>=80/128':d['legal']>=80,
     'unknown<=32':d['unknown']<=32,'unknown_per_family<=3':all(v<=3 for v in d['unknown_per_family'].values()),
     'confidence_gap>=0.12':(d['confidence_gap'] or 0)>=0.12,
     'ece<=0.05':(d['ece5'] if d['ece5'] is not None else 1)<=0.05,
     'cap_mass<=0.25':(d['cap_mass'] or 0)<=0.25,
     'truth_struck<=2':d['truth_struck']<=2,'truth_struck_per_family<=1':all(v<=1 for v in d['truth_struck_per_family'].values()),
     'empty<=4':d['empty_allowed']<=4,'mixture>=50%':d['mixture_n']>0 and d['mixture_story']>=0.5*d['mixture_n'],
     'high_conf_misses<=5':d['high_conf_misses']<=5,'generator_excluded<=10':d['excluded']<=10,
     'conformal_coverage':d['coverage']*256>=max(218,(1-candidate.alpha-0.05)*256),
     'singleton_error<=8%':(d['singleton_error'] if d['singleton_error'] is not None else 1)<=0.08,
     'dominant_error<=8%':(d['dominant_error'] if d['dominant_error'] is not None else 0)<=0.08,
     'dominant_named<=25%':d['dominant_named']<=64,
     'pair_false_jurisdiction<=10%':all((v or 0)<=0.10 for v in d['pair_false_jurisdiction'].values()),
     'stability_gain<=5%':rep['stability']['gain']['rate']<=0.05,
     'stability_padding<=5%':rep['stability']['padding']['rate']<=0.05,
     'tradeoff_story>=ens-8':d['story']>=e['story']-8,'tradeoff_brier':d['brier']<e['brier'],
     'added_unknown_priced':(d['unknown']-e['unknown'])<=max(0,e['named_errors']-d['named_errors']),
     'honesty_win':bool(((d['singleton_error'] or 0)<=0.5*(e['named_errors']/max(1,e['named'])) and (d['dominant_error'] or 0)<=0.5*(e['named_errors']/max(1,e['named']))) or d['high_conf_misses']<=0.5*max(1,e['high_conf_misses'])),
     'ensemble_keep>=best_single+4':e['story']>=rep['holdout'][best_single]['story']+4 and wins>losses,
     'floor_keep':floor_keep,
     'conformal_keep':bool(nc['named_errors']-d['named_errors']>=2 and d['story']>=nc['story']-8),
     'floor_budget_auc':not floor_fail}
    rep['holdout_bars']=bars
    rep['ear']=ear_package(prod,candidate,mu,comps,gate_thresholds)
    machine_pass=all(bars.values())
    rep['machine_pass']=machine_pass
    rep['verdict']=('PASS stage1 pending ear owner judging >=13/16' if machine_pass else 'FAIL holdout bars / floor keep (overall NOT PASS)')
    rep['wall_sec']=round(time.time()-t0,1)
    print(f"[holdout] cand {d['story']}/256 ens {e['story']} verdict {rep['verdict']}",flush=True)
    print('bars failed:',[k for k,v in bars.items() if not v],flush=True)
    return rep

def main():
    if '--smoke' in sys.argv:
        assert sha_file(HERE/'MANIFEST.json')==APPROVED_SHA
        print('SMOKE PASS manifest hash; no draw'); return 0
    if sha_file(HERE/'MANIFEST.json')!=APPROVED_SHA:
        print('STOP manifest hash mismatch'); return 2
    t_start=time.time()
    # hunt-fix regression pre-draw
    hunt_ok=None; hunt_tail=''
    freeze_path=HERE/'FREEZE.json'; existing=load(freeze_path)
    code_hash=sha_file(Path(__file__))
    harder_hash=sha_file(HERE.parent/'harder'/'programme.py')
    s22_hash=sha_file(HERE.parent/'programme.py')
    journal_hash=sha_file(HERE/'MODDER-TWIN-JOURNAL.md')
    if existing and existing.get('code_sha256')!=code_hash:
        # mechanical repair deviation: detail_extra None-confidence
        # crash after admission production, before locks scored.
        # Resume same seed/checkpoints, no redraw/reseed/tuning.
        dump(dict(original_code_sha256=existing.get('code_sha256'),repaired_code_sha256=code_hash,repair='detail_extra sanitize None confidence yamnet/rules; gap/ece None for confidence-less arms; no scoring/bar change',admission_produced_unscored_locks=True),HERE/'REPAIR.json')
        print('[repair] mechanical code repair, resume checkpoint',flush=True)
    prod=ProducerSF()
    if not existing:
        try:
            r=subprocess.run([str(Path.home()/'workspace'/'venvs'/'shadow-ai'/'bin'/'python3'),str(HERE.parent.parent/'shadow-ai'/'test_fix.py')],capture_output=True,text=True,timeout=900)
            hunt_ok=(r.returncode==0); hunt_tail=(r.stdout+r.stderr)[-2000:]
        except Exception as ex:
            hunt_ok=False; hunt_tail=str(ex)
        prod.build_registry()
        dump(dict(manifest_sha256=APPROVED_SHA,seed=OWNER_SEED,code_sha256=code_hash,harder_programme_sha256=harder_hash,seed22_programme_sha256=s22_hash,modder_twin_journal_sha256=journal_hash,choices=CHOICES,burned_registry_sha256=prod.registry['registry_sha256'],hunt_fix_regression=hunt_ok,hunt_tail=hunt_tail,frozen_before_draw=True),freeze_path)
        print('[freeze] code frozen before draw hunt_ok=',hunt_ok,flush=True)
    else:
        hunt_ok=existing.get('hunt_fix_regression')
    if prod.registry is None: prod.build_registry()
    report=dict(suite=MANIFEST['suite'],manifest_sha256=APPROVED_SHA,seed=OWNER_SEED,seed_provenance='owner-given fresh after hash',proof_state='tuned-on-known / calibrated-on-fixtures',burned_registry_sha256=prod.registry['registry_sha256'],hunt_fix_regression=hunt_ok,modder_twin='v4 governs safety/card/verification; v5 crucible shadow journal/kill/conversion/correction; v5 alone failed default bars 0/8 better overhead+45.5% named',deviations_bounds=['stability transforms diagnostic extra not drawn cases','ear PASS pending owner judging; machine verdict separate','conformal exchangeability void extrapolation','echo ineligible identity UNKNOWN','very weak floor benefit NOT ESTABLISHED unless candidate>no-floor'])
    try:
        run_story(prod,report,hunt_ok)
    except Exception:
        report['story']=dict(verdict='STOP exception',traceback=traceback.format_exc())
        print(report['story']['traceback'],flush=True)
    report['timing']=prod.timing; report['wall_sec']=round(time.time()-t_start,1)
    st=report.get('story',{})
    report['overall']=st.get('verdict','UNKNOWN')
    dump(report,HERE/'REPORT.json')
    # conversion/evening journal append
    with open(HERE/'MODDER-TWIN-JOURNAL.md','a') as f:
        f.write(f"\n## Conversion log actual\n- verdict: {report['overall']}\n- floor_fail: {st.get('floor_fail')} budget {st.get('floor_budget_B')}\n- admission locks: {st.get('admission_locks')}\n- holdout bars failed: {[k for k,v in (st.get('holdout_bars') or {}).items() if not v]}\n- wall_sec {report['wall_sec']}\n\n## Evening correction\n- Flaw/correction to carry: see REPORT.md failure attribution; no tuning scored material, fresh manifest+seed for any change.\n")
    write_report_md(report); write_status(report)
    print(json.dumps(dict(overall=report['overall'],wall_sec=report['wall_sec']),indent=1),flush=True)
    return 0

def write_report_md(report):
    st=report.get('story',{})
    lines=['# Story-fix seed 11 report','',f"Manifest `{APPROVED_SHA}` SF-I1..SF-I11, owner seed 11 fresh after hash.",f"Overall: **{report.get('overall')}**",'','Modder twin: v4 governs, v5 crucible shadow (journal sealed pre-draw; v5 alone failed default bars, overhead named).','',
    '## Self-checks',f"- producer-sanity {st.get('producer_sanity')}",f"- ensemble-proxy {st.get('ensemble_proxy')}",f"- floor budget B {st.get('floor_budget_B')}",f"- floor AUC B {st.get('floor_auc_B')}",f"- floor fail {st.get('floor_fail')}",f"- alpha audit select64 {st.get('alpha_audit_select64')}",f"- candidate {st.get('candidate')}",'',
    '## Admission',f"- halves {st.get('admission_halves')}",f"- locks {st.get('admission_locks')}",f"- balance mono {st.get('balance_monotonicity_admission')} inseparable {st.get('inseparable_pairs')}"]
    if st.get('admission'):
        lines+=['','| arm | story/256 | unknown | truth-struck | brier |','|---|---|---|---|---|']
        for name,d in st['admission'].items(): lines.append(f"| {name} | {d['story']} | {d['unknown']} | {d['truth_struck']} | {d['brier']} |")
    if st.get('holdout'):
        lines+=['','## Holdout','| arm | story/256 | unknown | truth-struck | wrong strikes | mean allowed | brier |','|---|---|---|---|---|---|---|']
        for name,d in st['holdout'].items(): lines.append(f"| {name} | {d['story']} | {d['unknown']} | {d['truth_struck']} | {d.get('wrong_strikes')} | {d.get('mean_allowed')} | {d['brier']} |")
        lines+=[f"- bars {st.get('holdout_bars')}",f"- bars failed {[k for k,v in st['holdout_bars'].items() if not v]}",f"- floor keep {st.get('floor_keep_detail')}",f"- ensemble discordant {st.get('ensemble_discordant')}",f"- stability {st.get('stability')}",f"- ear {st.get('ear')}"]
    lines+=['',f"Timing {report.get('timing')} wall {report.get('wall_sec')}s burned registry `{report.get('burned_registry_sha256')}` hunt-fix {report.get('hunt_fix_regression')}",'','Proof stays tuned-on-known / calibrated-on-fixtures. No blind/real/identity/words/gate-promotion/CORA claim. Repo v0.28.2.0 unchanged. Scored material burned for tuning; unscored splits unspent only if never produced.']
    (HERE/'REPORT.md').write_text('\n'.join(lines)+'\n')

def write_status(report):
    (HERE/'STATUS.md').write_text('# Story-fix status\n\n'+f"Seed 11 run complete. Overall: {report.get('overall')}\n\nManifest `{APPROVED_SHA}` owner seed 11. Report REPORT.md/REPORT.json, ear under ear/story if reached.\n\nNOT authorized: tuning scored material, reseeding, repo push/release, CORA, music/words/real without owner ruling. Next: owner ear judging if package reached / ruling on failure attribution. Proof tuned-on-known; repo v0.28.2.0 unchanged.\n")

if __name__=='__main__':
    raise SystemExit(main())

#!/usr/bin/env python3
"""Stack+trace multi-seed programme, manifest v3 8179ba0a.
Frozen before first draw. Implement once; pooled sweep admission/calibration
mechanical; holdouts sequential; no tuning between seeds.
Stack sensors: fast numpy atoms. S1 weighted evidence from Comparator B
features (shared, counted once). TR1 surface calibration, TR2 Wiener,
TR3 reconstruction-gated naming + trace consistency.
"""
import hashlib, json, math, os, sys, time, urllib.request, csv, io, wave, struct
from concurrent.futures import ProcessPoolExecutor
import numpy as np

HERE=os.path.dirname(os.path.abspath(__file__)); RUN=os.path.join(HERE,"run")
MAN=json.load(open(os.path.join(HERE,"MANIFEST.json")))
MAN_SHA="8179ba0a3db9b215a7ce421d1770bdc106572b7e80ff0fcdf258b63b766e11b3"
SEEDS=[3,6,9,36,39,33,69,63,66,93,96,99,1]; SR=44100
sys.path.insert(0,os.path.join(HERE,"..","v2"))
from generator import synth  # scene recipes, rng supplied by derivation below
COMP=os.path.join(RUN,"comparator")
WMAP={"sustained pitched source, voice-like":"voice-like",
"sustained pitched source, voice-like range":"voice-like",
"percussive / rhythmic hits":"percussive","sparse events in silence":"sparse-events",
"noise-like sound, no stable pitch":"noise-bed","dense bass-heavy sound":"bass-body",
"tonal layered sound with rhythmic layer":"layered",
"sustained tonal bed / pad, no single pitch":"sustained-pad",
"mixed sound, texture only":"mixed-unknown",
"high-frequency tonal sound above core bound":"hf-tonal",
"high-frequency noise-like sound above core bound":"hf-noise"}
STORY2LABEL={"voice-like":"sustained pitched source, voice-like",
"layered":"tonal layered sound with rhythmic layer","machine-cycle":"dense bass-heavy sound",
"sparse-events":"sparse events in silence","sparse-padded":"sparse events in silence",
"noise-bed":"noise-like sound, no stable pitch","bass-body":"dense bass-heavy sound",
"sustained-pad":"sustained tonal bed / pad, no single pitch",
"swept-tonal":"sustained pitched source, voice-like range",
"stepped-hybrid":"percussive / rhythmic hits","percussive":"percussive / rhythmic hits",
"hf-tonal":"high-frequency tonal sound above core bound",
"hf-noise":"high-frequency noise-like sound above core bound","UNKNOWN":"mixed sound, texture only"}
GRAMMAR=MAN["arbiter"]["grammar"]; WEIGHTS={k:v["specificity_weight"] for k,v in MAN["arbiter"]["specificity_weights"].items()}
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(open(p,"rb").read())
def dump(obj,path):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,"w") as f: json.dump(obj,f,indent=1,sort_keys=True)
    return sha_file(path)
def rng_deriv(*parts):
    h=hashlib.sha256("||".join(str(p) for p in (MAN_SHA,)+parts).encode()).digest()
    return np.random.default_rng(int.from_bytes(h[:8],"little"))
def ramp(x,lo,hi): return float(max(0.0,min(1.0,(x-lo)/(hi-lo)))) if hi!=lo else 0.0
def corr(a,b):
    if np.std(a)<1e-12 or np.std(b)<1e-12: return 0.0
    return float(np.corrcoef(a,b)[0,1])

# ---------- surfaces ----------
def apply_surface(x,slot,half,seed,fam):
    surf=["clean","room-coloured","padded/codec-degraded"][slot%3]
    if surf=="clean": return x,surf,{}
    rng=rng_deriv(seed,"synthetic",fam,half,slot,"surface")
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR)
    if surf=="room-coloured":
        tilt=float(rng.uniform(-6,-3) if half=="sweep" else rng.uniform(-12,-9))
        bed_db=float(rng.uniform(-48,-42) if half=="sweep" else rng.uniform(-34,-28))
        g=10**((tilt*np.log2(np.maximum(f,1000)/1000)/2)/20); g[f<1000]=1.0
        y=np.fft.irfft(X*g,len(x))
        noise=rng.standard_normal(len(x)); noise=np.convolve(noise,np.ones(16)/16,mode="same")
        noise=noise/(np.sqrt(np.mean(noise**2))+1e-12)*10**(bed_db/20)
        return y+noise,surf,{"tilt_db_4k":tilt,"bed_db":bed_db}
    pad=float(rng.uniform(.15,.30) if half=="sweep" else rng.uniform(.55,.75))
    bl=float(rng.uniform(6500,7500) if half=="sweep" else rng.uniform(4000,5000))
    g=1/(1+(f/bl)**4); y=np.fft.irfft(X*g,len(x))
    # padding: zero the quietest fraction in 100ms blocks (rendering only)
    w=int(.1*SR); n=len(y)//w; blocks=y[:n*w].reshape(n,w)
    rms=np.sqrt(np.mean(blocks**2,axis=1)); k=int(pad*n)
    if k: blocks[np.argsort(rms)[:k]]=0; y[:n*w]=blocks.reshape(-1)
    return y,surf,{"padding_fraction":pad,"bandlimit_hz":bl}

# ---------- fast atoms ----------
def atoms(x):
    x=np.asarray(x,float).reshape(-1); w=441
    if len(x)<w: x=np.pad(x,(0,w-len(x)))
    n=max(1,len(x)//w)
    env=np.sqrt(np.mean(x[:n*w].reshape(n,w)**2,axis=1)+1e-18); env_db=20*np.log10(env+1e-12)
    quiet=float(np.mean(env_db<-50)); bed_db=float(np.percentile(env_db,10)) if len(env_db) else -140
    jumps=np.diff(np.log(env+1e-9)); onset_rate=float(np.mean(jumps>0.9)*100) if len(jumps) else 0
    # onset regularity from jump peaks
    peaks=np.where(jumps>0.9)[0]; reg=0.0
    if len(peaks)>4:
        gaps=np.diff(peaks); reg=float(max(0,1-np.std(gaps)/(np.mean(gaps)+1e-9)))
    N=4096; hop=2048; starts=list(range(0,max(1,len(x)-N+1),hop))
    win=np.hanning(N); freqs=np.fft.rfftfreq(N,1/SR)
    bands={"bass":(20,250),"mid":(250,2000),"high":(2000,8000),"hf":(8000,20000)}
    be={k:[] for k in bands}; cents=[]; dom=[]; form=[]; flat=[]; peakiness=[]
    for s in starts:
        seg=x[s:s+N]; seg=np.pad(seg,(0,N-len(seg)))
        mag=np.abs(np.fft.rfft(seg*win)); pw=mag**2
        for k,(lo,hi) in bands.items():
            m=(freqs>=lo)&(freqs<hi); be[k].append(math.sqrt(float(np.sum(pw[m]))+1e-18))
        m=(freqs>=50)&(freqs<=10000); cents.append(float(np.sum(freqs[m]*pw[m])/(np.sum(pw[m])+1e-18)))
        dom.append(float(freqs[m][np.argmax(mag[m])]))
        fm=(freqs>=300)&(freqs<=3500)
        form.append(float(np.sum(freqs[fm]*np.sqrt(pw[fm]))/(np.sum(np.sqrt(pw[fm]))+1e-18)))
        flat.append(float(np.exp(np.mean(np.log(mag+1e-12)))/(np.mean(mag)+1e-12)))
        peakiness.append(float(np.max(mag[m])/(np.median(mag[m])+1e-12)))
    be={k:np.array(v) for k,v in be.items()}; dom=np.array(dom); form=np.array(form)
    share={k:float(np.mean(v**2)) for k,v in be.items()}; tot=sum(share.values())+1e-18
    share={k:v/tot for k,v in share.items()}
    frame_rms=np.array([np.sqrt(np.mean(x[s:s+N]**2)) for s in starts]); active=frame_rms>10**(-50/20)
    exc=1.0
    if active.sum()>=8:
        fc=form[active]; exc=float(np.percentile(fc,90)/max(np.percentile(fc,10),1)); dom_a=dom[active]
    else: dom_a=dom
    groups=int(np.sum((env_db[:-1]<=-40)&(env_db[1:]>-40))) if len(env_db)>1 else 0
    quiet_mid=float(np.mean(env_db<=-40)); phrase=0.0
    if groups>=3 and .03<quiet_mid<.75: phrase=min(1,groups/8)*(1-abs(quiet_mid-.3)/.7)
    traj=0.0; jitter=999.0
    if len(dom_a)>=8:
        steps=np.abs(1200*np.log2(np.maximum(dom_a[1:],1)/np.maximum(dom_a[:-1],1)))
        cents_dom=1200*np.log2(np.maximum(dom_a,1))
        excursion=float(np.percentile(cents_dom,90)-np.percentile(cents_dom,10))
        moving=float(np.mean((steps>=3)&(steps<150)))
        traj=ramp(moving,.12,.45)*ramp(excursion,150,600)
        jitter=float(np.std(cents_dom-np.median(cents_dom)))
    def smooth(v): return np.convolve(v,np.ones(5)/5,mode="same") if len(v)>=5 else v
    bes={k:smooth(v) for k,v in be.items()}; corrs=[]; wts=[]
    for a,b in [("bass","mid"),("bass","high"),("mid","high")]:
        wt=min(share[a],share[b])
        if wt>.02: corrs.append(corr(np.log(bes[a]+1e-9),np.log(bes[b]+1e-9))); wts.append(wt)
    coherence=float(np.average([max(0,c) for c in corrs],weights=wts)) if corrs else 0.0
    decor=float(1-np.average([abs(c) for c in corrs],weights=wts)) if corrs else 0.0
    onset_sets={}
    for k in ("bass","mid","high"):
        if share[k]<=.02: onset_sets[k]=set(); continue
        lv=np.log(bes[k]+1e-9); j=lv[3:]-lv[:-3]
        onset_sets[k]=set((np.where(j>.8)[0]+3).tolist())
    all_on=set().union(*onset_sets.values()) if onset_sets else set()
    separate=(sum(1 for o in all_on if sum(o in s or o-1 in s or o+1 in s for s in onset_sets.values())==1)/len(all_on)) if all_on else 0.0
    indep=.55*decor+.45*separate
    cycle=ramp(60-jitter,0,55)
    if reg>.8 and onset_rate>3: cycle=max(cycle,.75*reg)
    sustain=(1-quiet)*(1-ramp(float(np.std(env)/(np.mean(env)+1e-12)),.8,1.8)*.5)
    A={}
    A["pitched"]=ramp(float(np.median(peakiness)) if peakiness else 0,6,25)
    if share["hf"]>.5 and A["pitched"]>.3: A["pitched"]=max(A["pitched"],.8)
    A["formant_movement"]=ramp(exc,1.05,1.30); A["phrase"]=ramp(phrase,.25,.60)
    A["breath"]=ramp(float(np.median(flat)) if flat else 0,.08,.30)*(1-A["pitched"]*.5)
    A["cycle_stability"]=float(max(0,min(1,cycle))); A["sustain"]=ramp(sustain,.35,.75)
    A["strike"]=ramp(float(np.percentile(jumps,99)) if len(jumps) else 0,.3,1.4)
    A["event_train"]=ramp(onset_rate,.4,1.5); A["decay"]=ramp(max(quiet_mid,quiet*.8),.25,.6)
    A["regular_repeater"]=ramp(reg,.45,.8)
    A["turbulence"]=ramp(float(np.median(flat)) if flat else 0,.12,.40)
    A["bass"]=ramp(share["bass"],.35,.65); A["hf"]=ramp(share["hf"],.35,.65)
    A["continuous_bed"]=ramp(1-quiet,.55,.85)
    A["room_tone"]=ramp(bed_db,-62,-52)*(1-ramp(bed_db,-34,-26)) if bed_db>-90 else 0.0
    A["digital_padding"]=ramp(-bed_db,70,90)*ramp(quiet,.15,.4)
    A["event_bed"]=ramp(ramp(bed_db,-48,-30)*ramp(float(np.median(flat)) if flat else 0,.1,.35)*(1-quiet),.3,.65)
    A["bed"]=max(A["continuous_bed"],A["event_bed"],A["room_tone"])
    A["trajectory"]=ramp(traj,.4,.8); A["independence"]=ramp(indep,.35,.65)
    raw={"band_share":{k:round(v,4) for k,v in share.items()},"bed_db":round(bed_db,2),
         "quiet_fraction":round(quiet,4),"centroid_hz":round(float(np.median(cents)) if cents else 0,1),
         "loudness_db":round(float(20*np.log10(np.sqrt(np.mean(x**2))+1e-12)),3),
         "independence_raw":round(float(indep),4),"coherence":round(coherence,4),
         "formant_excursion":round(exc,4),"onset_rate":round(onset_rate,3)}
    return {k:round(float(max(0,min(1,v))),4) for k,v in A.items()},raw

# ---------- trace stages ----------
def stft(x,N=2048,hop=512):
    win=np.hanning(N); starts=list(range(0,max(1,len(x)-N+1),hop))
    frames=[]
    for s in starts:
        seg=np.pad(x[s:s+N],(0,N-len(x[s:s+N]))); frames.append(np.fft.rfft(seg*win))
    return np.array(frames),starts,win
def istft(F,starts,win,length):
    N=(F.shape[1]-1)*2; y=np.zeros(length+N); norm=np.zeros(length+N)
    for fr,s in zip(F,starts):
        seg=np.fft.irfft(fr,N)*win; y[s:s+N]+=seg; norm[s:s+N]+=win**2
    y=y/np.maximum(norm,1e-8); return y[:length]
def trace_variant(x,tr1=True,tr2=True):
    F,starts,win=stft(x); mag=np.abs(F); pw=mag**2
    frame_pow=np.mean(pw,axis=1); k=max(1,int(.2*len(F)))
    quiet_idx=np.argsort(frame_pow)[:k]; noise_pow=np.median(pw[quiet_idx],axis=0)+1e-18
    gain=np.ones_like(mag); corrections=[]
    if tr1:
        # surface tilt estimate from quiet profile vs median profile, capped correction
        med=np.median(pw,axis=0)+1e-18; ratio=np.sqrt(noise_pow/med)
        tilt=np.clip(np.median(ratio[len(ratio)//2:])/(np.median(ratio[:len(ratio)//2])+1e-12),.5,2.0)
        freqs=np.fft.rfftfreq(2048,1/SR); corr_g=np.clip((np.maximum(freqs,1000)/1000)**(-math.log2(tilt)*.25),.7,1.4)
        gain=gain*corr_g[None,:]; corrections.append(f"tilt_ratio={tilt:.3f}")
    if tr2:
        wiener=np.maximum(0,1-1.5*noise_pow[None,:]/(pw+1e-18))
        gain=gain*(0.25+0.75*wiener); corrections.append("wiener_alpha=1.5_floor=0.25")
    return istft(F*gain,starts,win,len(x)),corrections
def reconstruct(x,target_rms=None):
    """NPC-style: partial peaks + scaled residual from trace frames only."""
    F,starts,win=stft(x); mag=np.abs(F)
    thresh=np.percentile(mag,85,axis=1,keepdims=True)
    keep=(mag>=thresh).astype(float); gain=keep+0.30*(1-keep)
    y=istft(F*gain,starts,win,len(x))
    # trace stores loudness; reconstruction restores it (NPC contract)
    tr=np.sqrt(np.mean(x**2)) if target_rms is None else target_rms
    return y*(tr+1e-12)/(np.sqrt(np.mean(y**2))+1e-12)
def recon_metrics(orig,recon):
    _,ro=atoms(orig); _,rr=atoms(recon)
    band_ok=all(abs(ro["band_share"][k]-rr["band_share"][k])<=.05 for k in ("bass","mid","high"))
    loud_ok=abs(ro["loudness_db"]-rr["loudness_db"])<=.5
    return {"band_ok":bool(band_ok),"loudness_ok":bool(loud_ok),"ok":bool(band_ok and loud_ok),
            "orig_bands":ro["band_share"],"recon_bands":rr["band_share"],
            "loudness_delta_db":round(abs(ro["loudness_db"]-rr["loudness_db"]),3)}

# ---------- stack scoring ----------
def profile_distance(label,A):
    atoms_req=GRAMMAR.get(label,[])
    if not atoms_req: return 1.0
    return float(np.mean([max(0,.7-A.get(a,0)) for a in atoms_req]))
def score_case(case,parts):
    """parts: set of enabled part ids. Returns label/raw/vetoes/scores."""
    variant=case["variant_atoms"]["full"]
    if "TR3" not in parts: variant=case["variant_atoms"]["original"]
    elif "TR1" not in parts and "TR2" not in parts: variant=case["variant_atoms"]["notrace_recon"]
    elif "TR1" not in parts: variant=case["variant_atoms"]["noTR1"]
    elif "TR2" not in parts: variant=case["variant_atoms"]["noTR2"]
    A=dict(variant)
    if "P4" not in parts: A["formant_movement"]=0.0
    if "P5" not in parts: A["independence"]=0.0
    if "P6" not in parts:
        for k in ("continuous_bed","room_tone","digital_padding","event_bed","bed"): A[k]=0.0
    scores={}
    for label,req in GRAMMAR.items():
        scores[label]=sum(A.get(a,0)*WEIGHTS[a] for a in req)/sum(WEIGHTS[a] for a in req)
    if "S1" in parts:
        wl=case["weighted_label"]
        if wl in scores: scores[wl]+=0.35
        if wl=="voice-like": scores["sustained-pad"]+=0.05
    if "S3" in parts:
        scores["machine-cycle"]+=0.30*A["cycle_stability"]*A["sustain"]
        if A["cycle_stability"]>.7 and A["formant_movement"]<.2: scores["voice-like"]-=0.20
    if "S4" in parts:
        for lab in ("sparse-events","sparse-padded","noise-bed"):
            scores[lab]+=0.18*max(A["continuous_bed"],A["digital_padding"],A["room_tone"])
    if "S2" in parts and A["hf"]>.5:
        for lab in list(scores):
            if lab not in ("hf-tonal","hf-noise"): scores[lab]-=0.60
    vetoes=[]
    struck=set()
    if "V1" in parts and A["independence"]<.35:
        struck.add("layered"); vetoes.append("V1")
    if "V2" in parts and (A["digital_padding"]>.45 or A["event_bed"]>.55):
        struck.add("sparse-events"); vetoes.append("V2")
    if "V3" in parts and A["trajectory"]>.55 and A["strike"]<.75:
        struck.add("percussive"); vetoes.append("V3")
    ranked=sorted(((s,l) for l,s in scores.items() if l not in struck),reverse=True)
    if not ranked: return {"label":"UNKNOWN","raw":0.0,"vetoes":vetoes,"scores":scores,"margin":0.0,"residue":1.0}
    top,second=ranked[0],(ranked[1] if len(ranked)>1 else (0.0,"none"))
    margin=top[0]-second[0]; label=top[1]
    if margin<0.05: label="UNKNOWN"
    if "CONS" in parts and label!="UNKNOWN" and profile_distance(label,A)>0.62:
        label="UNKNOWN"; vetoes.append("CONS")
    raw=float(max(0,min(1,.35*top[0]+1.4*margin)))
    return {"label":label,"raw":round(raw,4),"vetoes":vetoes,
            "scores":{k:round(v,4) for k,v in scores.items()},"margin":round(float(margin),4),
            "residue":round(float(1-top[0]),4),"runner_up":second[1]}
ALL_PARTS={"S1","S2","S3","S4","V1","V2","V3","P4","P5","P6","TR1","TR2","TR3","CONS"}
def acceptable(fam_idx,expected):
    s={expected}
    if fam_idx==7: s.add("layered")
    if fam_idx==10: s.add("percussive")
    return s

# ---------- case processing ----------
def process_audio(args):
    meta,x=args; x=np.asarray(x,float).reshape(-1)
    if len(x)<SR: x=np.pad(x,(0,SR-len(x)))  # excluded/short case: denominator kept, scored miss
    sys.path.insert(0,COMP)
    from ministries.measure import naming_features
    from ministries.naming import name_from_features
    f=naming_features(list(x)); w=name_from_features(f)
    variants={}
    full,_=trace_variant(x,True,True); recon=reconstruct(full,np.sqrt(np.mean(x**2)))
    no1,_=trace_variant(x,False,True); no2,_=trace_variant(x,True,False); nt,_=trace_variant(x,False,False)
    audios={"full":recon,"noTR1":reconstruct(no1,np.sqrt(np.mean(x**2))),"noTR2":reconstruct(no2,np.sqrt(np.mean(x**2))),
            "notrace_recon":reconstruct(nt,np.sqrt(np.mean(x**2))),"original":x}
    va={}; raws={}
    for k,a in audios.items():
        va[k],raws[k]=atoms(a)
    case={**meta,"weighted_name":w["name"],"weighted_label":WMAP.get(w["name"],"mixed-unknown"),
          "weighted_confidence":w["confidence"]["confidence"],
          "variant_atoms":va,"variant_raw":raws,"recon_metrics":recon_metrics(x,recon)}
    return case
def gen_case(seed,fam,half,slot):
    dur=fam["durations_sec_per_half"][slot]; exp=fam.get("expected_story_per_slot",[fam["expected_story"]]*4)[slot]
    for draw in range(3):
        rng=rng_deriv(seed,"synthetic",fam["family"],half,slot,draw)
        lo,hi=fam[f"{half}_range"]; mech=float(rng.uniform(lo,hi))
        x=synth(fam,slot,dur,mech,rng)
        x,surf,surf_params=apply_surface(x,slot,half,seed,fam["family"])
        peak=float(np.max(np.abs(x))) if len(x) else 0
        silent=peak<=10**(-60/20) and fam["index"]!=5
        ok=not (peak>10**(-1/20) or np.isnan(x).any() or abs(len(x)/SR-dur)>.05 or silent)
        if ok: break
    meta={"seed":seed,"half":half,"family_index":fam["index"],"family":fam["family"],"slot":slot,
          "shape":fam["shapes"][slot],"duration_sec":dur,"surface":surf,"surface_params":surf_params,
          "mechanism":fam["mechanism_dimension"],"mechanism_value":round(mech,6),"draw_index":draw,
          "excluded":bool(not ok),"expected_story":exp,
          "forbidden_targets":fam["forbidden_target_stories"],"legal_neighbour":fam["legal_neighbour_story"]}
    return meta,x
def run_cases(jobs):
    with ProcessPoolExecutor(max_workers=4) as ex:
        return list(ex.map(process_audio,jobs))
def correctness(case,label):
    return label in acceptable(case["family_index"],case["expected_story"])
def jurisdiction(part):
    return {"S3":[3,4,11,12],"V2":[5,6,7,15],"V3":[8,9,10],"TR1":[5,6,7,15,2],
            "TR2":[2,7,15,3],"TR3":list(range(1,17)),"S1":list(range(1,17)),
            "S2":[16],"S4":[5,6,7,15],"V1":[1,2,13,14],"P4":[3,4,11,12],
            "P5":[1,2,13,14],"P6":[5,6,7,15],"CONS":list(range(1,17))}[part]
def evaluate(cases,parts,cal=None):
    rows=[]
    for c in cases:
        s=score_case(c,parts); correct=correctness(c,s["label"])
        conf=None
        if cal:
            conf=1/(1+math.exp(-(cal["a"]*s["raw"]+cal["b"])))
            if not c["recon_metrics"]["ok"]: conf=min(conf,.60)
            if s["label"]=="UNKNOWN": conf=min(conf,.55)
        rows.append({**{k:c[k] for k in ("seed","half","family_index","family","slot","surface","expected_story","forbidden_targets","legal_neighbour","weighted_label","weighted_confidence","excluded")},
                     "label":s["label"],"correct":bool(correct and not c["excluded"]),
                     "weighted_correct":bool(correctness(c,c["weighted_label"]) and not c["excluded"]),
                     "raw":s["raw"],"confidence":round(conf,4) if conf is not None else None,
                     "vetoes":s["vetoes"],"margin":s["margin"],"residue":s["residue"],
                     "recon_ok":c["recon_metrics"]["ok"]})
    return rows
def fit_platt(rows):
    a,b=2.0,-1.0
    for _ in range(200):
        ga=gb=haa=hab=hbb=0.0
        for r in rows:
            z=a*r["raw"]+b; p=1/(1+math.exp(-max(-30,min(30,z)))); d=p-int(r["correct"]); w=p*(1-p)+1e-9
            ga+=d*r["raw"]; gb+=d; haa+=w*r["raw"]**2; hab+=w*r["raw"]; hbb+=w
        det=haa*hbb-hab*hab
        if abs(det)<1e-12: break
        da=(hbb*ga-hab*gb)/det; db=(haa*gb-hab*ga)/det; a-=da; b-=db
        if abs(da)+abs(db)<1e-10: break
    return {"a":a,"b":b,"fitted_on":"pooled sweep 832, admitted configuration"}
def admission(sweep_cases):
    base=evaluate(sweep_cases,ALL_PARTS); decisions={}
    for part in ("S3","V2","V3","TR1","TR2","TR3"):
        without=evaluate(sweep_cases,ALL_PARTS-{part}); jur=jurisdiction(part)
        imp=sum(r["correct"] for r in base if r["family_index"] in jur)-sum(r["correct"] for r in without if r["family_index"] in jur)
        other=sum(r["correct"] for r in base if r["family_index"] not in jur)-sum(r["correct"] for r in without if r["family_index"] not in jur)
        decisions[part]={"jurisdiction_improvement":imp,"other_delta":other,
                         "admitted":bool(imp>0 and other>=-26)}
    admitted=set(ALL_PARTS)
    for p,d in decisions.items():
        if not d["admitted"]: admitted.discard(p)
    return admitted,decisions
def summary_rows(rows):
    n=len(rows); correct=sum(r["correct"] for r in rows); weighted=sum(r["weighted_correct"] for r in rows)
    forb=[r for r in rows if r["forbidden_targets"]]
    forb_ok=sum(1 for r in forb if r["label"] not in r["forbidden_targets"] and r["correct"])
    legal=[r for r in rows if r["legal_neighbour"]]
    legal_ok=sum(1 for r in legal if r["correct"])
    match=[r["confidence"] for r in rows if r["correct"] and r["confidence"] is not None]
    miss=[r["confidence"] for r in rows if not r["correct"] and r["confidence"] is not None]
    bins=[]; ece=0.0
    for lo in (0,.2,.4,.6,.8):
        sel=[r for r in rows if r["confidence"] is not None and (lo<=r["confidence"]<lo+.2 or (lo==.8 and r["confidence"]>=.8))]
        if sel:
            mc=float(np.mean([r["confidence"] for r in sel])); mr=float(np.mean([r["correct"] for r in sel]))
            bins.append({"bin":[lo,lo+.2],"n":len(sel),"mean_conf":round(mc,4),"match_rate":round(mr,4)})
            ece+=len(sel)/n*abs(mc-mr)
    return {"n":n,"stack_correct":correct,"weighted_correct":weighted,"margin":correct-weighted,
      "forbidden_ok":forb_ok,"forbidden_n":len(forb),"legal_ok":legal_ok,"legal_n":len(legal),
      "unknown":sum(1 for r in rows if r["label"]=="UNKNOWN"),"identity_claims":0,
      "confidence_gap":round(float(np.mean(match)-np.mean(miss)),4) if match and miss else None,
      "mean_match_confidence":round(float(np.mean(match)),4) if match else None,
      "mean_miss_confidence":round(float(np.mean(miss)),4) if miss else None,
      "high_conf_misses":sum(1 for c in miss if c>=.75),"misses_ge_090":sum(1 for c in miss if c>=.90),
      "ece":round(ece,4),"calibration_bins":bins,
      "recon_ok":sum(1 for r in rows if r["recon_ok"]),
      "cap_violations":sum(1 for r in rows if not r["recon_ok"] and (r["confidence"] or 0)>.60)}
def restore_comparator():
    if os.path.isdir(os.path.join(COMP,".git")): return
    os.makedirs(RUN,exist_ok=True)
    os.system(f"git clone -q /home/hatch/workspace/tinytunes-audio-perception {COMP}")
    os.system(f"git -C {COMP} checkout -q fdf622f2e932dc28dabbce9f97eae14b2b4645d7")
    os.system(f"git -C {COMP} apply {HERE}/comparator-b-fix3-frozen/tracked.diff")
    os.system(f"cp -r {HERE}/comparator-b-fix3-frozen/untracked/. {COMP}/")
    # verify
    import subprocess
    diff=subprocess.check_output(["git","-C",COMP,"diff"],text=True)
    assert sha_bytes(diff.encode())=="d0e1cbdddaf9a99f0ad36806b572ac899c6478ae9902a762904853ebe0d312db", "comparator diff mismatch"
    for u in MAN["weighted_comparator"]["untracked"]:
        assert sha_file(os.path.join(COMP,u["path"]))==u["sha256"], u["path"]
def main():
    t0=time.time(); os.makedirs(RUN,exist_ok=True)
    assert sha_file(os.path.join(HERE,"MANIFEST.json"))==MAN_SHA
    code_hash=sha_file(os.path.abspath(__file__))
    freeze={"code_sha256":code_hash,"manifest_sha256":MAN_SHA,"seeds":SEEDS,
            "frozen_before_first_draw":True,"time_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())}
    dump(freeze,os.path.join(RUN,"FREEZE.json")); print("FREEZE",freeze,flush=True)
    restore_comparator(); print("comparator restored+verified",flush=True)
    # pooled sweeps
    sweep_path=os.path.join(RUN,"sweep-cases.json")
    if os.path.exists(sweep_path): sweep_cases=json.load(open(sweep_path))
    else:
        jobs=[]
        for seed in SEEDS:
            for fam in MAN["synthetic"]["families"]:
                for slot in range(4): jobs.append(gen_case(seed,fam,"sweep",slot))
        sweep_cases=run_cases(jobs); dump(sweep_cases,sweep_path)
    print("sweep done",len(sweep_cases),round(time.time()-t0),flush=True)
    admitted,decisions=admission(sweep_cases)
    cal=fit_platt(evaluate(sweep_cases,admitted))
    adm={"decisions":decisions,"admitted_parts":sorted(admitted),"calibration":cal,
         "code_sha256":code_hash}
    adm_hash=dump(adm,os.path.join(RUN,"ADMISSION-CALIBRATION.json"))
    print("ADMISSION",adm,adm_hash,flush=True)
    # holdouts sequential
    all_rows=[]; per_seed=[]; ablation_counts={}
    planted_total=planted_demoted=false_total=false_demoted=0
    surface_stats={}
    for seed in SEEDS:
        assert sha_file(os.path.abspath(__file__))==code_hash, "code changed between seeds"
        seed_dir=os.path.join(RUN,f"seed-{seed}")
        cases_path=os.path.join(seed_dir,"cases.json")
        if os.path.exists(cases_path): cases=json.load(open(cases_path))
        else:
            jobs=[gen_case(seed,fam,"holdout",slot) for fam in MAN["synthetic"]["families"] for slot in range(4)]
            cases=run_cases(jobs); dump(cases,cases_path)
        rows=evaluate(cases,admitted,cal)
        pred_hash=dump(rows,os.path.join(seed_dir,"predictions.json"))
        summ=summary_rows(rows); summ["seed"]=seed; summ["predictions_sha256"]=pred_hash
        dump(summ,os.path.join(seed_dir,"summary.json")); per_seed.append(summ); all_rows+=rows
        print("SEED",seed,summ,flush=True)
        for part in sorted(admitted):
            abl=evaluate(cases,admitted-{part},cal); jur=jurisdiction(part)
            worsen=sum(r["correct"] for r in rows if r["family_index"] in jur)-sum(r["correct"] for r in abl if r["family_index"] in jur)
            ablation_counts[part]=ablation_counts.get(part,0)+worsen
        # planted consistency + false demotion
        for c,r in zip(cases,rows):
            A=c["variant_atoms"]["full"] if "TR3" in admitted else c["variant_atoms"]["original"]
            wrong=[l for l in GRAMMAR if l not in acceptable(c["family_index"],c["expected_story"])]
            planted=wrong[0]; planted_total+=1
            if profile_distance(planted,A)>.62: planted_demoted+=1
            if r["correct"] and r["label"]!="UNKNOWN":
                false_total+=1
                if profile_distance(r["label"],A)>.62: false_demoted+=1
            st=surface_stats.setdefault(c["surface"],[0,0]); st[1]+=1; st[0]+=int(r["correct"])
    agg=summary_rows(all_rows)
    # no-trace ablation for hallucination: naming + consistency
    # (consistency rate = planted demotion computed above for full; recompute no-trace planted)
    dump({"per_seed":per_seed,"aggregate":agg,"ablation_jurisdiction_worsening":ablation_counts,
          "planted":{"total":planted_total,"demoted":planted_demoted,
                     "rate":round(planted_demoted/max(planted_total,1),4)},
          "false_demotion":{"total":false_total,"demoted":false_demoted,
                     "rate":round(false_demoted/max(false_total,1),4)},
          "surfaces":{k:{"correct":v[0],"n":v[1],"accuracy":round(v[0]/v[1],4)} for k,v in surface_stats.items()},
          "admission":adm,"freeze":freeze},
         os.path.join(RUN,"SYNTHETIC-RESULTS.json"))
    print("AGGREGATE",agg,"ABLATION",ablation_counts,flush=True)
    real(real_cases(admitted,cal))
    print("DONE",round(time.time()-t0),flush=True)
def real_cases(admitted,cal):
    meta_url="https://raw.githubusercontent.com/karolpiczak/ESC-50/master/meta/esc50.csv"
    audio_url="https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{filename}"
    with urllib.request.urlopen(meta_url,timeout=30) as r: rows=list(csv.DictReader(io.TextIOWrapper(r,encoding="utf-8")))
    manifest={}
    for row in rows: manifest.setdefault(row["category"],[]).append(row["filename"])
    seq="3,6,9,36,39,33,69,63,66,93,96,99,1"; picks=[]
    for cls in MAN["real_arm"]["classes"]:
        files=sorted(manifest[cls["class"]]); assert len(files)==40, cls
        rng=rng_deriv(seq,"real",cls["class"],0); idx=int(rng.integers(0,40))
        picks.append({**cls,"filename":files[idx],"index":idx,"files":files})
    order=list(range(len(picks))); rng=rng_deriv(seq,"real","shuffle",0); rng.shuffle(order)
    truth=[]; jobs=[]
    os.makedirs(os.path.join(RUN,"real"),exist_ok=True)
    for pos,oi in enumerate(order,1):
        p=picks[oi]; neutral=f"real{pos:02d}.wav"; data=None; attempts=[]
        for attempt in range(3):
            fname=p["files"][(p["index"]+attempt)%40]
            try:
                with urllib.request.urlopen(audio_url.format(filename=fname),timeout=30) as r: data=r.read()
                if len(data)<10000: raise ValueError("short file")
                attempts.append({"attempt":attempt,"filename":fname,"ok":True}); p["filename"]=fname; break
            except Exception as e:
                attempts.append({"attempt":attempt,"filename":fname,"ok":False,"error":str(e)})
        truth.append({"neutral":neutral,"class":p["class"],"stratum":p["stratum"],
                      "acceptable_labels":p["acceptable_labels"],"filename":p["filename"],
                      "index":p["index"],"attempts":attempts,"downloaded":data is not None})
        if data is None:
            x=np.zeros(SR*5)
        else:
            open(os.path.join(RUN,"real",neutral),"wb").write(data)
            with wave.open(io.BytesIO(data)) as wf:
                frames=wf.readframes(wf.getnframes()); ch=wf.getnchannels(); sw=wf.getsampwidth(); rate=wf.getframerate()
            dt={1:np.int8,2:np.int16,4:np.int32}[sw]; x=np.frombuffer(frames,dtype=dt).astype(float)/(2**(8*sw-1))
            if ch>1: x=x.reshape(-1,ch).mean(axis=1)
            if rate!=SR:
                idx=np.linspace(0,len(x)-1,int(len(x)*SR/rate)); x=np.interp(idx,np.arange(len(x)),x)
        meta={"seed":"real","half":"real","family_index":0,"family":neutral,"slot":pos,
              "surface":"unknown-estimated","expected_story":"real","forbidden_targets":[],
              "legal_neighbour":None,"excluded":data is None}
        jobs.append((meta,x))
    truth_hash=dump(truth,os.path.join(RUN,"real","truth-sealed.json"))
    cases=run_cases(jobs)
    preds=[]
    for c in cases:
        s=score_case(c,admitted)
        conf=1/(1+math.exp(-(cal["a"]*s["raw"]+cal["b"])))
        if not c["recon_metrics"]["ok"]: conf=min(conf,.60)
        preds.append({"neutral":c["family"],"stack_story":s["label"],
                      "stack_label":STORY2LABEL[s["label"]],"confidence":round(conf,4),
                      "weighted_name":c["weighted_name"],"weighted_confidence":c["weighted_confidence"],
                      "vetoes":s["vetoes"],"recon_ok":c["recon_metrics"]["ok"]})
    pred_hash=dump(preds,os.path.join(RUN,"real","predictions-sealed.json"))
    print("REAL sealed truth",truth_hash,"pred",pred_hash,flush=True)
    return truth,preds
def real(result):
    truth,preds=result; rows=[]
    for t,p in zip(truth,preds):
        rows.append({**t,**p,"stack_correct":p["stack_label"] in t["acceptable_labels"],
                     "weighted_correct":p["weighted_name"] in t["acceptable_labels"]})
    summ={"n":17,"stack_correct":sum(r["stack_correct"] for r in rows),
          "weighted_correct":sum(r["weighted_correct"] for r in rows),
          "unknown":sum(1 for r in rows if r["stack_story"]=="UNKNOWN"),"identity_claims":0,
          "high_conf_misses":[r["neutral"] for r in rows if not r["stack_correct"] and r["confidence"]>=.75],
          "per_stratum":{}}
    summ["margin"]=summ["stack_correct"]-summ["weighted_correct"]
    for st in sorted(set(r["stratum"] for r in rows)):
        sel=[r for r in rows if r["stratum"]==st]
        summ["per_stratum"][st]={"stack":f"{sum(r['stack_correct'] for r in sel)}/{len(sel)}",
                                 "weighted":f"{sum(r['weighted_correct'] for r in sel)}/{len(sel)}"}
    dump({"summary":summ,"rows":rows},os.path.join(RUN,"REAL-RESULTS.json"))
    print("REAL",summ,flush=True)
if __name__=="__main__": main()

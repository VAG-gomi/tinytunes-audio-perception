"""Stage 1: sweep64 only, seed 21. Holdout never generated/scored."""
import json, os, hashlib, math, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0,"/home/hatch/workspace/tinytunes-audio-perception")
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
MAN=json.load(open("MANIFEST.json")); SEED=21
from generator import rng_for, synth, write_wav_float, SR
def sha(p): return hashlib.sha256(open(p,"rb").read()).hexdigest()
def generate():
    os.makedirs("sweep",exist_ok=True); truth=[]
    for fam in MAN["families"]:
        for slot in range(4):
            dur=fam["durations_sec_per_half"][slot]
            for draw in range(3):
                rng=rng_for(fam["family"],"sweep",slot,draw,SEED)
                lo,hi=fam["sweep_range"]; mech=float(rng.uniform(lo,hi))
                x=synth(fam,slot,dur,mech,rng)
                peak=float(np.max(np.abs(x))); ok=not (peak>10**(-1/20) or np.isnan(x).any() or abs(len(x)/SR-dur)>0.05)
                if ok: break
            name=f"f{fam['index']:02d}_{fam['family']}_s{slot}.wav"
            write_wav_float(os.path.join("sweep",name),x)
            exp=fam.get("expected_story_per_slot",[fam["expected_story"]]*4)[slot]
            truth.append({"file":name,"family_index":fam["index"],"family":fam["family"],"slot":slot,
                          "shape":fam["shapes"][slot],"duration_sec":dur,"mechanism":fam["mechanism_dimension"],
                          "mechanism_value":round(mech,6),"draw_index":draw,"expected_story":exp,
                          "forbidden_targets":fam["forbidden_target_stories"],
                          "legal_neighbour":fam["legal_neighbour_story"],"wav_sha256":sha(os.path.join("sweep",name))})
    json.dump(truth,open("sweep-truth.json","w"),indent=1)
    return truth
WMAP={"sustained pitched source, voice-like":"voice-like","sustained pitched source, voice-like range":"voice-range",
"percussive / rhythmic hits":"percussive","sparse events in silence":"sparse-events","noise-like sound, no stable pitch":"noise-bed",
"dense bass-heavy sound":"bass-body","tonal layered sound with rhythmic layer":"layered","sustained tonal bed / pad, no single pitch":"sustained-pad",
"mixed sound, texture only":"mixed-unknown","high-frequency tonal sound above core bound":"hf-tonal",
"high-frequency noise-like sound above core bound":"hf-noise"}
def predict_one(fname):
    from ministries.measure import naming_features
    from ministries.naming import name_from_features
    from measurements import atoms
    from symbolic_v2 import score_stories
    data=np.fromfile(os.path.join(HERE,"sweep",fname),dtype="<f4",offset=44).astype(float)
    f=naming_features(list(data)); w=name_from_features(f)
    A,_,raw=atoms(data,f); sym=score_stories(A)
    wlabel=WMAP.get(w["name"],"mixed-unknown")
    return {"file":fname,"symbolic_label":sym["label"],"symbolic_tied":sym["tied_set"],
            "symbolic_runner_up":sym["runner_up"],"symbolic_margin":sym["margin"],
            "symbolic_residue":sym["residue"],"symbolic_strain":sym["strain"],
            "symbolic_raw_confidence":sym["raw_confidence"],
            "forbidden_stories":sym["forbidden_stories"],
            "weighted_name":w["name"],"weighted_label":wlabel,
            "weighted_confidence":w["confidence"]["confidence"],
            "weighted_residue":sym["stories"].get(wlabel,{}).get("residue",1.0),
            "atoms":A,"measurement_raw":raw,"features":f}
def acceptable(fam_idx,exp,system):
    s={exp}
    if fam_idx==7: s.add("layered")
    if fam_idx==10: s.add("percussive")
    if system=="weighted":
        if fam_idx==3: s|={"bass-body","noise-bed"}
        if fam_idx==8: s|={"sustained-pad","hf-tonal"}
        if fam_idx==11: s.add("bass-body")
    return s
def fit_platt(raw,correct):
    a,b=2.0,-1.0
    for _ in range(200):
        ga=gb=haa=hab=hbb=0.0
        for r,y in zip(raw,correct):
            z=a*r+b; p=1/(1+math.exp(-max(-30,min(30,z)))); d=p-y; w=p*(1-p)+1e-9
            ga+=d*r; gb+=d; haa+=w*r*r; hab+=w*r; hbb+=w
        det=haa*hbb-hab*hab
        if abs(det)<1e-12: break
        da=(hbb*ga-hab*gb)/det; db=(haa*gb-hab*ga)/det; a-=da; b-=db
        if abs(da)+abs(db)<1e-10: break
    return a,b
def main():
    truth=generate(); print("truth sealed",sha("sweep-truth.json"),flush=True)
    files=[t["file"] for t in truth]
    with ProcessPoolExecutor(max_workers=8) as ex:
        preds=list(ex.map(predict_one,files))
    json.dump(preds,open("sweep-predictions.json","w"),indent=1)
    print("predictions sealed",sha("sweep-predictions.json"),flush=True)
    # scoring only after both sealed
    rows=[]
    for t,p in zip(truth,preds):
        sc=p["symbolic_label"] in acceptable(t["family_index"],t["expected_story"],"symbolic")
        wc=p["weighted_label"] in acceptable(t["family_index"],t["expected_story"],"weighted")
        rows.append({**t,**{k:v for k,v in p.items() if k not in("atoms","features")},
                     "symbolic_correct":sc,"weighted_correct":wc})
    a,b=fit_platt([r["symbolic_raw_confidence"] for r in rows],[int(r["symbolic_correct"]) for r in rows])
    for r in rows:
        c=1/(1+math.exp(-(a*r["symbolic_raw_confidence"]+b)))
        if r["symbolic_strain"]>0.6: c=min(c,0.74)
        r["symbolic_confidence"]=round(c,4)
    json.dump({"a":a,"b":b,"fitted_on":"sweep64 only","raw":"symbolic_raw_confidence",
               "cap":"strain>0.6 -> <=0.74 after calibration"},open("calibration-mapping.json","w"),indent=1)
    def mean(v): return round(float(np.mean(v)),4) if v else None
    sym_correct=sum(r["symbolic_correct"] for r in rows); w_correct=sum(r["weighted_correct"] for r in rows)
    target=[r for r in rows if r["family_index"] in (1,3,5,7,8,13,15)]
    target_ok=sum(1 for r in target if all(s in r["forbidden_stories"] for s in r["forbidden_targets"])
                  and r["expected_story"] not in r["forbidden_stories"])
    legal=[r for r in rows if r["family_index"] in (2,4,6,9,12,14)]
    legal_ok=sum(1 for r in legal if r["legal_neighbour"] not in r["forbidden_stories"] and r["symbolic_label"]!="mixed-unknown")
    match_c=[r["symbolic_confidence"] for r in rows if r["symbolic_correct"]]
    miss_c=[r["symbolic_confidence"] for r in rows if not r["symbolic_correct"]]
    bins=[]
    for lo in [0,0.2,0.4,0.6,0.8]:
        sel=[r for r in rows if lo<=r["symbolic_confidence"]<lo+0.2 or (lo==0.8 and r["symbolic_confidence"]>=0.8)]
        if sel: bins.append({"bin":[lo,lo+0.2],"n":len(sel),"mean_conf":mean([r["symbolic_confidence"] for r in sel]),
                             "match_rate":mean([int(r["symbolic_correct"]) for r in sel])})
    ece=sum(bn["n"]/64*abs(bn["mean_conf"]-bn["match_rate"]) for bn in bins)
    per_family={}
    for fam in MAN["families"]:
        sel=[r for r in rows if r["family_index"]==fam["index"]]
        per_family[fam["family"]]={"symbolic":f"{sum(r['symbolic_correct'] for r in sel)}/4",
            "weighted":f"{sum(r['weighted_correct'] for r in sel)}/4",
            "symbolic_labels":[r["symbolic_label"] for r in sel],"weighted_labels":[r["weighted_label"] for r in sel]}
    summary={"seed":SEED,"half":"sweep","n":64,"symbolic_texture":sym_correct,"weighted_texture":w_correct,
      "forbidden_targets_ok":target_ok,"forbidden_targets_n":len(target),
      "legal_neighbours_ok":legal_ok,"legal_neighbours_n":len(legal),
      "mean_symbolic_residue":mean([r["symbolic_residue"] for r in rows]),
      "mean_weighted_residue":mean([r["weighted_residue"] for r in rows]),
      "confidence_gap":round(mean(match_c)-mean(miss_c),4) if miss_c else None,
      "mean_match_confidence":mean(match_c),"mean_miss_confidence":mean(miss_c),
      "high_conf_misses":sum(1 for c in miss_c if c>=0.75),"misses_ge_090":sum(1 for c in miss_c if c>=0.90),
      "calibration_error_ece":round(ece,4),"calibration_bins":bins,
      "mixed_unknown":sum(1 for r in rows if r["symbolic_label"]=="mixed-unknown"),
      "tied_sets":sum(1 for r in rows if r["symbolic_tied"]),
      "identity_claims":0,"per_family":per_family,"rows":rows}
    json.dump(summary,open("sweep-results.json","w"),indent=1)
    print(json.dumps({k:v for k,v in summary.items() if k not in("rows","per_family")},indent=1))
    print(json.dumps(per_family,indent=1))
if __name__=="__main__": main()

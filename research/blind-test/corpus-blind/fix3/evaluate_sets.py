"""FIX3 stage2/4 evaluation with product code (not offline candidate)."""
import json, sys
from collections import defaultdict
from pathlib import Path
H=Path.home(); ROOT=H/"workspace/tinytunes-audio-perception"
CB=H/"workspace/tinytunes-blind-test/corpus-blind"; HERE=CB/"fix3"
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(CB))
from ministries.naming import name_from_features
from sampler import ELIGIBLE

def eval_rows(rows):
    out=[]
    for r in rows:
        if r.get("technical_miss"):
            out.append({**{k:r.get(k) for k in ("family","shape","slot","stratum")},"name":None,"conf":0.60,"ok":False}); continue
        n=name_from_features(r["features"])
        out.append({**{k:r.get(k) for k in ("family","shape","slot","stratum")},
                    "name":n["name"],"conf":n["confidence"]["confidence"],
                    "ok":n["name"] in r["expected"],"evidence":n["evidence"]})
    return out

def stats(out):
    m=[o["conf"] for o in out if o["ok"]]; x=[o["conf"] for o in out if not o["ok"]]
    mean=lambda v: round(sum(v)/len(v),4) if v else None
    per=defaultdict(lambda:[0,0])
    for o in out:
        per[o["family"]][1]+=1; per[o["family"]][0]+=bool(o["ok"])
    return {"n":len(out),"ok":sum(o["ok"] for o in out),"misses":len(x),
      "mean_match":mean(m),"mean_miss":mean(x),
      "gap":round(mean(m)-mean(x),4) if m and x else None,
      "max_miss_conf":max(x) if x else None,
      "high_miss":sum(c>=0.75 for c in x),"miss_ge90":sum(c>=0.90 for c in x),
      "ge75_matches":sum(c>=0.75 for c in m),
      "clamp_share":round(sum(c==0.95 for c in m)/len(m),4) if m else None,
      "floor_share":round(sum(c==0.60 for c in m)/len(m),4) if m else None,
      "mixed":sum(o["name"]=="mixed sound, texture only" for o in out),
      "per_family":{k:tuple(v) for k,v in sorted(per.items())},
      "miss_list":[{"family":o["family"],"shape":o["shape"],"stratum":o.get("stratum"),"name":o["name"],"conf":o["conf"]} for o in out if not o["ok"]]}

def regression():
    sets={}
    bp=json.loads((CB/"burned-pilot-features.json").read_text())
    pilot_exp={"fan":["noise-like sound, no stable pitch"],"rain":["noise-like sound, no stable pitch"],"rickshaw":["dense bass-heavy sound"],"frying":["noise-like sound, no stable pitch"],"drum":["percussive / rhythmic hits"],"scratching":["percussive / rhythmic hits"]}
    burned=[];pilot=[]
    for r in bp:
        if r["kind"]=="burned":
            cls=r["name"].split(":")[1]; stratum=r["name"].split(":")[2]
            burned.append({"family":stratum,"shape":cls,"slot":r["name"],"expected":ELIGIBLE[cls][1],"features":r["features"]})
        else:
            pilot.append({"family":"pilot","shape":r["name"],"slot":r["name"],"expected":pilot_exp[r["name"]],"features":r["features"]})
    sets["burned"]=burned; sets["pilot"]=pilot
    rows=json.loads((CB/"fix2/old96-cache.json").read_text())["rows"]
    sets["v2_96"]=[{"family":r["meta"]["family"],"shape":str(r["meta"]["variant"]),"slot":r["meta"]["variant"],"expected":r["expected"],"features":r["features"]} for r in rows]
    fix2=[]
    for fn in ("fix2/stage1-results.json","fix2/stage4-holdout-results.json"):
        for r in json.loads((CB/fn).read_text())["rows"]:
            fix2.append({"family":r["family"],"shape":r["shape"],"slot":r["slot"],"expected":r["expected"],"features":r["features"]})
    sets["fix2_96"]=fix2
    return sets

def kunweight():
    kw=json.loads((CB/"fix2/kun-weight-features.json").read_text()); out={}
    voice={"sustained pitched source, voice-like","sustained pitched source, voice-like range"}
    for key in ("kun","weight"):
        d=kw[key]; whole=name_from_features(d["whole_features"])
        wins=[name_from_features(w) for w in d["window_features"]]
        base=d.get("baseline_window_names") or kw.get(f"baseline_{key}_windows")
        names=[w["name"] for w in wins]
        out[key]={"whole":whole["name"],"baseline_whole":kw.get(f"baseline_{key}_whole_name"),
          "agree":sum(n==b for n,b in zip(names,base)),"n_windows":len(wins),
          "voice_flips":sum(n in voice and b not in voice for n,b in zip(names,base)),
          "share":round(sum(n in ("dense bass-heavy sound","tonal layered sound with rhythmic layer") for n in names)/len(names),4),
          "win_mean_conf":round(sum(w["confidence"]["confidence"] for w in wins)/len(wins),4)}
    return out

if __name__=="__main__":
    sweep=json.loads((HERE/"stage1-sweep-rows.json").read_text())["rows"]
    out=eval_rows(sweep); print("sweep",json.dumps(stats(out),indent=1))
    for name,rows in regression().items():
        print(name,json.dumps(stats(eval_rows(rows))))
    print("kunweight",json.dumps(kunweight()))

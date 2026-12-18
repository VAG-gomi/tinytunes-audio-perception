#!/usr/bin/env python3
"""Hunt #2 probes — evidence only, no fixes, no tuning. Known/burned B only."""
import csv, json, subprocess
from pathlib import Path
import numpy as np
import onnxruntime as ort
HERE=Path(__file__).resolve().parent; SA=HERE.parent; WS=SA.parents[1]
labels=[r["display_name"] for r in csv.DictReader(open(SA/"model/yamnet_class_map.csv"))]
sess=ort.InferenceSession(str(SA/"model/yamnet_wave15600.onnx"),providers=["CPUExecutionProvider"])
name=sess.get_inputs()[0].name; PATCH,HOP=15600,7800
def decode(p,af=None):
    cmd=["ffmpeg","-v","error","-i",str(p)]
    if af: cmd+=["-af",af]
    cmd+=["-ac","1","-ar","16000","-f","f32le","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,dtype=np.float32).copy()
def scores(x):
    starts=list(range(0,max(1,len(x)-PATCH+1),HOP)) or [0]; outs=[]
    for s in starts:
        p=x[s:s+PATCH]
        if len(p)<PATCH: p=np.pad(p,(0,PATCH-len(p)))
        outs.append(sess.run(["scores"],{name:p.astype(np.float32)})[0][0])
    a=np.stack(outs); return a
def top(a,agg):
    v=a.mean(0) if agg=="mean" else a.max(0); i=np.argsort(-v)[:3]
    return [(labels[j],round(float(v[j]),3)) for j in i]
res=json.load(open(SA/"shadow-results.json"))["cases"]
out={}
# 1 determinism + aggregation + per-patch label churn on all 24
det=0; churn=[]; meanmax=[]
for c in res:
    x=decode(c["recon"]); a=scores(x); a2=scores(x)
    det+=bool(np.array_equal(a,a2))
    patch_top=[labels[int(np.argmax(r))] for r in a]
    churn.append((c["set"],c["case"],len(set(patch_top)),len(patch_top)))
    meanmax.append((c["set"],c["case"],c["truth"],top(a,"mean")[0],top(a,"max")[0]))
out["determinism_identical"]=f"{det}/24"
out["patch_top1_distinct_labels"]=churn
out["mean_vs_max_top1"]=meanmax
# 2 gain/limiter seam: undo approx 101% (divide 1.01), and -6dB, +6dB on 8 ear cases
gain=[]
for c in res[:16]:
    x=decode(c["recon"])
    row=[c["case"],c["truth"]]
    for g in (1/1.01,0.5,2.0):
        row.append(top(scores(np.clip(x*g,-1,1)),"mean")[0])
    gain.append(row)
out["gain_sensitivity_ear16_div101_half_double"]=gain
# 3 tail padding: truncate last patch region vs full; silence-append 2s
pad=[]
for c in res:
    x=decode(c["recon"])
    full=top(scores(x),"mean")[0]
    app=top(scores(np.concatenate([x,np.zeros(32000,dtype=np.float32)])),"mean")[0]
    pad.append((c["set"],c["case"],full,app))
out["silence_append_2s"]=pad
# 4 threshold descriptive (NOT refit): counts at grid
tops=[c["top5"][0]["mean"] for c in res]
out["threshold_grid_descriptive"]={str(t):sum(v>=t for v in tops) for t in (0.1,0.2,0.3,0.4,0.5,0.7)}
# 5 metadata of B files
meta=[]
for c in res:
    p=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,sample_rate,channels,bit_rate","-of","json",c["recon"]],capture_output=True,text=True)
    s=json.loads(p.stdout)["streams"][0]; meta.append((c["set"],c["case"],s,c["seconds"],c["patches"]))
out["b_metadata"]=meta
# 6 label inventory relevant
out["identity_labels_present"]=[l for l in labels if any(k in l.lower() for k in ("dog","cat","bark","meow","speech","voice","music","silence","noise"))]
(HERE/"probe-results.json").write_text(json.dumps(out,indent=1,default=str))
print(json.dumps({k:(v if not isinstance(v,list) else v[:4]) for k,v in out.items()},indent=1,default=str)[:6000])

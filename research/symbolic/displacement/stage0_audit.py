#!/usr/bin/env python3
"""Stage-0 feasibility audit: 9 connections x 3 producers on declared smoke fixtures.
Smoke fixtures are known-answer feasibility material only, never tuning/draw material.
No seed, no sweep/holdout generation."""
import hashlib, json, math, os, random, struct, subprocess, sys, time, wave

ROOT = os.path.dirname(os.path.abspath(__file__))
SMOKE = os.path.join(ROOT, "smoke")
SR = 44100

def write_wav(path, chans):
    n = len(chans[0]); os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(len(chans)); w.setsampwidth(2); w.setframerate(SR)
        frames = b"".join(struct.pack("<" + "h"*len(chans),
            *[max(-32767, min(32767, int(32767*ch[i]))) for ch in chans]) for i in range(n))
        w.writeframes(frames)

def fixtures():
    dur = 4.0; n = int(SR*dur); t = [i/SR for i in range(n)]
    # stereo harmonic glide 220->330 with formant-ish harmonics, L/R asymmetry
    ph = 0.0; L=[]; R=[]
    for i,ti in enumerate(t):
        f = 220*(1.5**(ti/dur)); ph += 2*math.pi*f/SR
        v = 0.35*math.sin(ph)+0.18*math.sin(2*ph)+0.10*math.sin(3*ph+0.5)
        L.append(v); R.append(0.7*v)
    write_wav(f"{SMOKE}/glide_stereo.wav", [L,R])
    # mono silence
    write_wav(f"{SMOKE}/silence_mono.wav", [[0.0]*n])
    # two independent trains stereo: 180Hz pulses L-ish + 520Hz pulses offset
    L=[];R=[]
    for ti in t:
        a = 0.4*math.sin(2*math.pi*180*ti) if (ti % 0.5) < 0.18 else 0.0
        b = 0.3*math.sin(2*math.pi*520*ti) if ((ti+0.25) % 0.75) < 0.15 else 0.0
        L.append(a+0.3*b); R.append(0.3*a+b)
    write_wav(f"{SMOKE}/two_trains_stereo.wav", [L,R])
    # stereo noise bed (fixed local rng, smoke only, not a programme seed)
    rng = random.Random(12345)
    write_wav(f"{SMOKE}/noise_stereo.wav",
              [[rng.uniform(-0.25,0.25) for _ in t],[rng.uniform(-0.25,0.25) for _ in t]])
    return ["glide_stereo","silence_mono","two_trains_stereo","noise_stereo"]

PRODUCERS = {
 "A_published": {"dir": os.path.join(ROOT,"producers/published"), "connections_flag": False},
 "B_fix3_frozen": {"dir": os.path.expanduser("~/workspace/tinytunes-symbolic/stack/run/comparator"), "connections_flag": False},
 "C_connections_candidate": {"dir": os.path.expanduser("~/workspace/tinytunes-connections-clean"), "connections_flag": True},
}
FIELDS = ["formant_track","independence","lattice_track","split_spectra","picture_phase","stereo_fine"]

def sha(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for c in iter(lambda:f.read(65536),b""): h.update(c)
    return h.hexdigest()

def validate_field(name, f):
    errs=[]
    if not isinstance(f,dict): return ["not_object"]
    for k in ("schema","t0_sec","frame_sec","frames","coverage","unknown_spans","grade"):
        if k not in f: errs.append(f"missing:{k}")
    if f.get("schema")!="tinytunes.connections/v1": errs.append("schema_mismatch")
    cov=f.get("coverage")
    if not isinstance(cov,(int,float)) or not (0<=cov<=1): errs.append("coverage_range")
    spans=f.get("unknown_spans") or []
    last=-1
    for s in spans:
        if s.get("start_sec",0)<last: errs.append("spans_unsorted_overlap")
        last=s.get("end_sec",0)
    return errs

def main():
    names=fixtures()
    out={"smoke_fixtures":{n:{"path":f"smoke/{n}.wav","sha256":sha(f"{SMOKE}/{n}.wav"),
          "duration_sec":4.0,"purpose":"declared known smoke, feasibility only, not tuning"} for n in names},
         "producers":{}}
    only=os.environ.get("ONLY")
    for pname,p in PRODUCERS.items():
        if only and pname!=only:
            prev=json.load(open(os.path.join(ROOT,"STAGE0-AUDIT.json"))) if os.path.exists(os.path.join(ROOT,"STAGE0-AUDIT.json")) else None
            if prev: out["producers"][pname]=prev["producers"][pname]; continue
        rec={"dir":p["dir"],"cases":{}}
        for n in names:
            wav=f"{SMOKE}/{n}.wav"
            prefix=os.path.join(SMOKE,f"{pname}-{n}")
            cmd=[sys.executable,"audio_perception.py","--naming","--stereo","--fingerprint",
                 "--evidence","--ml-export-prefix",prefix,"--partials-data-prefix",prefix]
            if p["connections_flag"]: cmd.append("--connections=all")
            cmd.append(wav)
            t0=time.time()
            r=subprocess.run(cmd,cwd=p["dir"],capture_output=True,text=True,timeout=600)
            dt=time.time()-t0
            case={"runtime_sec":round(dt,3),"exit":r.returncode}
            if r.returncode!=0:
                case["stderr_tail"]=r.stderr[-500:]; rec["cases"][n]=case; continue
            obj=json.loads(r.stdout)
            case["top_keys"]=sorted(obj.keys())
            case["naming_label"]=(obj.get("naming") or {}).get("name")
            case["picture_windows"]=len(((obj.get("picture") or {}).get("windows_db") or []))
            conn=obj.get("connections")
            case["connections_present"]=conn is not None
            fields={}
            for fn in FIELDS:
                f=(conn or {}).get(fn)
                if f is None: fields[fn]={"present":False}
                else:
                    fields[fn]={"present":True,"frame_sec":f.get("frame_sec"),"frames":f.get("frames"),
                        "coverage":f.get("coverage"),"grade":f.get("grade"),
                        "unknown_reasons":sorted({s.get("reason") for s in f.get("unknown_spans") or []}),
                        "validation_errors":validate_field(fn,f)}
            case["fields"]=fields
            for ext in ("-ml.ttml","-partials.ttp"):
                fp=prefix+ext
                case[ext]={"exists":os.path.exists(fp),
                           "bytes":os.path.getsize(fp) if os.path.exists(fp) else None,
                           "sha256":sha(fp) if os.path.exists(fp) else None}
            rec["cases"][n]=case
        out["producers"][pname]=rec
    with open(os.path.join(ROOT,"STAGE0-AUDIT.json"),"w") as f:
        json.dump(out,f,indent=1,sort_keys=True)
    print(json.dumps({p:{n:{"rt":c.get("runtime_sec"),"conn":c.get("connections_present"),
        "cov":{k:v.get("coverage") for k,v in (c.get("fields") or {}).items()}}
        for n,c in r["cases"].items()} for p,r in out["producers"].items()},indent=1))

if __name__=="__main__": main()

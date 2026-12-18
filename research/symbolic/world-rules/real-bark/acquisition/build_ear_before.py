#!/usr/bin/env python3
import json, hashlib, pathlib, subprocess, re
BASE = pathlib.Path(__file__).parent
reg = json.loads((BASE/"registry.json").read_text())
assert not reg["failed_minima"], reg["failed_minima"]
OUT = BASE/"ear-before"; CLIPS = OUT/"clips"; CLIPS.mkdir(parents=True, exist_ok=True)
MANIFEST_HASH = reg["manifest_hash"]

def present(src, dst):
    # measure loudness, apply linear gain to -16 LUFS, cap true peak -1 dBTP, no EQ
    r = subprocess.run(["ffmpeg","-i",str(src),"-af","loudnorm=I=-16:TP=-1:LRA=11:print_format=json","-f","null","-"],
                       capture_output=True,text=True)
    m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
    meas = json.loads(m.group(0)) if m else {}
    gain = -16.0 - float(meas.get("input_i",-16))
    peak = float(meas.get("input_tp",-1))
    if peak + gain > -1.0: gain = -1.0 - peak
    subprocess.run(["ffmpeg","-v","quiet","-y","-i",str(src),"-af",f"volume={gain:.2f}dB",
                    "-codec:a","libmp3lame","-b:a","192k",str(dst)],check=True)
    return {"measured_input_i": meas.get("input_i"), "measured_input_tp": meas.get("input_tp"),
            "gain_db": round(gain,2), "target_lufs": -16, "peak_cap_dbtp": -1, "eq": "none"}

before = [r for r in reg["registry"] if r["assignment"]=="before_ear"]
order = sorted(before, key=lambda r: hashlib.sha256(f"{MANIFEST_HASH}|ear-before-order|{r['freesound_id']}".encode()).hexdigest())
cal = [r for r in reg["registry"] if r["assignment"]=="calibration_quarantine"]
cal_pos = next(r for r in cal if r["stratum"]=="positive")
cal_riv = next(r for r in cal if r["stratum"]!="positive")

public = []; sealed = []
for i,r in enumerate(order,1):
    name = f"Clip{i:02d}.mp3"; dst = CLIPS/name
    pres = present(BASE/r["local_file"], dst)
    public.append({"clip": name, "duration_s": r["duration_s"],
                   "presentation": pres, "mp3_sha256": hashlib.sha256(dst.read_bytes()).hexdigest()})
    sealed.append({"clip": name, "freesound_id": r["freesound_id"], "stratum": r["stratum"],
                   "uploader": r["uploader"], "title": r["title"], "licence": r["licence"],
                   "acceptable": {
                     "positive": ["bark","dog barking","dog","কুকুরের ডাক","কুকুর"],
                     "layered": ["two dogs","layered","both barking","multiple dogs","dogs barking together","দুটি কুকুর"],
                     "echo": ["echo","distant bark with echo","bark with echo","প্রতিধ্বনি"],
                     "imitation": ["human","imitation","not dog","human imitating","মানুষের অনুকরণ"],
                     "clap_drum": ["clap","drum","percussive","other","not dog","তালি","ঢোল"],
                     "knock": ["knock","percussive","other","not dog","ঠকঠক"],
                     "other": ["cat","bird","shout","other animal","other","not dog","বিড়াল","পাখি"],
                   }[r["stratum"]],
                   "boundary_note": "plain 'dog barking' on layered = boundary-unknown, not rival agreement; echo must name echo" if r["stratum"] in ("layered","echo") else ""})
for label,r in [("CalA-bark-example.mp3",cal_pos),("CalB-rival-example.mp3",cal_riv)]:
    pres = present(BASE/r["local_file"], CLIPS/label)
    public.append({"clip": label, "calibration_unscored": True, "duration_s": r["duration_s"],
                   "presentation": pres, "mp3_sha256": hashlib.sha256((CLIPS/label).read_bytes()).hexdigest()})

sealed_doc = {"manifest_hash": MANIFEST_HASH, "sealed_before_listening": "2026-12-17",
              "bars": {"agreement_min":"9/12","positive_min":"5/6","rival_min":"4/6"},
              "clips": sealed}
sealed_bytes = (json.dumps(sealed_doc,indent=1,ensure_ascii=False)+"\n").encode()
(OUT/"SEALED-ACCEPTABLE-SETS.json").write_bytes(sealed_bytes)
public_doc = {"manifest_hash": MANIFEST_HASH,
  "sealed_acceptable_sets_sha256": hashlib.sha256(sealed_bytes).hexdigest(),
  "presentation": "MP3 loudness-normalized -16 LUFS integrated target, true peak <= -1 dBTP, no EQ; supplement clips preview-codec surface declared in registry",
  "clips": public}
(OUT/"PUBLIC-CLIP-LIST.json").write_text(json.dumps(public_doc,indent=1)+"\n")
print("sealed sha256", hashlib.sha256(sealed_bytes).hexdigest())
print("clips", [c["clip"] for c in public])

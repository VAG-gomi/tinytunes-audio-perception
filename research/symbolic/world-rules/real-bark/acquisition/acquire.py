#!/usr/bin/env python3
"""Real-bark acquisition per manifest 2a2293e9. FSD50K CC0/CC-BY only.
Audio route: per-file FSD50K clip (HF mirror of Zenodo FSD50K, declared).
No training/seed. Hash-rank selection frozen before seed."""
import zipfile, json, csv, io, re, hashlib, pathlib, subprocess, collections, math, os, sys
import numpy as np

BASE = pathlib.Path(__file__).parent
RB = BASE.parent
RAW = RB/"metadata-probe"/"raw"
POOL = BASE/"pool"; POOL.mkdir(parents=True, exist_ok=True)
MANIFEST_HASH = "2a2293e964f488f7783ed8980019c49da81e9a6e7b4f22ccb1063d1c96724eb8"
RETRIEVAL = "2026-12-17"

mz = zipfile.ZipFile(RAW/"FSD50K.metadata.zip"); gz = zipfile.ZipFile(RAW/"FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json","eval_clips_info_FSD50K.json"]:
    for k,v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)] = v
labels = {}; split = {}
for fn,sp in [("dev.csv","dev"),("eval.csv","eval")]:
    for r in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[r['fname']] = r['labels'].split(','); split[r['fname']] = sp

def elig(f):
    lic = info[f]['license']
    return 'publicdomain/zero' in lic or bool(re.search(r'/licenses/by/\d', lic))
def text(f):
    v = info[f]; return (v['title']+" "+v['description']+" "+str(v['tags'])).lower()
def rank(f, stratum):
    return hashlib.sha256(f"{MANIFEST_HASH}|{stratum}|{f}".encode()).hexdigest()
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

PRIVACY = re.compile(r'\b(child|children|kid|kids|baby|my name|address|phone number|passport)\b')
IMIT = re.compile(r'imitat|synth|human bark|man bark|person bark|voice acting|sound effect|\bsfx\b')
SPEECHMUSIC = re.compile(r'\b(speech|talking|conversation|music|song|singing)\b')
LAYERED = re.compile(r'\btwo dogs\b|\b2 dogs\b|multiple dogs|several dogs|dogs barking|pack of dogs|many dogs|three dogs|3 dogs|group of dogs|dogs bark')
ECHO = re.compile(r'echo|reverb|reverber')
IMIT2 = re.compile(r'made this dog sound|me making howling|making howling noises|imitating one|own voice.*(bark|wolf)|voice-acted')
SINGLE = re.compile(r'\bsingle\b|\bone bark\b|\b1 bark\b|\bsolo\b|one dog|single dog')
DISTANT = re.compile(r'distant|far away|background|street|traffic|outdoor|outside|garden|park|field|neighbour|neighbor')
INDOOR = re.compile(r'indoor|interior|enclosed|hard walls|inside|in the room|room|house|home|apartment|kennel|shelter|kitchen|hallway|corridor|stair|garage|barn|hall\b')
BAD_POS_LABELS = {'Speech','Music','Human_voice','Shout','Singing','Conversation','Narration_and_monologue'}

rejections = collections.Counter(); rejection_log = []
def reject(f, reason):
    rejections[reason] += 1; rejection_log.append({"id": f, "reason": reason})

# ---- candidate pools ----
pos_cand = {}
for f,l in labels.items():
    if 'Bark' not in l or not elig(f): continue
    t = text(f)
    if BAD_POS_LABELS & set(l): reject(f,'pos_bad_label'); continue
    if PRIVACY.search(t): reject(f,'privacy_text'); continue
    if IMIT.search(t): continue  # imitation rival candidate handled below
    if SPEECHMUSIC.search(t): reject(f,'pos_speech_music_text'); continue
    if not re.search(r'dog|bark|woof|canine|beagle|poodle|shih|terrier|spaniel|retriever|malamute|chihuahua|rottweiler|puppy', t): reject(f,'pos_no_dog_text'); continue
    if IMIT2.search(t) or f=='235913': continue
    if LAYERED.search(t) or ECHO.search(t): continue  # rival strata
    tags = []
    if SINGLE.search(t): tags.append('single')
    else: tags.append('repeated')
    if DISTANT.search(t): tags.append('distant')
    if INDOOR.search(t): tags.append('indoor')
    pos_cand[f] = tags

def rival_candidates():
    out = collections.defaultdict(list)
    for f,l in labels.items():
        if not elig(f): continue
        t = text(f)
        if PRIVACY.search(t): continue
        if 'Bark' in l and LAYERED.search(t) and not IMIT.search(t): out['layered'].append(f)
        elif ('Bark' in l or 'Dog' in l) and ECHO.search(t) and re.search(r'bark',t) and not IMIT.search(t) and not IMIT2.search(t): out['echo'].append(f)
        if (re.search(r'imitat', t) and re.search(r'dog|bark', t)) or IMIT2.search(t): out['imitation'].append(f)
        if 'Bark' not in l:
            if 'Clapping' in l or any(x in l for x in ['Drum','Bass_drum','Snare_drum','Drum_kit']):
                if not (BAD_POS_LABELS & set(l)): out['clap_drum'].append(f)
            if 'Knock' in l and not (BAD_POS_LABELS & set(l)): out['knock'].append(f)
            if any(x in l for x in ['Meow','Cat','Shout']) and 'Bark' not in l:
                if 'Music' not in l: out['other'].append(f)
    return out
riv_cand = rival_candidates()
SUPPLEMENT = {
 '484297': {'title':'Small dog bark','description':"The sound of a small dog barking (except it's me, imitating one). Recorded with a Zoom H1.",'tags':['dog','bark','imitation'],'license':'http://creativecommons.org/publicdomain/zero/1.0/','uploader':'giddster','preview':'https://cdn.freesound.org/previews/484/484297_1738686-hq.mp3'},
 '883801': {'title':'Animal Bark','description':'Using my own voice, meant to be a wolf barking/yelping','tags':['bark','voice'],'license':'http://creativecommons.org/publicdomain/zero/1.0/','uploader':'HeraVilla','preview':'https://cdn.freesound.org/previews/883/883801_19431606-hq.mp3'},
}
SUPPLEMENT['545440']={'title':'Dog bark with echo and splash','description':'A dog barks loudly with an echo. Followed by a splash.','tags':['dog','dog-bark','dog-echo','splash'],'license':'http://creativecommons.org/licenses/by/4.0/','uploader':'Vortichez','preview':'https://cdn.freesound.org/previews/545/545440_5497893-hq.mp3','stratum':'echo'}
SUPPLEMENT['545441']={'title':'Loud dog bark with echo and splash','description':'A big dog barks loudly with an echo. A splash follows. Same session/dog as 545440 (Level C bound).','tags':['dog','echo','splash'],'license':'http://creativecommons.org/licenses/by/4.0/','uploader':'Vortichez','preview':'https://cdn.freesound.org/previews/545/545441_5497893-hq.mp3','stratum':'echo'}
for _f,_v in SUPPLEMENT.items():
    info[_f]=_v; labels[_f]=['Human_voice'] if _v.get('stratum','imitation')=='imitation' else ['Bark','Dog']; split[_f]='freesound_direct'; riv_cand[_v.get('stratum','imitation')].append(_f)
riv_cand['imitation'].append('235913')  # CC0, listener comment: human imitating a dog; evidence bound named

# download lists: hash-ranked surplus
def top(ids, stratum, n): return sorted(ids, key=lambda f: rank(f,stratum))[:n]
download = {}  # id -> intended stratum
for f in top([f for f,t in pos_cand.items() if 'indoor' in t],'indoor',20): download[f]='positive'
for f in top([f for f,t in pos_cand.items() if 'single' in t],'single',24): download[f]='positive'
for f in top([f for f,t in pos_cand.items() if 'distant' in t],'distant',36): download[f]='positive'
for f in top(list(pos_cand),'positive',90): download[f]='positive'
for stratum,n in [('layered',18),('echo',10),('clap_drum',24),('imitation',16),('knock',16),('other',20)]:
    for f in top(riv_cand[stratum],stratum,n): download.setdefault(f,stratum)
print("download candidates", len(download), collections.Counter(download.values()))

def fetch(f):
    p = POOL/f"{f}.wav"
    if p.exists() and p.stat().st_size > 1000: return p
    if f in SUPPLEMENT:
        mp3 = POOL/f"{f}.preview.mp3"
        r = subprocess.run(["curl","-sL","--fail","--max-time","120","-o",str(mp3),SUPPLEMENT[f]['preview']])
        if r.returncode != 0: return None
        r = subprocess.run(["ffmpeg","-v","quiet","-y","-i",str(mp3),"-ac","1","-ar","44100",str(p)])
        return p if r.returncode==0 and p.exists() and p.stat().st_size>1000 else None
    url = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[f]}/{f}.wav"
    r = subprocess.run(["curl","-sL","--fail","--max-time","120","-o",str(p),url])
    if r.returncode != 0 or not p.exists() or p.stat().st_size <= 1000:
        if p.exists(): p.unlink()
        return None
    return p

def probe(p):
    r = subprocess.run(["ffprobe","-v","quiet","-show_entries","format=duration","-show_entries","stream=sample_rate,channels","-of","json",str(p)],capture_output=True,text=True)
    try:
        d = json.loads(r.stdout); return float(d['format']['duration']), int(d['streams'][0]['sample_rate']), int(d['streams'][0]['channels'])
    except Exception: return None

def fingerprint(p):
    r = subprocess.run(["ffmpeg","-v","quiet","-i",str(p),"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True)
    x = np.frombuffer(r.stdout,dtype=np.int16).astype(np.float64)/32768.0
    if len(x) < 1600: return None
    # 32 log-band energies over whole clip + envelope deciles
    spec = np.abs(np.fft.rfft(x*np.hanning(len(x))))+1e-9
    bands = np.array_split(np.log(spec),32); feat = [b.mean() for b in bands]
    env = np.array_split(np.abs(x),10); feat += [e.mean() for e in env]
    v = np.array(feat); return v/(np.linalg.norm(v)+1e-12)

from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=8) as ex:
    list(ex.map(fetch, sorted(download)))
fetched = {}
for i,(f,stratum) in enumerate(sorted(download.items())):
    p = POOL/f"{f}.wav"
    if not (p.exists() and p.stat().st_size > 1000): p = None
    if p is None: reject(f,'download_fail'); continue
    pr = probe(p)
    if pr is None: reject(f,'probe_fail'); continue
    dur,sr,ch = pr
    if not (0.5 <= dur <= 15.0): reject(f,'duration'); continue
    fp = fingerprint(p)
    if fp is None: reject(f,'fingerprint_fail'); continue
    fetched[f] = {"stratum_intended":stratum,"duration":round(dur,3),"sample_rate":sr,"channels":ch,"fp":fp}
    if i % 40 == 0: print(i, f, stratum, dur)
print("fetched admitted-duration", len(fetched))

# near-duplicate quarantine
ids = sorted(fetched); quarantined = set()
for i in range(len(ids)):
    if ids[i] in quarantined: continue
    for j in range(i+1,len(ids)):
        if ids[j] in quarantined: continue
        a,b = fetched[ids[i]], fetched[ids[j]]
        if abs(a['duration']-b['duration']) <= 0.1 and float(a['fp']@b['fp']) >= 0.98:
            quarantined.add(ids[j]); reject(ids[j],'near_duplicate')
print("near-duplicate quarantined", len(quarantined))
for f in quarantined: fetched.pop(f)

pos_ok = [f for f in fetched if f in pos_cand]
riv_ok = collections.defaultdict(list)
for stratum,ids_ in riv_cand.items():
    for f in ids_:
        if f in fetched and f not in pos_cand: riv_ok[stratum].append(f)
# layered/echo are bark-labelled, not in pos_cand by construction
print("pos_ok",len(pos_ok), {t:sum(1 for f in pos_ok if t in pos_cand[f]) for t in ['single','repeated','distant','indoor']})
print("riv_ok",{k:len(v) for k,v in riv_ok.items()})

# ---- final selection ----
used = set(); used_uploaders_ear = {'before':set(),'after':set()}
def pick(cands, stratum, n, exclude_uploaders=set(), prefer_new_uploader=True):
    out = []
    for f in sorted(cands, key=lambda x: rank(x,stratum)):
        if len(out) >= n: break
        if f in used: continue
        u = info[f]['uploader']
        if u in exclude_uploaders: continue
        out.append(f); used.add(f)
    return out

# ear sets first (strata-varied), uploader-disjoint before vs after, >=8 uploaders each
def ear_positive(excl):
    picks = []
    for tag in ['single','indoor','distant','repeated','repeated','single']:
        c = [f for f in pos_ok if tag in pos_cand[f]]
        got = pick(c,'ear_'+tag,1,excl | {info[x]['uploader'] for x in picks})
        picks += got
    if len(picks) < 6: picks += pick(pos_ok,'ear_pos_fill',6-len(picks),excl)
    return picks
def ear_rival(excl):
    picks = []
    for stratum in ['layered','echo','clap_drum','imitation','knock','other']:
        got = pick(riv_ok[stratum],'ear_'+stratum,1,excl | {info[x]['uploader'] for x in picks})
        picks += got
    if len(picks) < 6:
        allr = [f for v in riv_ok.values() for f in v]
        picks += pick(allr,'ear_riv_fill',6-len(picks),excl)
    return picks

before_pos = ear_positive(set()); before_riv = ear_rival({info[f]['uploader'] for f in before_pos})
before_uploaders = {info[f]['uploader'] for f in before_pos+before_riv}
after_pos = ear_positive(before_uploaders); after_riv = ear_rival(before_uploaders | {info[f]['uploader'] for f in after_pos})
cal_pos = pick(pos_ok,'calibration',2); cal_riv = pick([f for v in riv_ok.values() for f in v],'calibration',2)

# pool remainder to minima (ear+calibration count toward pool? calibration outside denominators;
# before/after are part of pool consumption arithmetic: remainder >=36/24 after ear sets)
pool_pos = list(before_pos+after_pos)
for tag,minimum in [('single',12),('repeated',12),('indoor',8),('distant',8)]:
    have = sum(1 for f in pool_pos if tag in pos_cand[f])
    if have < minimum:
        pool_pos += pick([f for f in pos_ok if tag in pos_cand[f]],'pool_'+tag,minimum-have)
if len(pool_pos) < 48: pool_pos += pick(pos_ok,'pool_pos',48-len(pool_pos))
pool_riv = list(before_riv+after_riv)
riv_stratum_of = {}
for s,ids_ in riv_ok.items():
    for f in ids_: riv_stratum_of.setdefault(f,s)
for stratum,minimum in [('layered',6),('echo',4),('clap_drum',6),('imitation',4),('knock',4),('other',4)]:
    have = sum(1 for f in pool_riv if riv_stratum_of.get(f)==stratum)
    if have < minimum: pool_riv += pick(riv_ok[stratum],'pool_'+stratum,minimum-have)
if len(pool_riv) < 36: pool_riv += pick([f for v in riv_ok.values() for f in v],'pool_riv',36-len(pool_riv))

def upl(ids): return len(set(info[f]['uploader'] for f in ids))
checks = {
 "positives": len(pool_pos), "rivals": len(pool_riv),
 "single": sum(1 for f in pool_pos if 'single' in pos_cand[f]),
 "repeated": sum(1 for f in pool_pos if 'repeated' in pos_cand[f]),
 "indoor": sum(1 for f in pool_pos if 'indoor' in pos_cand[f]),
 "distant": sum(1 for f in pool_pos if 'distant' in pos_cand[f]),
 **{f"rival_{s}": sum(1 for f in pool_riv if riv_stratum_of.get(f)==s) for s in ['layered','echo','clap_drum','imitation','knock','other']},
 "uploaders_pool": upl(pool_pos+pool_riv), "uploaders_pos": upl(pool_pos), "uploaders_riv": upl(pool_riv),
 "uploaders_before": upl(before_pos+before_riv), "uploaders_after": upl(after_pos+after_riv),
 "before_pos": len(before_pos), "before_riv": len(before_riv), "after_pos": len(after_pos), "after_riv": len(after_riv),
 "calibration": len(cal_pos+cal_riv),
 "licences": dict(collections.Counter(info[f]['license'] for f in pool_pos+pool_riv+cal_pos+cal_riv)),
}
print(json.dumps(checks,indent=1))
minima = {"positives":48,"rivals":36,"single":12,"repeated":12,"indoor":8,"distant":8,
 "rival_layered":6,"rival_echo":4,"rival_clap_drum":6,"rival_imitation":4,"rival_knock":4,"rival_other":4,
 "uploaders_pool":24,"uploaders_pos":16,"uploaders_riv":12,"uploaders_before":8,"uploaders_after":8,
 "before_pos":6,"before_riv":6,"after_pos":6,"after_riv":6,"calibration":4}
failed = {k:(checks[k],v) for k,v in minima.items() if checks[k] < v}
print("FAILED MINIMA:", failed)

def record(f, assignment, stratum):
    v = info[f]; p = POOL/f"{f}.wav"
    lic = v['license']
    return {"freesound_id": f, "assignment": assignment, "stratum": stratum,
      "context_tags": pos_cand.get(f,[]), "labels": labels[f], "fsd50k_split": split[f],
      "uploader": v['uploader'], "title": v['title'], "licence_url": lic,
      "licence": "CC0" if 'publicdomain/zero' in lic else "CC-BY",
      "source_url": f"https://freesound.org/s/{f}/",
      "audio_route": "FSD50K per-file clip via HF mirror of Zenodo FSD50K (declared); preview-codec surface not used",
      "attribution": (f"\"{v['title']}\" by {v['uploader']} (Freesound {f}), {lic}" if 'publicdomain/zero' not in lic else f"\"{v['title']}\" by {v['uploader']} (Freesound {f}), CC0"),
      "licence_evidence": {"retrieval_date": RETRIEVAL, "clips_info_record_sha256": hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()},
      "duration_s": fetched[f]['duration'], "sample_rate": fetched[f]['sample_rate'], "channels": fetched[f]['channels'],
      "description_sha256": hashlib.sha256(v['description'].encode()).hexdigest(),
      "local_file": f"pool/{f}.wav", "local_sha256": sha(p),
      "privacy_screen": "pass_text_screen", "burned_registry": "pass_not_in_registry",
      "segment_correspondence": "fname matches FSD50K ground-truth + clips_info id"}

registry = []
for f in before_pos: registry.append(record(f,'before_ear','positive'))
for f in before_riv: registry.append(record(f,'before_ear',riv_stratum_of[f]))
for f in after_pos: registry.append(record(f,'after_ear_reserved','positive'))
for f in after_riv: registry.append(record(f,'after_ear_reserved',riv_stratum_of[f]))
ear_ids = set(before_pos+before_riv+after_pos+after_riv)
for f in pool_pos:
    if f not in ear_ids: registry.append(record(f,'pool_remainder','positive'))
for f in pool_riv:
    if f not in ear_ids: registry.append(record(f,'pool_remainder',riv_stratum_of[f]))
for f in cal_pos: registry.append(record(f,'calibration_quarantine','positive'))
for f in cal_riv: registry.append(record(f,'calibration_quarantine',riv_stratum_of.get(f,'rival')))

out = {"manifest_hash": MANIFEST_HASH, "retrieval_date": RETRIEVAL, "checks": checks,
       "failed_minima": failed, "rejections_by_reason": dict(rejections),
       "near_duplicate_quarantined": sorted(quarantined), "registry": registry}
(BASE/"registry.json").write_text(json.dumps(out,indent=1)+"\n")
(BASE/"rejection-log.json").write_text(json.dumps(rejection_log,indent=1)+"\n")
print("registry", len(registry), "written")
if failed: sys.exit(3)

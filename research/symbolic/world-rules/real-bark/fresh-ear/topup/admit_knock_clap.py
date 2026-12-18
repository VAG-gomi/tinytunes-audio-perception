#!/usr/bin/env python3
"""Knock/clap deeper hash-rank screening (same Tier-A rules as
admit_fsd50k.py plus echo/reverb-text exclusion for plainness symmetry;
reverb clap admitted in round 1 is withdrawn)."""
import importlib.util, json, pathlib, collections, hashlib, subprocess, re, concurrent.futures
TOP = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location('base', TOP/'admit_fsd50k.py')
# do not exec base (it runs admission); copy needed logic by reading registry instead
import zipfile, csv, io
RB = TOP.parents[1]; POOL = TOP/'pool'; OLD_POOL = RB/'acquisition/pool'
mz = zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.metadata.zip")
gz = zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json","eval_clips_info_FSD50K.json"]:
    for k,v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)] = v
labels = {}; split = {}
for fn,sp in [("dev.csv","dev"),("eval.csv","eval")]:
    for r in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[r['fname']] = r['labels'].split(','); split[r['fname']] = sp
reg = json.loads((RB/"acquisition/registry.json").read_text())['registry']
reg_ids = {r['freesound_id'] for r in reg}
after_up = {r['uploader'] for r in reg if r['assignment']=='after_ear_reserved'}
burned_up = {r['uploader'] for r in reg if r['assignment'] in ('before_ear','calibration_quarantine')}
PRIV = re.compile(r'\b(child|children|kid|kids|baby|infant|my name|address|phone number|passport)\b')
def td(f): return (info[f].get('title','')+" "+info[f].get('description','')).lower()
def lic_ok(f):
    lic = info[f].get('license','')
    return 'publicdomain/zero' in lic or bool(re.search(r'/licenses/by/\d', lic))
def tier_a(f,s):
    lab=set(labels[f]); t=td(f)
    if PRIV.search(t+" "+" ".join(info[f].get('tags') or [])): return False
    if re.search(r'\b(echo|reverb|reverberation)\b',t): return False
    if s=='clap_drum':
        if 'Bark' in lab or 'Music' in lab or lab & {'Human_voice','Speech','Singing'}: return False
        if not lab <= {'Clapping','Hands','Drum','Bass_drum','Snare_drum','Drum_kit','Percussion','Musical_instrument','Applause','Finger_snapping'}: return False
        if not (lab & {'Clapping','Drum','Bass_drum','Snare_drum','Drum_kit'}): return False
        return bool(re.search(r'clap|applause|drum|hands',t))
    if s=='knock':
        if not lab <= {'Knock','Door','Wood','Domestic_sounds_and_home_sounds','Thump_and_thud','Tap'}: return False
        return 'Knock' in lab and bool(re.search(r'knock',t))
    return False
def rank(f,s): return hashlib.sha256(f"fresh-ear-topup-2026-12-17|{s}|{f}".encode()).hexdigest()
def fetch(f):
    for p in (POOL/f"{f}.wav", OLD_POOL/f"{f}.wav"):
        if p.exists() and p.stat().st_size>1000: return p
    p=POOL/f"{f}.wav"
    url=f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[f]}/{f}.wav"
    r=subprocess.run(["curl","-sL","--fail","--max-time","120","-o",str(p),url])
    if r.returncode!=0 or not p.exists() or p.stat().st_size<=1000:
        if p.exists(): p.unlink()
        return None
    return p
def measure(p):
    r=subprocess.run(['ffprobe','-v','quiet','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True)
    try: dur=float(json.loads(r.stdout)['format']['duration'])
    except Exception: return None
    if not (1.0<=dur<=8.0): return (dur,None,None)
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
    m=re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S)
    if not m: return None
    d=json.loads(m.group(0)); return dur,float(d['input_i']),float(d['input_tp'])
admitted=[]; rejections=collections.Counter()
for s,need,cap in [('knock',4,248)]:
    cs=[f for f in labels if f not in reg_ids and lic_ok(f)
        and info[f].get('uploader') not in after_up|burned_up and tier_a(f,s)]
    cs.sort(key=lambda f:rank(f,s)); screen=cs[:cap]
    print(s,'candidates',len(cs),'screening',len(screen),flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        paths=dict(zip(screen,ex.map(fetch,screen)))
    got=0; used=set()
    for f in screen:
        if got>=need: break
        p=paths[f]
        if p is None: rejections[f'{s}:download_fail']+=1; continue
        meas=measure(p)
        if meas is None: rejections[f'{s}:measure_fail']+=1; continue
        dur,lufs,tp=meas
        if lufs is None: rejections[f'{s}:duration']+=1; continue
        gain=-16.0-lufs
        if abs(gain)>18 or lufs+min(gain,-1.0-tp)<-17.0:
            rejections[f'{s}:loudness_infeasible']+=1; continue
        if info[f]['uploader'] in used:
            rejections[f'{s}:uploader_duplicate']+=1; continue
        used.add(info[f]['uploader']); got+=1
        admitted.append({'freesound_id':f,'stratum':s,'source':'FSD50K',
            'uploader':info[f]['uploader'],'title':info[f]['title'],
            'description':info[f]['description'],'tags':info[f].get('tags'),
            'labels':labels[f],'licence_url':info[f]['license'],
            'licence':'CC0' if 'publicdomain/zero' in info[f]['license'] else 'CC-BY',
            'source_url':f"https://freesound.org/s/{f}/",
            'attribution':f"\"{info[f]['title']}\" by {info[f]['uploader']} (Freesound {f}), {info[f]['license']}",
            'duration_s':round(dur,3),'input_lufs':lufs,'input_true_peak_dbtp':tp,
            'gain_to_target_db':round(gain,2),
            'local_file':str(p.relative_to(RB)),'local_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'tier':'A','privacy_screen':'pass_text_screen',
            'audio_route':'FSD50K per-file clip via HF mirror of Zenodo FSD50K (declared); preview-codec surface not used'})
        print(s,'admit',f,round(dur,2),lufs,tp,flush=True)
    print(s,'admitted',got,'/',need)
print(dict(rejections))
json.dump({'admitted':admitted,'rejections':dict(rejections)},open(TOP/'topup-registry-knock-clap.json','w'),indent=1)

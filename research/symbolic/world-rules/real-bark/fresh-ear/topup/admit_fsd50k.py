#!/usr/bin/env python3
"""M1 top-up admission from FSD50K (CC0/CC-BY per clip, HF mirror route
declared as in acquisition). Tier-A strict metadata rules, hash-rank
selection, duration 1-8s, gain-only loudness feasibility to -16+-1 LUFS
under -1 dBTP, uploader disjoint from after-ear + burned sets.
No listening. Writes topup-registry-fsd50k.json + rejection counts."""
import zipfile, json, csv, io, re, collections, pathlib, hashlib, subprocess, concurrent.futures
RB = pathlib.Path.home()/"workspace/tinytunes-symbolic/world-rules/real-bark"
TOP = RB/"fresh-ear/topup"; POOL = TOP/"pool"; POOL.mkdir(parents=True, exist_ok=True)
OLD_POOL = RB/"acquisition/pool"
mz = zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.metadata.zip")
gz = zipfile.ZipFile(RB/"metadata-probe/raw/FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json", "eval_clips_info_FSD50K.json"]:
    for k, v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)] = v
labels = {}; split = {}
for fn, sp in [("dev.csv", "dev"), ("eval.csv", "eval")]:
    for r in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[r['fname']] = r['labels'].split(','); split[r['fname']] = sp
reg = json.loads((RB/"acquisition/registry.json").read_text())['registry']
reg_ids = {r['freesound_id'] for r in reg}
after_up = {r['uploader'] for r in reg if r['assignment'] == 'after_ear_reserved'}
burned_up = {r['uploader'] for r in reg if r['assignment'] in ('before_ear', 'calibration_quarantine')}
PRIV = re.compile(r'\b(child|children|kid|kids|baby|infant|my name|address|phone number|passport)\b')
def td(f): return (info[f].get('title','')+" "+info[f].get('description','')).lower()
def lic_ok(f):
    lic = info[f].get('license','')
    return 'publicdomain/zero' in lic or bool(re.search(r'/licenses/by/\d', lic))
DOG_CLEAN = {'Bark','Dog','Growling','Domestic_animals_and_pets','Animal','Whimper_(dog)','Yip'}
LAYERED = re.compile(r'\b(two|2|three|3|four|4|five|5|multiple|several|many|pack|group)\b[^.]{0,25}\bdogs\b|\bdogs\b[^.]{0,25}\b(together|in unison|chorus|barking at each other)\b')
ECHO = re.compile(r'\b(echo|reverb|reverberation|hall)\b')
def tier_a(f, stratum):
    lab = set(labels[f]); t = td(f)
    if PRIV.search(t + " " + " ".join(info[f].get('tags') or [])): return False, 'privacy'
    if stratum in ('positive','echo','layered'):
        if not {'Bark','Dog'} <= lab: return False, 'no_bark_dog_label'
        if not lab <= DOG_CLEAN: return False, 'contaminating_label'
        if re.search(r'distort|speech|talking|singing|\bmusic\b', t): return False, 'contaminating_text'
    if stratum == 'positive':
        if ECHO.search(t) or LAYERED.search(t) or re.search(r'\bdogs\b', t): return False, 'not_plain'
        if re.search(r'imitat|simulat', t): return False, 'imitation_text'
        return (bool(re.search(r'dog|bark|woof|puppy', t)), 'no_dog_text')
    if stratum == 'echo':
        if not ECHO.search(t): return False, 'no_echo_text'
        if re.search(r'splash|water', t) or LAYERED.search(t): return False, 'second_event_or_layered'
        return True, ''
    if stratum == 'layered':
        return (bool(LAYERED.search(t)), 'no_multiple_dogs_text')
    if stratum == 'imitation':
        if not re.search(r'imitat|my voice|own voice|human voice|made by.*voice|voice.*bark', t): return False, 'no_human_source_text'
        if not re.search(r'bark|woof', t): return False, 'no_bark_text'
        if re.search(r'whin', t) and not re.search(r'bark', t): return False, 'whine_not_bark'
        return True, ''
    if stratum == 'clap_drum':
        if 'Bark' in lab or 'Music' in lab or lab & {'Human_voice','Speech','Singing'}: return False, 'contaminating_label'
        if not lab <= {'Clapping','Hands','Drum','Bass_drum','Snare_drum','Drum_kit','Percussion','Musical_instrument','Applause','Finger_snapping'}: return False, 'contaminating_label'
        if not (lab & {'Clapping','Drum','Bass_drum','Snare_drum','Drum_kit'}): return False, 'no_clap_drum_label'
        return (bool(re.search(r'clap|applause|drum|hands', t)), 'no_text')
    if stratum == 'knock':
        if not lab <= {'Knock','Door','Wood','Domestic_sounds_and_home_sounds','Thump_and_thud','Tap'}: return False, 'contaminating_label'
        if 'Knock' not in lab: return False, 'no_knock_label'
        return (bool(re.search(r'knock', t)), 'no_text')
    if stratum == 'other':
        if not lab <= {'Cat','Meow','Domestic_animals_and_pets','Animal','Purr'}: return False, 'contaminating_label'
        if not (lab & {'Cat','Meow'}): return False, 'no_cat_label'
        return (bool(re.search(r'cat|meow|kitten', t)), 'no_text')
    return False, 'unknown_stratum'
def rank(f, s): return hashlib.sha256(f"fresh-ear-topup-2026-12-17|{s}|{f}".encode()).hexdigest()
MINIMA = {'echo':4,'imitation':4,'layered':4,'knock':4,'clap_drum':3,'other':4,'positive':2}
SCREEN_CAP = {'echo':12,'imitation':12,'layered':16,'knock':48,'clap_drum':40,'other':32,'positive':20}
cands = {}
for s in MINIMA:
    cs = []
    for f in labels:
        if f in reg_ids or not lic_ok(f): continue
        if info[f].get('uploader') in after_up | burned_up: continue
        ok, _ = tier_a(f, s)
        if ok: cs.append(f)
    cs.sort(key=lambda f: rank(f, s))
    cands[s] = cs
    print(s, 'Tier-A candidates', len(cs), 'uploaders', len({info[f]['uploader'] for f in cs}))
def fetch(f):
    for p in (POOL/f"{f}.wav", OLD_POOL/f"{f}.wav"):
        if p.exists() and p.stat().st_size > 1000: return p
    p = POOL/f"{f}.wav"
    url = f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[f]}/{f}.wav"
    r = subprocess.run(["curl","-sL","--fail","--max-time","120","-o",str(p),url])
    if r.returncode != 0 or not p.exists() or p.stat().st_size <= 1000:
        if p.exists(): p.unlink()
        return None
    return p
def measure(p):
    r = subprocess.run(['ffprobe','-v','quiet','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True)
    try: dur = float(json.loads(r.stdout)['format']['duration'])
    except Exception: return None
    r = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
    m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
    if not m: return None
    d = json.loads(m.group(0))
    return dur, float(d['input_i']), float(d['input_tp'])
admitted = []; rejections = collections.Counter()
for s in ['echo','imitation','layered','knock','clap_drum','other','positive']:
    screen = cands[s][:SCREEN_CAP[s]]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        paths = dict(zip(screen, ex.map(fetch, screen)))
    got = 0; used_up = set()
    for f in screen:
        if got >= MINIMA[s]: break
        p = paths[f]
        if p is None: rejections[f'{s}:download_fail'] += 1; continue
        meas = measure(p)
        if meas is None: rejections[f'{s}:measure_fail'] += 1; continue
        dur, lufs, tp = meas
        if not (1.0 <= dur <= 8.0): rejections[f'{s}:duration'] += 1; continue
        gain = -16.0 - lufs
        achieved_at_cap = lufs + min(gain, -1.0 - tp)
        if abs(gain) > 18 or achieved_at_cap < -17.0:
            rejections[f'{s}:loudness_infeasible'] += 1; continue
        if info[f]['uploader'] in used_up:
            rejections[f'{s}:uploader_duplicate_in_stratum'] += 1; continue
        used_up.add(info[f]['uploader']); got += 1
        admitted.append({
            'freesound_id': f, 'stratum': s, 'source': 'FSD50K',
            'uploader': info[f]['uploader'], 'title': info[f]['title'],
            'description': info[f]['description'], 'tags': info[f].get('tags'),
            'labels': labels[f], 'licence_url': info[f]['license'],
            'licence': 'CC0' if 'publicdomain/zero' in info[f]['license'] else 'CC-BY',
            'source_url': f"https://freesound.org/s/{f}/",
            'attribution': f"\"{info[f]['title']}\" by {info[f]['uploader']} (Freesound {f}), {info[f]['license']}",
            'duration_s': round(dur,3), 'input_lufs': lufs, 'input_true_peak_dbtp': tp,
            'gain_to_target_db': round(gain,2),
            'local_file': str(p.relative_to(RB)) if str(p).startswith(str(RB)) else str(p),
            'local_sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
            'tier': 'A', 'privacy_screen': 'pass_text_screen',
            'audio_route': 'FSD50K per-file clip via HF mirror of Zenodo FSD50K (declared); preview-codec surface not used',
        })
    print(s, 'admitted', got, '/', MINIMA[s], 'screened', len(screen))
print('rejections', dict(rejections))
out = {'date':'2026-12-17','minima':MINIMA,
       'candidate_counts':{s:len(cands[s]) for s in cands},
       'rejections':dict(rejections),'admitted':admitted}
(TOP/'topup-registry-fsd50k.json').write_text(json.dumps(out, indent=1))
print('total admitted', len(admitted), collections.Counter(a['stratum'] for a in admitted))

#!/usr/bin/env python3
"""Imitation top-up from Vocal Imitation Set v1.1.3 (Zenodo 1340763,
CC-BY-4.0 dataset licence). Included (rater-passed) Bark imitations only.
Hash-rank screen, duration/loudness feasibility, participant hashed."""
import urllib.request, struct, json, pathlib, hashlib, zlib, subprocess, re, collections
TOP = pathlib.Path(__file__).parent; POOL = TOP/"pool"; POOL.mkdir(exist_ok=True)
URL = "https://zenodo.org/api/records/1340763/files/VocalImitationSet_v1.1.3.zip/content"
entries = json.load(open(TOP/'vis-entries.json'))
def fetch_range(a, b):
    req = urllib.request.Request(URL, headers={"Range": f"bytes={a}-{b}", "User-Agent": "TinyTunes research"})
    return urllib.request.urlopen(req, timeout=60).read()
def extract(e):
    lh = fetch_range(e['lhoff'], e['lhoff'] + 29)
    sig, ver, flags, method, mt, md, crc, cs, us, nlen, elen = struct.unpack('<IHHHHHIIIHH', lh)
    start = e['lhoff'] + 30 + nlen + elen
    data = fetch_range(start, start + e['csize'] - 1)
    return zlib.decompress(data, -15) if method == 8 else data
# metadata
meta_e = [e for e in entries if e['name'].endswith('vocal_imitations.txt')][0]
meta = extract(meta_e).decode('utf-8', 'ignore').splitlines()
print('meta header:', meta[0])
print('meta sample bark:', [l for l in meta if 'Bark' in l][:2])
bark = [e for e in entries if '/vocal_imitations/included/' in e['name'] and '_Dog_Bark-' in e['name']]
print('included bark imitations', len(bark))
def rank(name): return hashlib.sha256(f"fresh-ear-topup-2026-12-17|imitation-vis|{name}".encode()).hexdigest()
bark.sort(key=lambda e: rank(e['name']))
# participant mapping if present in meta
part = {}
hdr = meta[0].split('\t')
for line in meta[1:]:
    cols = line.split('\t')
    if len(cols) != len(hdr): continue
    row = dict(zip(hdr, cols))
    fn = row.get('imitation_filename') or row.get('filename') or ''
    part[fn] = row
admitted = []; rejections = collections.Counter(); used_part = set()
for e in bark[:14]:
    if len(admitted) >= 4: break
    raw = extract(e)
    stem = pathlib.Path(e['name']).stem
    p = POOL/f"vis-{stem}.wav"; p.write_bytes(raw)
    r = subprocess.run(['ffprobe','-v','quiet','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True)
    try: dur = float(json.loads(r.stdout)['format']['duration'])
    except Exception: rejections['measure_fail'] += 1; continue
    r = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
    m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
    if not m: rejections['measure_fail'] += 1; continue
    d = json.loads(m.group(0)); lufs, tp = float(d['input_i']), float(d['input_tp'])
    print(stem, round(dur,2), lufs, tp)
    if not (1.0 <= dur <= 8.0): rejections['duration'] += 1; continue
    gain = -16.0 - lufs
    if abs(gain) > 18 or lufs + min(gain, -1.0 - tp) < -17.0:
        rejections['loudness_infeasible'] += 1; continue
    row = part.get(pathlib.Path(e['name']).name, {})
    pid_src = str(row.get('participant_id') or row.get('worker_id') or stem)
    pid = hashlib.sha256(pid_src.encode()).hexdigest()[:12]
    if pid in used_part: rejections['participant_duplicate'] += 1; continue
    used_part.add(pid)
    admitted.append({
        'freesound_id': None, 'vis_file': e['name'], 'stratum': 'imitation',
        'source': 'VocalImitationSet v1.1.3 (Zenodo 1340763)',
        'uploader': f'vis-participant-{pid}',
        'title': 'Vocal imitation of dog bark (included, rater-passed)',
        'description': 'Crowd-sourced human vocal imitation of a reference dog-bark recording; included set = human raters deemed it a vocal imitation of the paired reference.',
        'tags': ['imitation','human voice','dog','bark'],
        'labels': ['Bark','Human_voice'],
        'licence_url': 'https://creativecommons.org/licenses/by/4.0/',
        'licence': 'CC-BY',
        'source_url': 'https://doi.org/10.5281/zenodo.1340763',
        'attribution': 'Vocal Imitation Set v1.1.3, Kim et al., Zenodo 1340763, CC-BY-4.0',
        'duration_s': round(dur,3), 'input_lufs': lufs, 'input_true_peak_dbtp': tp,
        'gain_to_target_db': round(gain,2),
        'local_file': f'fresh-ear/topup/pool/{p.name}',
        'local_sha256': hashlib.sha256(raw).hexdigest(),
        'tier': 'A', 'privacy_screen': 'pass_no_identifying_text_participant_hashed',
        'audio_route': 'Zenodo range-extracted single file from dataset zip (declared)',
    })
print('admitted', len(admitted), dict(rejections))
json.dump({'admitted': admitted, 'rejections': dict(rejections),
           'included_bark_total': len(bark)}, open(TOP/'topup-registry-vis.json','w'), indent=1)

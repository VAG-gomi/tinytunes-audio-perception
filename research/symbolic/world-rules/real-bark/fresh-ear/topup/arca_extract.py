#!/usr/bin/env python3
"""Extract selected ARCA23K audio files via Zenodo range requests on the
split zip parts. Central directory lives in final part ARCA23K.audio.zip."""
import urllib.request, struct, json, pathlib, zlib, hashlib, subprocess, re, collections
TOP = pathlib.Path(__file__).parent; POOL = TOP/'pool'
BASE = "https://zenodo.org/api/records/5117901/files/{}/content"
PARTS = ['ARCA23K.audio.z01','ARCA23K.audio.z02','ARCA23K.audio.z03','ARCA23K.audio.z04','ARCA23K.audio.zip']
PART_SIZE = 2147483648
LAST_SIZE = 271410263
def fetch_range(part, a, b):
    req = urllib.request.Request(BASE.format(part), headers={"Range": f"bytes={a}-{b}", "User-Agent": "TinyTunes research"})
    return urllib.request.urlopen(req, timeout=60).read()
def fetch_global(a, b):
    """Fetch global split-zip byte range [a,b] inclusive."""
    out = b''
    while a <= b:
        part_idx = a // PART_SIZE
        part = PARTS[part_idx]
        off = a - part_idx * PART_SIZE
        part_len = PART_SIZE if part_idx < 4 else LAST_SIZE
        take = min(b - a + 1, part_len - off)
        out += fetch_range(part, off, off + take - 1)
        a += take
    return out
TOTAL = 4 * PART_SIZE + LAST_SIZE
tail = fetch_global(TOTAL - 100000, TOTAL - 1)
i = tail.rfind(b'PK\x05\x06')
sig, disk, cddisk, n1, n, cdsize, cdoff, clen = struct.unpack('<IHHHHIIH', tail[i:i+22])
print('entries', n, 'cdsize', cdsize, 'cdoff', cdoff, 'total', TOTAL)
if cdoff == 0xFFFFFFFF or cdsize == 0xFFFFFFFF:
    j = tail.rfind(b'PK\x06\x07')
    _, _, z64off, _ = struct.unpack('<IIQI', tail[j:j+20])
    rec = fetch_global(z64off, z64off + 55)
    vals = struct.unpack('<IQHHIIQQQQ', rec[:56])
    n, cdsize, cdoff = vals[7], vals[8], vals[9]
    print('zip64', n, cdsize, cdoff)
if cdoff < LAST_SIZE:  # disk-relative offset in this split archive
    cdoff = 4 * PART_SIZE + cdoff
cd = fetch_global(cdoff, cdoff + cdsize - 1)
entries = {}; pos = 0
while pos < len(cd):
    if cd[pos:pos+4] != b'PK\x01\x02': break
    f = struct.unpack('<IHHHHHHIIIHHHHHII', cd[pos:pos+46])
    method, csize, usize = f[4], f[8], f[9]
    nlen, elen, comlen, lhoff = f[10], f[11], f[12], f[16]
    name = cd[pos+46:pos+46+nlen].decode('utf-8','ignore')
    extra = cd[pos+46+nlen:pos+46+nlen+elen]; ep = 0
    while ep + 4 <= len(extra):
        tag, sz = struct.unpack('<HH', extra[ep:ep+4])
        if tag == 0x0001:
            vals = struct.unpack('<'+'Q'*(sz//8), extra[ep+4:ep+4+sz]); vi = 0
            if usize == 0xFFFFFFFF: usize = vals[vi]; vi += 1
            if csize == 0xFFFFFFFF: csize = vals[vi]; vi += 1
            if lhoff == 0xFFFFFFFF: lhoff = vals[vi]; vi += 1
        ep += 4 + sz
    disk_start = f[13]
    if lhoff < PART_SIZE and disk_start:
        lhoff = disk_start * PART_SIZE + lhoff
    entries[name] = {'method': method, 'csize': csize, 'usize': usize, 'lhoff': lhoff, 'disk': disk_start}
    pos += 46 + nlen + elen + comlen
print('parsed', len(entries), list(entries)[:5])
json.dump(entries, open(TOP/'arca-entries.json','w'))
CANDS = {'layered': ['533187','446370','548424','511687','536216','463331','460495']}
meta = json.loads(__import__('zipfile').ZipFile(TOP/'arca23k-metadata.zip').read('ARCA23K.metadata/train.json'))
def extract(name):
    e = entries[name]
    lh = fetch_global(e['lhoff'], e['lhoff'] + 29)
    sig, ver, flags, method, mt, md, crc, cs, us, nlen, elen = struct.unpack('<IHHHHHIIIHH', lh)
    start = e['lhoff'] + 30 + nlen + elen
    data = fetch_global(start, start + e['csize'] - 1)
    return zlib.decompress(data, -15) if method == 8 else data
admitted = []; rejections = collections.Counter()
for stratum, ids in CANDS.items():
    for sid in ids:
        names = [nm for nm in entries if pathlib.Path(nm).stem == sid]
        if not names:
            print(sid, 'NOT IN ARCHIVE'); rejections[f'{stratum}:not_in_archive'] += 1; continue
        raw = extract(names[0])
        p = POOL/f"{sid}.wav"; p.write_bytes(raw)
        r = subprocess.run(['ffprobe','-v','quiet','-show_entries','format=duration','-of','json',str(p)],capture_output=True,text=True)
        try: dur = float(json.loads(r.stdout)['format']['duration'])
        except Exception: rejections[f'{stratum}:measure_fail'] += 1; continue
        r = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
        m = re.search(r'\{\s*"input_i".*?\}', r.stderr, re.S)
        if not m: rejections[f'{stratum}:measure_fail'] += 1; continue
        d = json.loads(m.group(0)); lufs, tp = float(d['input_i']), float(d['input_tp'])
        print(stratum, sid, names[0], round(dur,2), lufs, tp)
        if not (1.0 <= dur <= 8.0): rejections[f'{stratum}:duration'] += 1; continue
        gain = -16.0 - lufs
        if abs(gain) > 18 or lufs + min(gain, -1.0 - tp) < -17.0:
            rejections[f'{stratum}:loudness_infeasible'] += 1; continue
        rmeta = meta[sid]
        admitted.append({'freesound_id': sid, 'stratum': stratum, 'source': 'ARCA23K (Zenodo 5117901)',
            'uploader': rmeta['username'], 'title': rmeta['name'], 'description': rmeta['description'],
            'tags': rmeta['tags'], 'labels': ['Bark'], 'licence_url': rmeta['license'],
            'licence': 'CC0' if 'publicdomain/zero' in rmeta['license'] else 'CC-BY',
            'source_url': rmeta['url'],
            'attribution': f"\"{rmeta['name']}\" by {rmeta['username']} (Freesound {sid}), {rmeta['license']}",
            'duration_s': round(dur,3), 'input_lufs': lufs, 'input_true_peak_dbtp': tp,
            'gain_to_target_db': round(gain,2), 'local_file': f'fresh-ear/topup/pool/{sid}.wav',
            'local_sha256': hashlib.sha256(raw).hexdigest(), 'tier': 'A',
            'privacy_screen': 'pass_text_screen',
            'audio_route': 'ARCA23K split-zip range-extracted single file via Zenodo (declared)'})
print('admitted', [(a['stratum'], a['freesound_id']) for a in admitted], dict(rejections))
json.dump({'admitted': admitted, 'rejections': dict(rejections)}, open(TOP/'topup-registry-arca.json','w'), indent=1)

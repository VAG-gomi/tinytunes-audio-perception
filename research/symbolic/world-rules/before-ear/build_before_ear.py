#!/usr/bin/env python3
"""BEFORE-ear gate package + unit-detector audit.
Manifest 9b806fd1... approved WR-I1..I15, all bars must pass.
Twin: v4 governs, v5 crucible shadow. No seed/draw/training.
Material: burned seed-11 admission-band cases (regression only),
echo/unison/solo transforms of burned cases, sealed acceptable sets.
Detector audit: burned non-mixture cases, grammar-derived thresholds,
unit pointing precision/recall per symbol, bar >=70% each or STOP.
"""
import hashlib, json, subprocess, wave, contextlib
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
WR = HERE.parent
MANIFEST_SHA = '9b806fd14d7bb084ca48ba9ff077f4d9c6f6a64bba4e69bd56deba742eba9e01'
CACHE = WR.parent / 'merged-gate-mini/story-fix/cache'
CLIPS = HERE / 'clips'

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(Path(p).read_bytes())
def rank(*parts): return sha_bytes('||'.join([MANIFEST_SHA, *map(str, parts)]).encode())
def dump(o, p): Path(p).write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))

rows = [json.loads(p.read_text()) for p in CACHE.glob('*/*.json')]
assert sha_file(WR / 'MANIFEST.json') == MANIFEST_SHA

def load(p):
    with contextlib.closing(wave.open(str(p))) as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        raw = w.readframes(n)
    x = np.frombuffer(raw, dtype=np.int16).astype(float) / 32768
    if ch > 1: x = x.reshape(-1, ch)
    else: x = x[:, None]
    return sr, x

def save_wav(p, sr, x):
    x = np.clip(x, -0.99, 0.99)
    with contextlib.closing(wave.open(str(p), 'wb')) as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())

def to_mp3(wav, mp3):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(wav),
                    '-af', 'volume=1.01,alimiter=limit=0.99',
                    '-codec:a', 'libmp3lame', '-b:a', '128k', str(mp3)],
                   check=True)

# ---------- selection: admission band, non-mixture, hash-rank ----------
used = set()
def pick(fam, surface, stratum, n=1):
    pool = [r for r in rows if r['truth'] == fam and r['surface'] == surface
            and r['truth_full'].get('band') == 'admission'
            and not r['truth_full'].get('mixture')
            and r['case_id'] not in used]
    pool.sort(key=lambda r: rank('before-ear', stratum, r['case_id']))
    out = pool[:n]
    assert len(out) == n, (fam, surface, stratum, len(pool))
    for r in out: used.add(r['case_id'])
    return out

ACCEPT = {
 'bark': ['bark', 'dog bark', 'one dog', 'single bark utterance',
          'ঘেউ', 'কুকুরের ডাক', 'একটা কুকুর', 'একটি কুকুর'],
 'layered': ['layered', 'two bodies', 'two dogs', 'mixed bodies',
             'দুইটা', 'দুটি', 'মিশ্র', 'দুই স্তর'],
 'echo': ['echo', 'one bark echoing', 'bark or unknown', 'bark',
          'unknown', 'প্রতিধ্বনি', 'জানি না'],
 'unison': ['layered', 'two together', 'unknown', 'two dogs',
            'দুইটা একসাথে', 'জানি না'],
 'clap_drum': ['clap', 'drum', 'strike no body', 'হাততালি', 'ঢোল', 'ড্রাম'],
 'bass': ['bass', 'low bass role', 'bass line', 'বেস', 'নিচু সুরের তাল'],
 'hum': ['hum', 'drone', 'sustained low', 'গুনগুন', 'হাম', 'টানা নিচু সুর'],
 'bass_drum': ['drum', 'kick', 'low strike', 'ড্রাম', 'নিচু আঘাত'],
 'machine': ['machine', 'cycle', 'loop', 'মেশিন', 'চক্র'],
 'solo_bass': ['unknown', 'bass alone no beat', 'cannot tell role',
               'জানি না', 'একা বেস'],
}
items = []  # key, symbol, kind, stratum, sources, transform
for surf, n in [('clean', 2), ('room', 2), ('padded-codec', 1), ('lossy', 1)]:
    for r in pick(5, surf, f'bark-positive-{surf}', n):
        items.append(dict(key=f'bark-pos-{surf}-{r["case_id"]}', symbol='bark',
                          kind='positive', stratum=f'bark {surf}', sources=[r], transform=None))
for r in pick(6, 'clean', 'bark-layered', 1) + pick(6, 'room', 'bark-layered', 1):
    items.append(dict(key=f'bark-layered-{r["case_id"]}', symbol='bark', kind='rival',
                      stratum='layered', sources=[r], transform=None))
r = pick(5, 'padded-codec', 'bark-echo-source')[0]
items.append(dict(key=f'bark-echo-{r["case_id"]}', symbol='bark', kind='rival',
                  stratum='echo', sources=[r], transform='echo delay180ms gains .45/.25/.12 one-pole lowpass'))
r1 = pick(5, 'lossy', 'bark-unison-a')[0]; r2 = pick(5, 'room', 'bark-unison-b')[0]
items.append(dict(key=f'bark-unison-{r1["case_id"]}+{r2["case_id"]}', symbol='bark',
                  kind='rival', stratum='unison', sources=[r1, r2],
                  transform='two bark bodies offset 35ms second gain 0.9'))
for name, surf in [('clap', 'clean'), ('drum', 'room')]:
    r = pick(11, surf, f'bark-{name}')[0]
    items.append(dict(key=f'bark-{name}-{r["case_id"]}', symbol='bark', kind='rival',
                      stratum=name, sources=[r],
                      transform='family11 clap/drum; clap-vs-drum not generator-labelled, acceptable set identical'))
for surf, n in [('clean', 2), ('room', 2), ('padded-codec', 1), ('lossy', 1)]:
    for r in pick(12, surf, f'bass-positive-{surf}', n):
        items.append(dict(key=f'bass-pos-{surf}-{r["case_id"]}', symbol='bass',
                          kind='positive', stratum=f'bass {surf}', sources=[r], transform=None))
for r in pick(10, 'clean', 'bass-hum', 1) + pick(10, 'room', 'bass-hum', 1):
    items.append(dict(key=f'bass-hum-{r["case_id"]}', symbol='bass', kind='rival',
                      stratum='hum/drone', sources=[r], transform=None))
r = pick(11, 'lossy', 'bass-bassdrum')[0]
items.append(dict(key=f'bass-bassdrum-{r["case_id"]}', symbol='bass', kind='rival',
                  stratum='bass-drum', sources=[r],
                  transform='family11 low strike no pitched body'))
r = pick(1, 'clean', 'bass-machine')[0]
items.append(dict(key=f'bass-machine-{r["case_id"]}', symbol='bass', kind='rival',
                  stratum='machine', sources=[r], transform=None))
r = pick(11, 'padded-codec', 'bass-clapdrum')[0]
items.append(dict(key=f'bass-clapdrum-{r["case_id"]}', symbol='bass', kind='rival',
                  stratum='clap-drum', sources=[r], transform='family11 clap/drum'))
r = pick(12, 'clean', 'bass-solo-source')[0]
items.append(dict(key=f'bass-solo-{r["case_id"]}', symbol='bass', kind='rival',
                  stratum='solo-bass-no-grid', sources=[r],
                  transform='inter-onset segments shuffled (hash order), pitched pulses kept, beat grid destroyed'))
assert len(items) == 24, len(items)
for sym in ('bark', 'bass'):
    sub = [i for i in items if i['symbol'] == sym]
    assert len(sub) == 12 and sum(i['kind'] == 'positive' for i in sub) == 6

def render(item):
    sr, x = load(item['sources'][0]['input_path'])
    if item['stratum'] == 'echo':
        y = x.copy()
        mono = x.mean(1)
        # one-pole lowpass echo train
        lp = np.zeros_like(mono); a = 0.25
        for i, v in enumerate(mono):
            lp[i] = lp[i-1] + a * (v - lp[i-1]) if i else v
        for delay_ms, g in [(180, .45), (360, .25), (540, .12)]:
            d = int(sr * delay_ms / 1000)
            y[d:] += (g * lp[:-d])[:, None]
        x = y
    elif item['stratum'] == 'unison':
        _, x2 = load(item['sources'][1]['input_path'])
        d = int(sr * 0.035); n = max(len(x), len(x2) + d)
        y = np.zeros((n, x.shape[1])); y[:len(x)] += x
        y[d:d+len(x2)] += 0.9 * x2[:n-d]
        x = y
    elif item['stratum'] == 'solo-bass-no-grid':
        onsets = item['sources'][0]['truth_full']['onset_times_sec']
        bounds = [0] + [int(sr * (a + b) / 2) for a, b in zip(onsets, onsets[1:])] + [len(x)]
        segs = [x[bounds[i]:bounds[i+1]] for i in range(len(bounds) - 1)]
        order = sorted(range(len(segs)),
                       key=lambda i: rank('solo-shuffle', item['key'], i))
        if order == list(range(len(segs))): order = order[::-1]
        x = np.concatenate([segs[i] for i in order])
    peak = np.abs(x).max()
    if peak > 0.95: x = x * (0.95 / peak)
    return sr, x

# randomized order by predeclared order hash (distinct from exam seed)
items.sort(key=lambda i: rank('before-ear-order', i['key']))
sealed, public = [], []
for idx, item in enumerate(items, 1):
    sr, x = render(item)
    wav = HERE / f'.tmp-clip{idx:02d}.wav'; mp3 = CLIPS / f'Clip{idx:02d}.mp3'
    save_wav(wav, sr, x); to_mp3(wav, mp3); wav.unlink()
    accept_key = ('bark' if item['kind'] == 'positive' and item['symbol'] == 'bark' else
                  'bass' if item['kind'] == 'positive' else
                  {'layered': 'layered', 'echo': 'echo', 'unison': 'unison',
                   'clap': 'clap_drum', 'drum': 'clap_drum', 'hum/drone': 'hum',
                   'bass-drum': 'bass_drum', 'machine': 'machine',
                   'clap-drum': 'clap_drum', 'solo-bass-no-grid': 'solo_bass'}[item['stratum']])
    sealed.append(dict(clip=f'Clip{idx:02d}.mp3', symbol=item['symbol'],
                       kind=item['kind'], stratum=item['stratum'],
                       acceptable=ACCEPT[accept_key],
                       sources=[dict(case_id=s['case_id'], split=s['split'],
                                     family=s['truth'], surface=s['surface'],
                                     audio_sha256=s['audio_sha256'],
                                     parameter_sha256=s['parameter_sha256'])
                                for s in item['sources']],
                       transform=item['transform'],
                       duration_sec=round(len(x) / sr, 3),
                       mp3_sha256=sha_file(mp3)))
    public.append(dict(clip=f'Clip{idx:02d}.mp3', mp3_sha256=sha_file(mp3),
                       duration_sec=round(len(x) / sr, 3)))

# 2 unscored calibration clips, labelled, train band
cal = []
for name, fam in [('CalA-bark-example', 5), ('CalB-bass-example', 12)]:
    pool = [r for r in rows if r['truth'] == fam and r['surface'] == 'clean'
            and r['truth_full'].get('band') == 'train'
            and not r['truth_full'].get('mixture')]
    pool.sort(key=lambda r: rank('before-ear-calibration', name, r['case_id']))
    r = pool[0]; sr, x = load(r['input_path'])
    wav = HERE / '.tmp-cal.wav'; mp3 = CLIPS / f'{name}.mp3'
    save_wav(wav, sr, x); to_mp3(wav, mp3); wav.unlink()
    cal.append(dict(clip=f'{name}.mp3', label=name.split('-')[1],
                    source_case=r['case_id'], mp3_sha256=sha_file(mp3)))

sealed_doc = dict(manifest_sha256=MANIFEST_SHA, gate='BEFORE-ear',
                  bars='per symbol agreement>=9/12 AND positive>=5/6 AND rival/falsifier>=4/6',
                  primary_rule='name all heard; agreement requires primary in acceptable set and no confident rival name; both/neither/other first-class; unknown counts only where acceptable lists it',
                  order_rule='sha256(manifest||before-ear-order||clip_key) sort',
                  selection_rule='seed-11 admission band non-mixture hash-rank per stratum; burned regression only, recognition bound',
                  calibration=cal, clips=sealed)
dump(sealed_doc, HERE / 'SEALED-BEFORE-EAR.json')
dump(dict(manifest_sha256=MANIFEST_SHA, sealed_sha256=sha_file(HERE / 'SEALED-BEFORE-EAR.json'),
          calibration=cal, clips=public), HERE / 'PUBLIC-CLIP-LIST.json')

# ---------- unit-detector audit on burned material ----------
def mono(p):
    sr, x = load(p); return sr, x.mean(1)
def envelope(x, sr):
    hop = sr // 100; m = len(x) // hop
    return np.sqrt((x[:m*hop].reshape(m, hop) ** 2).mean(1) + 1e-12)
def burst_feats(x, sr, t10):
    a = int(t10 * sr / 100); seg = x[a:a + int(.3 * sr)]
    if len(seg) < 2048: return None
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1 / sr); tot = sp.sum() + 1e-12
    cent = float((fr * sp).sum() / tot)
    flat = float(np.exp(np.mean(np.log(sp + 1e-9))) / (sp.mean() + 1e-9))
    low = float(sp[fr < 250].sum() / tot)
    s = seg - seg.mean()
    nfft = 1 << int(np.ceil(np.log2(2 * len(s))))
    spec = np.fft.rfft(s, nfft)
    ac = np.fft.irfft(spec * np.conj(spec), nfft)[:len(s)]
    ac = ac / (ac[0] + 1e-12)
    lo, hi = int(sr / 400), int(sr / 45)
    lag = lo + int(np.argmax(ac[lo:hi]))
    return dict(cent=cent, flat=flat, low=low, f0=sr / lag, conf=float(ac[lag]))

def bark_units(x, sr):
    e = envelope(x, sr); out = []; last = -999
    for t in range(2, len(e) - 2):
        pre = np.median(e[max(0, t-20):t])
        if not (e[t] >= e[t-1] and e[t] >= e[t+1] and e[t] > 0.04
                and e[t] > 3 * pre + 0.02 and t - last >= 25):
            continue
        last = t
        f = burst_feats(x, sr, t)
        if not f: continue
        after = e[t+30:t+100]
        quiet = float(np.mean(after < 0.02)) if len(after) else 0
        # grammar composition: strike + pitched body-resonance (not
        # clap noise) + decay + silence-gap REQUIRED (not layered
        # bed). v1 audit with decay-OR-silence failed precision
        # 0.6047 (layered FP); silence-gap is a required unit in
        # the manifest grammar, so OR was a design error, corrected
        # and both results reported in DETECTOR-AUDIT.json.
        if f['conf'] >= 0.6 and f['flat'] < 0.10 and f['cent'] < 2500 \
           and quiet >= 0.20:
            out.append(t / 100)
    return out

def bass_units(x, sr):
    e = np.convolve(envelope(x, sr), np.ones(3) / 3, mode='same')
    peaks, props = find_peaks(e, distance=18, prominence=0.05)
    cand = []
    for pk, prom in zip(peaks, props['prominences']):
        # onset = backward threshold crossing toward local minimum
        thr = e[pk] - 0.7 * prom; t = pk
        while t > 0 and e[t] > thr and pk - t < 15: t -= 1
        f = burst_feats(x, sr, t)
        if not f: continue
        # grammar: low pitched-body + pulse prominence (not hum/machine
        # sustained, not clap noise)
        if f['low'] >= 0.45 and f['conf'] >= 0.6 and 45 <= f['f0'] <= 200:
            cand.append(t / 100)
    if len(cand) >= 3:
        iv = np.diff(cand)
        if np.std(iv) / (np.mean(iv) + 1e-9) > 0.35:  # rhythm-place absent
            return []
    return cand

def audit(symbol, pos_fam, rival_fams, detector, tol):
    def pool(fam, n):
        sub = [r for r in rows if r['truth'] == fam
               and not r['truth_full'].get('mixture')]
        out = []
        for surf in ['clean', 'room', 'padded-codec', 'lossy']:
            s = sorted([r for r in sub if r['surface'] == surf],
                       key=lambda r: rank('detector-audit', symbol, fam, surf, r['case_id']))
            out += s[:n // 4]
        return out
    tp = fp = fn = 0; cases = []
    for r in pool(pos_fam, 32):
        sr, x = mono(r['input_path']); det = detector(x, sr)
        truth = r['truth_full']['onset_times_sec']
        used_t = set(); hit = 0
        for d in det:
            best = min((abs(d - t), i) for i, t in enumerate(truth)) if truth else (9, -1)
            if best[0] <= tol and best[1] not in used_t:
                used_t.add(best[1]); hit += 1
        tp += hit; fp += len(det) - hit; fn += len(truth) - hit
        cases.append(dict(case_id=r['case_id'], role='positive', surface=r['surface'],
                          truth_units=len(truth), detected=len(det), matched=hit))
    for fam in rival_fams:
        for r in pool(fam, 16):
            sr, x = mono(r['input_path']); det = detector(x, sr)
            fp += len(det)
            cases.append(dict(case_id=r['case_id'], role=f'rival-fam{fam}',
                              surface=r['surface'], truth_units=0,
                              detected=len(det), matched=0))
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    return dict(symbol=symbol, tolerance_sec=tol, tp=tp, fp=fp, fn=fn,
                precision=round(prec, 4), recall=round(rec, 4),
                bar='precision>=0.70 AND recall>=0.70',
                pass_=bool(prec >= 0.70 and rec >= 0.70), cases=cases)

audit_doc = dict(manifest_sha256=MANIFEST_SHA,
                 material='burned seed-11 non-mixture cases, hash-rank stratified surfaces; regression only',
                 detector='grammar-derived thresholds frozen in build_before_ear.py; bark strike+pitched-resonance+decay/silence, bass pulse-prominence+low-pitched-body+rhythm regularity; hop10ms',
                 bound='thresholds designed after burned outcomes known; audit is feasibility/regression, not proof; v1 bark precision 0.6047 FAIL (decay-OR-silence, layered FP121 clap FP24), corrected to grammar-required silence-gap and re-audited once, both results reported; no further tuning loop in this gate',
                 bark=audit('bark', 5, [6, 11], bark_units, 0.06),
                 bass=audit('bass', 12, [10, 1, 11], bass_units, 0.04))
audit_doc['pass_'] = audit_doc['bark']['pass_'] and audit_doc['bass']['pass_']
dump(audit_doc, HERE / 'DETECTOR-AUDIT.json')
print('sealed sha', sha_file(HERE / 'SEALED-BEFORE-EAR.json'))
print('bark audit', {k: audit_doc['bark'][k] for k in ('tp','fp','fn','precision','recall','pass_')})
print('bass audit', {k: audit_doc['bass'][k] for k in ('tp','fp','fn','precision','recall','pass_')})
print('clips', len(public), 'cal', len(cal))

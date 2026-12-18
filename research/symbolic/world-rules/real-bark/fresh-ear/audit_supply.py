# Fresh-ear supply audit: aggregate counts only, no listening, no sealed answers.
# Method and verdict: SUPPLY-AUDIT.md. Loudness = gain-only feasibility to -16+-1 LUFS under -1 dBTP.
import json, collections, pathlib, subprocess, re, hashlib
base=pathlib.Path.home()/"workspace/tinytunes-symbolic/world-rules/real-bark/acquisition"
reg=json.loads((base/"registry.json").read_text())['registry']
rem=[r for r in reg if r['assignment']=='pool_remainder']
burned_up={r['uploader'] for r in reg if r['assignment'] in ('before_ear','calibration_quarantine')}
after_up={r['uploader'] for r in reg if r['assignment']=='after_ear_reserved'}
def measure(path):
    p=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True)
    m=re.search(r'\{\s*"input_i".*?\}',p.stderr,re.S)
    if not m: return None
    d=json.loads(m.group(0)); return float(d['input_i']), float(d['input_tp'])
rows=[]
for r in rem:
    f=base/r['local_file']
    if not f.exists():
        cand=list((base/'pool').glob(pathlib.Path(r['local_file']).name))
        f=cand[0] if cand else f
    exists=f.exists()
    hok=hashlib.sha256(f.read_bytes()).hexdigest()==r['local_sha256'] if exists and r.get('local_sha256') else None
    meas=measure(f) if exists else None
    gain=tp_after=None; loud_ok=False
    if meas:
        i,tp=meas; gain=-16.0-i; tp_after=tp+gain
        achieved_at_cap=-15.0-tp_after  # LUFS if gain capped by -1 dBTP
        loud_ok=abs(gain)<=18 and achieved_at_cap>=-17.0  # within -16+-1, gain-only, no limiter
    rows.append(dict(stratum=r['stratum'],dur=r['duration_s'],inband=1.0<=r['duration_s']<=8.0,
        licence_ok=r['licence'] in ('CC0','CC-BY'),exists=exists,hash_ok=hok,
        up_burned=r['uploader'] in burned_up, up_after=r['uploader'] in after_up,
        uploader=r['uploader'], loud_ok=loud_ok, gain=gain, tp_after=tp_after,
        labels=r['labels'], title=r['title']))
def tier_proxy(r):
    lab=set(r['labels']); t=r['title'].lower()
    if r['stratum']=='positive':
        if not ({'Bark','Dog'}<=lab): return 'C'
        if lab & {'Human_voice','Speech','Music'}: return 'C'
        if re.search(r'distort|echo|reverb',t): return 'C'
        return 'A-proxy'
    if r['stratum']=='echo':
        return 'A-proxy' if ({'Bark','Dog'}<=lab and re.search(r'echo|reverb|hall',t)) else 'B/C'
    if r['stratum']=='layered':
        if lab & {'Human_voice','Speech'}: return 'C'
        return 'A-proxy' if ({'Bark','Dog'}<=lab and re.search(r'two|multiple|dogs|pack',t)) else 'B'
    if r['stratum']=='imitation':
        return 'A-via-acquire.py-description' if 'Human_voice' in lab else 'B'
    if r['stratum']=='other':
        return 'A-proxy' if lab & {'Cat','Meow','Bird','Chicken_and_rooster'} else 'B/C-human-voice-labels'
    if r['stratum']=='knock':
        return 'A-proxy' if 'Knock' in lab else 'B'
    if r['stratum']=='clap_drum':
        return 'A-proxy' if lab & {'Clapping','Drum'} else 'B'
    return 'B'
for r in rows: r['tier']=tier_proxy(r)
need={'positive':9,'echo':2,'layered':2,'imitation':2,'clap_drum':3,'knock':4,'other':2}
summary={}
for s in ['positive','echo','layered','imitation','clap_drum','knock','other']:
    rs=[r for r in rows if r['stratum']==s]
    def ok(r,disj):
        b=r['inband'] and r['licence_ok'] and r['exists'] and r['hash_ok'] and r['loud_ok'] and r['tier'].startswith('A')
        if disj=='after': return b and not r['up_after']
        if disj=='all': return b and not r['up_after'] and not r['up_burned']
        return b
    summary[s]=dict(remainder=len(rs),inband=sum(r['inband'] for r in rs),licence=sum(r['licence_ok'] for r in rs),
      file_hash=sum(bool(r['exists'] and r['hash_ok']) for r in rs),loud_ok=sum(r['loud_ok'] for r in rs),
      tierA=sum(r['tier'].startswith('A') for r in rs),
      eligible_disj_after=sum(ok(r,'after') for r in rs),eligible_disj_all=sum(ok(r,'all') for r in rs),
      uploaders_disj_all=len({r['uploader'] for r in rs if ok(r,'all')}),
      tiers=dict(collections.Counter(r['tier'] for r in rs)),need_upper=need[s])
    print(s, summary[s])
out=pathlib.Path(__file__).with_name("supply-audit.json")
out.write_text(json.dumps(summary,indent=2))
for s in ['echo','imitation','other','layered']:
    for r in rows:
        if r['stratum']==s:
            print(s, f"dur={r['dur']:.2f} inband={r['inband']} gain={None if r['gain'] is None else round(r['gain'],1)} tp_after={None if r['tp_after'] is None else round(r['tp_after'],1)} loud_ok={r['loud_ok']} tier={r['tier']} up_burned={r['up_burned']} up_after={r['up_after']}")

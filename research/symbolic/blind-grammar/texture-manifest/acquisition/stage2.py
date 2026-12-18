#!/usr/bin/env python3
import collections,csv,hashlib,importlib.util,io,itertools,json,pathlib,subprocess,sys,urllib.request,urllib.error,zlib
from concurrent.futures import ThreadPoolExecutor,as_completed
import numpy as np
HERE=pathlib.Path(__file__).parent;TM=HERE.parent;BG=TM.parent;SYM=BG.parent;AUDIO=HERE/'audio';DEC=HERE/'decoded16k';DEC.mkdir(exist_ok=True)
MANIFEST_SHA='938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8';BYTE_CAP=10605168000;PER_FILE=10584000
def loadmod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pf=loadmod('pf',TM/'frozen_scripts/pool_freeze.py');fp=loadmod('fp',TM/'frozen_scripts/fingerprint.py')
plan=json.loads((HERE/'plan.json').read_text());state=json.loads((HERE/'acquisition-state.json').read_text())
def save(): (HERE/'acquisition-state.json').write_text(json.dumps(state,indent=1,sort_keys=True))
def event(x): state['events'].append(x);print(x,flush=True);save()
# metadata full records
import zipfile
RAW=SYM/'world-rules/real-bark/metadata-probe/raw';mz=zipfile.ZipFile(RAW/'FSD50K.metadata.zip');info={};split={}
for fn,sp in [('dev_clips_info_FSD50K.json','dev'),('eval_clips_info_FSD50K.json','eval')]:
 d=json.loads(mz.read('FSD50K.metadata/'+fn));info.update(d)
 for k in d:split[str(k)]=sp
bsd={}
for zname,csvname,source in [('bsd35k-cs-metadata.zip','metadata/BSD35k-CS_metadata.csv','BSD35k-CS'),('bsd10k-metadata.zip','metadata/BSD10k_metadata.csv','BSD10k')]:
 z=zipfile.ZipFile(TM/'pad-probe/raw'/zname)
 for r in csv.DictReader(io.StringIO(z.read(csvname).decode('utf-8','replace'))):bsd[(source,r['sound_id'])]=r
def full(r,dur=None):
 cid=str(r['clip_id']);src=r['source'];desc=info[cid]['description'] if src=='FSD50K' else (bsd[(src,cid)].get('description','') or '')
 return {'clip_id':cid,'uploader':r['uploader'],'stratum':r['stratum'],'licence':r['licence'],'duration_s':dur,'source':src,'title':r['title'],'tags':r['tags'],'description':desc,'labels':r['labels'],'family':r['family']}
def audio_path(r):return AUDIO/f"{r['source']}_{r['clip_id']}.wav"
def probe(p):
 try:
  out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True,timeout=30);return float(out.strip())
 except Exception:return None
def durations(records):
 out={}
 with ThreadPoolExecutor(max_workers=8) as ex:
  futs={ex.submit(probe,audio_path(r)):r for r in records}
  for f in as_completed(futs):out[str(futs[f]['clip_id'])]=f.result()
 return out
UA={'User-Agent':'TinyTunes-texture-acquisition/1.0 (research; CC0/CC-BY clips)'}
def req(url,method='GET',headers=None):
 h=dict(UA);h.update(headers or {});q=urllib.request.Request(url,method=method,headers=h)
 try:
  with urllib.request.urlopen(q,timeout=180) as resp:return resp.status,{k.lower():v for k,v in resp.headers.items()},resp.read() if method=='GET' else b''
 except urllib.error.HTTPError as e:return e.code,{k.lower():v for k,v in e.headers.items()},e.read() if method=='GET' else b''
def fsd_url(cid):return f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[cid]}/{cid}.wav"
ZEN={'BSD35k-CS':'https://zenodo.org/records/19187100/files/audio.zip?download=1','BSD10k':'https://zenodo.org/records/17233905/files/audio.zip?download=1'}
members=json.loads((HERE/'bsd-members.json').read_text())
def head_record(r,prefix):
 if r['source']!='FSD50K':return True
 key=f"{prefix}:FSD50K:{r['clip_id']}"
 if key not in state['head']:
  st,h,_=req(fsd_url(str(r['clip_id'])),'HEAD');state['head'][key]={'url':fsd_url(str(r['clip_id'])),'status':st,'content_length':int(h['content-length']) if h.get('content-length','').isdigit() else None,'content_type':h.get('content-type')};save()
 h=state['head'][key];return h['status']==200 and h['content_length'] and h['content_length']<=PER_FILE
def range_get(url,start,end,key):
 if key in state['get']:return (HERE/state['get'][key]['path']).read_bytes()
 st,h,body=req(url,'GET',{'Range':f'bytes={start}-{end}'})
 if st!=206 or len(body)!=end-start+1:raise RuntimeError(f'range {key} {st} {len(body)}')
 if state['bytes_get']+len(body)>BYTE_CAP:raise RuntimeError('byte cap')
 p=HERE/'ranges';p.mkdir(exist_ok=True);f=p/(key.replace(':','_')+'.bin');f.write_bytes(body);state['bytes_get']+=len(body);state['get'][key]={'path':str(f.relative_to(HERE)),'bytes':len(body),'status':st};save();return body
def download(r,bucket):
 out=audio_path(r)
 if out.exists() and out.stat().st_size>1000:return out
 cid=str(r['clip_id']);src=r['source']
 if src=='FSD50K':
  st,h,body=req(fsd_url(cid))
  if st!=200:raise RuntimeError(f'GET {cid} {st}')
  if state['bytes_get']+len(body)>BYTE_CAP:raise RuntimeError('byte cap')
  out.write_bytes(body);state['bytes_get']+=len(body);state['get'][f'{bucket}:{src}:{cid}']={'path':str(out.relative_to(HERE)),'bytes':len(body)};save()
 else:
  name=f'audio/{cid}.wav';m=members[src].get(name)
  if not m:raise RuntimeError(f'no BSD member {src} {cid}')
  hdr=range_get(ZEN[src],m['local_offset'],m['local_offset']+29,f'member-hdr:{src}:{cid}')
  import struct;nlen,elen=struct.unpack('<HH',hdr[26:30]);off=m['local_offset']+30+nlen+elen
  comp=range_get(ZEN[src],off,off+m['compressed']-1,f'member:{src}:{cid}')
  body=comp if m['method']==0 else zlib.decompress(comp,-15)
  if len(body)!=m['uncompressed'] or (zlib.crc32(body)&0xffffffff)!=m['crc']:raise RuntimeError('CRC')
  out.write_bytes(body)
 return out

capped=plan['capped'];reserve=plan['reserve']
dur=durations(capped)
survivors=[];excluded=[]
for r in capped:
 d=dur[str(r['clip_id'])]
 if d is not None and 2<=d<=30:survivors.append((r,d))
 else:excluded.append({'clip_id':str(r['clip_id']),'stratum':r['stratum'],'duration_s':d,'reason':'duration outside 2-30 or unmeasured'})
event(f'duration capped survivors={len(survivors)} excluded={len(excluded)} by_stratum={dict(collections.Counter(x["stratum"] for x in excluded))}')
# backfill to capped target per stratum from reserve order
backfill=[]
for stratum in pf.SCARCEST_ORDER:
 target=66 if stratum=='sustained_tonal_bed_pad' else 96
 have=sum(1 for r,d in survivors if r['stratum']==stratum)
 for r in [x for x in reserve if x['stratum']==stratum]:
  if have>=target:break
  if not head_record(r,'reserve'):
   excluded.append({'clip_id':str(r['clip_id']),'stratum':stratum,'reason':'reserve HEAD/oversize skip'});continue
  download(r,'reserve');d=probe(audio_path(r))
  if d is not None and 2<=d<=30:survivors.append((r,d));backfill.append(str(r['clip_id']));have+=1
  else:excluded.append({'clip_id':str(r['clip_id']),'stratum':stratum,'duration_s':d,'reason':'reserve duration outside 2-30'})
 event(f'backfill {stratum} have={have}/{target} cumulative_bytes={state["bytes_get"]}')
# controls licence-clean queue, HEAD/duration skip
controls={}
for tex,v in plan['controls'].items():
 chosen=[];skipped=[]
 for r in v['fallback_queue']:
  if len(chosen)>=16:break
  if not r['licence_exact_cc0_ccby']:skipped.append((str(r['clip_id']),'licence'));continue
  # sparse source1 are burned local/acquired; audio may already exist under burned_ or source_
  cid=str(r['clip_id'])
  if audio_path(r).exists():pass
  elif (AUDIO/f'burned_{cid}.wav').exists():
   # copy burned rendition as control audio (same clip)
   audio_path(r).write_bytes((AUDIO/f'burned_{cid}.wav').read_bytes())
  else:
   if r['source']=='FSD50K' and not head_record(r,f'control:{tex}'):skipped.append((cid,'HEAD/oversize'));continue
   try:download(r,'control')
   except Exception as e:skipped.append((cid,str(e)));continue
  d=probe(audio_path(r))
  if d is None or d<16000/(0.7*16000):skipped.append((cid,f'crop-invalid duration {d}'));continue
  chosen.append((r,d))
 controls[tex]=chosen;event(f'controls {tex} chosen={len(chosen)} skipped={len(skipped)} {skipped[:20]} cumulative={state["bytes_get"]}')
 if len(chosen)<16:event(f'STOP controls {tex} <16');sys.exit(2)
# decode 16k survivors+controls+burned115
def decode(src,dst):
 if dst.exists() and dst.stat().st_size>1000:return True
 r=subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-ac','1','-ar','16000',str(dst)],capture_output=True,text=True)
 return r.returncode==0 and dst.exists()
decode_fail=[]
for r,d in survivors+sum(controls.values(),[]):
 if not decode(audio_path(r),DEC/f"{r['source']}_{r['clip_id']}.wav"):decode_fail.append(str(r['clip_id']))
burned_paths={}
local_pool=SYM/'world-rules/real-bark/acquisition/pool'
for r in plan['burned']:
 cid=str(r['clip_id']);src=AUDIO/f'burned_{cid}.wav'
 if not src.exists():src=local_pool/f'{cid}.wav'
 dst=DEC/f'burned_{cid}.wav'
 if not src.exists() or not decode(src,dst):decode_fail.append('burned:'+cid)
 else:burned_paths[cid]=dst
event(f'decode fail={decode_fail} burned_decoded={len(burned_paths)}/115')
if decode_fail or len(burned_paths)!=115:sys.exit(2)
# fingerprint controls
def landmarks_path(p):
 x,sr=fp.load_wav(p);return fp.landmarks(x,sr),x
ctrl_lm={};transform_scores={};distinct={}
for tex,chosen in controls.items():
 lms=[];scores=[]
 for r,d in chosen:
  p=DEC/f"{r['source']}_{r['clip_id']}.wav";lm,x=landmarks_path(p);lms.append(lm)
  for var in fp.TRANSFORM_VARIANTS:
   if var=='codec_mp3_64k':
    mp3=HERE/'tmp.mp3';wav=HERE/'tmp.wav'
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(p),'-ac','1','-ar','16000','-codec:a','libmp3lame','-b:a','64k',str(mp3)])
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(mp3),'-ac','1','-ar','16000',str(wav)]);y,sr=fp.load_wav(wav)
   elif var=='lowpass':
    wav=HERE/'tmp.wav';subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(p),'-ac','1','-ar','16000','-af','lowpass=f=4000:poles=2',str(wav)]);y,sr=fp.load_wav(wav)
   else:y=fp.apply_transform(x,var)
   scores.append(fp.offset_score(lm,fp.landmarks(y,16000)))
 ctrl_lm[tex]=lms;transform_scores[tex]=scores
 distinct[tex]=[fp.offset_score(a,b) for a,b in itertools.combinations(lms,2)]
cross=[]
texs=list(controls)
for a,b in itertools.combinations(texs,2):
 for x in ctrl_lm[a]:
  for y in ctrl_lm[b]:cross.append(fp.offset_score(x,y))
distinct['cross']=cross
verdict=fp.evaluate_controls(transform_scores,distinct)
event(f'fingerprint controls {verdict}')
# same-uploader capped pool pairs
pool_lm={}
for r,d in survivors:
 lm,x=landmarks_path(DEC/f"{r['source']}_{r['clip_id']}.wav");pool_lm[str(r['clip_id'])]=lm
by_up=collections.defaultdict(list)
for r,d in survivors:by_up[pf.identity_key(r['uploader'])].append(r)
collisions=[];pairs=0
for up,rs in by_up.items():
 for a,b in itertools.combinations(rs,2):
  pairs+=1;s=fp.offset_score(pool_lm[str(a['clip_id'])],pool_lm[str(b['clip_id'])])
  if fp.collides(s):collisions.append({'a':str(a['clip_id']),'b':str(b['clip_id']),'strata':[a['stratum'],b['stratum']],'score':s})
quarantined={c['a'] for c in collisions}|{c['b'] for c in collisions}
event(f'same-uploader pairs={pairs} collisions={len(collisions)} quarantined={len(quarantined)} {collisions[:20]}')
final=[(r,d) for r,d in survivors if str(r['clip_id']) not in quarantined]
# minima + partition check via pf functions if available
stats={}
for stratum in pf.SCARCEST_ORDER:
 rs=[r for r,d in final if r['stratum']==stratum];ups=collections.Counter(pf.identity_key(r['uploader']) for r in rs)
 stats[stratum]={'clips':len(rs),'uploaders':len(ups),'cap2_selectable':sum(min(c,2) for c in ups.values()),'sources':dict(collections.Counter(r['source'] for r in rs))}
event(f'pool stats {stats}')
minima_pass=all(v['cap2_selectable']>=41 and v['uploaders']>=21 for v in stats.values())
records=[full(r,d) for r,d in final]
# screen_record verify
screen_fail=[]
for rec in records:
 ok,reason=pf.screen_record(rec)
 if not ok:screen_fail.append((rec['clip_id'],reason))
event(f'screen_record fail={screen_fail[:20]} n={len(screen_fail)} minima_pass={minima_pass} controls={verdict["verdict"]}')
pool_hash=pf.pool_entry_hash(MANIFEST_SHA,records) if not screen_fail else None
anon=pf.anonymized_list(pool_hash,records);anon_hash=pf.anonymized_list_hash(pool_hash,anon)
out={'manifest_sha256':MANIFEST_SHA,'bytes_get_cumulative':state['bytes_get'],'byte_cap':BYTE_CAP,'pool_stats':stats,'minima_pass':minima_pass,'controls_verdict':verdict,'transform_scores':transform_scores,'distinct_max':{k:max(v) if v else None for k,v in distinct.items()},'same_uploader_pairs':pairs,'collisions':collisions,'quarantined':sorted(quarantined),'excluded':excluded,'backfill_ids':backfill,'control_ids':{t:[str(r['clip_id']) for r,d in v] for t,v in controls.items()},'pool_entry_hash':pool_hash,'anonymized_list':anon,'anonymized_list_hash':anon_hash,'records':records,'screen_fail':screen_fail}
(HERE/'pool-freeze.json').write_text(json.dumps(out,indent=1,sort_keys=True))
# attribution
lines=['# Attribution — texture v6 acquisition (local pool, not published)','',f'Manifest {MANIFEST_SHA}. Per-clip CC0/CC-BY only in pool/controls. FSD50K, BSD35k-CS (Zenodo 19187100, dataset CC BY 4.0), BSD10k citations required. Burned ESC excerpts are fingerprint comparison only, not pool.','']
for rec in sorted(records,key=lambda x:(x['stratum'],x['clip_id'])):
 lines.append(f"- {rec['clip_id']} | {rec['source']} | {rec['uploader']} | {rec['licence']} | {rec['title']}")
(HERE/'ATTRIBUTION.md').write_text('\n'.join(lines)+'\n')
print('STAGE2_DONE',json.dumps({'bytes':state['bytes_get'],'pool':stats,'minima':minima_pass,'controls':verdict,'pool_hash':pool_hash,'anon_hash':anon_hash},indent=1))

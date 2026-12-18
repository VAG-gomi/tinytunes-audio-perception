#!/usr/bin/env python3
"""v8 fresh-controls gate. Owner approved manifest 6f1c22d0.
Selection rules fixed in this file before acquisition:
- noise/sparse: Tier-A candidates passing frozen screen_metadata;
  licence exact; clip+uploader disjoint from v6+v7 controls, capped+
  reserve pool tranches, diagnostic pool, burned IDs/uploaders.
- pad: control-only sustained-tonal definition (pool screen-pass
  supply disjoint from pool is 3, so pool family cannot supply):
  tags/title has pad/drone/organ/choir AND ambient/sustain/chord/
  drone/pad; exclusions multisample/one-shot/single/melody/lead/
  bass/drum/piano/guitar/speech/child/AI/ringtone/cartoon/imitation/
  stab/hit/percussion/voice/vocal; licence exact; disjoint as above
  vs diagnostic pool (pad reserve empty). Hard-negative greedy:
  first by hash, then maximize shared non-generic metadata tokens
  with already-selected pad controls, tie hash.
- queue hash texture-control-v8; distinct uploaders across all 48;
  skip HEAD/oversize/duration outside 2-30/decode in queue order.
- transforms v6 six + combined crop->mp3-64k->gain-12.
- IDF corpus diagnostic pool 721 + burned 115, never controls.
- verifier fp-waveform-v3 frozen; bars transform>=107/112 + >=14/16/variant,
  verified false 0/120+0/768, suspect<=3/120/texture + <=12/768 cross,
  pad wave>=0.40 distinct pairs>=8 else UNDERPOWERED STOP.
One run; failure STOP no refit/redesign (third design cap). Pool freeze only on PASS.
Compute budgets: suspect>5000/round or projected>4h/round STOP; controls pair count fixed 1128+336 transforms.
Compute note: executions interrupted for runtime/memory before any texture
result; same acquired controls resumed with cached frames/envelope/coarse
+ FFT/prefix-sum refine + FFT landmark-vote correlation, equivalence vs frozen verify required on 33
burned pairs before scoring. Thresholds/design unchanged.
"""
import collections,csv,hashlib,math,importlib.util,io,itertools,json,pathlib,struct,subprocess,sys,urllib.request,urllib.error,wave,zipfile,zlib
import numpy as np
HERE=pathlib.Path(__file__).parent;ACQ=HERE.parent;TM=ACQ.parent;BG=TM.parent;SYM=BG.parent
MANIFEST_SHA='6f1c22d0c52da752c80a8ce4267c2d76d1cc406d3a9212eca69f69ee45e7a07c'
BYTE_CAP=10605168000;PER_FILE=10584000
def loadmod(n,p):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pf=loadmod('pf',TM/'frozen_scripts/pool_freeze.py');fp=loadmod('fp',TM/'frozen_scripts/fingerprint.py');fv3=loadmod('fv3',TM/'frozen_scripts/fingerprint_v3.py')
assert hashlib.sha256((TM/'MANIFEST.json').read_bytes()).hexdigest()==MANIFEST_SHA
plan=json.loads((ACQ/'plan.json').read_text());diag=json.loads((ACQ/'pool-freeze.json').read_text());state=json.loads((ACQ/'acquisition-state.json').read_text())
bytes_start=state['bytes_get']
def save_state(): (ACQ/'acquisition-state.json').write_text(json.dumps(state,indent=1,sort_keys=True))
def event(x): state['events'].append('v8 '+x);print(x,flush=True);save_state()
# metadata
RAW=SYM/'world-rules/real-bark/metadata-probe/raw';mz=zipfile.ZipFile(RAW/'FSD50K.metadata.zip');gz=zipfile.ZipFile(RAW/'FSD50K.ground_truth.zip');info={};labels={};split={}
for fn,sp in [('dev_clips_info_FSD50K.json','dev'),('eval_clips_info_FSD50K.json','eval')]:
 d=json.loads(mz.read('FSD50K.metadata/'+fn));info.update(d)
 for k in d:split[str(k)]=sp
for fn in ['dev.csv','eval.csv']:
 for r in csv.DictReader(io.StringIO(gz.read('FSD50K.ground_truth/'+fn).decode())):labels[r['fname']]=sorted(set(r['labels'].split(',')))
bsdrows=[]
for zname,csvname,source in [('bsd35k-cs-metadata.zip','metadata/BSD35k-CS_metadata.csv','BSD35k-CS'),('bsd10k-metadata.zip','metadata/BSD10k_metadata.csv','BSD10k')]:
 z=zipfile.ZipFile(TM/'pad-probe/raw'/zname)
 for r in csv.DictReader(io.StringIO(z.read(csvname).decode('utf-8','replace'))):bsdrows.append((source,r))
def rec(cid,up,stratum,lic,source,title,tags,desc,labs,fam):return {'clip_id':str(cid),'uploader':up,'stratum':stratum,'licence':lic,'duration_s':None,'source':source,'title':title,'tags':tags,'description':desc,'labels':labs,'family':fam}
def toks(tags):
 t=set()
 for x in tags:
  n=pf.normalize_text(x)
  if n:t.add(n.replace(' ','-'));t.update(n.split())
 return t
# exclusion sets
v6ids={x for v in diag['control_ids'].values() for x in v};upmap={}
for coll in [plan['capped'],plan['reserve'],diag['records']]:
 for r in coll:upmap[str(r['clip_id'])]=pf.identity_key(r['uploader'])
for v in plan['controls'].values():
 for r in v['fallback_queue']:upmap[str(r['clip_id'])]=pf.identity_key(r['uploader'])
v6ups={upmap[i] for i in v6ids if i in upmap}
v7res=json.loads((ACQ/'fresh-controls-v7/controls-result.json').read_text());v7ids={x for v in v7res['control_ids'].values() for x in v}
# uploader lookup for v7 ids from metadata sources
_up={}
for _fid,_r in info.items():_up[str(_fid)]=pf.identity_key(_r['uploader'])
for _src,_r in bsdrows:_up[str(_r['sound_id'])]=pf.identity_key(_r['uploader'])
v7ups={_up[i] for i in v7ids if i in _up}
assert len(v7ids)==48 and len(v7ups)==48,(len(v7ids),len(v7ups))
v6ids=v6ids|v7ids;v6ups=v6ups|v7ups;poolids={r['clip_id'] for r in diag['records']};poolups={pf.identity_key(r['uploader']) for r in diag['records']}
capresids={str(r['clip_id']) for r in plan['capped']+plan['reserve']};capresups={pf.identity_key(r['uploader']) for r in plan['capped']+plan['reserve']}
# candidates noise/sparse screened
queues={};supply={}
for tex in ['noise_like_no_stable_pitch','sparse_events']:
 cand=[]
 for fid,r in info.items():
  labs=labels.get(fid,[]);ls=set(labs)
  for fam,(req,allowed) in pf.TIER_A[tex].items():
   if req<=ls<=allowed:cand.append(rec(fid,r['uploader'],tex,r['license'],'FSD50K',r['title'],r['tags'],r['description'],labs,fam));break
 # dedupe by id (single source)
 seen={}
 for r in cand:seen.setdefault(pf.identity_key(r['clip_id']),r)
 elig=[r for r in seen.values() if r['licence'] in pf.LICENCE_OK and pf.screen_metadata(r)[0]
  and pf.identity_key(r['clip_id']) not in (set(pf.BURNED_IDS)|v6ids|capresids)
  and pf.identity_key(r['uploader']) not in (set(pf.BURNED_UPLOADERS)|v6ups|capresups)]
 elig.sort(key=lambda r:hashlib.sha256(f"texture-control-v8:{tex}:{pf.identity_key(r['clip_id'])}".encode()).hexdigest())
 queues[tex]=elig;supply[tex]={'eligible_clips':len(elig),'eligible_uploaders':len({pf.identity_key(r['uploader']) for r in elig})}
# pad expanded
BAD={'multisample','one-shot','oneshot','single-note','single','melody','melodies','melodic','lead','bass','bassline','drum','drums','piano','guitar','speech','child','children','kid','kids','teen','baby','ringtone','cartoon','imitation','impersonation','ai','suno','udio','stab','stabs','hit','hits','percussion','voice','vocal','singing'}
pad=[]
allrows=[]
for fid,r in info.items():allrows.append(rec(fid,r['uploader'],'sustained_tonal_bed_pad',r['license'],'FSD50K',r['title'],r['tags'],r['description'],labels.get(fid,[]),'control_sustained_tonal'))
for source,r in bsdrows:allrows.append(rec(r['sound_id'],r['uploader'],'sustained_tonal_bed_pad',r['license'],source,r['title'],[t.strip() for t in r['tags'].split(',') if t.strip()],r.get('description','') or '',[r['class']],'control_sustained_tonal'))
for r in allrows:
 w=toks(r['tags'])|set(pf.normalize_text(r['title']).split())
 if bool(w&{'pad','pads','synth-pad','synthpad','drone','drones','organ','choir','choral'}) and bool(w&{'ambient','sustained','sustain','chord','chords','drone','drones','pad','pads'}) and not (w&BAD):
  r['_tokens']=sorted(w);pad.append(r)
seen={}
for r in pad:
 k=pf.identity_key(r['clip_id'])
 # prefer licence exact copy
 if k not in seen or (r['licence'] in pf.LICENCE_OK and seen[k]['licence'] not in pf.LICENCE_OK):seen[k]=r
elig=[r for r in seen.values() if r['licence'] in pf.LICENCE_OK and pf.identity_key(r['clip_id']) not in (set(pf.BURNED_IDS)|v6ids|poolids)
 and pf.identity_key(r['uploader']) not in (set(pf.BURNED_UPLOADERS)|v6ups|poolups)]
GENERIC={'ambient','drone','drones','pad','pads','sound','sounds','music','audio','sustained','sustain','chord','chords','synth','atmosphere','ambience','soundscape','design','sound-design','loop','loops','texture','background','fx','effect','effects','sample','samples','stereo','mono','field','recording'}
def hkey(r):return hashlib.sha256(f"texture-control-v8:sustained_tonal_bed_pad:{pf.identity_key(r['clip_id'])}".encode()).hexdigest()
# greedy hard-negative queue order (full queue): first hash, then max shared specific tokens with selected-so-far, distinct uploader preference in ordering
queue=[];remaining=list(elig);sel_tokens=[]
while remaining:
 if not queue:best=min(remaining,key=hkey)
 else:
  def score(r):
   shared=sum(len((set(r['_tokens'])-GENERIC)&t) for t in sel_tokens)
   return (-shared,hkey(r))
  best=min(remaining,key=score)
 queue.append(best);remaining.remove(best);sel_tokens.append(set(best['_tokens'])-GENERIC)
queues['sustained_tonal_bed_pad']=queue
supply['sustained_tonal_bed_pad']={'eligible_clips':len(elig),'eligible_uploaders':len({pf.identity_key(r['uploader']) for r in elig}),'sources':dict(collections.Counter(r['source'] for r in elig))}
(HERE/'supply.json').write_text(json.dumps({'manifest_sha256':MANIFEST_SHA,'supply':supply,'queue_ids':{t:[r['clip_id'] for r in q] for t,q in queues.items()}},indent=1,sort_keys=True))
event(f'fresh supply {supply}')
if any(v['eligible_clips']<16 or v['eligible_uploaders']<16 for v in supply.values()):
 (HERE/'REPORT.md').write_text(f"# v8 fresh controls STOP supply\n\n{supply}\n");print('STOP supply');sys.exit(2)
# acquisition helpers
UA={'User-Agent':'TinyTunes-texture-acquisition/1.0 (research; CC0/CC-BY clips)'}
def req(url,method='GET',headers=None):
 h=dict(UA);h.update(headers or {});q=urllib.request.Request(url,method=method,headers=h)
 try:
  with urllib.request.urlopen(q,timeout=180) as resp:return resp.status,{k.lower():v for k,v in resp.headers.items()},resp.read() if method=='GET' else b''
 except urllib.error.HTTPError as e:return e.code,{k.lower():v for k,v in e.headers.items()},e.read() if method=='GET' else b''
def fsd_url(cid):return f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[cid]}/{cid}.wav"
ZEN={'BSD35k-CS':'https://zenodo.org/records/19187100/files/audio.zip?download=1','BSD10k':'https://zenodo.org/records/17233905/files/audio.zip?download=1'}
# parse cached CDs
members={}
for src in ZEN:
 cd=(ACQ/'ranges'/f'cd_{src}.bin').read_bytes();m={};i=0
 while i+46<=len(cd):
  if cd[i:i+4]!=b'PK\x01\x02':break
  f=struct.unpack('<IHHHHHHIIIHHHHHII',cd[i:i+46]);method,comp,uncomp=f[4],f[8],f[9];nlen,elen,clen=f[10],f[11],f[12];lho=f[16]
  name=cd[i+46:i+46+nlen].decode('utf-8','replace');extra=cd[i+46+nlen:i+46+nlen+elen];j=0
  while j+4<=len(extra):
   tag,sz=struct.unpack('<HH',extra[j:j+4]);data=extra[j+4:j+4+sz]
   if tag==1:
    off=0
    if uncomp==0xffffffff:uncomp=struct.unpack('<Q',data[off:off+8])[0];off+=8
    if comp==0xffffffff:comp=struct.unpack('<Q',data[off:off+8])[0];off+=8
    if lho==0xffffffff:lho=struct.unpack('<Q',data[off:off+8])[0]
   j+=4+sz
  m[name]={'method':method,'compressed':comp,'uncompressed':uncomp,'local_offset':lho,'crc':f[7]};i+=46+nlen+elen+clen
 members[src]=m
def member(src,cid):
 for name in (f'audio/{cid}.wav',f'{cid}.wav'):
  if name in members[src]:return members[src][name]
 hits=[v for k,v in members[src].items() if k.endswith('/'+str(cid)+'.wav')]
 return hits[0] if len(hits)==1 else None
def range_get(url,start,end,key):
 if key in state['get']:
  p=ACQ/state['get'][key]['path']
  if p.exists():return p.read_bytes()
 st,h,body=req(url,'GET',{'Range':f'bytes={start}-{end}'})
 if st!=206 or len(body)!=end-start+1:raise RuntimeError(f'range {key} {st} {len(body)}')
 if state['bytes_get']+len(body)>BYTE_CAP:raise RuntimeError('byte cap')
 p=ACQ/'ranges'/(key.replace(':','_')+'.bin');p.write_bytes(body);state['bytes_get']+=len(body);state['get'][key]={'path':str(p.relative_to(ACQ)),'bytes':len(body),'status':st};save_state();return body
def download(r):
 out=HERE/'audio'/f"{r['source']}_{r['clip_id']}.wav"
 if out.exists() and out.stat().st_size>1000:return out
 cid=str(r['clip_id']);src=r['source']
 if src=='FSD50K':
  key=f"fresh-v8:{src}:{cid}"
  if key not in state['head']:
   st,h,_=req(fsd_url(cid),'HEAD');state['head'][key]={'url':fsd_url(cid),'status':st,'content_length':int(h['content-length']) if h.get('content-length','').isdigit() else None,'content_type':h.get('content-type')};save_state()
  hh=state['head'][key]
  if hh['status']!=200 or not hh['content_length'] or hh['content_length']>PER_FILE:raise RuntimeError('HEAD/oversize')
  st,h,body=req(fsd_url(cid))
  if st!=200:raise RuntimeError(f'GET {st}')
  if state['bytes_get']+len(body)>BYTE_CAP:raise RuntimeError('byte cap')
  out.write_bytes(body);state['bytes_get']+=len(body);state['get'][f'fresh-v8:{src}:{cid}']={'path':str(out.relative_to(ACQ)),'bytes':len(body)};save_state()
 else:
  m=member(src,cid)
  if not m or m['compressed']>PER_FILE:raise RuntimeError('BSD member/oversize')
  hdr=range_get(ZEN[src],m['local_offset'],m['local_offset']+29,f'member-hdr:{src}:{cid}')
  nlen,elen=struct.unpack('<HH',hdr[26:30]);off=m['local_offset']+30+nlen+elen
  comp=range_get(ZEN[src],off,off+m['compressed']-1,f'member:{src}:{cid}')
  body=comp if m['method']==0 else zlib.decompress(comp,-15)
  if len(body)!=m['uncompressed'] or (zlib.crc32(body)&0xffffffff)!=m['crc']:raise RuntimeError('CRC')
  out.write_bytes(body)
 return out
def probe(p):
 try:return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True,timeout=30).strip())
 except Exception:return None
def decode(src,dst):
 if dst.exists() and dst.stat().st_size>1000:return True
 r=subprocess.run(['ffmpeg','-v','error','-y','-i',str(src),'-ac','1','-ar','16000',str(dst)],capture_output=True,text=True)
 return r.returncode==0 and dst.exists()
controls={};used_ups=set();skips={}
for tex in ['sustained_tonal_bed_pad','noise_like_no_stable_pitch','sparse_events']:
 chosen=[];sk=[]
 for r in queues[tex]:
  if len(chosen)>=16:break
  up=pf.identity_key(r['uploader'])
  if up in used_ups:continue
  try:p=download(r)
  except Exception as e:sk.append((r['clip_id'],str(e)));continue
  d=probe(p)
  if d is None or not (2<=d<=30):sk.append((r['clip_id'],f'duration {d}'));continue
  dst=HERE/'decoded16k'/f"{r['source']}_{r['clip_id']}.wav"
  if not decode(p,dst):sk.append((r['clip_id'],'decode'));continue
  rr={k:v for k,v in r.items() if not k.startswith('_')};rr['duration_s']=d;chosen.append(rr);used_ups.add(up)
 controls[tex]=chosen;skips[tex]=sk;event(f'fresh controls {tex} chosen={len(chosen)} skipped={len(sk)} {sk[:10]} cumulative={state["bytes_get"]}')
 if len(chosen)<16:
  (HERE/'REPORT.md').write_text(f"# v8 fresh controls STOP acquisition {tex} {len(chosen)}/16\n\nSupply {supply}\nSkips {skips}\n");print('STOP acquisition');sys.exit(2)
# IDF corpus diagnostic pool + burned
def lm_path(p):
 x,sr=fp.load_wav(p);return fp.landmarks(x,sr),x
import pickle
cache_path=ACQ/'fresh-controls-v7/corpus-landmarks.pkl';corpus_paths=[ACQ/'decoded16k'/f"{r['source']}_{r['clip_id']}.wav" for r in diag['records']]+[ACQ/'decoded16k'/f'burned_{cid}.wav' for cid in sorted(pf.BURNED_IDS)]
cache_key=[(str(p),p.stat().st_size,p.stat().st_mtime_ns) for p in corpus_paths]
if cache_path.exists():
 cached=pickle.loads(cache_path.read_bytes())
 corpus=cached['corpus'] if cached['key']==cache_key else [lm_path(p)[0] for p in corpus_paths]
else:corpus=[lm_path(p)[0] for p in corpus_paths]
cache_path.write_bytes(pickle.dumps({'key':cache_key,'corpus':corpus}))
idf,n_idf=fv3.idf_table(corpus);del corpus;event(f'IDF corpus {n_idf}')
# transforms
def write_wav(p,x):
 x=np.clip(x,-1,1);pcm=(x*32767).astype(np.int16)
 with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(pcm.tobytes())
def mp3_roundtrip(p_in,tag):
 mp3=HERE/f'tmp-{tag}.mp3';wav=HERE/f'tmp-{tag}.wav'
 subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(p_in),'-ac','1','-ar','16000','-codec:a','libmp3lame','-b:a','64k',str(mp3)])
 subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(mp3),'-ac','1','-ar','16000',str(wav)])
 y,sr=fp.load_wav(wav);return y

_feat=collections.OrderedDict()
def _features(x):
 k=id(x)
 if k in _feat:_feat.move_to_end(k)
 else:
  x=np.asarray(x,dtype=np.float64).ravel()
  _feat[k]={'_ref':x,'x':x,'frames':fv3._frames(x),'env':fv3._envelope(x),'coarse':fv3._coarse(x),
   'px':np.concatenate(([0.0],np.cumsum(x))),'pxx':np.concatenate(([0.0],np.cumsum(x*x)))}
  while len(_feat)>32:_feat.popitem(last=False)
 return _feat[k]
def _coarse_candidates_fa(fa,fb,top=20):
 a,b=fa['coarse'],fb['coarse'];min_overlap=fv3.SR//fv3.DECIMATE
 if len(a)<min_overlap or len(b)<min_overlap:return []
 n_fft=1<<int(math.ceil(math.log2(len(a)+len(b))))
 conv=np.fft.irfft(np.fft.rfft(a,n_fft)*np.fft.rfft(b[::-1],n_fft),n_fft)
 ea,eb=fv3._window_energy(a),fv3._window_energy(b)
 s_vals=np.arange(-(len(a)-min_overlap),len(b)-min_overlap+1)
 a0=np.maximum(0,-s_vals);b0=np.maximum(0,s_vals);length=np.minimum(len(a)-a0,len(b)-b0)
 num=conv[len(b)-1-s_vals]
 den=np.sqrt(np.maximum(0.0,(ea[a0+length]-ea[a0])*(eb[b0+length]-eb[b0])))
 corr=np.where(den>0,np.abs(num)/np.maximum(den,1e-30),0.0);cov=length/min(len(a),len(b))
 order=np.lexsort((-cov,-corr));chosen=[];suppress=fv3.SR//fv3.DECIMATE//4
 for idx in order:
  sv=int(s_vals[idx])
  if all(abs(sv-c)>suppress for c in chosen):
   chosen.append(sv)
   if len(chosen)>=top:break
 if 0 not in chosen:chosen=chosen[:top-1]+[0]
 return [sv*fv3.DECIMATE for sv in chosen]

_lm_cache=collections.OrderedDict();ORIG_LM_IDS=set();_lm_last={}
def _lm_matrix(lm):
 k=id(lm)
 if k in _lm_last:return _lm_last[k]
 if k in _lm_cache:_lm_cache.move_to_end(k)
 else:
  tokens=list(lm);maxt=max((max(v) for v in lm.values() if v),default=-1)+1
  mat=np.zeros((len(tokens),maxt),dtype=np.float32);umat=np.zeros((len(tokens),maxt),dtype=np.float32);denom=0.0
  for i,tok in enumerate(tokens):
   w=fv3._w(idf,n_idf,tok);denom+=w*len(lm[tok])
   for t in lm[tok]:mat[i,t]+=math.sqrt(w);umat[i,t]+=1.0
  _lm_cache[k]={'_ref':lm,'tokens':tokens,'index':{t:i for i,t in enumerate(tokens)},'mat':mat,'umat':umat,'denom':denom,'stamps':sum(len(v) for v in lm.values())}
  if k in ORIG_LM_IDS or not ORIG_LM_IDS:
   while len(_lm_cache)>32:_lm_cache.popitem(last=False)
  else:
   _lm_last.clear();_lm_last[k]=_lm_cache.pop(k);return _lm_last[k]
 return _lm_cache[k]
def weighted_fast(a,b):
 # Exact fv3.weighted_score via FFT cross-correlation of token-time
 # indicator matrices (rows scaled sqrt(IDF weight)); votes[d] =
 # sum_token w * sum_t A_token[t] B_token[t+d].
 if not a or not b:return 0.0
 ca,cb=_lm_matrix(a),_lm_matrix(b)
 common=[t for t in ca['tokens'] if t in cb['index']]
 if not common:return 0.0
 A=ca['mat'][[ca['index'][t] for t in common]].astype(np.float64);B=cb['mat'][[cb['index'][t] for t in common]].astype(np.float64)
 size=1<<int(math.ceil(math.log2(A.shape[1]+B.shape[1])))
 votes=np.fft.irfft(np.sum(np.conj(np.fft.rfft(A,size,axis=1))*np.fft.rfft(B,size,axis=1),axis=0),size)
 denom=min(ca['denom'],cb['denom'])
 return float(max(0.0,votes.max())/denom) if denom else 0.0

def offset_fast(a,b):
 # Exact fp.offset_score via FFT token-time correlation.
 if not a or not b:return 0.0
 ca,cb=_lm_matrix(a),_lm_matrix(b);common=[t for t in ca['tokens'] if t in cb['index']]
 if not common:return 0.0
 A=ca['umat'][[ca['index'][t] for t in common]].astype(np.float64);B=cb['umat'][[cb['index'][t] for t in common]].astype(np.float64)
 size=1<<int(math.ceil(math.log2(A.shape[1]+B.shape[1])))
 votes=np.fft.irfft(np.sum(np.conj(np.fft.rfft(A,size,axis=1))*np.fft.rfft(B,size,axis=1),axis=0),size)
 return float(max(0.0,votes.max())/max(1,min(ca['stamps'],cb['stamps'])))
def verify_fast(x,y,lx,ly,ls):
 # Equivalence-checked optimization of fv3.verify: cached frames/env/
 # coarse; refine wave via FFT cross-correlation + prefix sums
 # (mean-centred formula identical to fv3._corr).
 fa,fb=_features(x),_features(y);x,y=fa['x'],fb['x']
 weighted=weighted_fast(lx,ly) if lx is not None and ly is not None and idf else 0.0
 fx,fy,ex,ey=fa['frames'],fb['frames'],fa['env'],fb['env']
 size=1<<int(math.ceil(math.log2(len(x)+len(y))))
 cc=np.fft.irfft(np.conj(np.fft.rfft(x,size))*np.fft.rfft(y,size),size)  # cc[s]=sum_i x[i]y[i+s]
 px,pxx,py,pyy=fa['px'],fa['pxx'],fb['px'],fb['pxx']
 best=None
 for coarse_s in _coarse_candidates_fa(fa,fb):
  cand_wave,cand_cov,cand_s=0.0,0.0,coarse_s
  for ds in range(-fv3.REFINE_SAMPLES,fv3.REFINE_SAMPLES+1):
   sv=coarse_s+ds;a0,b0=max(0,-sv),max(0,sv);length=min(len(x)-a0,len(y)-b0)
   if length<fv3.MIN_OVERLAP_SAMPLES:continue
   sx=px[a0+length]-px[a0];sy=py[b0+length]-py[b0]
   sxx=pxx[a0+length]-pxx[a0];syy=pyy[b0+length]-pyy[b0];sxy=cc[sv%size]
   num=sxy-sx*sy/length;den=math.sqrt(max(0.0,(sxx-sx*sx/length)*(syy-sy*sy/length)))
   c=abs(num/den) if den>0 else 0.0
   if c>cand_wave:cand_wave,cand_s=c,sv;cand_cov=length/min(len(x),len(y))
  lag=round(cand_s/512);a0,b0=max(0,-lag),max(0,lag);length=min(len(fx)-a0,len(fy)-b0)
  if length>=16:
   xx,yy=fx[a0:a0+length],fy[b0:b0+length];spec=fv3._corr(xx-xx.mean(0),yy-yy.mean(0))
  else:spec=0.0
  ea0,eb0=max(0,-lag),max(0,lag);elen=min(len(ex)-ea0,len(ey)-eb0)
  env=(fv3._corr(ex[ea0:ea0+elen],ey[eb0:eb0+elen]) if elen>=16 and ex[ea0:ea0+elen].std()>=0.005 and ey[eb0:eb0+elen].std()>=0.005 else 0.0)
  micro=env>=0.35 or spec>=0.65
  verified=(cand_cov>=fv3.COVERAGE_MIN and ((cand_wave>=fv3.WAVE_A_MIN and spec>=fv3.SPEC_A_MIN and micro) or (cand_wave>=fv3.WAVE_B_MIN and weighted>=fv3.WEIGHTED_B_MIN and micro) or (weighted>=fv3.WEIGHTED_C_MIN and spec>=fv3.SPEC_C_MIN and env>=0.35)))
  suspect=(not verified) and cand_cov>=fv3.SUSPECT_COVERAGE_MIN and ((cand_wave>=fv3.SUSPECT_WAVE_MIN and spec>=fv3.SUSPECT_SPEC_MIN) or weighted>=fv3.SUSPECT_WEIGHTED_MIN)
  rank=(2 if verified else 1 if suspect else 0,cand_wave+max(0.0,spec),cand_cov)
  row={'verdict':'verified' if verified else 'suspect' if suspect else 'distinct','wave':cand_wave,'spec_centered':spec,'envelope':env,'weighted':weighted,'coverage':cand_cov,'offset_samples':int(cand_s),'landmark':ls}
  if best is None or rank>best[0]:best=(rank,row)
 if best is None:return {'verdict':'distinct','wave':0.0,'spec_centered':0.0,'envelope':0.0,'weighted':weighted,'coverage':0.0,'offset_samples':0,'landmark':ls}
 return best[1]
# Equivalence gate vs frozen verify on 33 deterministic burned pairs,
# before any control scoring. Mismatch = STOP, no scoring.
_burned=sorted(pf.BURNED_IDS)
_eq_pairs=[(_burned[i],_burned[(i+37)%len(_burned)]) for i in range(33)]
for _a,_b in _eq_pairs:
 _xa,_=fp.load_wav(ACQ/'decoded16k'/f'burned_{_a}.wav');_xb,_=fp.load_wav(ACQ/'decoded16k'/f'burned_{_b}.wav')
 _la,_lb=fp.landmarks(_xa,16000),fp.landmarks(_xb,16000);_ls=offset_fast(_la,_lb);assert abs(_ls-fp.offset_score(_la,_lb))<1e-9,(_a,_b,_ls)
 _ref=fv3.verify(_xa,_xb,_la,_lb,idf,n_idf);_fast=verify_fast(_xa,_xb,_la,_lb,_ls)
 assert _ref['verdict']==_fast['verdict'] and abs(_ref['wave']-_fast['wave'])<1e-6 and abs(_ref['spec_centered']-_fast['spec_centered'])<1e-9 and abs(_ref['envelope']-_fast['envelope'])<1e-9 and abs(_ref['coverage']-_fast['coverage'])<1e-12 and abs(_ref['weighted']-_fast['weighted'])<1e-6,(_a,_b,_ref,_fast)
event('equivalence vs frozen fv3.verify + offset_score PASS 33 burned pairs')
VARIANTS=['crop','gain_minus12db','gain_plus6db','codec_mp3_64k','lowpass','quantize','combined_crop_mp3_gain']
ctrl={}
for tex,chosen in controls.items():
 items=[]
 for r in chosen:
  p=HERE/'decoded16k'/f"{r['source']}_{r['clip_id']}.wav";lm,x=lm_path(p);items.append({'record':r,'path':p,'lm':lm,'x':x})
 ctrl[tex]=items
_feat.clear();_lm_cache.clear();_lm_last.clear();ORIG_LM_IDS.update(id(it['lm']) for items in ctrl.values() for it in items)
results={'manifest_sha256':MANIFEST_SHA,'supply':supply,'control_ids':{t:[r['clip_id'] for r in c] for t,c in controls.items()},'skips':skips,'bytes_start':bytes_start,'bytes_end':state['bytes_get'],'per_texture':{},'cross':{}}
all_pass=True
for tex,items in ctrl.items():
 per_variant={v:0 for v in VARIANTS};transform=[]
 for it in items:
  for var in VARIANTS:
   if var=='codec_mp3_64k':y=mp3_roundtrip(it['path'],'codec')
   elif var=='lowpass':
    wav=HERE/'tmp-low.wav';subprocess.check_call(['ffmpeg','-v','error','-y','-i',str(it['path']),'-ac','1','-ar','16000','-af','lowpass=f=4000:poles=2',str(wav)]);y,sr=fp.load_wav(wav)
   elif var=='combined_crop_mp3_gain':
    cropped=fp.apply_transform(it['x'],'crop');tmp=HERE/'tmp-crop.wav';write_wav(tmp,cropped);y=mp3_roundtrip(tmp,'combined')*10**(-12/20)
   else:y=fp.apply_transform(it['x'],var)
   lm_y=fp.landmarks(y,16000);ls=offset_fast(it['lm'],lm_y);ver=verify_fast(it['x'],y,it['lm'],lm_y,ls)
   ok=ver['verdict']=='verified';per_variant[var]+=ok;transform.append({'clip_id':it['record']['clip_id'],'variant':var,**ver})
 within=[]
 for a,b in itertools.combinations(items,2):
  ls=offset_fast(a['lm'],b['lm']);ver=verify_fast(a['x'],b['x'],a['lm'],b['lm'],ls)
  within.append({'a':a['record']['clip_id'],'b':b['record']['clip_id'],**ver})
 verified=sum(x['verdict']=='verified' for x in transform);false_v=sum(x['verdict']=='verified' for x in within);suspect=sum(x['verdict']=='suspect' for x in within);landmark_pos=sum(x['landmark']>=0.10 for x in within);wave_pos=sum(x['wave']>=0.40 for x in within)
 bars={'transform_verified':verified,'transform_pairs':112,'per_variant':per_variant,'within_verified_false':false_v,'within_suspect':suspect,'within_landmark_positive':landmark_pos,'within_wave_positive':wave_pos}
 bars['pass']=verified>=107 and all(v>=14 for v in per_variant.values()) and false_v==0 and suspect<=3 and (tex!='sustained_tonal_bed_pad' or wave_pos>=8)
 if tex=='sustained_tonal_bed_pad' and wave_pos<8:bars['underpowered']=True
 results['per_texture'][tex]={**bars,'transform':transform,'within':within};all_pass=all_pass and bars['pass']
 event(f'fresh {tex} {bars}')
cross=[]
texs=list(ctrl)
for ta,tb in itertools.combinations(texs,2):
 for a in ctrl[ta]:
  for b in ctrl[tb]:
   ls=offset_fast(a['lm'],b['lm']);ver=verify_fast(a['x'],b['x'],a['lm'],b['lm'],ls);cross.append({'a':a['record']['clip_id'],'b':b['record']['clip_id'],'ta':ta,'tb':tb,**ver})
cross_false=sum(x['verdict']=='verified' for x in cross);cross_suspect=sum(x['verdict']=='suspect' for x in cross)
results['cross']={'pairs':len(cross),'verified_false':cross_false,'suspect':cross_suspect,'pairs_detail':cross}
all_pass=all_pass and len(cross)==768 and cross_false==0 and cross_suspect<=12
results['verdict']='CONTROLS_PASS' if all_pass else 'CONTROLS_FAIL'
results['bytes_end']=state['bytes_get']
(HERE/'controls-result.json').write_text(json.dumps(results,indent=1,sort_keys=True))
# attribution
lines=['# Attribution — v8 fresh controls (local, not published)','',f'Manifest {MANIFEST_SHA}. CC0/CC-BY only.','']
for tex,chosen in controls.items():
 for r in chosen:lines.append(f"- {tex} | {r['clip_id']} | {r['source']} | {r['uploader']} | {r['licence']} | {r['title']}")
(HERE/'ATTRIBUTION.md').write_text('\n'.join(lines)+'\n')
if not all_pass:
 rep=f"""# v8 fresh controls — STOP FAIL (no refit, no freeze, no seed)\n\nManifest `{MANIFEST_SHA}` owner-approved. Supply {supply}. Bytes {bytes_start} -> {state['bytes_get']} (cap {BYTE_CAP}).\n\n"""
 for tex in texs:
  b=results['per_texture'][tex];rep+=f"- {tex}: transform verified {b['transform_verified']}/112, per-variant {b['per_variant']}, within verified false {b['within_verified_false']}/120, suspect {b['within_suspect']}/120, landmark-positive {b['within_landmark_positive']}/120, wave-positive {b['within_wave_positive']}/120, pass={b['pass']}\n"
 rep+=f"- cross verified false {cross_false}/768, suspect {cross_suspect}/768\n\nControls burned regardless. No threshold refit, no second fresh set/redesign without explicit owner ruling naming it (third-design cap). Pool NOT frozen, seed blocked.\n"
 (HERE/'REPORT.md').write_text(rep);event('fresh controls FAIL STOP');print(rep);sys.exit(2)
# PASS: pool freeze v3 same-uploader quarantine from survivors (diag records + v1-quarantined)
plan_by_id={}
for r in plan['capped']+plan['reserve']:plan_by_id[str(r['clip_id'])]=r
survivors=list(diag['records'])
for cid in diag['quarantined']:
 r=dict(plan_by_id[cid]);p=ACQ/'audio'/f"{r['source']}_{cid}.wav";r['duration_s']=probe(p)
 # full description
 if r['source']=='FSD50K':r['description']=info[cid]['description']
 survivors.append({k:r[k] for k in ['clip_id','uploader','stratum','licence','duration_s','source','title','tags','description','labels','family']})
# landmarks survivors
slm={}
for r in survivors:
 p=ACQ/'decoded16k'/f"{r['source']}_{r['clip_id']}.wav";slm[r['clip_id']]=lm_path(p)
by_up=collections.defaultdict(list)
for r in survivors:by_up[pf.identity_key(r['uploader'])].append(r)
collisions=[];pairs=0
for up,rs in by_up.items():
 for a,b in itertools.combinations(rs,2):
  pairs+=1;la,xa=slm[a['clip_id']];lb,xb=slm[b['clip_id']];ls=offset_fast(la,lb);ver=verify_fast(xa,xb,la,lb,ls)
  if ver['verdict'] in ('suspect','verified'):collisions.append({'a':a['clip_id'],'b':b['clip_id'],'strata':[a['stratum'],b['stratum']],**ver})
quarantined=sorted({c['a'] for c in collisions}|{c['b'] for c in collisions})
final=[r for r in survivors if r['clip_id'] not in quarantined]
stats=pf.pool_minima_report(final);minima=all(v['meets_minima_41cap2_21uploaders'] for v in stats.values())
screen_fail=[(r['clip_id'],pf.screen_record(r)[1]) for r in final if not pf.screen_record(r)[0]]
event(f'pool freeze v3 same-uploader pairs={pairs} collisions={len(collisions)} quarantined={len(quarantined)} minima={minima} screen_fail={len(screen_fail)} stats={stats}')
if not minima or screen_fail:
 (HERE/'REPORT.md').write_text(f"# v8 controls PASS but pool freeze STOP\n\nStats {stats}\nScreen fail {screen_fail}\nCollisions {collisions}\n");print('STOP freeze');sys.exit(2)
pool_hash=pf.pool_entry_hash(MANIFEST_SHA,final);anon=pf.anonymized_list(pool_hash,final);anon_hash=pf.anonymized_list_hash(pool_hash,anon)
freeze={'manifest_sha256':MANIFEST_SHA,'controls_verdict':'CONTROLS_PASS','pool_stats':stats,'minima_pass':minima,'same_uploader_pairs':pairs,'collisions_v3':collisions,'quarantined_v3':quarantined,'records':final,'pool_entry_hash':pool_hash,'anonymized_list':anon,'anonymized_list_hash':anon_hash,'bytes_get_cumulative':state['bytes_get']}
(HERE/'pool-freeze-v8.json').write_text(json.dumps(freeze,indent=1,sort_keys=True))
rep=f"""# v8 fresh controls PASS — pool frozen, stop before seed\n\nManifest `{MANIFEST_SHA}`. Supply {supply}. Bytes {bytes_start} -> {state['bytes_get']}.\n\n"""
for tex in texs:
 b=results['per_texture'][tex];rep+=f"- {tex}: transform verified {b['transform_verified']}/112, per-variant {b['per_variant']}, within verified false {b['within_verified_false']}/120, suspect {b['within_suspect']}/120, landmark-positive {b['within_landmark_positive']}/120, wave-positive {b['within_wave_positive']}/120\n"
rep+=f"- cross verified false {cross_false}/768, suspect {cross_suspect}/768\n- pool same-uploader pairs {pairs}, v3 suspect/verified collisions {len(collisions)}, quarantined {len(quarantined)}\n- pool stats {stats}\n- **pool-entry hash `{pool_hash}`**\n- **anonymized-list hash `{anon_hash}`**\n\nNext: owner-shown hashes above, then owner CSPRNG 16-byte/32-hex seed, commitment, frozen draw/quarantine, prediction hash before ear. No seed yet.\n"
(HERE/'REPORT.md').write_text(rep);event(f'fresh controls PASS pool frozen {pool_hash} {anon_hash}');print(rep)

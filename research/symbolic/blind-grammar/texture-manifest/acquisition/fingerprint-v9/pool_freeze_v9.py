#!/usr/bin/env python3
"""v9 pool freeze: same-uploader quarantine under fp-waveform-v3.

Owner 2026-12-18 accepted v8 bound + power-gate amendment + pool
freeze, stop seed. Reconstructs pre-quarantine survivors (diagnostic
721 + old-landmark-quarantined 7 = 728), IDF corpus survivors+burned115,
same-uploader pairs verified/suspect -> both quarantined, hub>4 or
suspect>5000 STOP, minima 41cap2/21 or STOP. Checkpointed pair results
(resume same manifest hash only). No seed/draw/prediction/ear.
"""
import collections,csv,hashlib,importlib.util,io,itertools,json,pathlib,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).parent;ACQ=HERE.parent;TM=ACQ.parent;SYM=TM.parent.parent
MANIFEST_SHA='a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216'
def loadmod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pf=loadmod('pf',TM/'frozen_scripts/pool_freeze.py')
fp=loadmod('fp',TM/'frozen_scripts/fingerprint.py')
fv3=loadmod('fv3',TM/'frozen_scripts/fingerprint_v3.py')
assert hashlib.sha256((TM/'MANIFEST.json').read_bytes()).hexdigest()==MANIFEST_SHA,'manifest hash mismatch'
plan=json.loads((ACQ/'plan.json').read_text());diag=json.loads((ACQ/'pool-freeze.json').read_text())
# full records for quarantined 7 (same construction as stage2.full)
RAW=SYM/'world-rules/real-bark/metadata-probe/raw';mz=zipfile.ZipFile(RAW/'FSD50K.metadata.zip');info={}
for fn in ['dev_clips_info_FSD50K.json','eval_clips_info_FSD50K.json']:info.update(json.loads(mz.read('FSD50K.metadata/'+fn)))
bsd={}
for zname,csvname,source in [('bsd35k-cs-metadata.zip','metadata/BSD35k-CS_metadata.csv','BSD35k-CS'),('bsd10k-metadata.zip','metadata/BSD10k_metadata.csv','BSD10k')]:
 z=zipfile.ZipFile(TM/'pad-probe/raw'/zname)
 for r in csv.DictReader(io.StringIO(z.read(csvname).decode('utf-8','replace'))):bsd[(source,r['sound_id'])]=r
def probe(p):
 out=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],text=True,timeout=30);return float(out.strip())
plan_by_id={str(r['clip_id']):r for r in plan['capped']+plan['reserve']}
survivors=list(diag['records'])
for cid in diag['quarantined']:
 r=plan_by_id[cid];src=r['source']
 desc=info[cid]['description'] if src=='FSD50K' else (bsd[(src,cid)].get('description','') or '')
 dur=probe(ACQ/'audio'/f"{src}_{cid}.wav")
 survivors.append({'clip_id':cid,'uploader':r['uploader'],'stratum':r['stratum'],'licence':r['licence'],'duration_s':dur,'source':src,'title':r['title'],'tags':r['tags'],'description':desc,'labels':r['labels'],'family':r['family']})
print('survivors',len(survivors),dict(collections.Counter(r['stratum'] for r in survivors)),flush=True)
assert len(survivors)==728
# landmarks checkpoint
LM=HERE/'landmarks-cache.json'
cache=json.loads(LM.read_text()) if LM.exists() else {}
def landmarks(key,path):
 if key not in cache:
  x,sr=fp.load_wav(path);lm=fp.landmarks(x,sr)
  cache[key]={str(k):v for k,v in lm.items()}
  if len(cache)%100==0:LM.write_text(json.dumps(cache));print('landmarks',len(cache),flush=True)
 return {eval(k):v for k,v in cache[key].items()}
corpus=[]
for r in survivors:corpus.append(landmarks(f"{r['source']}_{r['clip_id']}",ACQ/'decoded16k'/f"{r['source']}_{r['clip_id']}.wav"))
burned_ids=[str(r['clip_id']) for r in plan['burned']]
for cid in burned_ids:corpus.append(landmarks(f'burned_{cid}',ACQ/'decoded16k'/f'burned_{cid}.wav'))
LM.write_text(json.dumps(cache));print('corpus landmarks',len(corpus),flush=True)
idf,n=fv3.idf_table(corpus)
lm_by_id={str(r['clip_id']):corpus[i] for i,r in enumerate(survivors)}
# same-uploader pairs checkpointed
by_up=collections.defaultdict(list)
for r in survivors:by_up[pf.identity_key(r['uploader'])].append(r)
pairs=[]
for up,rs in by_up.items():
 for a,b in itertools.combinations(sorted(rs,key=lambda r:str(r['clip_id'])),2):pairs.append((a,b))
print('same-uploader pairs',len(pairs),flush=True)
CK=HERE/'quarantine-pairs.jsonl'
done={}
if CK.exists():
 for line in CK.read_text().splitlines():
  d=json.loads(line);assert d['manifest_sha256']==MANIFEST_SHA;done[(d['a'],d['b'])]=d
audio={}
def load(r):
 cid=str(r['clip_id'])
 if cid not in audio:audio[cid]=fp.load_wav(ACQ/'decoded16k'/f"{r['source']}_{cid}.wav")[0]
 return audio[cid]
results=[]
with CK.open('a') as ck:
 for i,(a,b) in enumerate(pairs):
  key=(str(a['clip_id']),str(b['clip_id']))
  if key in done:results.append(done[key]);continue
  v=fv3.verify(load(a),load(b),lm_by_id[key[0]],lm_by_id[key[1]],idf,n)
  d={'manifest_sha256':MANIFEST_SHA,'a':key[0],'b':key[1],'strata':[a['stratum'],b['stratum']],**v}
  ck.write(json.dumps(d,sort_keys=True)+'\n');ck.flush();results.append(d)
  print(i+1,'/',len(pairs),key,d['verdict'],round(d['wave'],3),flush=True)
coll=[d for d in results if d['verdict'] in('verified','suspect')]
quarantined=sorted({d['a'] for d in coll}|{d['b'] for d in coll})
degree=collections.Counter()
for d in coll:degree[d['a']]+=1;degree[d['b']]+=1
hub=max(degree.values()) if degree else 0
suspects=sum(d['verdict']=='suspect' for d in coll)
print('collisions',len(coll),'quarantined',quarantined,'hub',hub,'suspects',suspects,flush=True)
final=[r for r in survivors if str(r['clip_id']) not in quarantined]
stats={}
for stratum in pf.SCARCEST_ORDER:
 rs=[r for r in final if r['stratum']==stratum];ups=collections.Counter(pf.identity_key(r['uploader']) for r in rs)
 stats[stratum]={'clips':len(rs),'uploaders':len(ups),'cap2_selectable':sum(min(c,2) for c in ups.values()),'sources':dict(collections.Counter(r['source'] for r in rs))}
minima=all(v['cap2_selectable']>=41 and v['uploaders']>=21 for v in stats.values())
screen_fail=[(r['clip_id'],pf.screen_record(r)[1]) for r in final if not pf.screen_record(r)[0]]
stop = hub>4 or suspects>5000 or not minima or bool(screen_fail)
out={'manifest_sha256':MANIFEST_SHA,'verdict':'STOP' if stop else 'POOL_FROZEN_STOP_SEED',
 'power_bound':'real pad hard-negative power NOT ESTABLISHED (v8 0/120 wave>=0.40); synthetic distinct0/8 wave-hard8/8; excerpt bar FAIL as written',
 'survivors_pre_quarantine':len(survivors),'same_uploader_pairs':len(pairs),
 'collisions':coll,'quarantined':quarantined,'old_landmark_quarantined':diag['quarantined'],
 'hub_degree_max':hub,'suspect_pairs':suspects,'pool_stats':stats,'minima_pass':minima,
 'screen_fail':screen_fail,'bytes_get_cumulative':972384276,'byte_cap':10605168000,
 'records':final if not stop else []}
if not stop:
 out['pool_entry_hash']=pf.pool_entry_hash(MANIFEST_SHA,final)
 out['anonymized_list']=pf.anonymized_list(out['pool_entry_hash'],final)
 out['anonymized_list_hash']=pf.anonymized_list_hash(out['pool_entry_hash'],out['anonymized_list'])
(HERE/'pool-freeze-v9.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps({k:out.get(k) for k in('verdict','pool_stats','minima_pass','pool_entry_hash','anonymized_list_hash','quarantined')},indent=1))
sys.exit(2 if stop else 0)

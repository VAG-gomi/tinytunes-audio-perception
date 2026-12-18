#!/usr/bin/env python3
"""Texture v6 capped acquisition. Owner approved v6+burn+acquisition.
Route execution interpretation (logged in REPORT): FSD50K HF per-file;
BSD pad per-ID via Zenodo HTTP-range central-directory + member bytes
(never whole archive, exact BSD rendition); burned-missing ESC excerpt
per-file (6 FSD50K-routed where in FSD50K); HEAD audio/* accepted;
controls licence-clean skip-in-hash-order. Stop before seed/draw.
"""
import collections, csv, hashlib, importlib.util, io, json, pathlib, re
import struct, subprocess, sys, time, urllib.request, urllib.error, zipfile, zlib
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE=pathlib.Path(__file__).parent; TM=HERE.parent; BG=TM.parent; SYM=BG.parent
AUDIO=HERE/'audio'; DECODED=HERE/'decoded16k'; AUDIO.mkdir(exist_ok=True); DECODED.mkdir(exist_ok=True)
MANIFEST_SHA='938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8'
BYTE_CAP=10605168000; PER_FILE=10584000
assert hashlib.sha256((TM/'MANIFEST.json').read_bytes()).hexdigest()==MANIFEST_SHA
spec=importlib.util.spec_from_file_location('pf',TM/'frozen_scripts/pool_freeze.py'); pf=importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)
spec2=importlib.util.spec_from_file_location('fp',TM/'frozen_scripts/fingerprint.py'); fp=importlib.util.module_from_spec(spec2); spec2.loader.exec_module(fp)
plan=json.loads((HERE/'plan.json').read_text())
# full records (description) via build_plan logic import would rewrite; reconstruct from metadata by id/source/stratum using recount logic
RAW=SYM/'world-rules/real-bark/metadata-probe/raw'
mz=zipfile.ZipFile(RAW/'FSD50K.metadata.zip'); gz=zipfile.ZipFile(RAW/'FSD50K.ground_truth.zip')
info={}; split={}
for fn,sp in [('dev_clips_info_FSD50K.json','dev'),('eval_clips_info_FSD50K.json','eval')]:
    d=json.loads(mz.read('FSD50K.metadata/'+fn)); info.update(d)
    for k in d: split[str(k)]=sp
labels={}
for fn in ['dev.csv','eval.csv']:
    for r in csv.DictReader(io.StringIO(gz.read('FSD50K.ground_truth/'+fn).decode())): labels[r['fname']]=sorted(set(r['labels'].split(',')))
bsd={}
for zname,csvname,source in [('bsd35k-cs-metadata.zip','metadata/BSD35k-CS_metadata.csv','BSD35k-CS'),('bsd10k-metadata.zip','metadata/BSD10k_metadata.csv','BSD10k')]:
    z=zipfile.ZipFile(TM/'pad-probe/raw'/zname)
    for r in csv.DictReader(io.StringIO(z.read(csvname).decode('utf-8','replace'))): bsd[(source,r['sound_id'])]=r

def full_record(r):
    cid=str(r['clip_id']); src=r['source']
    if src=='FSD50K':
        m=info[cid]; desc=m['description']
    else:
        m=bsd[(src,cid)]; desc=m.get('description','') or ''
    return {'clip_id':cid,'uploader':r['uploader'],'stratum':r['stratum'],'licence':r['licence'],'duration_s':r.get('duration_s'),'source':src,'title':r['title'],'tags':r['tags'],'description':desc,'labels':r['labels'],'family':r['family']}

state_path=HERE/'acquisition-state.json'
state=json.loads(state_path.read_text()) if state_path.exists() else {'head':{},'get':{},'bytes_get':0,'events':[]}
def save(): state_path.write_text(json.dumps(state,indent=1,sort_keys=True))
def event(x): state['events'].append(x); print(x,flush=True); save()

UA={'User-Agent':'TinyTunes-texture-acquisition/1.0 (research; CC0/CC-BY clips)'}
def req(url,method='HEAD',headers=None,timeout=60):
    h=dict(UA); h.update(headers or {})
    q=urllib.request.Request(url,method=method,headers=h)
    try:
        with urllib.request.urlopen(q,timeout=timeout) as resp:
            body=resp.read() if method=='GET' else b''
            return resp.status,{k.lower():v for k,v in resp.headers.items()},body,resp.geturl().split('?')[0]
    except urllib.error.HTTPError as e:
        return e.code,{k.lower():v for k,v in e.headers.items()},e.read() if method=='GET' else b'',url

def head_one(item):
    key,url=item
    if key in state['head']: return key,state['head'][key]
    st,h,_,final=req(url,'HEAD')
    rec={'url':url,'final_url':final,'status':st,'content_length':int(h.get('content-length','')) if h.get('content-length','').isdigit() else None,'content_type':h.get('content-type'),'x_linked_size':int(h.get('x-linked-size','')) if h.get('x-linked-size','').isdigit() else None}
    if rec['x_linked_size']: rec['content_length']=rec['x_linked_size']
    return key,rec

def head_many(items):
    todo=[x for x in items if x[0] not in state['head']]
    with ThreadPoolExecutor(max_workers=8) as ex:
        for fut in as_completed([ex.submit(head_one,x) for x in todo]):
            k,v=fut.result(); state['head'][k]=v
            if len(state['head'])%100==0: save(); print('HEAD',len(state['head']),flush=True)
    save()

def fsd_url(cid): return f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{split[cid]}/{cid}.wav"
ZEN={'BSD35k-CS':'https://zenodo.org/records/19187100/files/audio.zip?download=1','BSD10k':'https://zenodo.org/records/17233905/files/audio.zip?download=1'}
ZEN_SIZE={'BSD35k-CS':35091942026,'BSD10k':7899576911}

# ESC mapping metadata GET (HEAD first)
esc_csv_url='https://raw.githubusercontent.com/karolpiczak/ESC-50/master/meta/esc50.csv'
head_many([('esc50-csv',esc_csv_url)]+[(f'zenodo:{s}',u) for s,u in ZEN.items()])
if state['head']['esc50-csv']['status']!=200: raise SystemExit('STOP esc csv HEAD')
esc_path=HERE/'esc50.csv'
if not esc_path.exists():
    st,h,body,_=req(esc_csv_url,'GET'); assert st==200
    esc_path.write_bytes(body); state['bytes_get']+=len(body); event(f'GET esc50.csv {len(body)} cumulative={state["bytes_get"]}')
esc={}
for r in csv.DictReader(io.StringIO(esc_path.read_text())):
    # filename fold-src-take-target.wav ; src is freesound id
    parts=r['filename'][:-4].split('-')
    if len(parts)>=4: esc[parts[1]]=r['filename']

# initial records
capped=plan['capped']; reserve=plan['reserve']
controls={}
for tex,v in plan['controls'].items():
    q=[r for r in v['fallback_queue'] if r['licence_exact_cc0_ccby']]
    controls[tex]=q
burned_missing=[r for r in plan['burned'] if r['acquisition_needed_missing']]

def item_url(r):
    if r['source']=='FSD50K': return fsd_url(str(r['clip_id']))
    return ZEN[r['source']]  # archive HEAD; member verified via CD
def head_items(records,prefix):
    out=[]
    for r in records:
        if r['source']=='FSD50K': out.append((f"{prefix}:{r['source']}:{r['clip_id']}",fsd_url(str(r['clip_id']))))
    return out

# HEAD capped FSD + first control candidates (queue until enough HEAD-pass later; HEAD 64/texture max initially) + burned
head_many(head_items(capped,'capped'))
for tex,q in controls.items(): head_many(head_items(q[:80],f'control:{tex}'))
burned_items=[]
for r in burned_missing:
    cid=str(r['clip_id'])
    if cid in info: burned_items.append((f'burned:{cid}',fsd_url(cid)))
    elif cid in esc: burned_items.append((f'burned:{cid}',f"https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{esc[cid]}"))
    else: event(f'STOP burned missing no route {cid}'); raise SystemExit(2)
head_many(burned_items)
event(f"HEAD phase done records={len(state['head'])}")

# BSD central directories via range GET
def range_get(url,start,end,key):
    if key in state['get']:
        p=HERE/state['get'][key]['path']; return p.read_bytes()
    st,h,body,final=req(url,'GET',{'Range':f'bytes={start}-{end}'},timeout=180)
    if st!=206 or len(body)!=end-start+1:
        event(f'STOP range {key} status={st} len={len(body)} expected={end-start+1}'); raise SystemExit(2)
    if state['bytes_get']+len(body)>BYTE_CAP: raise SystemExit('STOP byte cap CD')
    p=HERE/'ranges'; p.mkdir(exist_ok=True); f=p/(key.replace(':','_')+'.bin'); f.write_bytes(body)
    state['bytes_get']+=len(body); state['get'][key]={'path':str(f.relative_to(HERE)),'bytes':len(body),'status':st,'content_range':h.get('content-range')}
    save(); return body

bsd_members={}
for src,url in ZEN.items():
    size=ZEN_SIZE[src]; tail=range_get(url,size-65557,size-1,f'cd-tail:{src}')
    # find EOCD / zip64
    pos=tail.rfind(b'PK\x05\x06')
    if pos<0: raise SystemExit(f'STOP no EOCD {src}')
    eocd=tail[pos:pos+22]; _,_,_,_,entries,cd_size,cd_off,comment=struct.unpack('<IHHHHIIH',eocd)
    if entries==0xffff or cd_size==0xffffffff or cd_off==0xffffffff:
        # zip64 locator before EOCD
        loc=tail.rfind(b'PK\x06\x07',0,pos)
        if loc<0: raise SystemExit('STOP zip64 locator')
        z64_off=struct.unpack('<Q',tail[loc+8:loc+16])[0]
        z64=range_get(url,z64_off,z64_off+55,f'cd-z64:{src}')
        entries,cd_size,cd_off=struct.unpack('<QQQ',z64[24:48])[0],struct.unpack('<Q',z64[40:48])[0],struct.unpack('<Q',z64[32:40])[0]
        # correct fields: entries total at 32? parse below robustly
        entries=struct.unpack('<Q',z64[32:40])[0]; cd_size=struct.unpack('<Q',z64[40:48])[0]; cd_off=struct.unpack('<Q',z64[48:56])[0]
    event(f'{src} CD entries={entries} size={cd_size} off={cd_off}')
    cd=range_get(url,cd_off,cd_off+cd_size-1,f'cd:{src}')
    members={}; i=0
    while i+46<=len(cd):
        if cd[i:i+4]!=b'PK\x01\x02': break
        fields=struct.unpack('<IHHHHHHIIIHHHHHII',cd[i:i+46])
        method,comp,uncomp=fields[4],fields[8],fields[9]
        nlen,elen,clen=fields[10],fields[11],fields[12]; lho=fields[16]
        name=cd[i+46:i+46+nlen].decode('utf-8','replace')
        extra=cd[i+46+nlen:i+46+nlen+elen]
        # zip64 extra
        j=0
        while j+4<=len(extra):
            tag,sz=struct.unpack('<HH',extra[j:j+4]); data=extra[j+4:j+4+sz]
            if tag==1:
                off=0
                if uncomp==0xffffffff: uncomp=struct.unpack('<Q',data[off:off+8])[0]; off+=8
                if comp==0xffffffff: comp=struct.unpack('<Q',data[off:off+8])[0]; off+=8
                if lho==0xffffffff: lho=struct.unpack('<Q',data[off:off+8])[0]
            j+=4+sz
        members[name]={'method':method,'compressed':comp,'uncompressed':uncomp,'local_offset':lho,'crc':fields[7]}
        i+=46+nlen+elen+clen
    bsd_members[src]=members
    event(f'{src} members parsed={len(members)} sample={list(members)[:3]}')
(HERE/'bsd-members.json').write_text(json.dumps({s:{k:v for k,v in m.items() if any(k.endswith('/'+str(r['clip_id'])+'.wav') or k==str(r['clip_id'])+'.wav' for r in capped+sum(controls.values(),[]))} for s,m in bsd_members.items()},indent=1))

def member_for(src,cid):
    m=bsd_members[src]
    for name in (f'audio/{cid}.wav',f'{cid}.wav'):
        if name in m: return name,m[name]
    hits=[(k,v) for k,v in m.items() if k.endswith('/'+str(cid)+'.wav')]
    return hits[0] if len(hits)==1 else (None,None)

# verify HEAD / member sizes initial
failures=[]
for r in capped:
    if r['source']=='FSD50K':
        h=state['head'][f"capped:FSD50K:{r['clip_id']}"]
        if h['status']!=200 or not h['content_length'] or h['content_length']>PER_FILE: failures.append((r['clip_id'],r['stratum'],h))
    else:
        name,m=member_for(r['source'],r['clip_id'])
        if not m or m['compressed']>PER_FILE: failures.append((r['clip_id'],r['stratum'],name,m))
event(f'initial HEAD/member failures={len(failures)} {[(f[0],f[1]) for f in failures[:20]]}')
# oversize capped failures backfilled later; non-200 route failures stop
route_fail=[f for f in failures if not (isinstance(f[2],dict) and f[2].get('status')==200)]
if route_fail: event(f'STOP route HEAD failures {route_fail[:20]}'); raise SystemExit(2)

def download_record(r,bucket):
    cid=str(r['clip_id']); src=r['source']; key=f'{bucket}:{src}:{cid}'
    out=AUDIO/f'{src}_{cid}.wav'
    if out.exists() and out.stat().st_size>1000:
        return out,0
    if src=='FSD50K':
        url=fsd_url(cid); st,h,body,_=req(url,'GET',timeout=180)
        if st!=200: raise RuntimeError(f'GET {key} {st}')
    else:
        name,m=member_for(src,cid)
        if not m: raise RuntimeError(f'no member {key}')
        # local header 30 + name/extra unknown: range header first
        hdr=range_get(ZEN[src],m['local_offset'],m['local_offset']+29,f'member-hdr:{src}:{cid}')
        if hdr[:4]!=b'PK\x03\x04': raise RuntimeError('bad local header')
        nlen,elen=struct.unpack('<HH',hdr[26:30]); data_off=m['local_offset']+30+nlen+elen
        comp=range_get(ZEN[src],data_off,data_off+m['compressed']-1,f'member:{src}:{cid}')
        body=comp if m['method']==0 else zlib.decompress(comp,-15)
        if len(body)!=m['uncompressed'] or (zlib.crc32(body)&0xffffffff)!=m['crc']: raise RuntimeError(f'member CRC/size {key}')
        out.write_bytes(body); return out,0
    if state['bytes_get']+len(body)>BYTE_CAP: raise RuntimeError('byte cap')
    out.write_bytes(body); state['bytes_get']+=len(body); state['get'][key]={'path':str(out.relative_to(HERE)),'bytes':len(body),'status':st}; save()
    return out,len(body)

def download_many(records,bucket):
    # scarcest order preserved in records; parallel within
    errs=[]
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs={ex.submit(download_record,r,bucket):r for r in records}
        done=0
        for fut in as_completed(futs):
            r=futs[fut]
            try: fut.result(); done+=1
            except Exception as e: errs.append((str(r['clip_id']),r['stratum'],str(e)))
            if done%100==0: print(bucket,done,'bytes',state['bytes_get'],flush=True)
    save(); return errs

# GET scarcest-first strata sequentially
oversize={str(f[0]) for f in failures}
for stratum in pf.SCARCEST_ORDER:
    recs=[r for r in capped if r['stratum']==stratum and str(r['clip_id']) not in oversize]
    errs=download_many(recs,'capped'); event(f'GET capped {stratum} n={len(recs)} errs={errs[:10]} cumulative={state["bytes_get"]}')
    if errs: raise SystemExit(2)
# burned
for r in burned_missing:
    cid=str(r['clip_id']); out=AUDIO/f'burned_{cid}.wav'
    if out.exists(): continue
    url=fsd_url(cid) if cid in info else f"https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{esc[cid]}"
    st,h,body,_=req(url,'GET',timeout=180)
    if st!=200: event(f'STOP burned GET {cid} {st}'); raise SystemExit(2)
    if state['bytes_get']+len(body)>BYTE_CAP: raise SystemExit('STOP byte cap burned')
    out.write_bytes(body); state['bytes_get']+=len(body); state['get'][f'burned:{cid}']={'path':str(out.relative_to(HERE)),'bytes':len(body)}
save(); event(f'GET burned missing done cumulative={state["bytes_get"]}')
print('ACQUIRE_STAGE1_DONE bytes',state['bytes_get'])

#!/usr/bin/env python3
"""Integrated acquisition-scope recount v5 (W6/D3). Metadata only.

Counts ALL-passing acquisition scope per stratum under v5 frozen
screens (pool_freeze.screen_metadata: Tier-A, burned 115/75, licence
exact 9, stemmed globals, voice child/privacy, pad gaps), with
combined-pad claiming first in scarcest order and duplicate clip_id
across strata quarantined (both/all copies excluded, counted).
Duration/session/fingerprint/privacy-content/texture NOT ESTABLISHED
metadata-only: counts are the acquisition upper bound the owner
authorizes against, never pool-freeze minima proof.
Bytes: actual download bytes NOT ESTABLISHED (no size/duration
field). Planning cap per clip = 30 s x 44100 Hz x stereo x 16-bit
= 5,292,000 B; acquisition must HEAD/size-check each file and STOP
before cumulative bytes exceed the authorized cap. Decoded planning
= 30 s mono 16 kHz 16-bit = 960,000 B/clip.
Licence false-exclusions (D3): Tier-A+burned-passing candidates whose
licence is CC0/CC-BY-like but not an exact pinned string, counted.
No network, no audio, no seed/draw/training.
"""
import collections, csv, hashlib, importlib.util, io, json, pathlib, re, zipfile
HERE=pathlib.Path(__file__).parent; TM=HERE.parent; BG=TM.parent; SYM=BG.parent
spec=importlib.util.spec_from_file_location("pf",TM/"frozen_scripts/pool_freeze.py")
pf=importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)
def sha(b): return hashlib.sha256(b).hexdigest()
burned=json.loads((BG/"pre-seed/burned-registry.json").read_text())
RAW=SYM/"world-rules/real-bark/metadata-probe/raw"
mz=zipfile.ZipFile(RAW/"FSD50K.metadata.zip"); gz=zipfile.ZipFile(RAW/"FSD50K.ground_truth.zip")
info={}
for fn in ["dev_clips_info_FSD50K.json","eval_clips_info_FSD50K.json"]:
    info.update(json.loads(mz.read("FSD50K.metadata/"+fn)))
labels={}
for fn in ["dev.csv","eval.csv"]:
    for row in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[row["fname"]]=sorted(set(row["labels"].split(",")))
esc_up=sorted({info[e]["uploader"] for e in burned["esc50_ids"] if e in info})
BURN_IDS=set(burned["freesound_burned_ids"])
BURN_UP=set(burned["burned_uploaders_real_bark"])|set(esc_up)
assert len(BURN_IDS)==115 and len(BURN_UP)==75
def rec(cid,up,stratum,lic,source,title,tags,desc,labs,fam):
    return {"clip_id":str(cid),"uploader":up,"stratum":stratum,"licence":lic,
            "duration_s":None,"source":source,"title":title,"tags":tags,
            "description":desc,"labels":labs,"family":fam}
candidates={s:[] for s in pf.SCARCEST_ORDER}
# 7 FSD50K strata: Tier-A family candidates
for stratum,fams in pf.TIER_A.items():
    for fid,r in info.items():
        labs=labels.get(fid,[]); ls=set(labs)
        for fam,(req,allowed) in fams.items():
            if req<=ls<=allowed:
                candidates[stratum].append(rec(fid,r["uploader"],stratum,
                    r["license"],"FSD50K",r["title"],r["tags"],
                    r["description"],labs,fam)); break
# Pad combined: FSD50K + BSD35k-CS + BSD10k tag-token families
def tag_tokens(tags):
    t=set()
    for x in tags:
        x=x.strip().lower()
        if x: t.add(x); t.update(re.findall(r"[a-z0-9]+",x))
    return t
pad_rows=[]
for fid,r in info.items():
    pad_rows.append(("FSD50K",fid,r["uploader"],r["license"],r["title"],
                     r["tags"],r["description"],labels.get(fid,[])))
def load_bsd(zname,csvname,source,md5):
    p=TM/"pad-probe/raw"/zname
    assert hashlib.md5(p.read_bytes()).hexdigest()==md5
    z=zipfile.ZipFile(p)
    for r in csv.DictReader(io.StringIO(z.read(csvname).decode("utf-8","replace"))):
        pad_rows.append((source,r["sound_id"],r["uploader"],r["license"],
            r["title"],[t.strip() for t in r["tags"].split(",") if t.strip()],
            r.get("description","") or "",[r["class"]]))
load_bsd("bsd35k-cs-metadata.zip","metadata/BSD35k-CS_metadata.csv","BSD35k-CS","9876254ce2ed845691a9a76efe13fe5a")
load_bsd("bsd10k-metadata.zip","metadata/BSD10k_metadata.csv","BSD10k","7569ecaae70e0ec5eb05c1b59196eef3")
for source,cid,up,lic,title,tags,desc,labs in pad_rows:
    toks=tag_tokens(tags)
    for fam,(fset,sset) in pf.PAD_FAMILIES.items():
        if toks&fset and toks&sset:
            candidates["sustained_tonal_bed_pad"].append(rec(cid,up,
                "sustained_tonal_bed_pad",lic,source,title,tags,desc,labs,fam))
            break
# Screen, licence false-exclusion count, dedupe same stratum+id
screened={}; reasons_all={}
for stratum in pf.SCARCEST_ORDER:
    seen={}; reasons=collections.Counter(); false_lic=0
    for r in candidates[stratum]:
        if r["clip_id"] in seen:
            reasons["duplicate-same-stratum-source-dedupe"]+=1; continue
        seen[r["clip_id"]]=r
        ok,reason=pf.screen_metadata(r,BURN_IDS,BURN_UP)
        if ok: reasons["pass"]+=1
        else:
            reasons[reason]+=1
            if reason=="licence not exact CC0/CC-BY" and (
                "publicdomain/zero" in r["licence"] or "/licenses/by/" in r["licence"]
                or r["licence"].lower().startswith(("cc0","cc by","cc-by"))):
                false_lic+=1
    screened[stratum]=[r for r in seen.values()
                       if pf.screen_metadata(r,BURN_IDS,BURN_UP)[0]]
    reasons_all[stratum]={"candidates":len(candidates[stratum]),
        "unique_candidates":len(seen),
        "reasons":dict(sorted(reasons.items())),
        "licence_false_exclusions_cc_like_not_exact":false_lic}
    assert reasons["pass"]==len(screened[stratum])
# Duplicate clip_id across strata: quarantine all copies (W2)
id_strata=collections.defaultdict(set)
for s,rs in screened.items():
    for r in rs: id_strata[r["clip_id"]].add(s)
dup_ids={i for i,ss in id_strata.items() if len(ss)>1}
for s in screened:
    screened[s]=[r for r in screened[s] if r["clip_id"] not in dup_ids]
# Cross-strata allocation scarcest-first (pad claims first)
alloc=pf.allocate_cross_strata([r for rs in screened.values() for r in rs])
def partition_cap2(rs):
    caps=[min(c,2) for c in collections.Counter(r["uploader"] for r in rs).values()]
    states={(0,0,0)}
    for cap in caps:
        new=set(states)
        for a,b,c in states:
            new.add((min(20,a+cap),b,c)); new.add((a,min(20,b+cap),c))
            new.add((a,b,min(1,c+cap)))
        states=new
    return (20,20,1) in states
PLAN_BYTES=30*44100*2*2; DECODED_BYTES=30*16000*2
strata={}
for s in pf.SCARCEST_ORDER:
    rs=alloc[s]; ups=collections.Counter(r["uploader"] for r in rs)
    capped2=sum(min(c,2) for c in ups.values())
    strata[s]={"clips":len(rs),"uploaders":len(ups),
        "capped2_selectable":capped2,
        "capped5_selectable":sum(min(c,5) for c in ups.values()),
        "partition_A20_B20_cal1_cap2":partition_cap2(rs),
        "meets_v5_minima_41cap2_21uploaders":capped2>=41 and len(ups)>=21,
        "sources":dict(sorted(collections.Counter(r["source"] for r in rs).items())),
        "licences":dict(sorted(collections.Counter(r["licence"] for r in rs).items())),
        "planning_download_cap_bytes":len(rs)*PLAN_BYTES,
        "planning_decoded_bytes":len(rs)*DECODED_BYTES,
        "eligible_ids_sha256":sha("\n".join(sorted(r["source"]+":"+r["clip_id"] for r in rs)).encode())}
total_clips=sum(v["clips"] for v in strata.values())
result={"schema":"tinytunes-texture-acquisition-scope-v5","date":"2026-12-17",
 "scope":"metadata only; ALL-passing acquisition upper bound under v5 frozen screens; no audio/seed/draw/training",
 "screens":"pool_freeze.screen_metadata v5 (Tier-A, burned 115/75, licence exact 9, stemmed globals, voice child/privacy, pad gaps); duration/session/fingerprint/privacy-content/texture NOT ESTABLISHED",
 "duplicate_clip_ids_across_strata_quarantined":len(dup_ids),
 "screen_reasons":reasons_all,"strata":strata,
 "total_clips":total_clips,
 "total_planning_download_cap_bytes":total_clips*PLAN_BYTES,
 "total_planning_decoded_bytes":total_clips*DECODED_BYTES,
 "planning_bytes_per_clip":{"download_cap_30s_44100_stereo16":PLAN_BYTES,
   "decoded_30s_mono16k16":DECODED_BYTES},
 "route":"FSD50K per-file via HF mirror of Zenodo FSD50K; BSD pad per-Freesound-ID only, never whole 35.1GB audio.zip, direct block STOP; HEAD/size-check each file, cumulative authorized byte cap STOP",
 "bounds":["actual download bytes NOT ESTABLISHED metadata-only",
   "counts upper bound before duration/session/fingerprint/privacy/texture audio screens",
   "ALL-passing scope is thousands of clips: acquisition authorization must state byte cap + route, or owner re-cards a deterministic pool cap under amended hash"]}
text=json.dumps(result,indent=1,sort_keys=True,ensure_ascii=False)+"\n"
(HERE/"counts.json").write_text(text,encoding="utf-8")
lines=["# Acquisition scope recount v5 (W6) — counted, metadata only","",
 f"Total ALL-passing upper bound: **{total_clips} clips**, planning download cap "
 f"**{total_clips*PLAN_BYTES/1e9:.2f} GB** (30 s 44.1 kHz stereo16/clip), decoded "
 f"{total_clips*DECODED_BYTES/1e9:.2f} GB. Actual bytes NOT ESTABLISHED; HEAD/size-check + cumulative cap STOP at acquisition.","",
 "| Stratum | Clips | Uploaders | Cap2 selectable | Partition cap2 | Sources |",
 "|---|---:|---:|---:|---|---|"]
for s in pf.SCARCEST_ORDER:
    v=strata[s]; lines.append(f"| {s} | {v['clips']} | {v['uploaders']} | {v['capped2_selectable']} | {v['partition_A20_B20_cal1_cap2']} | {v['sources']} |")
lines+=["",f"Duplicate clip IDs across strata quarantined: {len(dup_ids)}.",
 "Licence false-exclusions (CC-like not exact, D3): "+
 ", ".join(f"{s}={reasons_all[s]['licence_false_exclusions_cc_like_not_exact']}" for s in pf.SCARCEST_ORDER)+".",
 "Route: FSD50K per-file HF mirror; BSD pad per-ID only, never whole archive; direct block STOP.",
 "Bound: ALL-passing scope is thousands of clips. Acquisition authorization must state byte cap/route, or owner re-cards deterministic pool cap under amended hash. No audio/seed/draw in this recount."]
(HERE/"REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print(total_clips, {s:(v["clips"],v["uploaders"],v["capped2_selectable"],v["partition_A20_B20_cal1_cap2"]) for s,v in strata.items()})
print("dup",len(dup_ids),"sha",sha(text.encode()))

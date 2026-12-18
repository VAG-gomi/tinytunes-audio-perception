"""FIX3 stage4: generate+score holdout ONCE (seed99), retain features/params, parity same samples."""
import hashlib, json, sys
from multiprocessing import Pool
from pathlib import Path
H=Path.home(); ROOT=H/"workspace/tinytunes-audio-perception"
CB=H/"workspace/tinytunes-blind-test/corpus-blind"; HERE=CB/"fix3"
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(CB/"fix2")); sys.path.insert(0,str(HERE))
import importlib.util
_spec=importlib.util.spec_from_file_location("fix3_probe",HERE/"stage1_probe.py")
probe=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(probe)
probe.HALF="holdout"
from ministries.measure import naming_features
from ministries.naming import name_from_features, _compete

def one(job):
    fam,slot=job; exclusions=[]
    for draw_index in (0,1):
        rng,digest=probe.slot_rng(fam["family"],slot["slot"],draw_index)
        mech=probe.draw_mech(rng,slot)
        samples=probe.synth(fam["family"],rng,slot["duration_sec"],slot["shape"],mech,slot["stratum"])
        fail=probe.technical_failure(samples)
        if fail is None: break
        exclusions.append({"draw_index":draw_index,"criterion":fail})
    else:
        return {"family":fam["family"],"slot":slot["slot"],"shape":slot["shape"],"stratum":slot["stratum"],
                "duration_sec":slot["duration_sec"],"mechanism_value":mech,"seed_digest":digest,
                "exclusions":exclusions,"technical_miss":True,"expected":fam["expected_labels_by_shape"][slot["shape"]],
                "ok":False,"name":None,"confidence":0.60},None
    feats=naming_features(samples); named=name_from_features(feats)
    win,ws,run,rs,margin=_compete(feats)
    row={"family":fam["family"],"slot":slot["slot"],"shape":slot["shape"],"stratum":slot["stratum"],
         "duration_sec":slot["duration_sec"],"mechanism_dimension":fam["mechanism_dimension"],
         "mechanism_value":round(mech,6),"seed_digest":digest,"draw_index":draw_index,
         "exclusions":exclusions,"technical_miss":False,
         "expected":fam["expected_labels_by_shape"][slot["shape"]],
         "name":named["name"],"ok":named["name"] in fam["expected_labels_by_shape"][slot["shape"]],
         "confidence":named["confidence"]["confidence"],"evidence":named["evidence"],
         "basis":named["confidence"]["basis"],
         "winner_route":win,"winner_score":ws,"runner_route":run,"runner_score":rs,"margin":margin,
         "features":feats}
    return row,samples

if __name__=="__main__":
    out_path=HERE/"stage4-holdout-results.json"
    if out_path.exists():
        print("REFUSE: holdout already scored"); raise SystemExit(2)
    jobs=[(fam,slot) for fam in probe.MANIFEST["families"] for slot in fam["holdout_slots"]]
    assert len(jobs)==48
    with Pool(4) as pool: pairs=pool.map(one,jobs)
    rows=[r for r,_ in pairs]
    drawn=[{k:r.get(k) for k in ("family","slot","shape","stratum","duration_sec","mechanism_value","seed_digest","draw_index","exclusions")} for r in rows]
    dh=hashlib.sha256(json.dumps(drawn,sort_keys=True).encode()).hexdigest()
    # parity on same scored samples (retained artefacts = rows+params hashed)
    import parity_check as pc
    items=[(f"holdout/{r['family']}/{r['slot']}",s) for r,s in pairs if s is not None]
    parity=pc.run_set("holdout",items,workers=4)
    result={"seed":99,"half":"holdout","manifest_sha256":hashlib.sha256(probe.MANIFEST_BYTES).hexdigest(),
            "drawn_parameters_sha256":dh,"drawn_parameters":drawn,"rows":rows,"parity":parity}
    out_path.write_text(json.dumps(result,indent=1,sort_keys=True))
    print("holdout",sum(r["ok"] for r in rows),"/48 params",dh)
    print("file sha256",hashlib.sha256(out_path.read_bytes()).hexdigest())
    for r in rows:
        if not r["ok"]: print("MISS",r["family"],r["shape"],r["stratum"],r["mechanism_value"],"->",r["name"],r["confidence"])

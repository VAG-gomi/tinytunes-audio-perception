"""FIX3 bar17 parity sweep/old96/burned+pilot; holdout added stage4."""
import json, sys
from pathlib import Path
H=Path.home(); ROOT=H/"workspace/tinytunes-audio-perception"
CB=H/"workspace/tinytunes-blind-test/corpus-blind"; HERE=CB/"fix3"
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(CB/"fix2")); sys.path.insert(0,str(HERE))
import parity_check as pc
import importlib.util
_spec=importlib.util.spec_from_file_location("fix3_probe",HERE/"stage1_probe.py")
probe=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(probe)

def sweep_items():
    items=[]
    for fam in probe.MANIFEST["families"]:
        for slot in fam["sweep_slots"]:
            rng,digest=probe.slot_rng(fam["family"],slot["slot"],0)
            mech=probe.draw_mech(rng,slot)
            samples=probe.synth(fam["family"],rng,slot["duration_sec"],slot["shape"],mech,slot["stratum"])
            items.append((f"sweep/{fam['family']}/{slot['slot']}",samples))
    return items

if __name__=="__main__":
    which=sys.argv[1:] or ["sweep"]
    allr={}
    if "sweep" in which: allr["sweep"]=pc.run_set("sweep",sweep_items(),workers=4)
    if "old96" in which:
        sys.path.insert(0,str(ROOT/"research/tools"))
        from naming_route_fixtures import FAMILIES
        items=[(f"old96/{fam}/{v}",("old96",idx,v)) for idx,(fam,_f) in enumerate(FAMILIES) for v in range(8)]
        allr["old96"]=pc.run_set("old96",items,workers=4)
    if "burned_pilot" in which:
        from ministries.naming import _decode_mono
        items=[]
        for i in range(1,25):
            items.append((f"burned/clip{i:02d}",_decode_mono(CB/f"run/clip{i:02d}.wav",None)))
        for fn in ("clip_1_0_h73b.wav","clip_2_0_26d1.wav","clip_3_1_suc7.wav","clip_4_2_7wu7.wav","clip_5_0_ij96.mp3","clip_6_1_d5zw.wav"):
            items.append((f"pilot/{fn}",_decode_mono(H/"workspace/user/files"/fn,None)))
        allr["burned_pilot"]=pc.run_set("burned_pilot",items,workers=4)
    caps=sorted({c for rs in allr.values() for r in rs for c in r["caps"]})
    print("caps fired whole-file:",caps)
    out=HERE/"parity-results.json"; out.write_text(json.dumps(allr,indent=1)); print("wrote",out)

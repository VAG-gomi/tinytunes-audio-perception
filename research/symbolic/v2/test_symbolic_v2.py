import json
from symbolic_v2 import score_stories, GRAM
def A(**kw):
    base={a:{"strength":0.0,"support":0.5,"uncertainty":0.3} for g in GRAM.values() for a in g["required"]+g["permitted"]+g["forbidden"]}
    for k,v in kw.items(): base[k]["strength"]=v
    return base
def test_layered_needs_independence():
    r=score_stories(A(pitched_body=1,continuous_bed=1,envelope_coherence_single=1))
    assert "layered" in r["forbidden_stories"]
def test_voice_forbidden_by_cycle():
    r=score_stories(A(pitched_body=1,formant_movement=0,phrase_structure=0,cycle_stability_high=1,sustain_excitation=1))
    assert "voice-like" in r["forbidden_stories"] and r["label"]=="machine-cycle"
def test_specificity_broad_atom_low_credit():
    r=score_stories(A(event_train=1))
    assert r["stories"]["percussive"]["credit"]<0.12
if __name__=="__main__":
    test_layered_needs_independence(); test_voice_forbidden_by_cycle(); test_specificity_broad_atom_low_credit(); print("3 tests pass")

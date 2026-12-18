"""Disjoint calibration audit for NEW measurements (formant L4, independence L8).
Material constructed here, parameters disjoint from sweep families/ranges;
anchors are manifest anchors, not fitted here. Run BEFORE sweep generation.
"""
import numpy as np, json, hashlib
from generator import harmonic, filtered_noise, env_phrase, hits, room_tone, norm_peak, SR
from measurements import atoms
def build():
    rng=np.random.default_rng(20261215); dur=8; t=np.arange(dur*SR)/SR; cases=[]
    e=env_phrase(t,rng,(1.0,1.6),(0.3,0.5))
    cases.append(("moving_formant_voice",norm_peak(harmonic(t,175,formant=1000,formant_exc=1.45,breath=0.1,rng=rng)*e)))
    cases.append(("static_formant_hum",norm_peak(harmonic(t,140,formant=800,formant_exc=1.0,rng=rng))))
    cases.append(("single_bark_like",norm_peak(harmonic(t,420,formant=1200,formant_exc=1.03,breath=0.15,rng=rng)*env_phrase(t,rng,(0.35,0.45),(0.6,0.9)))))
    voice=harmonic(t,190,formant=950,formant_exc=1.4,breath=0.1,rng=rng)*e
    bed=filtered_noise(t,rng,1600,1.3)*0.18
    cases.append(("voice_plus_independent_bed",norm_peak(voice)+bed))
    a=hits(t,rng,1.7,decay=0.3,f0=180,jitter=0.08); b=hits(t,rng,2.6,decay=0.28,f0=310,jitter=0.08)
    cases.append(("two_independent_trains",norm_peak(a+0.85*b)))
    cases.append(("single_bass_repeater",norm_peak(hits(t,rng,2.0,decay=0.22,f0=75,jitter=0.02)+0.35*harmonic(t,75,nh=6,rng=rng))))
    return cases
def run():
    rows=[]
    for name,x in build():
        A,f,raw=atoms(x)
        rows.append({"case":name,"formant_movement":A["formant_movement"]["strength"],
                     "independence":A["independence_evidence"]["strength"],
                     "coherence_single":A["envelope_coherence_single"]["strength"],
                     "cycle_stability":A["cycle_stability_high"]["strength"],"raw":raw})
    checks={
      "formant_moving_gt_static": rows[0]["formant_movement"]>rows[1]["formant_movement"],
      "independence_layered_gt_single_bark": rows[3]["independence"]>rows[2]["independence"],
      "independence_two_trains_gt_bass_single": rows[4]["independence"]>rows[5]["independence"],
    }
    out={"material":"disjoint synthetic calibration, seed 20261215, not sweep/holdout/burned",
         "rows":rows,"checks":checks,"all_checks_pass":all(checks.values())}
    with open("calibration-results.json","w") as fh: json.dump(out,fh,indent=1)
    print(json.dumps(out,indent=1))
    return out
if __name__=="__main__": run()

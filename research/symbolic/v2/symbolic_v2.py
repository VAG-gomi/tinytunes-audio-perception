"""Story scoring: specificity credit, strain, complexity, residue (M1-M4)."""
import json, math, os
MAN=json.load(open(os.path.join(os.path.dirname(__file__),"MANIFEST.json")))
GRAM=MAN["story_grammar"]; SPEC={k:v["specificity_weight"] for k,v in MAN["specificity_weights"].items()}
COST=MAN["complexity_costs"]
COMPLEXITY={"layered":COST["per_source_beyond_first"]+COST["per_layer_beyond_bed"],
            "mixed-unknown":0.0}
def score_stories(A):
    total=sum(SPEC[a]*A[a]["strength"] for a in SPEC if a in A)
    out={}
    for story,g in GRAM.items():
        if story=="mixed-unknown": continue
        admitted=set(g["required"]+g["permitted"])
        credit=sum(SPEC[a]*A[a]["strength"] for a in admitted if a in A)
        req_missing=sum(SPEC[a]*(1-A[a]["strength"]) for a in g["required"] if a in A)
        forb=sum(SPEC[a]*A[a]["strength"] for a in g["forbidden"] if a in A)
        strain=req_missing+1.5*forb
        unexplained=sum(SPEC[a]*A[a]["strength"] for a in SPEC if a in A and a not in admitted)
        residue=(unexplained+forb)/(total+1e-9)
        complexity=COMPLEXITY.get(story,0.0)
        coverage=1.0  # all grammar atoms measured; SPACE unknown never spent
        forbidden=any(A[a]["strength"]>=0.60 for a in g["forbidden"] if a in A) or \
                  (g["required"] and sum(A[a]["strength"] for a in g["required"])/len(g["required"])<0.22)
        out[story]={"score":round(credit-strain-complexity,4),"credit":round(credit,4),
                    "strain":round(strain,4),"residue":round(min(1.0,residue),4),
                    "complexity":complexity,"coverage":coverage,"forbidden":bool(forbidden),
                    "forbidden_by":[a for a in g["forbidden"] if a in A and A[a]["strength"]>=0.60]}
    ranked=sorted(out.items(),key=lambda kv:-kv[1]["score"])
    win,ws=ranked[0]; run,rs=ranked[1]
    margin=ws["score"]-rs["score"]
    tied=[win,run] if margin<=0.05 else []
    # anti-retreat: mixed only if winner weak and residue high
    label=win
    if ws["score"]<0.05 and ws["residue"]>0.65: label="mixed-unknown"
    raw_conf=1/(1+math.exp(-(2.2*margin+1.2*(0.6-ws["residue"])-0.8*ws["strain"])))
    if ws["strain"]>MAN["strain_and_confidence_caps"]["law_strain_cap_threshold"] or ws["coverage"]<0.6:
        raw_conf=min(raw_conf,0.74)
    return {"label":label,"tied_set":tied,"runner_up":run,"margin":round(margin,4),
            "residue":ws["residue"] if label!="mixed-unknown" else 1.0,
            "strain":ws["strain"],"raw_confidence":round(raw_conf,4),
            "forbidden_stories":sorted([s for s,v in out.items() if v["forbidden"]]),
            "stories":out}
def residue_for_story(A,story):
    if story not in GRAM or story=="mixed-unknown": return 1.0
    return score_stories(A)["stories"][story]["residue"]

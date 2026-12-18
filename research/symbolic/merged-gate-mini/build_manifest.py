#!/usr/bin/env python3
import hashlib, json, pathlib
HERE=pathlib.Path(__file__).resolve().parent; WS=HERE.parents[1]
def load(p): return json.loads((WS/p).read_text())
def sha(p): return hashlib.sha256((WS/p).read_bytes()).hexdigest()
run9=load("tinytunes-symbolic/displacement/run9/MANIFEST-v5.json")
mini=load("tinytunes-symbolic/shadow-ai/MINI-MANIFEST.json")
assert run9["families"]==mini["families"] and run9["surfaces"]==mini["surfaces"]
m={
 "suite":"tinytunes-merged-gate-mini-bplus-e-f-v1","version":1,"date":"2026-12-16",
 "stage":"MANIFEST ONLY - STOP at hash for owner approval of hash+interpretations, then owner seed; no training/draw/admission/holdout authorized by this file",
 "card":"displacement/run9/GATE-DIAGNOSIS-AND-FIX-CARD.md v2 B+ + E + F owner-confirmed 2026-12-16",
 "card_sha256":sha("tinytunes-symbolic/displacement/run9/GATE-DIAGNOSIS-AND-FIX-CARD.md"),
 "card_stress_sha256":sha("tinytunes-symbolic/displacement/run9/GATE-DIAGNOSIS-AND-FIX-CARD-V2-STRESS-TEST.md"),
 "historical_manifests":{"run9":"66a83b08e5ea828bc3ba10a0da88aaf1ed921f7964e090f7cfe4421fbdb5f064","mini":"baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18",
  "dependency_amendment":"mini run9_dependency amended by card v2 + owner confirm: run9 gate no longer gates channels/training; one merged programme, fresh hash+seed; historical manifests remain records"},
 "seed_provenance_bound":"run9 seed19/mini seed91 Muse-picked by owner delegation, independence weakened; seed19 material known regression only; seed91 never drawn. Fresh seed owner-given recommended.",
 "synthetic_only":True,"proof_state":"tuned-on-known","identity":"forced UNKNOWN","echo":"ineligible everywhere",
 "families":run9["families"],"surfaces":run9["surfaces"],
 "layout":{
  "train":{"cases":2048,"form":"16x4x4x8 sweep ranges; teacher+pair specialists+global-mini arm, known generator truth only"},
  "combiner_calibration":{"cases":1024,"form":"16x4x4x4 sweep ranges disjoint draw",
   "subpartitions":{
    "predicate_half_A":{"cases":256,"form":"16x4x4x1 replicate0"},
    "predicate_half_B":{"cases":256,"form":"16x4x4x1 replicate1"},
    "combiner":{"cases":256,"form":"16x4x4x1 replicate2; combiner+NLL temperature"},
    "conformal":{"cases":256,"form":"16x4x4x1 replicate3; split-conformal calibration"}}},
  "law_pairs":{"cases":384,"form":"6 laws A-F x64 (32 forbidden+32 legal), halves 16+16"},
  "admission":{"cases":512,"form":"16x4x4x2 sweep; half1 256 law/floor story, half2 256 architecture/alpha/channel selection counted"},
  "holdout":{"cases":512,"form":"16x4x4x2 holdout ranges sealed until locks pass, scored once"},
  "ear":{"cases":16,"form":"one/family from holdout sub-seed; owner names own words before narration reveal; UNKNOWN narration <=0.5; hashed before listening; 101%+limiter no EQ"},
  "total_generated_cases":4480,"denominators_never_shrink":True,"excluded_scored_misses":True,
  "durations_sec_by_shape":[6,8,8,10],
  "calibration_self_check_lock":"derive predicates/floor on predicate_half_A, score direction on predicate_half_B >=144/256 (56.25%) else STOP before admission spent",
  "real_bundle_smoke":"known/burned regression cases through pipeline pre-seed; synthetic-only insufficient",
  "balance_probe":"stratified all 16 families; plant validated per family type; monotonicity lock >=80%"},
 "architecture":{
  "order":"jurisdiction -> law veto + distilled defining floor (E) -> pair-mini inside allowed set (B+) -> global calibration -> conformal UNKNOWN (F) -> owner ear; struck cannot resurrect",
  "pair_specialists":[{"pair":i+1,"A":run9["families"][2*i]["name"],"B":run9["families"][2*i+1]["name"],"classes":["A","B","neither"]} for i in range(8)],
  "specialist":"3-way multinomial logistic floor over admitted channels <=32 (mini M-I3 pool/selection carried); MLP hidden<=8 architecture selection on admission half2 frozen rule counted; class weights inverse-frequency frozen; claim iff P(neither)<0.5; false-claim reported; params/specialist <=(32+1)*3 logistic, MLP <=(32*8+8)+(8*3+3)=287",
  "combiner":"logistic stacking over 8x(P(A),P(B),P(neither))+allowed mask on combiner subpartition only; 16-way posterior allowed only; one global NLL temperature; confidence cap 0.55+0.34*coverage max0.89",
  "teacher_distillation_E":"teacher=244/256 comparator recipe logistic body channels retrained train split only, never candidate/names; per family top5 |standardized coef| predicates sign=coef; admission both predicate halves sign consistent AUC>=0.70, common-channel ban, per-surface AUC<0.60 padded/lossy excluded, cap<=4/family worst-half AUC rank tie-at-cutoff disables tied; floor threshold=10th percentile family evidence on predicate halves (interpretation); struck/truth-struck per family",
  "laws_A_F":"mini admission unchanged pooled+split-half bars cap<=4 mirrored-pair slot tie-disable; G gate rule not law; H deferred; echo ineligible; all-laws-fail AND floor<1 predicate >8 families => STOP holdout unspent",
  "conformal_F":"split-conformal nonconformity 1-p_true on conformal subpartition; set {p>=1-qhat}; singleton names, empty/multi UNKNOWN inside caps; alpha grid {0.05,0.10,0.15} smallest alpha admission-half2 UNKNOWN<=12.5% and singleton error<=10%, none=>STOP pre-holdout; exchangeability bound: holdout extrapolation voids guarantee, coverage measured bar only"},
 "admission_locks_STOP_holdout_unspent":["story <144/256 either admission half","bark <8/16 or bass <8/16","padded-codec <40/64","inseparable >=7","balance monotonicity <80% stratified","calibration self-check <144/256","all-laws-fail+floor-empty branch","alpha grid infeasible","candidate direction not shown vs all arms on admission","hunt-fix regression failure"],
 "bars_holdout_512":{**mini["bars_holdout_512"],
  "run9_carried_where_applicable":{k:run9["bars_holdout_512"][k] for k in ["5_balance","6_movement","8_trace","9_cross_surface","12_classical_filter","13_learned_filter","14_connections"]},
  "NEW_conformal_coverage":">=436/512 (85%) truth in set; per-family reported bark/bass named",
  "NEW_singleton_error":"<=12% of named cases",
  "NEW_pair_false_jurisdiction":"<=10% per specialist on holdout neither cases"},
 "ablation_arms_margins":{"pair_mini_only":"+16","global_mini_only":"+16","laws_floor_only":"+16","no_distill":"+8 NEW","no_conformal":"F keep iff candidate singleton error<arm AND story>=arm-16; arm story>=candidate+16 and error<=candidate => F leaves NEW","yamnet_shadow_v1":"+32","rules_only_run9_gate":"+32 weak-evidence bound gate already 48/256","per_law_channel_masking":">=4 worsening else decoration leaves","discordant_pairs":"beside every margin, no rescue"},
 "burned_excluded":{**mini["burned_excluded"],"sets":mini["burned_excluded"]["sets"]+["seed-19 run9 sweep+admission (known, regression only, excluded training/proof)","seed-8 holdout","mini seed91 never drawn - no material"]},
 "runtime_caps":{**mini["runtime_caps"],"basis":"4480 cases estimate <2h machine bundle~0.8s CPU/case+shadow~0.31s/case; caps ceilings exceedance stop-and-report never shrink/drop arms"},
 "failure_attribution":["pair-only~=candidate => veto/conformal decoration","global~=pair => pair jurisdiction unearned simplify","no-distill~=candidate => distillation leaves","no-conformal dominates => F leaves","laws/floor-only~=candidate => mini unearned","candidate>arms bars fail => edges insufficient bound UNKNOWN/add sensors not threshold round","candidate<any arm => interaction defect hunt first","all fail locks => no holdout spend bound mechanism"],
 "rollback":"delete merged-gate-mini/; run9/mini records repo v0.28.2.0 proof tuned-on-known unchanged; workspace only no commit/push/release/APK CORA waits",
 "pass_meaning":"candidate status only; promotion needs bars+owner review disagreement/law-strike/conformal log+owner ruling own words; proof tuned-on-known",
 "code_files":{"programme.py":hashlib.sha256((HERE/"programme.py").read_bytes()).hexdigest()},
 "seed_gate":{"rule":"owner approves hash+interpretations first, then gives ONE seed (owner-given recommended restores independence; delegate again only deviation recorded)","plain_why":"your number after hash so draw cannot suit method; no seed luckier; searching passing seed destroys proof","sub_seeds":"sha256(manifest_sha256||owner_seed||label) labels train,combiner-calibration,law-pairs,admission-half1,admission-half2,holdout,ear,artefact-probes,mini-init"},
 "interpretations_for_owner_approval":[
  "MG-I1 combiner-calibration 1024 subpartition arithmetic: predicate A256+B256+combiner256+conformal256 disjoint (card 512/512 predicate halves cannot also fit combiner/conformal disjointly in 1024; this is conservative disjoint reading)",
  "MG-I2 specialist claim threshold P(neither)<0.5, inverse-frequency class weights, param budgets as frozen",
  "MG-I3 floor threshold 10th percentile family evidence on predicate halves",
  "MG-I4 channel pool/selection mini M-I3 carried <=32, selection admission half2 counted",
  "MG-I5 run9 balance/movement/trace/cross-surface/filter/connection bars carried where applicable exact list in bars; texture margins A/B replaced by ablation arms section (labelled)",
  "MG-I6 programme.py skeleton only: even hash+seed stops implementation-not-authorized; building programme inside manifest needs separate owner authorization after seed (manifest build authorized no implementation beyond skeleton/smoke)",
  "MG-I7 burned registry mechanism carried, registry hash reported at draw; seed19/seed8 named excluded",
  "MG-I8 ear template owner-names-first carried run9/mini"]}
(HERE/"MANIFEST.json").write_text(json.dumps(m,indent=1,sort_keys=True)+"\n")
print(hashlib.sha256((HERE/"MANIFEST.json").read_bytes()).hexdigest())

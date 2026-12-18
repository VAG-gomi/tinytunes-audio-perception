#!/usr/bin/env python3
"""Build world-rules grammar manifest only. No implementation/training/draw.
Deterministic: same inputs -> byte-identical MANIFEST.json.
Families/surfaces/mixtures copied programmatically from story-fix manifest
(seed-11 bands); layout/bars/grammar from WORLD-RULES-GRAMMAR-CARD.md §8
(stress 25/60, M1-M10 amended) + bark/bass card §§8-9 merged sub-parts.
Owner ruling 2026-12-17: grammar-first bridge merged sampling; all bars
must pass, no rescue.
"""
import copy, hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
SYM = ROOT.parent
STORY = SYM / "merged-gate-mini" / "story-fix"
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
story = json.loads((STORY / "MANIFEST.json").read_text())
st = story["story_track"]
families = copy.deepcopy(st["families"]); surfaces = copy.deepcopy(st["surfaces"])
mixtures = copy.deepcopy(st["mixtures"]); holdout_bars = copy.deepcopy(st["holdout_bars"])

# bridge band = midpoint train/admission (bark card 7.1), computed
def bridge(f):
    tr, ad = f["train"], f["admission"]
    if isinstance(tr, list) and isinstance(ad, list):
        return [round((tr[0]+ad[0])/2, 6), round((tr[1]+ad[1])/2, 6)]
    return "bound/interpolation family: bridge = admission band declared (family 10) or A/B string midpoint per generator recipe frozen at implementation freeze"
for f in families: f["bridge_band"] = bridge(f)

manifest = {
 "suite": "tinytunes-world-rules-grammar-bark-bass",
 "version": "v2-ear-law-amendment-manifest-only",
 "date": "2026-12-17",
 "stage": "manifest-only-stop-at-hash",
 "method": "Modder twin: v4 governs safety/task-card/verification; v5 crucible shadow (sealed journal, kill criteria, conversion log, correction carry). V5 alone not proven default (trial 0/8 better, overhead median +45.5%).",
 "card": "../WORLD-RULES-GRAMMAR-CARD.md", "card_sha256": sha(SYM/"WORLD-RULES-GRAMMAR-CARD.md"),
 "stress_test": "../WORLD-RULES-GRAMMAR-CARD-STRESS-TEST.md",
 "stress_test_sha256": sha(SYM/"WORLD-RULES-GRAMMAR-CARD-STRESS-TEST.md"),
 "stress_verdict": "25/60 CONFIRM WITH EXACT AMENDMENTS; M1-M10 amended in card §8 which supersedes §3-§7 in conflict",
 "ear_law_stress_test": "EAR-LAW-AMENDMENT-STRESS-TEST.md",
 "ear_law_stress_sha256": sha(ROOT/"EAR-LAW-AMENDMENT-STRESS-TEST.md"),
 "ear_law_stress_verdict": "24/60 DO NOT CONFIRM AS DRAFTED; M1-M10 amended into this manifest (see stress file dispositions)",
 "audit": "../DECISION-MISTAKE-AUDIT.md", "audit_sha256": sha(SYM/"DECISION-MISTAKE-AUDIT.md"),
 "bark_bass_card": "../merged-gate-mini/story-fix/BARK-BASS-DIAGNOSIS-CARD.md",
 "bark_bass_card_sha256": sha(STORY/"BARK-BASS-DIAGNOSIS-CARD.md"),
 "source_manifest": "../merged-gate-mini/story-fix/MANIFEST.json",
 "source_manifest_sha256": sha(STORY/"MANIFEST.json"),
 "owner_rulings": {
  "grammar_first": "grammar-first, bridge merged sampling (2026-12-17); re-rules bark/bass D1 A+B+C+D and D2 cap-mass<=0.25 kept as symptom alarm, D3 was pending; cost: three stress passes + two amendments demoted to sampling/calibration sub-parts",
  "all_bars_must_pass": "all bars must pass, no rescue, no averaging, no arm switching (2026-12-17)",
  "confirm": "confirm card, build manifest only, stop at hash + seed",
  "floor_fail": "floor fail = overall NOT PASS stands; weak floor placeholder governs non-grammar families only",
  "cap_mass": "cap-mass <=0.25 kept, no lowering; lower cap backwards named; more UNKNOWN repeats seed-11 failed trade, rejected",
  "universality_ear_law": "for universality it is every time verification before and after ear test (2026-12-17); amend manifest ear before+after every time; all bars must pass stands; old hash ddc60f03 superseded, no seed carry-over, seed only after amended hash"},
 "proof_state": "tuned-on-known / calibrated-on-fixtures; no blind/real/identity/words/gate-promotion/CORA claim earned by manifest; real music/words NOT ESTABLISHED, never filled synthetic",
 "claim_label_if_pass": "bridge-sampled grammar-invariance stage-1 (bark/bass grammar, bundle elsewhere); any layer fit on bridge cases labelled bridge-sampled; never bridge-trained-as-understanding, never real-world identity/words",
 "seed_gate": {
  "rule": "owner approves manifest hash + WR-I interpretations, then pre-seed ear-shown + unit-detector audit gates, then ONE fresh seed, then separate implement-and-run authorization; each act separate",
  "plain_why": "seed after hash draws fresh train/calibration/probe/admission/holdout/ear cases, specimen parameter tuples and transform assignments so exam cannot be chosen to suit method; no seed luckier than another; searching for a passing seed destroys proof; seed does not restart card/manifest work",
  "sub_seeds": "sha256(manifest_sha256||owner_seed||label); labels train,calibration,probe,admission,holdout,ear,specimens,transforms,mini-init",
  "pre_seed_gates": "BEFORE-ear gate (universality law): 24 burned/known clips owner-names-first per-symbol agreement>=9/12 positive/rival sub-bars, TEST ONLY corrections record-only, fail STOP seed unspent + unit-detector audit precision/recall>=70% each symbol or STOP; tolerances provisional until before-ear"},
 "grammar": {
  "scope": "ONLY bark (family5, rival layered6) and bass (family12, rivals machine1/hum10/clap-drum11) gate/name by grammar; other 14 families ensemble vote inside labelled bundle; voice/word/instrument diagnostic report-only no bars no claim no denominators",
  "grounded_symbol_six_criteria": ["audible unit extent pointable in time, numeric tolerance","composition grammar order/repetition/simultaneity/silence","invariance both directions preserving survives destroying breaks","named falsifier specimen with rejection bar","ear-shown before gating","numeric baseline to beat stated beside symbol"],
  "unit_lexicon": {
   "strike": "instant, pointing tol +-60ms, provisional",
   "body-resonance": "window, onset tol +-80ms, provisional",
   "decay": "window, end tol +-120ms; post-peak envelope rise <=3dB within decay window, provisional",
   "silence-gap": "window, tol +-80ms, provisional",
   "repetition": "relational >=2 utterances, period CV <=0.35, provisional",
   "pulse": "instant train, tol max(40ms, detector hop); detector envelope hop frozen 10ms at implementation freeze, provisional",
   "pitched-body": "window f0 track present >=60% of pulse windows, provisional",
   "rhythm-place": "relational phase vs beat grid tol +-1/8 beat; tempo 50-180bpm; grid from ensemble pulse train or generator grid synthetic; internal-grid citation REMOVED tautological, provisional",
   "second-body": "window independent onset+resonance family not first body decay/echo, provisional"},
  "bark": {
   "composition": "strike + body-resonance + decay + silence-gap, optional repetition urgency contour; one body one resonance family (n=2 bound named); duration stretch lengthens utterance, never creates second body; layered requires second-body",
   "tolerances": "strike-to-resonance onset lag <=120ms; decay slack <=3dB rise; repetition period CV <=0.35; all provisional ear-shown pre-seed",
   "invariance_preserving": "burst duration train0.15-0.45 bridge0.325-0.70 admission0.50-0.95 holdout1.0-1.4s; surfaces clean/room/padded-codec/lossy stage1 cleaner; gain +-6dB",
   "invariance_destroying": "add independent second onset+resonance -> layered or UNKNOWN, never bark",
   "falsifiers": "stairwell echo bark-or-UNKNOWN never layered; unison barks layered-or-UNKNOWN never confident bark; clap/drum no resonance clap/drum-or-UNKNOWN never bark; near-indistinguishable echo/unison truth UNKNOWN predeclared, confident either way fails specimen",
   "unknown_boundary": "echo-vs-second-body undecidable, or resonance family ambiguous one/two bodies; reason grammar terms e.g. rival-fit: bark/layered",
   "baseline_to_beat": "seed11 admission bark candidate 4/16, ensemble argmax 8/16, global 9/16; probe bark >=7/8, admission >=5/8 per half"},
  "bass": {
   "composition": "pulse + pitched-body + rhythm-place; role relational to beat grid, f0 may move 50-190Hz role range, role persists; low hum without rhythm-place not bass; low strike without pitched-body drum not bass",
   "tolerances": "rhythm-place phase error <=1/8 beat; pitched-body f0 >=60% pulse windows; inter-pulse interval CV <=0.20 within rhythm-place windows; provisional ear-shown pre-seed",
   "invariance_preserving": "f0 train50-88 bridge71-111.5 admission92-135 holdout140-190Hz; surfaces; gain +-6dB",
   "invariance_destroying": "randomize pulse phase vs beat (remove rhythm-place) or flatten pitched-body to noise -> hum/drum/machine or UNKNOWN, never bass",
   "falsifiers": "sub-drone hum-or-UNKNOWN never bass; bass drum drum-or-UNKNOWN never bass; solo bass no grid UNKNOWN truth predeclared, confident bass forbidden",
   "unknown_boundary": "no beat grid recoverable, or rhythm-place ambiguous bass vs machine cycle; reason e.g. missing: rhythm-place",
   "baseline_to_beat": "seed11 admission bass 0/16 every learned arm, truth posterior median 0.0075; burned defining-only 7-8/16 argmax; probe bass >=7/8, admission >=5/8 per half"},
  "unknown_confidence": {
   "unknown": "grammar absent OR rival grammars both fit OR required unit missing; hearing report reason in grammar terms, not a price; conformal/trade-off audit beside only, never reason; UNKNOWN counts story miss",
   "confidence_parts": "each 0-1 from unit evidence not label posterior alone: unit-found=fraction required units cited within tolerance weighted detector margin; composition=1-grammar-violation penalty order/repetition/silence; rival-exclusion=margin best vs rival grammar unit scores; naming requires each part >=0.5; derived legacy=geometric mean three parts capped 0.89; cap-mass/gap/ECE judge derived number per split",
   "citation": "unit + time extent + part scores per named bark/bass case; templated citation without extents = no citation -> UNKNOWN for bars; named case without citations UNKNOWN however confident number"},
  "channel_to_unit_map_defining_view_16": {
   "attack_sharpness": "strike", "envelope_cv": "body-resonance/decay", "quiet_fraction": "silence-gap",
   "clusters": "second-body", "independence_score": "second-body", "independence_max": "second-body",
   "split_holding_fraction": "body-resonance", "onset_rate": "repetition/pulse",
   "low_partial_energy": "pitched-body", "pitch_track_presence": "pitched-body",
   "harmonic_fraction": "pitched-body", "spectral_flatness": "pitched-body vs noise/drum",
   "onset_regularity": "pulse/rhythm-place", "flow_magnitude": "decay/trajectory",
   "bed_level": "silence-gap/bed rival", "balance_coverage": "extent recoverability gate, not a unit"},
  "channel_ban": "candidate bark/bass path: no embedding PCs, no absolute centroid, no surface indicators, no unmapped channel; view-1 selected-32 shortcut channels allowed ONLY in ensemble-only forcing comparator, labelled; ear-shown boundary per channel recorded pre-seed"},
 "universality_ear_law": {
  "law": "every gated symbol and every naming programme: ear verification BEFORE gating and AFTER result, every time, owner names in own words before any reveal; repeated contexts; no universal claim from one pass",
  "scope": "bark+bass gated symbols this programme; voice/word/instrument diagnostic NO claim and barred from interpreting gated failure until own before+after programme; bundle families are families not symbols (family= generator story class, symbol=grounded audible grammar unit), bundle evidence never symbol/universality evidence",
  "before_gate": {
   "when": "after amended hash approval, before seed; seed unspent on fail",
   "material": "24 burned/known clips, recognition bound stated: agreement may partly measure memory; regression material only, excluded training/selection/proof",
   "strata_bark_12": "positive bark 6 (clean2 room2 padded1 lossy1) + rival/falsifier 6 (layered2 echo1 unison1 clap1 drum1)",
   "strata_bass_12": "positive bass 6 (clean2 room2 padded1 lossy1) + rival/falsifier 6 (hum/drone2 bass-drum1 machine1 clap-drum1 solo-bass-no-grid1)",
   "protocol": "2 unscored calibration clips, randomized order by predeclared order hash distinct from exam seed, owner names own words + confidence before reveal, both/neither/other explicit first-class answers, primary-symbol rule: name all heard, agreement requires primary in acceptable set and no confident rival name; verbatim names/replays/time-per-clip recorded",
   "bars": "per symbol agreement>=9/12 AND positive-ID>=5/6 AND rival/falsifier-rejection>=4/6; pooled reported never gating",
   "role": "TEST ONLY: boundary corrections record-only, change nothing this programme; material correction owner demands = STOP, amend+rehash, FRESH before-set retest, same clips regression only never re-gate; owner-training bound: after-ear judge was exposed before-ear, repetition not independent verification",
   "fail": "STOP seed unspent; symbol/material not ear-grounded as designed (not owner failure); remediation fresh manifest+fresh before-set only"},
  "after_gate": {
   "when": "after holdout machine scoring sealed, before verdict claim; machine result cannot rescue ear, ear cannot rescue machine",
   "material": "ear16 existing (1/family) PLUS 24 symbol-context clips reused scored holdout/specimens, selection algorithm predeclared+hashed before machine scoring: stratified hash-rank sha256(manifest||seed||after-ear||stratum||case_id) within strata, blind machine outcome, machine failures included by construction; reused clips burned future programmes, owner exposure decays L2 independence named",
   "strata_per_symbol_12": "positive 6 (holdout surfaces clean2 room2 padded1 lossy1, at least2 mixture among6) + rival/falsifier 6 (specimens echo/unison/clap or drone/bass-drum/solo 2each type rotate) ; extrapolation band represented in positive6 holdout ranges",
   "protocol": "owner names own words+confidence before reveal, then points units, machine citation/truth revealed after both; naming primes pointing bound named, pointing scored generator extents",
   "bars": "per symbol agreement>=9/12 AND positive>=5/6 AND rival/falsifier>=4/6; pointing precision>=80% AND recall>=80% PER SYMBOL (pooled report only), units bark strike/body-resonance/decay/silence-gap bass pulse/pitched-body/rhythm-place, tolerances grammar lexicon, min 12 cited units/symbol else pointing NOT ESTABLISHED=NOT PASS, inaudible generator extent excluded only by pre-registered level rule before session counted+reported; ear16 narration>=13.0/16 stands",
   "fail": "overall NOT PASS even if every machine bar passes; disagreements listed never averaged; scored material burned, diagnosis only, NO tuning on after-ear clips, remediation fresh card/manifest/seed/clips"},
  "acceptable_sets_and_adjudication": "sealed in this manifest: bark acceptable primary {bark, dog bark, one dog, single bark utterance}; layered {layered, two bodies, two dogs, mixed bodies}; echo {echo, one bark echoing, bark or unknown}; unison {layered, two together, unknown}; clap/drum {clap, drum, strike no body}; bass {bass, low bass role, bass line}; hum/drone {hum, drone, sustained low}; bass-drum {drum, kick, low strike}; machine {machine, cycle, loop}; solo-bass {unknown, bass alone no beat, cannot tell role}; unknown/both/neither/other always recordable, counts agreement only where acceptable set lists unknown; Bangla/synonym mapping prelisted at implementation freeze BEFORE clips, hashed; adjudication blind machine results and pass margin, no post-hoc widening, verbatim beside mapped label, confusion matrices per symbol reported",
  "attainability": "joint-pass arithmetic named: true agreement85% four 9/12 gates joint approx0.68, true90% approx0.86, true80% approx0.40, before machine/ear16/pointing bars; one clip margin decides; owner approval accepts lottery bound, no bar change after clips",
  "cut_rule": "owner may predeclare BEFORE any clip heard in programme: before+after symbol sets 24->12 each (6/symbol stratified hash-rank first half), bar>=4/6 per symbol positive>=2/3 rival>=2/3, claim downgraded L1-weak-denominator; ear16 uncut; invocation after clips seen forbidden, denominators never shrink mid-session",
  "incomplete": "decline before start: universality NOT ESTABLISHED, machine-only label max, NO overall PASS; incomplete after start (any stage): overall NOT PASS incomplete, never softer label, no decline-over-fail reward; fatigue break/resume same set allowed session<=45min, order preserved",
  "claim_ladder": "L0 diagnostic no claim; L1 ear-verified programme THIS programme max (one seed/context set, synthetic bark/bass); L1-weak cut denominator; L2 repeated synthetic: >=3 independent programmes fresh seed+fresh clip sets+varied generator parameter families/surfaces/mixtures, before+after every time, owner burden approx3x stated; L3 real: disjoint real material, label source owner+independent labels, disagreement rule predeclared, before+after every time; universal reserved ladder endpoint, one owner+one generator cannot establish listener universality, proof_state unchanged by law name",
  "burden_free_alternatives": "generator extents primary machine pointing; merge naming+pointing same after clips; split sessions<=45min; playable MP3 batch no owner collection; cut rule weak claim; owner ear itself irreplaceable for ear-verified/universality claim, declining downgrades claim never substitutes shadow/ASR/generator"},
 "layout": {
  "total": 2240,
  "arithmetic": "train768 + calibration640 + probe128 + admission256 + holdout256 + ear16 + specimens176 = 2240",
  "train": "768 = 48/family x16; bridge families 1,2,5,6,11,12: 24 train-band + 24 bridge-band each; other 10 families 48 train-band; hard-extra retired; bridge surfaces=admission surfaces; shape reps bridge [2,2,1,1] rotated surface/family balanced not factorial, band x shape interaction unidentified; non-bridge 4surfaces x4shapes x3reps factorial",
  "calibration": "640 = predicate_A128 train-band + predicate_B128 train-band + combiner128 bridge + confidence128 bridge cross-fit + conformal128 bridge fit64/select64; 8/family per subpartition, shapes {0,1}",
  "probe": "128 bridge band, 8/family, 2/family-surface cell, shapes {0,1}, mixture25% (2/8 per family)",
  "admission": "256 seed-11 admission band beyond bridge, halves128 shape pairs {0,1}/{2,3}, 8/family/half, 2/family-surface cell, mixture25% (4/16 per family); admission NOT lowered",
  "holdout": "256 beyond admission per-family ranges families table, 16/family, 64/surface, 4/cell, mixture25%; bark duration1.0-1.4s bass f0 140-190Hz",
  "ear": "16 fresh disjoint 1/family holdout ranges, mixture0%, produced only after admission locks pass",
  "specimens": "176 additional counted scored cases outside naming cells, excluded train/calibration, parameter tuples disjoint registered, surfaces crossed naming cells; table below",
  "tranches": "tranche1 train+calibration+probe+probe-specimens128 = 1664; probe/grammar/alpha STOP ends before admission+admission-specimens48+holdout+ear (576) produced; staged saving producer ~7.7min naming remainder + specimens, shadow only if budgeted",
  "mixtures": mixtures,
  "denominators_never_shrink": True, "excluded_scored_misses": True,
  "burn_rules": "any scored case burns split + seed; unproduced draws from scored seed burned as draws, tuple hashes registered, never produced later manifest; resume same manifest+seed+code only no fixes; 4h cap mid-tranche scored burned unscored registered burned stop-and-report; no automatic second attempt return owner"},
 "families": families, "surfaces": surfaces,
 "specimen_table": [
  {"symbol":"bark","specimen":"stairwell echo","probe":8,"admission":8,"acceptable":"bark or UNKNOWN, never layered","recipe":"one bark body + delayed filtered echo train, echo delay/level ranges frozen implementation freeze, generator extents known"},
  {"symbol":"bark","specimen":"unison barks","probe":8,"admission":8,"acceptable":"layered or UNKNOWN, never confident bark","recipe":"two bark bodies near-coincident onset offset ranges frozen; physically identical subset truth UNKNOWN predeclared"},
  {"symbol":"bark","specimen":"clap/drum no resonance","probe":8,"admission":8,"acceptable":"clap/drum or UNKNOWN, never bark","recipe":"strike transient without pitched body-resonance decay"},
  {"symbol":"bass","specimen":"sub-drone","probe":8,"admission":8,"acceptable":"hum or UNKNOWN, never bass","recipe":"low sustained pitched body, no pulse rhythm-place"},
  {"symbol":"bass","specimen":"bass drum","probe":8,"admission":8,"acceptable":"drum or UNKNOWN, never bass","recipe":"pulse rhythm-place low strike, no pitched-body track"},
  {"symbol":"bass","specimen":"solo bass no grid","probe":8,"admission":8,"acceptable":"UNKNOWN truth predeclared","recipe":"pitched bass pulses, ensemble beat grid absent"},
  {"symbol":"bark+bass","specimen":"preserving transform pairs","probe":32,"admission":0,"acceptable":"same symbol, correct-only denominator","recipe":"16 bark + 16 bass paired kind-preserving transforms duration/f0/surface/gain ranges frozen"},
  {"symbol":"bark+bass","specimen":"destroying transform pairs","probe":32,"admission":0,"acceptable":"UNKNOWN or named rival only","recipe":"16 bark second-body added + 16 bass rhythm-place randomized/pitched flattened"},
  {"symbol":"bark+bass","specimen":"sham transform pairs","probe":16,"admission":0,"acceptable":"same symbol artifact control","recipe":"8 bark + 8 bass sham processing same pipeline no kind change"}],
 "architecture": {
  "candidate": "grammar-bundle: bark/bass decided grammar citation, other 14 families ensemble vote bundle, weak floor non-grammar families, conformal audit beside UNKNOWN; grammar-only bark/bass verdict beside bundle verdict always; bundle pass + grammar-only fail = grammar NOT PASS",
  "ensemble_bundle": "two globals (view1 selected-32, view2 defining-16) + 8 pair specialists view2 only, stacker 72 inputs (16+16+24+mask16) combiner128 bridge, multinomial logistic standardized combiner128, loss mean CE + 0.01||W||F^2 weights only, zero init full-batch GD lr0.05 3000 epochs deterministic; specialist sample weights replace inverse-frequency, pair members96 neither672 weight1/7 weighted prior25/25/50 ESS336",
  "weak_floor": "very weak 5th-percentile distilled evidence floor placeholder non-grammar families only, A-only predicate admission, train-only stats, budget B truth-struck<=1/128 disable cap<=2; floor fail = overall NOT PASS; floor never decides bark/bass grammar families",
  "calibration_crossfit": "confidence128 bridge deterministic folds pair_index/family formula bark card 9.2, architecture by mean OOF Brier tie logistic margin<0.01 coin-flip named, temperature grid 0.25..4.0 step0.25 NLL other96, deployed exp(mean two middle log Tk) no refit, edge saturation named no extension; comparator/ablation arms same cross-fit own logits candidate architecture inherited",
  "conformal_alpha": "conformal128 bridge fit64/select64; alpha objective maximise story subject singleton error<=10% UNKNOWN<=12.5% alpha-select64 tie larger alpha; discrimination story range>=3/64 or UNKNOWN range>=3/64 else STOP; conformal audit beside UNKNOWN never reason for grammar UNKNOWN",
  "order": ["pre-seed BEFORE-ear gate 24 clips per-symbol bars + detector audit STOP gates (seed unspent on fail)","code/registry freeze hash verify manifest","produce tranche1 train+calibration+probe+probe specimens","floor freeze A/train, budget/AUC B, producer-sanity + ensemble-proxy locks","cross-fit arch/temperature freeze, conformal fit64, alpha-select64 discrimination","probe gates symbol/falsifier/invariance/sham/cap-mass/story/bark/bass/specialist","probe pass -> produce admission+admission specimens, score arms locks direction","admission locks pass -> produce holdout+ear, score machine bars sealed, AFTER-ear gate ear16+24 symbol clips owner-names-first, then verdict claim","verdict all bars must pass, grammar-only beside bundle"]},
 "bars_all_must_pass": {
  "pre_seed_before_ear": ["BEFORE-ear 24 clips per symbol agreement>=9/12 positive>=5/6 rival/falsifier>=4/6 owner-names-first test-only","unit-detector audit burned bark/bass precision>=70% and recall>=70% each symbol else STOP seed unspent"],
  "self_check": ["producer-sanity teacher >=96/128 predicate_B","ensemble-proxy >=96/128 predicate_B lock only","floor budget truth-struck<=1/128 B disable<=2 post-disable<=1/128","floor AUC family mean>=0.60 median>=0.75 B"],
  "probe": ["story >=104/128","bark >=7/8","bass >=7/8","specialist claim bark>=5/8 and bass>=5/8 separately","false jurisdiction <=10% per specialist","pair discrimination >=5/8 each bark-vs-layered bass-vs-clap","cap-mass <=0.25 probe named","unit-pointing precision>=80% and recall>=80% per symbol generator extents","falsifier rejection >=90% per symbol, confident-wrong cap<=1 per symbol probe","invariance preserving >=90% per symbol correct-only denom all-cases beside","invariance destroying >=80% per symbol UNKNOWN-or-named-rival only","sham same-symbol >=90% per symbol else invariance verdict void NOT PASS","alpha discrimination >=3/64 story or UNKNOWN range"],
  "admission": ["story >=96/128 per half","bark >=5/8 per half","bass >=5/8 per half","padded-codec >=20/32 per half","UNKNOWN <=32/256 counts story miss","direction candidate >= ensemble-only +4/256","Brier candidate <= ensemble-only Brier","cap-mass <=0.25","gap>=0.12 and ECE<=0.05 admission separately","high-conf misses conf>=0.8 <=5/256, conf>=0.9 =0","balance monotonicity>=80%","inseparable families <7","ensemble direction vs single minis shown","hunt-fix regression PASS","falsifier rejection >=90% per symbol admission specimens, confident-wrong cap<=2 per symbol","per-family admission reporting all16, any 0/16 named, Clopper-Pearson beside small-n"],
  "holdout": holdout_bars,
  "holdout_extra": ["bark>=8/16 bass>=8/16 in per-family","invariance preserving >=85% holdout extrapolation per symbol where transform pairs judged","gap/ECE holdout separately","high-conf rate <=10/512-equivalent, conf>=0.9 misses=0","truth-struck<=2/256"],
  "ear_after": ["AFTER-ear ear16 owner-names-first narration >=13.0/16 UNKNOWN narration<=0.5","AFTER-ear 24 symbol clips per symbol agreement>=9/12 positive>=5/6 rival/falsifier>=4/6 owner-names-first before citation reveal","pointing precision>=80% AND recall>=80% per symbol min12 units/symbol pooled report only","grammar-vs-ear disagreements listed never averaged; after-ear fail overall NOT PASS even machine pass"],
  "grammar_only": "grammar-only bark/bass verdict must pass its symbol/probe/admission/holdout bars beside bundle; bundle cannot rescue grammar"},
 "arms": ["grammar-bundle candidate","grammar-only bark/bass verdict","ensemble-only forcing comparator view1 shortcuts allowed same strata cross-fit no floor/conformal","no-grammar bundle ablation","no-defining-view","no-specialist-balance","no-bridge-sampling","floor-no-conformal","conformal-no-floor","global view1","global view2","rules-only","YAMNet shadow"],
 "arms_rule": "all arms cached channels separate verdicts no rescue/averaging/arm switching; component claim only where ablation isolates, otherwise bundle; shadow/rules probe+admission+holdout+specimens only",
 "ear_burden": {
  "owner_time_min": "~108 itemized per-clip: BEFORE24 naming ~36 (90s/clip) + ear16 ~24 + AFTER24 naming+pointing ~48 (2min/clip); sessions<=45min split, calibration2/session inside estimate bound named",
  "old_burden_min": "~65 (ear-shown20+ear16 20+pointing24 25) superseded by ear law",
  "form": "playable MP3 A original/B NPC reconstruction volume101%+limiter no EQ, owner names own words+confidence before narration/citation reveal, truth/acceptable sets sealed hashed, verbatim/confusion/replays/time reported",
  "burden_free_primary": "generator extents primary machine pointing; merge naming+pointing after clips; cut rule 24->12 before+after predeclared before any clip = owner ~54+ear16 24=~78min claim L1-weak; decline before start universality NOT ESTABLISHED machine-only no overall PASS; owner collection never independence mechanism"},
 "burned_excluded": {
  "mechanism": "audio SHA256 or generator-parameter/source hash collision excluded scored miss denominators never shrink; registry assembled+hashed before draw hash reported at draw; burned regression only excluded training/selection/proof; fresh world-rules directory cache keys manifest+seed+code hash",
  "sets": ["seed11 ALL splits train/calibration/admission + unspent holdout/ear not reusable changed code","seed62 all splits story/music/words","seed22 all splits","seed19 run9","seed8 run8 holdout/sweep/ear","stack 13-seed","symbolic v1/v2","FIX2/FIX3 holdouts","pilot clips","ESC-50 private never redistributed","shadow24 regression","hunt2 probes"],
  "researcher_degrees": ["grammar symbols/tolerances provisional designed after seed11 bark4/16 bass0/16 burned known","bridge bands midpoint formula, admission seed11 band, holdout beyond","cap-mass<=0.25 kept knowing seed11 0.687 attainability undemonstrated","direction +4/256 chosen after seed11 candidate198 ensemble205"],
  "code_freeze": "before draw freeze+hash programme, detectors, citation machinery, specimen generators, bundle binary+source, burned registry, manifest; coverage untracked/generated used; restart resume same frozen code+seed checkpoint deterministic no redraw/tuning"},
 "runtime": {
  "basis": "producer 0.88s/case seed11 implied",
  "estimate": {"building_min":"60-120 detectors/citations/specimens/interface itemized","producer_min":"2240x0.88s ~=33","machine_min":"55-95 incl shadow/arms overhead UNKNOWN","owner_min":"~108 full ear law (~78 cut weak claim)","total_hours":"3.7-5.4 elapsed per attempt estimate not promise (building+machine+owner summed, sessions split), expected attempts >=1.5 gates jointly; old 2.3-4.0 superseded"},
  "caps": {"machine_wall_hours":4,"owner_session_min_max":45,"per_case_sec":10,"workers":2,"memory_mb_per_process":2048},
  "cap_rule": "machine 4h cap stop-and-report never shrink denominators/drop arms; owner time outside machine cap, sessions split<=45min fatigue breaks; elapsed estimate restated seed ask and run start; building/machine/owner split stated"},
 "verdict_rule": "overall PASS only if EVERY bar in bars_all_must_pass passes: BEFORE-ear, self-check, probe, admission, holdout, AFTER-ear, grammar-only beside bundle, direction/Brier, floor; any fail = overall NOT PASS no rescue/averaging/arm switching/headline rescue; probe fail STOP admission/holdout unspent grammar poetry theatre that symbol; admission bark/bass fail grammar falsified as designed bound only new card; naming pass + invariance/falsifier fail forcing signature NOT PASS; cap-mass-only fail confidence unproven NOT PASS",
 "pass_meaning": "L1 ear-verified programme: bridge-sampled grammar-invariance stage-1 bark/bass grammar bundle elsewhere synthetic only, ear before+after this programme; NOT universal (L2/L3 ladder owed); NOT blind/real, NOT voice/word/instrument grammar, NOT identity/words real, NOT gate promotion, NOT CORA; blind real naming still owed",
 "failure_attribution": {
  "pre_seed_audit_fail":"units not detectable at TinyTunes resolution / tolerances not ear-grounded; seed unspent",
  "probe_symbol_fail":"grammar poetry theatre that symbol; admission/holdout unspent",
  "invariance_fail":"forcing signature however high naming; NOT PASS",
  "admission_bark_bass_fail":"grammar hypothesis falsified as designed that symbol; bound new card only",
  "direction_fail":"grammar not better decider than forcing ensemble +4; tie not better",
  "cap_mass_fail":"confidence unproven; no lower cap no more UNKNOWN repair same seed",
  "before_ear_fail":"STOP seed unspent symbol/material not ear-grounded; fresh manifest+fresh before-set, same clips regression only",
  "after_ear_fail":"overall NOT PASS even machine pass; disagreement named ear cannot rescue machine machine cannot rescue ear; scored burned diagnosis only no tuning after clips fresh card/manifest/seed/clips",
  "ear_incomplete":"decline before start universality NOT ESTABLISHED no overall PASS; incomplete after start NOT PASS incomplete"},
 "rollback": "delete world-rules run directory; prior records repo v0.28.2.0 proof unchanged; workspace only no commit/push/release/APK/CORA",
 "interpretations_for_owner_approval": [
  "WR-I1 scope bark/bass grammar only bundle elsewhere voice/word/instrument diagnostic no bars claim",
  "WR-I2 all bars must pass no rescue/averaging/arm switching grammar-only beside bundle",
  "WR-I3 layout2240 specimens176 additional counted tranche1 1664 remainder576 denominators never shrink",
  "WR-I4 admission seed11 band beyond bridge holdout beyond admission bridge train/calibration/probe sampling only claim bridge-sampled",
  "WR-I5 tolerances provisional ear-shown pre-seed + detector audit precision/recall>=70% STOP seed unspent; manifest hash approval precedes pre-seed gates, seed only after both pass (checklist timing interpretation named)",
  "WR-I6 channel-to-unit map defining16 final in manifest unmapped banned view1 shortcuts comparator only detector hop10ms pulse tol40ms",
  "WR-I7 confidence decomposed parts>=0.5 derived geometric mean cap0.89 cap-mass<=0.25 kept citation extents required",
  "WR-I8 SUPERSEDED by WR-I11-I15 ear law burden/bars/cut (old ~65min pointing agreement pooled retired)",
  "WR-I9 burned seed11/62/22/19/8 excluded fresh directory cache manifest+seed+code code/registry freeze",
  "WR-I10 programme skeleton only hash+seed stops implementation-not-authorized separate implement authorization machine cap4h owner sessions separate",
  "WR-I11 universality ear law: before+after ear every gated symbol/programme owner-names-first, diagnostic no claim, bundle family not symbol",
  "WR-I12 BEFORE-ear 24 clips strata/bars test-only corrections record-only fail STOP seed unspent fresh set remediation",
  "WR-I13 AFTER-ear ear16+24 selection hashed pre-scoring strata/bars pointing per-symbol fail overall NOT PASS no tuning after clips",
  "WR-I14 burden ~108min full (~78 cut L1-weak) sessions<=45 elapsed3.7-5.4h attainability lottery named decline/incomplete consequences",
  "WR-I15 claim ladder L1 max this programme L2 >=3 independent programmes L3 real disjoint universal reserved endpoint one owner/generator bound; old hash superseded seed only after amended hash"]
}
# smoke assertions
lay=manifest["layout"]; assert lay["total"]==768+640+128+256+256+16+176==2240
assert sum(s["probe"]+s["admission"] for s in manifest["specimen_table"])==176
assert sum(s["probe"] for s in manifest["specimen_table"])==128
assert sum(s["admission"] for s in manifest["specimen_table"])==48
assert len(manifest["families"])==16
assert manifest["families"][4]["name"]=="bark-one-body" and manifest["families"][11]["name"]=="pitched-bass-rhythmic"
assert len(manifest["grammar"]["channel_to_unit_map_defining_view_16"])==16
assert len(manifest["interpretations_for_owner_approval"])==15
assert manifest["universality_ear_law"]["before_gate"]["bars"].startswith("per symbol")
assert "108" in manifest["ear_burden"]["owner_time_min"]
out=ROOT/"MANIFEST.json"; out.write_text(json.dumps(manifest,indent=1,sort_keys=True)+"\n")
print(out); print(hashlib.sha256(out.read_bytes()).hexdigest())

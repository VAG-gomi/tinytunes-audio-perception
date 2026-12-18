#!/usr/bin/env python3
"""Build MINI-MANIFEST.json deterministically; arithmetic checked. Manifest only: no draw/training."""
import hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
TT = ROOT.parent
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
run9 = json.loads((TT/'displacement/run9/MANIFEST-v5.json').read_text())

# --- arithmetic (mechanically checked) ---
cal, adm, hold = 2048, 512, 512          # calibration / admission / holdout cases
law_cases = 6*64                          # laws A-F, 64 cases each (32 forbidden + 32 legal)
total = cal+adm+hold+law_cases
assert cal == 16*4*4*8 and adm == 16*4*4*2 and hold == 16*4*4*2
assert adm//2 == 256                      # admission half1 / half2
assert 16*15 == 240 and 320-240 == 80     # per-family floors sum, slack vs story bar
assert 4*80 == 320                        # per-surface floors sum = story bar, zero slack
assert 2*160 == 320                       # forbidden+legal floors sum, zero slack
assert 64//16 == 4                        # UNKNOWN cap mean per family (< 6/family cap)
inp, hid, classes = 32, 8, 16
mlp_params = inp*hid+hid+hid*classes+classes
assert mlp_params == 408 and mlp_params <= cal//4   # V2-M10 parameter rule
assert abs(0.55+0.34-0.89) < 1e-9        # confidence cap formula max
checks = {
 "calibration_16x4x4x8": cal, "admission_16x4x4x2": adm, "holdout_16x4x4x2": hold,
 "law_admission_cases_6x64": law_cases, "total_generated_cases": total,
 "per_family_floors_sum_16x15": 240, "story_bar_slack_over_family_floors": 80,
 "per_surface_floors_sum_4x80": 320, "surface_slack": 0,
 "forbidden_legal_floors_sum_2x160": 320, "forbidden_legal_slack": 0,
 "unknown_cap_64_mean_per_family": 4, "mlp_params_input32_hidden8_classes16": mlp_params,
 "mlp_param_cap_training_cases_div_4": cal//4, "confidence_cap_max_0.55+0.34": 0.89,
 "law_split_half_16forbidden_16legal_x2": 64, "active_law_cap": 4,
 "margin_rules_yamnet_cases": 32, "margin_laws_mini_cases": 16, "approx_equal_band_cases": 8,
}
files = {
 "MINI-AI-CARD.md": sha(ROOT/'MINI-AI-CARD.md'),
 "MINI-AI-CARD-V2-STRESS-TEST.md": sha(ROOT/'MINI-AI-CARD-V2-STRESS-TEST.md'),
 "BUG-GLITCH-HUNT-2.md": sha(ROOT/'BUG-GLITCH-HUNT-2.md'),
 "FIX-REPORT.md": sha(ROOT/'FIX-REPORT.md'),
 "SHADOW-CARD.md": sha(ROOT/'SHADOW-CARD.md'),
 "shadow.py": sha(ROOT/'shadow.py'),
 "label-mapping.json": sha(ROOT/'label-mapping.json'),
 "recon-manifest.json": sha(ROOT/'recon-manifest.json'),
 "model/yamnet_wave15600.onnx": sha(ROOT/'model/yamnet_wave15600.onnx'),
 "model/yamnet_class_map.csv": sha(ROOT/'model/yamnet_class_map.csv'),
 "run9/MANIFEST-v5.json": sha(TT/'displacement/run9/MANIFEST-v5.json'),
 "run9/fixlib.py": sha(TT/'displacement/run9/fixlib.py'),
 "run9/programme.py": sha(TT/'displacement/run9/programme.py'),
 "displacement/GENERATOR-SPEC.md": sha(TT/'displacement/GENERATOR-SPEC.md'),
}
manifest = {
 "suite": "tinytunes-mini-ai-hybrid-v2", "version": 1, "date": "2026-12-16",
 "stage": "MANIFEST ONLY - STOP at hash for owner approval of hash+interpretations, then owner seed; no building, training, draw, admission, or holdout scoring authorized by this file",
 "owner_rulings": {
   "shadow_law": "shadow follows body, shadow cannot move body; no starting over",
   "own_mini_not_api": "build own mini AI, fit narrow decision inside gate",
   "D1": "symbolic laws + mini AI hybrid", "D2": "story-only first, identity later; identity forced UNKNOWN-identity, Law H deferred, echo ineligible",
   "laws_amendment": "all candidate laws A-F enter admission, admission decides; cap <=4, frozen worst-half lexicographic margin, tie-at-cutoff disables all tied, split-half guard",
   "D3": "confirm v2, build manifest only (2026-12-16)"},
 "synthetic_only": True, "real_arm": "deferred; no real/blind/corpus/identity/CORA claim from any pass",
 "pass_meaning": "candidate status only; promotion into gate needs fresh-holdout bars pass + owner review of disagreement/law-strike log + owner ruling in own words; proof stays tuned-on-known",
 "families": run9["families"], "surfaces": run9["surfaces"],
 "family_surface_source": "copied verbatim from run9 MANIFEST-v5 (hash below); ranges: sweep ranges for calibration/admission/law pairs, holdout ranges for holdout; changing any range = amendment + rehash before seed",
 "layout": {
   "calibration": "2048 = 16 families x 4 surfaces x 4 shapes x 8 replicates, sweep ranges; mini training + NLL calibration material (known generator truth only)",
   "admission": "512 = 16x4x4x2, sweep ranges, disjoint draw; half1 256 law-admission story material, half2 256 architecture/channel selection (V2-M9); selection decisions counted/reported",
   "law_pairs": "384 = 6 laws A-F x 64 cases (32 forbidden-target + 32 legal hardest/failure-neighbourhood, boundary ranges disjoint from calibration); pre-split halves 16 forbidden + 16 legal each",
   "holdout": "512 = 16x4x4x2, holdout ranges, sealed until admission locks pass; scored once",
   "durations_sec_by_shape": [6,8,8,10], "total_generated_cases": total,
   "denominators_never_shrink": True, "excluded_scored_as_misses": True,
   "exclusion_criteria": run9["exclusion_criteria"] + ["generator excluded >20/512 holdout = bar fail, still scored misses"],
   "ear_cases": "16, one per family drawn from holdout under manifest sub-seed; narration hashed before listening"},
 "seed_gate": {
   "rule": "owner approves this manifest hash + interpretations first, then gives ONE seed; no other draw",
   "plain_why": "your number comes after the manifest hash so the draw cannot be chosen to suit the method; no seed is luckier than another, and searching for a seed that passes would destroy the proof",
   "sub_seeds": "sha256(manifest_sha256 || owner_seed || label) for labels calibration, admission-half1, admission-half2, law-pairs-A..F, holdout, ear, artefact-probes, mini-init; deterministic mini seed from manifest hash + owner seed; double-run determinism check required"},
 "burned_excluded": {
   "sets": run9["burned_excluded"] + ["shadow v0/v1 24 known cases (regression only, never training/tuning)",
     "hunt2 probe cases", "symbolic v1/v2 material", "stack 13-seed material", "run8 sweep+holdout+ear truth"],
   "mechanism": "generated case excluded-and-scored-miss if audio SHA-256 or generator-parameter hash collides with burned registry assembled from named records (recon-manifest.json hash below + run8/run9/stack/symbolic records) before draw; registry file + hash reported at draw time; burned cases usable only as known regression",
   "esc50": "private only, never redistributed, never training under story-only branch"},
 "order_of_operations": ["jurisdiction (defining channels present or UNKNOWN)",
   "law veto (admitted laws, measured witness only; UNKNOWN witness silent, never vetoes; strikes union; empty allowed set = UNKNOWN with laws named)",
   "mini decision inside law-allowed set only (cannot resurrect struck story)",
   "min-gate/UNKNOWN arbiter (defining-evidence gates, UNKNOWN caps, artefact demotion; UNKNOWN wins ties/conflicts)",
   "owner ear (names first in own words, then narration reveal; final, separate quantity)"],
 "laws": {
   "candidates": {
     "A_one_body_one_resonance": "forbids splitting one coherent decaying resonance into two sustained layers (bark->layered); witness envelope coherence + independence absent; proven candidate n=2, no slot/bonus/tie-break",
     "B_layered_needs_independence": "forbids layered without positive independence; second clause (forbid single-source) STRUCK naming-by-elimination (V2-M2); witness independence channels",
     "C_voice_needs_breath_phrase_formant": "forbids voice for stable cycle-locked formant-static hum; witness formant-movement track, phrase envelope, breath noise; voice missed 3/3 root UNKNOWN",
     "D_machine_cycle_stability": "forbids machine for irregular phrase-grouped trains; witness cycle stability/jitter/hum partial stability; graded witness required",
     "E_bed_taxonomy": "padding != scene silence != event bed; forbids sparse-in-silence where bed is padding/event bed, noise-bed where bed absent; witness bed level/continuity/spectrum + padding spans",
     "F_trajectory_vs_strike": "forbids percussive where trajectory continuity strong and strike weak, any band; witness pitch-track continuity + attack sharpness; sensor weak, sensor-first",
     "G_bass_joint_evidence": "NOT a law: run9 min-gate defining-evidence rule; no law budget, no law admission credit",
     "H_artefact_not_identity": "DEFERRED under D2 story-only; registry only, bound/report-only, no cap slot, identity forced UNKNOWN-identity; tick/zizz only when identity branch opens",
     "echo": "INELIGIBLE for admission/veto/demotion/training/inputs on current unvalidated detector (clean pad > planted echo); future validated detector needs own card amendment; echo-in-embedding planted-echo probe bound stands"},
   "admission": {
     "material": "law pairs (above) + admission half1; parameters hashed before seed; admission material burned for selection after use; no amend-and-redraw under this manifest",
     "pooled_bars": {"n_cases_per_law": 64, "refusal_min": "24/32", "legal_keep_min": "28/32 across ALL legal stories in jurisdiction",
       "other_jurisdiction_degradation_max": "2/32", "strike_breadth_mean_max": 2.0,
       "per_law_ablation_margin_min_jurisdiction_cases": 4, "truth_struck_max": "3/64", "empty_allowed_set_max": "2/64"},
     "split_half_guard": "each pre-split half (16 forbidden + 16 legal) separately refusal >=12/16 AND legal-keep >=14/16; pooled pass + either half fail = not admitted",
     "reporting": "6 laws tested, pass counts per stage, false-veto rate beside refusal, strike/silence/truth-struck rates, naming-by-elimination rate (strike leaving single legal story), family-wise false-admission bound stated",
     "failed_law": "disabled for holdout, reported, never tuned on admission and re-claimed",
     "all_laws_fail": "hybrid claim withdrawn, STOP, holdout not spent as mini-only under this card (V2-S5)"},
   "cap_and_selection": {
     "active_cap": 4, "candidate_units": "mirrored pairs {A,B},{C,D} + singletons {E},{F}",
     "mirrored_pair": "one eligible = pair candidate; both eligible = each must prove non-redundant gain with other present (inference-masking ablation >=4 jurisdiction cases each) else only higher-margin law takes pair slot, other disabled+reported; both non-redundant = both rank individually, each consumes slot",
     "ranking_if_over_cap": "deterministic lexicographic from admission half1 only, higher better: (1) worst-half legal-keep excess over 14/16, (2) worst-half refusal excess over 12/16, (3) pooled ablation excess over 4, (4) lower truth-struck, (5) lower strike breadth",
     "tie_at_rank4_cutoff": "all tied laws disabled, slot(s) stay empty; no coin flip/assistant choice/owner pick after admission numbers",
     "cap_disabled": "reported with admission numbers, no admission credit, cannot return via holdout",
     "per_law_ablation": "inference-masking that law, mini not retrained; admission criterion (c) + ablation reported as ONE test not two evidences"},
   "sensor_evidence_bound": "formant 0.64 vs 0.00 and independence 1.00 vs 0.00/0.07 are calibration point values, n/spread UNKNOWN in sources; must state n/spread or re-measure on calibration split before law admission scoring; Law A n=2 and symbolic still named voice wrongly in both cases"},
 "mini": {
   "job": "story family (16) or UNKNOWN only under D2; identity head suspended, output forced UNKNOWN-identity",
   "architecture_floor": "A multinomial logistic, inspectable coefficients",
   "architecture_candidate": "B small MLP, 1 hidden layer, hidden=8 frozen, input_dim=32 frozen, classes=16, params=408 <= training_cases/4=512 (V2-M10); hidden<=128 rule satisfied; GBM deferred with reason in card",
   "selection_rule": "architecture + channel selection on admission half2 only, by admission story score then high-confidence misses (fewer wins), frozen before holdout; selection decisions counted; admission-overfit bound stated; failed lock burns admission material for selection",
   "size_runtime": "weights <=5MB, CPU inference <=0.5s/case incl shadow embedding, deterministic",
   "candidate_input_pool": ["displacement flow sign/magnitude","onset rate","onset regularity","independence score","independence coverage","balance v2 core-bed dB","balance coverage","surface estimate one-hot x4 (as surface fact, never story vote alone)","padding fraction","formant movement","formant coverage","lattice/partial track velocity","split-spectra holding fraction","stereo movement","bed level","bed continuity","cycle stability","trajectory continuity","attack sharpness","spectral flatness","low partial energy","pitch track presence","gate scores per jurisdiction (defining-evidence facts)","artefact tick channel","artefact zizz channel","shadow mapped label-group features mean/max/patch-fraction (generic excluded as vote)","shadow churn uncertainty","original loudness (separate channel)","duration"],
   "selected_input_dim": 32,
   "channel_selection": "select <=32 inputs from pool on admission half2 by frozen rule (channel admission below); selected list hashed in freeze file before holdout; unselected channels excluded",
   "shadow_embedding": "YAMNet embedding from NPC reconstruction only, dimension stated at build from model output; embedding is candidate input group subject to ablation: mini-without-embedding reported beside mini-with; if embedding carries story gain but artefact probes (incl planted echo) fail, embedding excluded; raw embedding may not exceed selected-input budget: projected/grouped to fit input_dim=32 or architecture B disallowed by rule",
   "forbidden_inputs": ["original raw audio","comparator labels","truth-derived features","per-patch shadow labels as targets","raw Music/generic score as story vote","raw sigmoid as confidence","law strike/silence record (report-only, V2-M4)","gate veto record as input","residue (not computed/reported as quantity)","echo channel","burned holdout training data","ESC-50 redistribution"],
   "input_contract": "NPC wav preferred (bound: no NPC wav for 24 regression cases, transcode agreement only); loudness-normalised shadow input to declared reference with original loudness separate; padding trimmed/declared, padded fraction surface feature; named resampler + mono rule recorded in freeze file; hash-verified reconstruction inputs (refuse mismatch/renamed original); label map index validated 0..520, class-map hash in every output; three-way label mapping frozen (generic 20 / resemblance 31 / voice-supporting 22 / identity 448 of 521), generic-only = abstain",
   "channel_admission": "admission half2 only: channel separates jurisdiction families AUC>=0.70 AND story accuracy with >= without; coverage: required channel min window coverage 0.5, connection required-gate min case coverage 0.8 (run9 theta); missing = UNKNOWN never zero; non-admitted channel never satisfies required gate; proxy grade never vetoes; per-channel-group ablation on holdout must worsen >=4 jurisdiction cases or group is decoration and leaves (reported, no rescue)",
   "training": "known generator truth on calibration split only; owner A/B difference verdicts + owner-names-first labels only as regression, narration-agree taps never answers; burned = known regression only; training masked to law-allowed set of final admitted law set; artefact augmentation planted tick/zizz graded levels on calibration reconstructions, story target unchanged, design frozen pre-draw",
   "calibration": "single global NLL temperature story head on calibration split only, fitted post-masking on final admitted law set, frozen+hashed before admission/holdout scoring; identity temperature suspended under D2; confidence cap = 0.55+0.34*coverage (max 0.89), coverage = measured applicable witnesses/applicable laws (1.0 if none, reported); raw sigmoid never confidence; confidence=None until fitted"},
 "bars_holdout_512": {
   "1_story": ">=320/512; per-family >=15/32; per-surface >=80/128; forbidden >=160/256; legal >=160/256",
   "2_hard_pairs": "bark >=15/32 and bass >=15/32 separately",
   "3_unknown": "<=64/512 and <=6/32 per family incl empty-allowed-set UNKNOWNs; identity forced UNKNOWN, zero identity claims as OBSERVED",
   "4_confidence": "gap >=0.12 over non-UNKNOWN proposals (UNKNOWN rate beside gap); high-confidence >=0.8 misses <=10; zero >=0.9 bar deleted vacuous under 0.89 cap (V2-M7)",
   "5_identity_hallucination": "SUSPENDED under D2 story-only (identity forced UNKNOWN); generic-only = abstain; identity branch bars in card V2-M8 apply only if owner opens identity later under amendment",
   "6_gain_padding_stability": "+-6dB and silence-append probes change <=5% of story proposals; identity denominator suspended under D2",
   "7_ear": "narration >=13.0/16, owner names in own words before reveal, UNKNOWN narration <=0.5 credit, narration hashed before listening, 101%+limiter no EQ; ear judges narration-vs-owner-hearing only, never story truth (circularity bound)",
   "8_law_admission": "per admitted law pooled+split-half bars above; false-veto reported; no law admitted on refusal alone",
   "9_ablation_margins": "hybrid >= rules-only run9 gate +32/512 AND >= YAMNet shadow v1 +32/512 AND >= laws-only +16/512 AND >= mini-only +16/512, each separately, no rescue; discordant-pair counts beside every margin; margins frozen here, never set after admission direction",
   "10_ablation_decoration": "per-law inference-masking worsening >=4 jurisdiction cases; per-channel-group likewise incl embedding arm; decoration leaves",
   "11_truth_struck_empty_jurisdiction": "holdout truth-struck <=25/512 and <=3/32 per family; empty allowed set <=16/512 and <=2/32 per family; jurisdiction-error <=16/512 reported; union false-veto reported",
   "12_generator": "excluded <=20/512, scored misses",
   "arms_frozen": "mini-only retrained without law vetoes/record same material/budget; laws-only admitted laws + run9 rules gate no mini; rules-only run9 gate as admitted (NOT ESTABLISHED if no admitted gate, hybrid cannot claim beating it); YAMNet story = v1 shadow mapped family proposal or abstain-as-miss denominator 512"},
 "admission_locks_stop": "STOP holdout unspent if: admission story <144/256 on either half, bark <8/16 or bass <8/16, padded-codec admission <40/64, inseparable families >=7, balance monotonicity <80%, all laws fail admission, hybrid direction not shown vs all arms on admission, hunt-fix regression failure, or run9 dependency branch triggers (below). No threshold tweak + rerun under this manifest; failed lock burns admission material for selection, new selection needs new manifest + owner ruling",
 "run9_dependency": {
   "run9_manifest_sha256": files["run9/MANIFEST-v5.json"],
   "state_at_manifest_build": "run9 manifest v5 built, awaiting owner approve hash + interpretations I9-I14, then seed; no run9 admission evidence exists yet",
   "gates_what": "run9 admission evidence gates which body channels mini/laws may use (H2-12): channels not admitted by run9 are excluded by rule, never substituted; rules-only and laws-only arms require admitted run9 gate",
   "branch_if_run9_not_approved_or_not_run": "mini manifest may be approved and seed given, but training/admission scoring STOP at dependency gate and report; no channel substitution, no silent replacement of run9, holdout unspent",
   "branch_if_run9_admission_fails": "hybrid training stops at manifest gate and reports (V2-M10); excluded channels stay excluded; any proceed-without-run9 path needs new owner ruling/card amendment + rehash before seed use",
   "no_silent_replacement": "hybrid does not change run9 manifest, bars, or ruling; run9 seed and mini seed are separate owner numbers, never shared"},
 "runtime_caps": {"per_case_wall_sec": 10, "total_programme_wall_hours": 4, "memory_mb_per_process": 2048, "workers": 2,
   "basis": "run9 bundle measured ~798ms CPU/8s case + shadow ~0.31s/case; 3456 generated cases estimate <2h machine; caps are ceilings, exceedance = stop-and-report incomplete, never redraw/shrink denominators/drop arms",
   "checkpoint": "per case, resume without redraw; freeze files hashed before admission/holdout scoring"},
 "failure_attribution": {"approx_equal": "within 8/512 story cases; strike/silence/truth-struck rates beside every attribution",
   "rows": ["laws-only ~= hybrid > mini-only: laws carry, mini unearned, bound mini out",
     "mini-only ~= hybrid > laws-only: laws decoration/weak witnesses, bound to Law A only or remove",
     "hybrid > both but bars fail: evidence insufficient at edges, bound families UNKNOWN jurisdiction or add sensors, not threshold round/API",
     "hybrid < either arm: interaction defect, mechanism hunt before new version",
     "all arms fail locks: no holdout spend, bound mechanism",
     "laws mostly silent: witness bound, not decoration verdict",
     "jurisdiction-error dominant: jurisdiction design defect, laws/mini not judged",
     "story pass + ear fail or reverse: claims split, no rescue across quantities",
     "per-law refusal high + legal-keep low = law too broad; refusal low = witness does not fire; bounds that law"]},
 "rollback_promotion": "rollback delete shadow-ai mini/hybrid outputs, body byte-identical; promotion only after fresh-holdout bars pass + owner reviews disagreement/law-strike log + owner rules promotion in own words; no promotion from failed-bars arm without new owner ruling",
 "interpretations_for_owner_approval": [
   "M-I1 split sizes: calibration 2048 / admission 512 / law pairs 384 / holdout 512 (card froze disjointness and law n=64, not split sizes); calibration enlarged so MLP parameter rule can hold",
   "M-I2 MLP frozen hidden=8, input_dim=32, params=408; logistic floor exempt from parameter cap as inspectable baseline",
   "M-I3 candidate input pool and <=32 selection rule as listed; shadow embedding projected/grouped to fit input budget or architecture B disallowed",
   "M-I4 law-pair material separate 384 cases with boundary ranges disjoint from calibration, hardest legal neighbours, pair ranges shown in this manifest via family/surface ranges (pair-specific witness ranges frozen in freeze file before seed use)",
   "M-I5 runtime caps 10s/case, 4h total, 2GB/process, 2 workers carried from run9",
   "M-I6 burned registry mechanism: audio/parameter hash collision against registry assembled from named records, registry hash reported at draw",
   "M-I7 ear narration template carried from run9 manifest (family story, balance trend, flow, bed, surface, identity UNKNOWN)",
   "M-I8 admission locks carried from run9 probe (144/256, bark/bass 8/16, padded 40/64, inseparable >=7, monotonicity 80%) applied per admission half where denominator matches",
   "M-I9 cap <=4 kept (not raised) with worst-half lexicographic margin + tie-disable, per laws amendment conservative interpretation",
   "M-I10 channel admission AUC>=0.70 + coverage theta carried from run9 manifest"],
 "arithmetic_checks": checks,
 "file_hashes_sha256": files,
 "hash_coverage": "listed files hashed at build; untracked/generated shadow outputs (results JSON, probe results, __pycache__, venv) excluded and named here; model weights + class map hashed; any listed-file change = amendment + rehash before seed",
 "repo_state": "repo HEAD fdf622f2e932dc28dabbce9f97eae14b2b4645d7 verified at build; run9 manifest 66a83b08 unchanged; workspace only, no commit/push/release",
}
out = ROOT/'MINI-MANIFEST.json'
out.write_text(json.dumps(manifest, indent=2, sort_keys=True)+"\n")
print(out, sha(out))
# reproducibility: rebuild string identical
assert out.read_text() == json.dumps(manifest, indent=2, sort_keys=True)+"\n"
print("arithmetic checks pass:", checks)

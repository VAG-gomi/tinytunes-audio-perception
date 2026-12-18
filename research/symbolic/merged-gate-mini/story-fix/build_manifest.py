#!/usr/bin/env python3
"""Build story-fix (B+D very weak floor, weaker/safer amendment) manifest only.

No training, draw, download, or implementation beyond skeleton.
Deterministic: same inputs -> byte-identical MANIFEST.json.
Story families/surfaces/mixtures/layout/bars are copied programmatically
from the seed-62 harder manifest so lowered stage-1 bars stay verbatim;
only the floor (weaker 5th-percentile amendment 2026-12-17), self-check, alpha-selection split, verdict semantics,
leakage controls, and arms named in the diagnosis card change.
"""
import copy
import hashlib
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
HARDER = ROOT.parent / "harder"
CARD = HARDER / "STORY-FLOOR-DIAGNOSIS-CARD.md"
STRESS = HARDER / "STORY-FLOOR-DIAGNOSIS-CARD-STRESS-TEST.md"
HARDER_MANIFEST = HARDER / "MANIFEST.json"
HARDER_REPORT = HARDER / "REPORT.md"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


harder = json.loads(HARDER_MANIFEST.read_text())
story_src = harder["story_track"]

# --- verbatim carry-over (deep copies; asserted unchanged below) ---
families = copy.deepcopy(story_src["families"])
surfaces = copy.deepcopy(story_src["surfaces"])
surfaces_amendment = copy.deepcopy(story_src["surfaces_amendment_stage1"])
mixtures = copy.deepcopy(story_src["mixtures"])
layout = copy.deepcopy(story_src["layout"])
holdout_bars = copy.deepcopy(story_src["holdout_bars"])
tradeoff = copy.deepcopy(story_src["tradeoff_lock"])
# layout self-check line is the one replaced item (card R2/M4)
holdout_bars["truth_struck"] = "<=2/256 and <=1/16/family jointly jurisdiction+floor [TIGHTENED weaker-floor amendment, was <=4/256; sample count not rate guarantee]"
holdout_bars["empty_allowed"] = "<=4/256 jointly jurisdiction+floor, diagnostic implied by truth-struck bar (empty implies truth struck), not independent safety [TIGHTENED, was <=8/256]"
tradeoff["floor_keep"] = ("full>=arm5-2 OR loss<=4/256 with high-confidence-miss reduction net of UNKNOWN increase >=loss; "
    "truth-struck bar <=2/256; activity floor wrong strikes>=64/256 (not switched off, benefit NOT ESTABLISHED by activity); "
    "candidate<=no-floor pass labelled floor tolerated benefit NOT ESTABLISHED, benefit label only candidate>no-floor; else floor FAIL overall NOT PASS")
layout["calibration_self_check_lock"] = (
    "REPLACED (card M4): floor-only A->B >=72/128 retired; see "
    "self_check_locks (producer-sanity + ensemble-proxy + floor budget/AUC)"
)

manifest = {
    "suite": "tinytunes-story-fix-very-weak-floor-BD",
    "version": "v2-weaker-floor-manifest-only",
    "date": "2026-12-17",
    "stage": "manifest-only-stop-at-hash",
    "card": "../harder/STORY-FLOOR-DIAGNOSIS-CARD.md",
    "card_sha256": sha(CARD),
    "stress_test": "../harder/STORY-FLOOR-DIAGNOSIS-CARD-STRESS-TEST.md",
    "stress_test_sha256": sha(STRESS),
    "stress_verdict": "26/60 CONFIRM WITH EXACT AMENDMENTS; must-changes M1-M9 incorporated; weaker-floor amendment stress 28/60 DO NOT CONFIRM AS PROPOSED, must-changes M1-M8 amended (WEAKER-FLOOR-STRESS-TEST.md)",
    "amendment_stress_test": "WEAKER-FLOOR-STRESS-TEST.md",
    "amendment_stress_test_sha256": sha(ROOT / "WEAKER-FLOOR-STRESS-TEST.md"),
    "source_manifest": "../harder/MANIFEST.json",
    "source_manifest_sha256": sha(HARDER_MANIFEST),
    "source_report": "../harder/REPORT.md",
    "source_report_sha256": sha(HARDER_REPORT),
    "owner_rulings": {
        "story_first": "story first; music/words/real wait (2026-12-17)",
        "D1": "B+D weak floor recommended: retire extreme floor, old evidence floor only, truth-strike budget lock, self-check judges ensemble proxy too",
        "D2": "floor fail = overall NOT PASS (ensemble+conformal separate sub-verdict only, never PASS label)",
        "D3": "confirm card, build manifest only, stop at hash approval + seed",
        "D4": "weaker floor, safer truth (2026-12-17): 5th-percentile threshold, stricter truth budget, floor fail = overall NOT PASS unchanged",
    },
    "proof_state": "tuned-on-known / calibrated-on-fixtures; no blind/real/identity/words/CORA claim earned by manifest",
    "diagnosis_summary": {
        "seed62": "story STOP calibration self-check 36/128 lock>=72; admission+holdout unspent",
        "recomputed_burned_B": "teacher 124/128; evidence-winner no floor 69/128; old floor 69/128 truth-struck 0 empty 0; extreme floor 36/128 truth-struck 77/128 empty 62/128 mean allowed 0.66/16",
        "root": "extreme quantiles q05/q0.5% from 8 values = 2 unique stems/family; one predicate below sample minimum strikes truth; self-check gated ensemble on weak floor-only winner",
        "refuted": "channels useless, cleaner surfaces, seed/restart, predicate signs (B AUC median 0.882); ensemble admission difficulty untested",
    },
    "seed_gate": {
        "rule": "owner approves manifest hash + SF-I interpretations, then gives ONE fresh seed, then separate implement-and-run authorization",
        "plain_why": "seed after hash so the fresh train/calibration/admission/holdout/ear draw cannot be chosen to suit the method; no seed is luckier than another; searching for a passing seed would destroy the proof",
        "sub_seeds": "sha256(manifest_sha256||owner_seed||label); labels story-train,story-calibration,story-admission,story-holdout,story-ear,mini-init",
        "seed_draws": "fresh story cases inside frozen ranges/surfaces (train1280, calibration640, admission256, holdout256, ear16) and mini init; seed does not restart card/manifest/code design",
    },
    "story_track": {
        "families": families,
        "gap_table": story_src["gap_table"],
        "surfaces": surfaces,
        "surfaces_amendment_stage1": surfaces_amendment,
        "mixtures": mixtures,
        "layout": layout,
        "cases_total": 2448,
        "cases_arithmetic": "train1280 (base1024 + hard-extra256 families2,4,7,12) + calibration640 (5x128) + admission256 (2x128) + holdout256 + ear16 = 2448",
        "stem_arithmetic_M3": "stem = fam|shape|rep group; train stems 16 base / 32 hard families, bound named; >=64 target withdrawn; calibration predicate halves 8/family = 2 unique stems/family (why extreme quantiles retired)",
        "architecture": {
            "order": "jurisdiction -> VERY WEAK distilled evidence floor veto (B+D weaker amendment, expected removal ~4% UNKNOWN mean allowed ~15.4/16) -> ensemble(global mini + 8 pair specialists stacked) inside allowed set -> disjoint confidence calibration -> conformal weak-UNKNOWN -> owner ear; struck cannot resurrect; echo ineligible; laws A-F retired",
            "ensemble": story_src["architecture"]["ensemble"],
            "floor_BD_M1": (
                "ONE strike rule, very weak veto labelled very weak (expected removal ~4% UNKNOWN extrapolated, mean allowed ~15.4/16, active 14-16/16): teacher retrained fresh train only, top5 predicates/family; "
                "predicates admitted on predicate_A ONLY (AUC>=0.70 on A, per-surface AUC>=0.60 padded-codec/lossy on A, "
                "common-channel ban, cap<=4/family, tie at cap cutoff disables tied); evidence(fam)=min over admitted "
                "predicates of sigmoid(sign*(x-thr)/scale), thr=(median truth+median rest)/2 and scale=(IQR truth+IQR rest)/4 "
                "derived on TRAIN split only; threshold(fam)=5th percentile of evidence(fam) over ALL train cases "
                "(not truth-only; 5% of all train case-family evaluations NOT 5% of truths; train truth 64/family 128 hard); quantile estimator frozen order statistic rank ceil(0.05*n) ascending n=1280, strike iff evidence<threshold STRICT, ties at threshold never struck, saturation atom named removal may collapse toward 0 activity floor catches; subset guarantee same evidence/predicates/active set 5th strikes subset of 10th truth pointwise safer; strike fam iff admitted predicates exist and evidence<threshold; expected wrong-option "
                "removal ~4% UNKNOWN extrapolated (seed-62 burned B at 10th: 8.2% mean allowed 14.77/16; burned B NOT recomputed at 5th exact UNKNOWN; in-sample evidence bias may push fresh removal below ~4%), NOT strong jurisdiction; "
                "evidence min-over-predicates count bias named (fewer predicates score higher); zero-predicate family "
                "never struck and counts toward disable cap; no >=3-groups rule, no extreme quantile, no single-predicate "
                "extreme strike this programme"
            ),
            "floor_budget_M2": (
                "admitted set + train thresholds frozen and hashed BEFORE predicate_B is scored/inspected for any "
                "selection (B sealed until freeze hash logged); no refit on A+B, no threshold calibration on B; "
                "budget floor-only computed on B BEFORE disabling: truth-struck<=1/128, empty<=1/128 diagnostic implied by truth count not independent safety, per-family truth-struck>1/8 pre-disable disable TRIGGER only not post-disable bar, "
                "per-surface and per-shape truth-struck reported beside total; ONLY trigger families (per-family>1/8 or "
                "zero predicates) are disable-eligible deterministic NO discretionary disabling to meet total/empty; disabled never struck named capped <=2, active>=14/16, pre-disable truth/empty/per-family headline beside post-disable, "
                "floor verdict PARTIAL if any disabled labelled very weak/partial numeric; post-disable truth-struck<=1/128 must pass; >2 trigger families or post-disable truth>1/128 "
                "= floor FAIL (overall NOT PASS per owner D2, ensemble sub-verdict continues); attainability paradox predeclared safer floor may fail halved budget where stronger passed old deep-tail strikes, floor FAIL overall NOT PASS no post-hoc percentile/bar change; budget sample count not rate guarantee"
            ),
            "laws_A_F": story_src["architecture"]["laws_A_F"],
            "conformal": (
                "split-conformal alpha grid {0.02,0.05,0.10}; conformal128 split stratified fam/surface/shape into "
                "fit64 + alpha-select64 (M7: alpha selection moved off admission half2); dominance threshold grid "
                "{0.5,0.6,0.7,0.8} fitted fit64 only (max story, tie lower); alpha = smallest feasible on "
                "alpha-select64 with UNKNOWN after dominance rescue <=12.5% and singleton error <=10%; none feasible "
                "STOP before admission (admission+holdout unspent); singleton names; multi names only top posterior>="
                "dominance threshold, dominant-multi <=25% named; empty UNKNOWN; coverage bar verbatim "
                "max(218/256,(1-alpha-0.05)*256); exchangeability bound: extrapolation voids guarantee; "
                "fit64 quantile coarseness bound named"
            ),
            "confidence": story_src["architecture"]["confidence"],
            "confidence_probe_M5": (
                "calibration confidence probe on alpha-select64 (disjoint from temperature fit on confidence128): "
                "gap, ECE 5-bin, cap-mass reported beside admission/holdout bars, diagnostic only (in-sample "
                "temperature probe forbidden as evidence); seed-22 gap 0.0 vs bar>=0.12 and direction failure "
                "(candidate500 vs global508/pair506/no-conformal505) priced as unproven risks, not assumed fixed"
            ),
            "hard_families": story_src["architecture"]["hard_families"],
            "split_provenance_ledger": (
                "every fitted/selected quantity named with selection split, never admission: teacher+floor stats/"
                "thresholds train; predicate admission A; floor budget/AUC check B (check only, no refit); channel "
                "selection combiner128; architecture+temperature confidence128; combiner stacker combiner128; "
                "dominance+conformal quantiles fit64; alpha alpha-select64; ensemble-proxy lock B (lock only, no "
                "fitting/selection on B, reuse named); selection budget counted in report; group-split by parameter "
                "tuple/mechanism/surface seed across splits"
            ),
            "pipeline_order_M7": [
                "1 code freeze + burned registry assemble/hash, verify manifest hash",
                "2 produce train+calibration only (admission/holdout/ear not yet produced)",
                "3 teacher train-only; predicate admission A-only; floor stats/thresholds train-only; freeze+hash admitted set and thresholds",
                "4 unseal B: floor budget before disabling, disable cap, AUC check, producer-sanity teacher lock",
                "5 channel selection (combiner), architecture+temperature (confidence), combiner training, dominance/conformal fit, alpha select; ensemble-proxy lock on B",
                "6 alpha feasible + proxy pass -> produce admission, score all arms, admission locks (candidate gates holdout; ensemble-only reported, no switching)",
                "7 candidate admission locks pass -> produce holdout+ear, score bars/keep rules, ear package",
                "8 verdict + report; floor FAIL at any stage caps overall NOT PASS, sub-verdicts separate",
            ],
        },
        "self_check_locks_M4": [
            "producer-sanity: teacher argmax >=96/128 on predicate_B (bar set knowing burned seed-62 actual 124/128, labelled); fail = STOP programme, admission+holdout unspent, diagnose producer/channels",
            "ensemble-proxy: ensemble-only (global+pair stacked, no floor, no conformal) argmax >=96/128 on predicate_B, lock only, no fitting/selection on B; fail = STOP before admission, holdout unspent",
            "floor budget: floor-only truth-struck<=1/128 B, empty<=1/128 diagnostic implied, per-family>1/8 pre-disable trigger only, deterministic disable cap<=2 no discretionary disabling, post-disable truth<=1/128, pre-disable headline; fail = floor FAIL, overall NOT PASS, ensemble sub-verdict continues",
            "floor AUC: every active family mean admitted-predicate AUC on B >=0.60 and median admitted-predicate AUC on B >=0.75; fail = floor FAIL, overall NOT PASS, ensemble sub-verdict continues",
            "evidence-winner score diagnostic only, never a lock (retired seed-62 self-check)",
        ],
        "ablation_arms": [
            "global-mini-only",
            "pair-mini-only",
            "ensemble-only",
            "ensemble+floor-no-conformal",
            "ensemble+conformal-no-floor",
            "full-candidate",
            "no-distill-hand-predicates-same-ensemble-very-weak-floor",
            "YAMNet-shadow",
            "rules-only",
            "strict-conformal-no-dominant-multi",
            "seed62-extreme-floor-diagnostic-expected-fail",
            "simple-average-combiner",
            "no-jurisdiction",
            "single-mini+honesty",
            "no-oversample",
        ],
        "arms_note": "seed22-strength-floor arm retired as duplicate: it IS the B+D candidate floor now; extreme floor diagnostic only, cannot rescue or gate; no-distill and no-oversample restored (M5); all arms score cached channels, separate verdicts, no rescue/averaging",
        "tradeoff_lock": tradeoff,
        "floor_keep_M5": (
            "holdout: full-candidate story >= ensemble+conformal-no-floor -2/256, OR loss<=4/256 AND "
            "high-confidence-miss reduction vs that arm NET of UNKNOWN increase >= loss (high-confidence miss = named pred, capped "
            "confidence>=0.80, pred!=truth; UNKNOWN never high-conf miss conversions priced via UNKNOWN delta); truth-struck <=2/256; report discordant wins/losses vs no-floor, truth-struck comparator-correct, struck-argmax, struck top-3, struck posterior mass, UNKNOWN delta; keep pass candidate<=no-floor labelled floor tolerated benefit NOT ESTABLISHED, benefit only candidate>no-floor; "
            "activity floor total wrong strikes >=64/256 else switched off/inert (activity by construction, benefit NOT ESTABLISHED by activity alone); "
            "floor-keep fail = floor FAIL = overall NOT PASS; admission floor-keep same arithmetic reported "
            "diagnostic, candidate>=ensemble-only-2 admission lock verbatim gates holdout; comparator shares "
            "alpha/dominance/base models with candidate"
        ),
        "admission_locks_STOP_holdout_unspent": [
            "story<96/128 either half [LOWERED stage1 192/256, scaled runtime same 75%]",
            "bark or bass<5/8 either half [LOWERED 10/16, scaled same 62.5%]",
            "padded-codec<20/32 either half [LOWERED 40/64, scaled same 62.5%]",
            "inseparable families>=7",
            "balance monotonicity<80%",
            "self-check locks fail (producer-sanity/ensemble-proxy STOP; floor budget/AUC floor FAIL overall NOT PASS)",
            "confidence cap-mass>25% named",
            "alpha infeasible (now pre-admission on alpha-select64; admission+holdout unspent)",
            "ensemble direction not shown vs both single minis",
            "candidate trade-off admission numeric/Brier not shown",
            "hunt-fix regression failure",
        ],
        "admission_arm_rule_M6": (
            "candidate fixed pre-draw = full-candidate; candidate locks gate holdout production; ensemble-only "
            "and ensemble+conformal-no-floor locks reported as sub-verdicts beside candidate; no arm switching, "
            "no rescue: candidate lock fail = holdout unspent + overall NOT PASS even if ensemble-only locks pass"
        ),
        "holdout_bars": holdout_bars,
        "bars_verbatim_note": "families/surfaces/mixtures/layout/non-floor bars copied programmatically seed-62 harder 051e58a6; weaker amendment tightens ONLY floor bars (B truth<=1/128, holdout truth<=2/256 empty<=4/256 diagnostic, keep -2/loss<=4 net UNKNOWN, activity>=64); no other bar lowered/raised",
    },
    "ear": {
        "cases": 16,
        "form": "playable MP3 A original/B NPC reconstruction, volume101%+limiter no EQ, owner names own words BEFORE narration reveal, truth/narration sealed hashed, agreement >=13.0/16 (agree1/partial0.5/disagree0, UNKNOWN narration<=0.5); ear cannot rescue machine verdict; ear fail = overall NOT PASS; owner burden listening only",
        "draw": "16 fresh ear cases (1/family, surfaces balanced) holdout ranges/surfaces, parameter tuples disjoint from holdout/admission/train/calibration; produced only after candidate admission locks pass; counted in 2448",
    },
    "burned_excluded": {
        "mechanism": "audio SHA256 or generator-parameter/source hash collision excluded-scored-miss, denominators never shrink; registry assembled+hashed before draw, hash reported at draw; burned regression only, excluded training/selection/proof; fresh story-fix directory, checkpoint/cache keys include manifest hash + owner seed + code hash, no seed-62 cache/checkpoint reuse",
        "sets": [
            "seed62 ALL splits story train/calibration/admission/holdout/ear + music + words (scored or not; admission/holdout unspent but not reusable under changed code)",
            "seed22 admission 512 + all seed22 splits",
            "seed19 run9 sweep/admission",
            "seed8 run8 holdout/sweep/ear",
            "run8/run9 case audio + parameter hashes",
            "stack 13-seed",
            "symbolic v1/v2",
            "FIX2/FIX3 holdouts",
            "pilot clips",
            "ESC-50 draws private never redistributed",
            "shadow 24 known regression only",
            "hunt2 probes",
        ],
        "researcher_degrees_design_on_burned": [
            "weak old floor chosen knowing seed-62 B truth0/empty0/removal8.2% at 10th; weaker 5th percentile + halved budgets + keep/activity chosen after burned known, burned B NOT recomputed at 5th removal UNKNOWN",
            "disable cap<=2 set after burned B recomputation",
            "producer-sanity bar 96/128 set knowing burned teacher 124/128",
            "ensemble-proxy bar 96/128 (ensemble itself unmeasured on burned B)",
            "alpha/dominance split redesign after seed-62 alpha-on-admission design",
            "hard families 2,4,7,12, trade-off lock, lowered bars, cleaner surfaces carried from seed22/62-informed design",
        ],
        "code_freeze_M7": "before draw freeze+hash programme.py, base/mini/fx modules, bundle binary+source, burned registry, manifest; hash coverage includes untracked/generated files used; restart resume same frozen code+seed checkpoint reuse, deterministic regeneration, no redraw/reseed/tuning; bundle rebuild from unchanged source generic target-cpu only as recorded deviation (seed-62 practice)",
    },
    "runtime": {
        "basis": "seed22 producer 0.82s/case; seed-62 story producer estimate 33min/2448 cases",
        "estimate_split_M8": {
            "implementation_pre_seed": "30-60min estimate, separate implement authorization, reuse seed-62 code architecture with floor/self-check/alpha changes; unmeasured",
            "producer": "~33min (2448 x 0.82s)",
            "training_arms_overhead": "unmeasured; total run wall estimate 1-1.5h including producer, overhead, report; estimate not promise",
            "ear_owner": "16 cases listening, owner names first",
        },
        "caps": {"per_programme_wall_hours": 4, "per_case_wall_sec": 10, "workers": 2, "memory_mb_per_process": 2048},
        "cap_enforcement": "4h cap enforced in code, stop-and-report on exceedance, never shrink denominators/drop arms; spent/burned/resume state predeclared: scored splits burned, unscored admission/holdout/ear unspent only if never produced/scored, resume same seed/code only",
        "cache_reuse": "produce each case once, all arms score cached channels; shadow/rules admission/holdout/ear subsets only; checkpoint per case keyed manifest+seed+code hash",
    },
    "verdict_rule": (
        "overall PASS only if ALL: floor budget+AUC pass (PARTIAL allowed, disabled<=2 named, labelled very weak/partial numeric removal~4% UNKNOWN mean allowed~15.4/16 active14-16/16), "
        "producer-sanity+ensemble-proxy pass, candidate admission locks pass, holdout bars pass, trade-off/ensemble/"
        "conformal/floor keep rules pass, ear>=13.0/16; floor FAIL or floor-keep fail at any stage = overall NOT PASS "
        "(owner D2) with ensemble+conformal separate sub-verdict; admission lock fail = holdout unspent; verdicts "
        "separate, no rescue/averaging/arm switching"
    ),
    "pass_meaning": "stage-1 lowered-bars cleaner-surfaces smaller-runtime synthetic story candidate with VERY WEAK floor veto only (removal ~4% UNKNOWN mean allowed ~15.4/16 active14-16/16 partial if disabled; keep/activity may certify tolerance only benefit NOT ESTABLISHED unless candidate>no-floor); NOT strong jurisdiction, NOT blind/real, NOT music identity, NOT song words, NOT gate promotion, NOT CORA; blind real naming still owed; stage-2 old bars/worse surfaces/larger denominators only fresh manifest+seed",
    "failure_attribution": {
        "producer_sanity_fail": "channels/teacher regression; stop, diagnose producer, admission unspent",
        "ensemble_proxy_fail": "ensemble does not beat floor-only evidence level on calibration; stop before admission",
        "floor_budget_or_auc_fail": "very weak floor still strikes truth beyond stricter budget (deep-tail attainability paradox possible) or predicates do not transfer A->B; floor leaves, jurisdiction not earned, overall NOT PASS",
        "floor_keep_fail_or_inert": "very weak veto switched off activity<64, harmful beyond -2/loss4, or tolerated benefit not established; floor leaves in future card, overall NOT PASS",
        "admission_fail": "ensemble does not generalize to harder ranges; story claim bounded train-band, holdout unspent",
        "holdout_fail": "extrapolation bound named; stage-2 not earned",
        "confidence_gap_fail": "calibration saturation bound; no confidence claim",
        "ear_fail": "narration/hearing bound; machine verdict not rescued",
    },
    "rollback": "delete story-fix run directory; seed62/seed22 records, repo v0.28.2.0, proof unchanged; workspace only no commit/push/release/APK/CORA",
    "interpretations_for_owner_approval": [
        "SF-I1 B+D very weak floor weaker amendment: A-only admission, train-only stats, all-train 5th-percentile order-statistic strict< ties never struck, removal ~4% UNKNOWN mean allowed ~15.4/16 active14-16/16, extreme diagnostic only",
        "SF-I2 floor budget/AUC fail continues programme for ensemble sub-verdict but overall capped NOT PASS (owner D2); producer-sanity/ensemble-proxy fail stops before admission",
        "SF-I3 PARTIAL deterministic disable only trigger>1/8 or zero predicates <=2 active>=14/16 post-disable truth<=1/128 pre-disable headline, PASS labelled very weak/partial numeric; >2/budget fail floor FAIL",
        "SF-I4 ensemble-proxy lock >=96/128 on predicate_B, lock only no fitting/selection on B, B reuse (budget/AUC/teacher/proxy) named",
        "SF-I5 alpha/dominance moved off admission: conformal128 = fit64 + alpha-select64, dominance fit64, alpha smallest feasible alpha-select64, infeasible STOP pre-admission; fit64 coarseness bound named",
        "SF-I6 candidate fixed full-candidate gates holdout; ensemble arms sub-verdicts only, no switching/rescue; candidate admission fail leaves holdout unspent even if ensemble passes",
        "SF-I7 ear16 fresh disjoint cases holdout ranges, produced only after admission locks pass, counted in 2448; ear>=13.0/16 gates overall",
        "SF-I8 non-floor bars/families/surfaces/mixtures/layout verbatim seed-62 (2448); weaker amendment tightens floor bars only B truth<=1/128 holdout truth<=2/256 keep -2/loss<=4 net UNKNOWN activity>=64, floor fail NOT PASS unchanged",
        "SF-I9 burned seed62 all splits excluded incl unspent admission/holdout; fresh directory, cache keys manifest+seed+code hash, code/registry freeze before draw",
        "SF-I11 attainability paradox/labels: safer floor may fail halved budget deep-tail floor FAIL NOT PASS no post-hoc change; empty diagnostic implied; keep candidate<=no-floor floor tolerated benefit NOT ESTABLISHED",
        "SF-I10 programme.py skeleton only: hash+seed alone stops implementation-not-authorized; separate implement-and-run authorization required; runtime estimate implementation30-60min + run1-1.5h, 4h cap stop-and-report",
    ],
}

# --- mechanical assertions (smoke arithmetic) ---
lay = manifest["story_track"]["layout"]
assert lay["train_total"] + lay["calibration_total"] + lay["admission"] + lay["holdout"] + lay["ear"] == 2448
assert lay["train_base"] + lay["train_hard_extra"] == lay["train_total"] == 1280
assert sum(lay["calibration_subpartitions"].values()) == lay["calibration_total"] == 640
assert lay["admission_halves"] == [128, 128]
assert len(manifest["story_track"]["families"]) == 16
assert {k:v for k,v in manifest["story_track"]["holdout_bars"].items() if k not in ("truth_struck","empty_allowed")} == {k:v for k,v in story_src["holdout_bars"].items() if k not in ("truth_struck","empty_allowed")}
assert {k:v for k,v in manifest["story_track"]["tradeoff_lock"].items() if k!="floor_keep"} == {k:v for k,v in story_src["tradeoff_lock"].items() if k!="floor_keep"}
assert manifest["story_track"]["families"] == story_src["families"]
assert manifest["story_track"]["surfaces"] == story_src["surfaces"]
assert len(manifest["interpretations_for_owner_approval"]) == 11

out = ROOT / "MANIFEST.json"
out.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
print(out)
print(hashlib.sha256(out.read_bytes()).hexdigest())

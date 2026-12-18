#!/usr/bin/env python3
"""Build the real-bark acquisition manifest (manifest only).

No audio download, metadata probe, training, draw, or seed is
performed by this script. It only writes MANIFEST.json
deterministically and runs arithmetic smoke assertions.
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

MANIFEST = {
    "schema": "tinytunes.real-bark-acquisition/v1",
    "status": "MANIFEST ONLY - stopped at owner hash approval; no audio download, metadata probe, training, draw, or seed authorized",
    "owner_rulings": {
        "date": "2026-12-17",
        "D1_source_route": "FSD50K CC0/CC-BY primary + Freesound direct CC0/CC-BY supplement",
        "D2_scope": "bark-only real material (bass claim frozen at partial 3/3 positives, hum rival miss; bark pass does not advance bass)",
        "D3": "confirm card, acquisition manifest only, stop at hash",
        "all_bars_must_pass": True,
        "ear_law": "ear verification before and after, every time; owner names first",
        "twin": "Modder v4 governs safety/task-card/verification; Modder v5 crucible shadow (sealed journal, kill criteria, conversion log, correction carry); v5 alone not proven default (sealed trial 0/8 better, overhead median +45.5%)",
    },
    "source_card": {
        "path": "workspace/tinytunes-symbolic/world-rules/REAL-BARK-MATERIAL-CARD.md",
        "sha256": "11be155eb5b014d3444236cd382cb0f93c4676fd98ebe50dfd784963735c4b63",
        "stress_path": "workspace/tinytunes-symbolic/world-rules/REAL-BARK-MATERIAL-CARD-STRESS-TEST.md",
        "stress_sha256": "b7016d7f6092ad8f492645fa545872b55a9011b8feba3c923fb683e7dfc45299",
        "stress_score": "32/60, must-changes M1-M13 amended into card section 9 and frozen below",
    },
    "identity_declaration_M1": {
        "this_manifest": "MATERIAL + EAR-GROUNDING ONLY for the real dog-bark symbol",
        "not_authorized": [
            "filling the synthetic 2240-case world-rules machine programme",
            "reporting ear-real + machine-synthetic as one verified symbol",
            "training, classifier fitting, seed draw, universality claim",
        ],
        "future_machine_programme_must_declare": "(a) real-material machine splits with denominators this pool can actually fill, or (b) synthetic story programme under renamed synthetic burst family with no bark claim",
        "claim_ceiling": "L1 ear-verified programme at most; L2 >=3 independent programmes; L3 real disjoint with label-source/disagreement rule; universal reserved; one owner + one pool is not listener universality",
        "synthetic_rename": "synthetic burst / one-body percussive family (formerly labelled bark; not heard as dog barking by owner ear 2026-12-17); fills no real denominator",
    },
    "sources": {
        "primary_FSD50K": {
            "rule": "admit ONLY clips whose per-clip Freesound licence is CC0 or CC-BY; dataset-level CC-BY never substitutes",
            "excluded_licences": ["CC-BY-NC", "CC Sampling+", "CC-BY-SA", "unknown"],
            "metadata": "dev/eval clips_info JSON per-clip licence + uploader mapping; Bark label human-curated, multi-label contamination screened, smeared ancestors (Dog, Animal) do not prove clean single-dog bark",
            "segment_correspondence_M11": "FSD50K segment vs fetched audio correspondence checked by canonical Freesound ID + duration; mismatch = exclusion, counted in rejection log",
        },
        "supplement_Freesound_direct": {
            "rule": "licence verified per sound on its own page/API record; admitted licence values exactly 'Creative Commons 0' or 'Attribution'; 'Attribution NonCommercial' banned",
            "description_screening": "mandatory; human imitation, synthesis, sound-effect renders, dog-like human vocalization are rivals or exclusions, never positives; silent description means ear-before is the test, not the title",
            "route": "preview vs original declared per clip; preview codec is a named surface, original fidelity never claimed from preview; Freesound API non-commercial terms respected, private research, no redistribution",
            "account_burden": "owner never creates accounts or API keys; if original download requires an account/OAuth not already available, use declared preview surface or STOP and report - burden never transferred to owner",
        },
        "excluded_routes": {
            "ESC50_ESC10": "not in admitted pool under owner D1 route; also avoids burned corpus-blind reuse",
            "UrbanSound8K_NC": "outside admitted pool; private diagnostic only if separately ruled, never denominators, never claim, never rescue licence/pool STOP",
            "AudioSet_audio": "rejected, no audio rights",
            "Wikimedia_Commons": "not in admitted pool under owner D1 route",
            "owner_recording": "optional supplement only, never required; private-only owner clips outside admitted pool, never denominators",
        },
    },
    "metadata_probe_plan_M2": {
        "when": "only after owner approves this manifest hash AND separately authorizes acquisition; probe itself is metadata only, no audio",
        "steps": [
            "1. Obtain FSD50K clips_info metadata only; if obtainable only inside the multi-GB archive, STOP and report re-cost - archive download is not authorized by this manifest",
            "2. Count Bark-class clips by per-clip licence (CC0/CC-BY/NC/Sampling+), uploader, duration band; report Bark-subset CC0/CC-BY count (currently UNKNOWN - pool existence unproven)",
            "3. Freesound API metadata counts for bark search filtered CC0/Attribution, with description-screen pass estimate from metadata text only",
            "4. Probe report gates acquisition: if eligible counts cannot plausibly fill pool minima after screens, STOP NOT ESTABLISHED, bars never shrink",
        ],
        "probe_output": "counts table + route feasibility + account/API burden statement; no clip selection by ear, no audio fetched",
    },
    "pool_minima_M3_M5": {
        "positives_min": 48,
        "positives_primary_form_strata": {"single_bark_min": 12, "repeated_or_bout_min": 12, "other_or_mixed_remainder": "fills to >=48"},
        "positives_context_tags_overlapping": {"distant_or_noisy_bed_min": 8, "indoor_or_enclosed_impression_min": 8},
        "rivals_min": 36,
        "rivals_primary_strata_min": {
            "layered_multi_dog": 6,
            "echo_or_unison": 4,
            "clap_drum_bassdrum": 6,
            "human_imitation": 4,
            "knock_household_percussive": 4,
            "other_animal_or_speech_shout": 4,
            "remainder_any_rival": "fills to >=36 (strata minima sum 28)",
        },
        "distinct_uploaders": {"admitted_pool_min": 24, "positives_min": 16, "rivals_min": 12, "before_ear_set_min": 8, "after_ear_set_min": 8},
        "calibration_quarantine": ">=4 surplus clips (2 positive, 2 rival) quarantined for unscored calibration exemplars; not counted in 48/36, never proof splits",
        "below_minima": "STOP NOT ESTABLISHED; denominators and bars never shrink to fit pool",
        "duration_rule": "admitted natural duration 0.5-15.0 s; no trimming that removes decay/silence grammar without naming transform; speech/music presence = rival stratum or exclusion from positives, never silent positive",
        "consumption_arithmetic": "before-ear burns 6 positive + 6 rival; after-ear reserves disjoint 6 + 6; remainder >=36 positive / >=24 rival for any future declared splits - this pool does NOT fill synthetic 768/640/256/256 denominators and no such claim is made",
    },
    "selection_rule_M4_M13": {
        "method": "metadata-first deterministic hash-rank within primary stratum after licence/disjoint/description screens",
        "rank_key": "sha256('real-bark-acquisition-v1|<primary_stratum>|<canonical_freesound_id>') ascending; frozen before any seed",
        "seed_role": "future seed, only after manifest hash approval + ear-before pass, draws split assignment/transform/order from admitted pool only; seed never selects licence pool, never searches for a passing pool; no seed is luckier than another",
        "screener_instruments": {
            "licence": "per-clip licence record (FSD50K clips_info / Freesound page-API), binary CC0/CC-BY",
            "description": "declared keyword/rule screen for imitation/synthesis/speech/music/other-animal, rules published in acquisition stage report before selection",
            "privacy": "100% description screen + 100% speech-presence screen of admitted candidates (automated screen if available, else Muse listens in full); flagged clips second-checked; 0 admitted with flagged private speech/identity",
            "fingerprint": "near-duplicate screen below",
            "ear": "owner ear only at sealed ear gates; cherry-picking by ear before ear gate forbidden for Muse and owner",
        },
        "rejection_log": "counts by reason (licence, description, duration, privacy, duplicate, correspondence, disjointness, stratum-full) published in acquisition stage report; rejected candidates counted, never silently dropped after selection",
    },
    "disjointness_registry_M6_M7_M8": {
        "canonical_key": "Freesound ID across FSD50K and Freesound direct; same ID = same recording everywhere, one split only",
        "level_A_required": "disjoint source recording across before-ear, calibration quarantine, any future train/calibration/admission/holdout, after-ear; no slices/windows of one recording in two splits",
        "level_B_required": "uploader-disjoint across before vs after ear sets and across any future train/calibration vs admission/holdout where uploader known; after-ear clips disjoint from holdout scoring clips (no declared-reuse downgrade in this manifest)",
        "level_C_bound": "disjoint dog/session claimed only if description/metadata proves it; same uploader + same described dog/location = same session proxy, one split; absence of dog identity caps claim wording, not automatic STOP if Level A+B and uploader minima pass; if Level A+B cannot pass, STOP",
        "near_duplicate_screen": "suspected duplicate if same canonical ID, or audio fingerprint cosine >=0.98 with duration difference <=0.1 s, or same uploader + near-identical title/description; suspected duplicates quarantined and counted, quarantine count reported; method/threshold frozen here, implementation verified at acquisition",
        "burned_registry_excluded": [
            "ESC-50 corpus-blind draws (route excluded entirely)",
            "synthetic seed-8/19/22/62/11 material and stopped BEFORE-ear synthetic clips",
            "any clip listened to in an ear gate is burned for training/proof after listening",
            "calibration quarantine clips never enter proof splits",
        ],
    },
    "licence_evidence_M10_M11": {
        "binary_rule": "admitted pool 100% CC0/CC-BY per-clip verified; NC/Sampling+/SA/unknown = 0 admitted, no exceptions, no diagnostic rescue",
        "per_clip_record": [
            "canonical Freesound ID", "source route", "source URL", "uploader",
            "licence name", "licence URL", "attribution text (CC-BY)",
            "licence evidence snapshot: retrieval date + page/API record SHA-256",
            "duration", "sample rate/channels", "tags", "description SHA-256",
            "primary stratum + context tags", "split assignment",
            "local file SHA-256", "transform history (none/preview-codec/presentation gain)",
            "privacy screen result", "burned-registry check result",
            "segment-correspondence check result (FSD50K route)",
        ],
        "privacy_and_repo": "audio stays local/private, never in MIT repo; public artefacts carry metadata + hashes + attribution only; reject intelligible private speech, names, addresses, identifiable children, location-revealing description; CC licence does not clear voice/privacy rights",
    },
    "ear_gates_bark_only": {
        "before_ear_pre_seed": {
            "clips": 12, "composition": "6 positive real bark + 6 rival, strata counts not disclosed before naming",
            "protocol": "owner names first in own words + confidence low/medium/high; both/neither/other/unknown first-class; one replay per clip allowed and counted; randomized order by predeclared hash; calibration exemplars unscored, labelled, from quarantine",
            "presentation": "playable MP3, loudness-normalized presentation gain to -16 LUFS integrated, true peak <= -1 dBTP, no EQ; preview-codec surface declared per clip in package manifest; owner collection never required",
            "acceptable_sets_M9": "sealed + hashed before listening, English+Bangla: positive agree = bark/dog barking/কুকুরের ডাক; layered agree = two dogs/layered/both barking (plain 'dog barking' on layered = boundary response, NOT rival agreement, reported as boundary-unknown count); echo agree = echo/distant bark with echo named; imitation agree = human/imitation/not dog; clap/drum/knock agree = named percussive/other/not dog",
            "bars_all_must_pass": {"agreement_min": "9/12", "positive_min": "5/6", "rival_min": "4/6", "slack_note": "sub-bars 5/6+4/6 sum exactly to 9/12, zero slack beyond sub-bars"},
            "fail": "STOP, seed unspent, material correction = fresh pool/manifest/before-set; no tuning on listened clips; decline before start = NOT ESTABLISHED; stop after start = NOT PASS incomplete, recorded honestly",
            "burden_estimate": "~18-24 min owner listening/naming, one session <=45 min; Muse collects/screens/packages",
        },
        "after_ear_post_result": {
            "clips": 12, "composition": "disjoint reserved 6 positive + 6 rival symbol-context clips, selection predeclared/hashed before any machine scoring, blind to outcome",
            "protocol": "owner names then points (unit extent) before citation reveal; acceptable sets sealed as before-ear",
            "bars_all_must_pass": {"agreement_min": "9/12", "positive_min": "5/6", "rival_min": "4/6", "pointing_precision_min": 0.8, "pointing_recall_min": 0.8},
            "fail": "overall NOT PASS even if machine passes; no tuning on after clips; remediation = fresh card/manifest/seed/clips",
            "burden_estimate": "~30 min owner naming+pointing, split sessions <=45 min",
        },
        "attainability_named": "at true 85% per-clip agreement one 12-clip ear gate passes p~0.74, before+after joint ~0.55; at 90% joint ~0.77; bars unchanged, expected attempts priced before confirmation",
        "detector_audit": "may accompany, never override ear; detector already passed once (bark P0.8488/R0.8831 on burned synthetic) while owner ear failed the material",
    },
    "material_bars_all_must_pass": [
        "licence 100% CC0/CC-BY per-clip verified, 0 NC/Sampling+/SA/unknown admitted",
        "pool >=48 positives + >=36 rivals with per-stratum minima, or STOP NOT ESTABLISHED",
        "distinct uploaders >=24 pool, >=16 positives, >=12 rivals, >=8 each ear set",
        "disjointness Level A 100%, Level B 100% where uploader known; duplicates quarantined+counted",
        "privacy 0 admitted flagged clips",
        "ear-before bars 9/12, 5/6, 4/6; fail STOP seed unspent",
        "ear-after bars 9/12, 5/6, 4/6, pointing precision+recall >=80%; fail overall NOT PASS",
        "no denominator shrinking, no rescue, no averaging, no synthetic filling real denominators",
    ],
    "runtime_burden_estimate_not_promise": {
        "metadata_probe": "30-60 min machine (metadata only)",
        "acquisition_screening": "selected-clip fetch + per-clip licence re-verification + description/privacy/fingerprint screens: 1.5-3.5 h machine depending route/API limits and rejection attrition (attrition unknown until probe)",
        "owner_burden": "before-ear ~18-24 min + after-ear ~30 min, split sessions; no collection, no account creation, no recording required",
        "failure_meaning": "licence/pool fail = material NOT ESTABLISHED; ear-before fail = symbol not grounded in this pool (presentation confounds named, not silently read as grammar falsification); machine fail after ear pass = grammar/bundle falsified or bounded in its own future manifest",
    },
    "interpretations_for_owner_approval": {
        "RB-I1": "bark-only scope; bass frozen partial, bark result does not advance bass",
        "RB-I2": "material+ear-grounding identity only; no synthetic programme filling, no combined symbol claim",
        "RB-I3": "pool existence NOT ESTABLISHED until metadata probe counts Bark CC0/CC-BY; probe is metadata only and separately authorized after hash",
        "RB-I4": "if FSD50K clips_info needs full archive, STOP/report; archive download not authorized here",
        "RB-I5": "preview route declared per clip as named surface; owner never creates account/API key; original-fidelity never claimed from preview",
        "RB-I6": "hash-rank selection frozen before seed; seed later draws splits/order only, never pool selection",
        "RB-I7": "duration admitted 0.5-15.0 s natural; presentation loudness -16 LUFS / peak -1 dBTP, no EQ, one counted replay",
        "RB-I8": "layered plain 'dog barking' = boundary-unknown, not rival agreement; echo must name echo",
        "RB-I9": "after-ear 12 disjoint reserved clips (bark-only), selection hashed before machine scoring; no holdout reuse",
        "RB-I10": "calibration quarantine >=4 surplus clips outside 48/36 denominators, never proof",
        "RB-I11": "privacy screen 100% description + speech-presence; flagged second check; 0 admitted flagged",
        "RB-I12": "skeleton programme STOP; acquisition/probe/download each need separate owner authorization after hash approval",
    },
    "authorization_boundary": "This manifest authorizes nothing beyond its own hash approval gate. Metadata probe, audio acquisition, ear package production, seed, training, and any machine programme each require separate explicit owner authorization naming that step.",
    "proof_label": "tuned-on-known / calibrated-on-fixtures; repo v0.28.2.0 unchanged; CORA waits",
}


def smoke(m):
    pool = m["pool_minima_M3_M5"]
    rival_minima = sum(v for k, v in pool["rivals_primary_strata_min"].items()
                       if isinstance(v, int))
    assert rival_minima == 28 and rival_minima <= pool["rivals_min"]
    assert pool["positives_min"] == 48 and pool["rivals_min"] == 36
    assert pool["positives_primary_form_strata"]["single_bark_min"] == 12
    assert pool["positives_primary_form_strata"]["repeated_or_bout_min"] == 12
    assert pool["distinct_uploaders"]["admitted_pool_min"] == 24
    before = m["ear_gates_bark_only"]["before_ear_pre_seed"]
    after = m["ear_gates_bark_only"]["after_ear_post_result"]
    assert before["clips"] == 12 and after["clips"] == 12
    assert before["bars_all_must_pass"]["agreement_min"] == "9/12"
    assert after["bars_all_must_pass"]["pointing_precision_min"] == 0.8
    assert len(m["interpretations_for_owner_approval"]) == 12
    assert len(m["material_bars_all_must_pass"]) == 8
    assert m["owner_rulings"]["all_bars_must_pass"] is True
    return True


def main():
    smoke(MANIFEST)
    text = json.dumps(MANIFEST, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    out = HERE / "MANIFEST.json"
    out.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"wrote {out} sha256={digest} smoke=PASS")


if __name__ == "__main__":
    main()

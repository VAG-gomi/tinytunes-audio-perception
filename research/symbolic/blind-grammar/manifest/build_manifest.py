#!/usr/bin/env python3
"""Build MANIFEST.json for blind-naming stage G2. Manifest only.

Deterministic: no timestamps, no absolute paths, no network, no audio,
no seed, no draw. Re-running must reproduce MANIFEST.json byte-for-byte
(unless a pinned source file changed, which must change the hash).
Stop point: owner approval of the manifest hash + interpretations.
Seed/draw/acquisition/training are NOT authorized by this manifest.
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
BG = HERE.parent            # blind-grammar/
SYM = BG.parent             # tinytunes-symbolic/

PINNED_FILES = [
    "blind-grammar/manifest/build_manifest.py",
    "blind-grammar/manifest/programme.py",
    "blind-grammar/integrity/integrity.py",
    "blind-grammar/integrity/test_integrity.py",
    "blind-grammar/metadata-probe/probe.py",
    "blind-grammar/metadata-probe/counts.json",
    "blind-grammar/metadata-probe/PROBE-REPORT.md",
    "blind-grammar/G0-G1-INTEGRITY-POOL-CARD.md",
    "blind-grammar/BLIND-GRAMMAR-ROADMAP.md",
    "UNKNOWNS-REGISTRY.md",
    "PARALLEL-REBUILD-ROADMAP.md",
]

# Strata: required label + allowed family set copied mechanically from
# metadata-probe/probe.py (Tier-A = required present AND labels subset
# of family). Acceptable names are for OWNER EAR free naming only;
# machine output must be the canonical token exactly (see scoring).
STRATA = [
    {
        "id": "dog_bark",
        "required_labels": ["Bark"],
        "allowed_family_labels": ["Animal", "Bark", "Dog",
            "Domestic_animals_and_pets", "Growling", "Whimper_(dog)"],
        "acceptable_en": ["dog bark", "dog barking", "barking dog", "bark", "dog"],
        "acceptable_bn": ["কুকুরের ঘেউ ঘেউ", "কুকুর ডাকছে", "কুকুরের ডাক",
                          "ঘেউ ঘেউ", "কুকুর"],
        "probe_pool_clips": 67, "probe_uploaders": 61,
    },
    {
        "id": "bird_vocal",
        "required_labels": ["Bird_vocalization_and_bird_call_and_bird_song"],
        "allowed_family_labels": ["Animal", "Bird",
            "Bird_vocalization_and_bird_call_and_bird_song",
            "Chirp_and_tweet", "Caw", "Crow", "Duck", "Goose", "Owl",
            "Pigeon_and_dove", "Squawk", "Wild_animals"],
        "acceptable_en": ["bird", "bird call", "bird song", "bird chirping",
                          "chirping", "duck", "goose", "owl", "crow",
                          "pigeon", "dove"],
        "acceptable_bn": ["পাখির ডাক", "পাখি ডাকছে", "কিচিরমিচির",
                          "পাখির গান", "পাখি", "হাঁসের ডাক", "পেঁচার ডাক",
                          "কাকের ডাক"],
        "probe_pool_clips": 407, "probe_uploaders": 197,
    },
    {
        "id": "human_speech",
        "required_labels": ["Speech"],
        "allowed_family_labels": ["Child_speech_and_kid_speaking",
            "Conversation", "Female_speech_and_woman_speaking",
            "Human_voice", "Male_speech_and_man_speaking",
            "Narration_and_monologue", "Speech"],
        "acceptable_en": ["human speech", "person speaking", "people talking",
                          "speech", "talking", "voice speaking"],
        "acceptable_bn": ["মানুষের কথা", "মানুষ কথা বলছে", "কথা বলা",
                          "মানুষের কণ্ঠস্বর"],
        "probe_pool_clips": 685, "probe_uploaders": 151,
    },
    {
        "id": "piano_tonal",
        "required_labels": ["Piano"],
        "allowed_family_labels": ["Keyboard_(musical)", "Music",
            "Musical_instrument", "Piano"],
        "acceptable_en": ["piano", "piano playing"],
        "acceptable_bn": ["পিয়ানো", "পিয়ানো বাজনা"],
        "probe_pool_clips": 431, "probe_uploaders": 87,
    },
    {
        "id": "guitar_plucked",
        "required_labels": ["Guitar"],
        "allowed_family_labels": ["Acoustic_guitar", "Banjo", "Bass_guitar",
            "Electric_guitar", "Guitar", "Mandolin", "Music",
            "Musical_instrument", "Plucked_string_instrument", "Ukulele"],
        "acceptable_en": ["guitar", "guitar playing", "acoustic guitar",
                          "electric guitar", "bass guitar", "banjo",
                          "mandolin", "ukulele"],
        "acceptable_bn": ["গিটার", "গিটার বাজনা", "ব্যাঞ্জো", "ম্যান্ডোলিন",
                          "উকুলেলে"],
        "probe_pool_clips": 775, "probe_uploaders": 189,
    },
    {
        "id": "drum_percussion",
        "required_labels": ["Drum"],
        "allowed_family_labels": ["Bass_drum", "Crash_cymbal", "Cymbal",
            "Drum", "Drum_kit", "Hi-hat", "Mallet_percussion", "Music",
            "Musical_instrument", "Percussion", "Snare_drum", "Tambourine"],
        "acceptable_en": ["drum", "drums", "drum kit", "percussion",
                          "snare drum", "bass drum", "hi-hat", "cymbal",
                          "tambourine"],
        "acceptable_bn": ["ড্রাম", "ড্রাম বাজনা", "সিম্বল", "তাম্বুরিন"],
        "probe_pool_clips": 994, "probe_uploaders": 161,
    },
    {
        "id": "rain_water",
        "required_labels": ["Rain"],
        "allowed_family_labels": ["Drip", "Ocean", "Rain", "Raindrop",
            "Splash_and_splatter", "Stream", "Thunder", "Thunderstorm",
            "Water"],
        "acceptable_en": ["rain", "rainfall", "raining", "rain sound",
                          "rain and thunder"],
        "acceptable_bn": ["বৃষ্টি", "বৃষ্টির শব্দ", "বৃষ্টি পড়ছে",
                          "বৃষ্টি ও বজ্রপাত"],
        "probe_pool_clips": 307, "probe_uploaders": 195,
    },
    {
        "id": "vehicle_engine",
        "required_labels": ["Engine"],
        "allowed_family_labels": ["Accelerating_and_revving_and_vroom",
            "Bus", "Car", "Engine", "Idling", "Motor_vehicle_(road)",
            "Motorcycle", "Traffic_noise_and_roadway_noise", "Truck",
            "Vehicle"],
        "acceptable_en": ["vehicle engine", "car engine", "engine",
                          "vehicle", "motor vehicle", "car", "truck",
                          "bus", "motorcycle"],
        "acceptable_bn": ["গাড়ির ইঞ্জিন", "ইঞ্জিনের শব্দ",
                          "যানবাহনের শব্দ", "গাড়ির শব্দ", "মোটরসাইকেল",
                          "বাস", "ট্রাক"],
        "probe_pool_clips": 393, "probe_uploaders": 202,
    },
]


def sha256_file(rel):
    return hashlib.sha256((SYM / rel).read_bytes()).hexdigest()


def build():
    strata = []
    for s in STRATA:
        strata.append({
            **s,
            "set_a_clips": 20,
            "reserve_b_clips": 20,
            "min_admitted_pool_clips": 40,
            "min_uploaders_in_pool": 16,
            "max_clips_per_uploader_per_set": 5,
            "per_stratum_bar_correct_of_20": 14,
            "per_stratum_unknown_cap_of_20": 6,
            "ear_subset_clips_from_set_a": 3,
            "probe_counts_are_upper_bound": True,
        })
    return {
        "manifest_id": "blind-naming-g2-manifest-v1",
        "date": "2026-12-17",
        "stage": "G2 blind naming (manifest only; stop at hash before seed)",
        "status": "STOPPED_AT_HASH_AWAITING_OWNER_APPROVAL",
        "owner": "Shariya Kabir",
        "proof_state_before": "tuned-on-known / calibrated-on-fixtures (+U31 never-calibrated debt)",
        "published_version_unchanged": "v0.28.2.0 zip+SHA, no APK",
        "cora": "waits; this manifest authorizes no CORA dataset or learning",
        "twin": {
            "v4": "governs: baseline, task card, verification, reversible handover",
            "v5": "crucible shadow only: sealed journal, kill criteria, conversion log, correction carry; v5 alone not proven default",
        },
        "authorization_boundary": {
            "authorized_now": ["build and hash this manifest",
                               "programme skeleton that refuses every stage"],
            "not_authorized": ["seed", "draw", "audio download/acquisition",
                               "training", "candidate run", "ear session",
                               "scoring", "push", "release", "any naming claim"],
            "next_gate": "owner approves/amends/stops this hash + interpretations I1-I10; approval of THIS hash still does not authorize seed until pre-seed gates G-a..G-e close under an amended manifest hash",
        },
        "baseline_fail_known": {
            "pilot_strict": "2/6", "corpus_blind_seed7_strict": "5/24",
            "fix2_fix3": "failed pre-stated bars; sets burned",
            "real_bark_ear_before": "FAIL 4/12, seed unspent (gates grammar, not this manifest)",
        },
        "vocabulary": {
            "canonical_machine_tokens": [s["id"] for s in STRATA] + ["UNKNOWN"],
            "machine_rule": "candidate/adapter output must be exactly one canonical token per clip; any other string is scored UNKNOWN (a miss) and logged verbatim",
            "adapter_rule": "if the frozen candidate natively emits other names, a deterministic raw->canonical mapping table must be pinned in an amended manifest before seed; unmapped raw output = UNKNOWN; mapping derived from candidate vocabulary only, never from pool/ear/scored material; no mapping may be created or edited after predictions",
            "ear_rule": "owner names in own words (EN or Bangla); scored against acceptable_en/acceptable_bn per stratum after normalization (case, surrounding punctuation/whitespace only); anything else = not that stratum; no post-hoc 'close enough' additions",
            "identity_claim_definition": "any output (token, raw_output, or evidence field) finer than the stratum token (brand/model/person/speaker identity/breed/species-beyond-stratum/exact words) is an identity claim; the stratum token itself (e.g. piano_tonal) is not",
            "speech_scope": "human_speech tests speech-kind/presence only; words, language, speaker identity out of scope",
            "silence_noise_scope": "OUT of scope in this manifest (U52); adding silence/noise strata requires a new manifest hash; voice-presence U18 is measured only inside human_speech and earns no separate >=85% claim",
        },
        "strata": strata,
        "counts": {
            "strata": 8, "set_a_total": 160, "reserve_b_total": 160,
            "ear_subset_total": 24, "ear_per_stratum": 3,
            "calibration_clips": 8,
            "calibration_rule": "1 per stratum, labelled, separate session/section, never scored, never in A/B, burned after use, disjoint at recording+uploader level",
            "denominators_never_shrink": True,
            "core_stratum_rule": "all 8 strata are core for this claim; any stratum below minima at pool freeze = STOP + NOT ESTABLISHED for that stratum, no smaller exam under the same claim, no synthetic/easier substitution",
        },
        "bars_all_must_pass_no_rescue": [
            {"bar": "headline_strict", "value": ">=128/160 (80%)",
             "provenance": "[inherited] gap M1 via registry M4/U01"},
            {"bar": "per_stratum_floor", "value": "every stratum >=14/20; no stratum zero identity-held without named cause",
             "provenance": "floor [proposal G0-G1 card]; no-zero-cause [inherited U02/M4]"},
            {"bar": "identity_claims", "value": "0",
             "provenance": "[inherited U01/U15]"},
            {"bar": "unknown_rate", "value": "<=24/160 (15%) overall AND <=6/20 per stratum; UNKNOWN counts as miss",
             "provenance": "overall [proposal]; per-stratum cap [proposal this manifest, anti-dumping]"},
            {"bar": "ear_owner_vs_sealed", "value": ">=18/24",
             "provenance": "[proposal values; ear subset inherited M11]"},
            {"bar": "ear_owner_vs_machine", "value": ">=15/24, reported beside",
             "provenance": "[proposal]"},
            {"bar": "hash_chain", "value": "complete, entry hashes owner-shown each step, all verify at reveal",
             "provenance": "mechanism [proposal]; prediction-before-reveal [inherited U01]"},
            {"bar": "integrity_checks", "value": "every registry field backed by executed check + evidence hash; any asserted-not-checked field = stage FAIL",
             "provenance": "[inherited direction U42/U45/U54]"},
            {"bar": "confidence", "value": "reported in bins beside accuracy + high-confidence (>=0.9) miss count + null rate (null >15% = confidence verdict NOT ESTABLISHED); NON-gating for naming, gating for any CORA-bound data until U03/U31 bars land",
             "provenance": "[inherited roadmap 4.3]"},
        ],
        "confidence_field": {
            "required_per_prediction": True,
            "type": "float in [0,1] or null (null = confidence UNKNOWN, counted and reported, never imputed)",
            "bins": ["[0,0.5)", "[0.5,0.75)", "[0.75,0.9)", "[0.9,1]", "null"],
        },
        "pool_admission": {
            "source": "FSD50K per-clip records only (metadata probe source); any added source = amended manifest",
            "licence_exact_strings": [
                "CC0-1.0", "CC-BY-3.0", "CC-BY-4.0",
                "http://creativecommons.org/publicdomain/zero/1.0/",
                "https://creativecommons.org/publicdomain/zero/1.0/",
                "http://creativecommons.org/licenses/by/3.0/",
                "https://creativecommons.org/licenses/by/3.0/",
                "http://creativecommons.org/licenses/by/4.0/",
                "https://creativecommons.org/licenses/by/4.0/"],
            "licence_rule": "per-clip CC0/CC-BY only, licence snapshot hashed per clip, attribution file generated from registry; NC/ND/unknown/other CC-BY versions excluded unless amended manifest pins them; dataset-level licence admits nothing",
            "tier_rule": "Tier-A mechanical only: required label present AND all labels inside allowed family; any human-judged tier = inspection = clip burned/excluded",
            "duration_sec": [2.0, 30.0],
            "duration_note": "[proposal] bounds fixed here before pool freeze; attrition from these bounds is unmeasured and may kill a stratum honestly",
            "disjointness": "no clip/recording/session/uploader shared with training, fixtures, calibration, ear, A vs B, or any burned set; same uploader across strata excluded; A and B uploader-disjoint within each stratum; <=5 clips/uploader within each of A and B per stratum (25% cap)",
            "near_duplicate": {"jaccard_threshold": 0.80,
                               "duration_tolerance": 0.10,
                               "fingerprint_algorithm": "NOT YET PINNED - pre-seed gate G-c: name algorithm+version, pass positive controls (same-recording crops/codecs fire, distinct do not) before pool freeze; missing fingerprint tokens = exclusion"},
            "counts_reconciled": "candidate/admitted/excluded-by-reason counts published and summing exactly",
            "probe_evidence": "metadata-only 8/8 strata meet minima; counts are an UPPER BOUND (duration/description/modifier attrition + M10 consolidation unmeasured); dog_bark thinnest 67 clips/61 uploaders",
        },
        "burned_registry_consolidation_M10": {
            "status": "PLAN ONLY, not executed in this manifest stage",
            "plan": [
                "inventory every programme's scored/ear/calibration/audited/revealed material: pilot 6, corpus-blind seed7 24, FIX2/FIX3, seed-11, seed-62, synthetic BEFORE-ear, real-bark ear-before + acquisition registry (91 IDs/70 uploaders already excluded in probe), harder-exam, displacement run8/9, merged seed-22, shadow/mini sets",
                "one append-only registry; entry = audio sha256, source id, recording/session id, uploader id, duration, fingerprint tokens, programme, date, reason burned; corrections appended, never removed",
                "counts reconciled per programme (inventoried vs known-scored); a programme not yet inventoried = UNKNOWN contamination and blocks pool admission for strata it could contaminate",
                "registry canonical self-hash recorded at pool step of hash chain; admission query result logged per clip (executed check, not asserted)",
            ],
            "gate": "pool freeze blocked until consolidation complete or affected strata declared NOT ESTABLISHED",
        },
        "hash_chain": {
            "stages_in_order": ["manifest", "pool", "seed", "sealed_labels",
                                "prediction", "ear", "score"],
            "entry_hash_owner_shown_each_step": True,
            "entry_fields": ["stage", "artifact_sha256",
                             "producer_fingerprint", "prev_entry_sha256",
                             "entry_sha256"],
            "prediction_artifact": "canonical JSON: predictions sorted by opaque clip id, each {clip_id, token, confidence, raw_output}; sha256 of canonical form; entry hash shown to owner BEFORE ear and BEFORE any label reveal",
            "ear_artifact": "hash covers ear answers + loudness-verification record + ear package hash",
            "sealed_labels": "labels file hashed and unopened until score; predictor gets opaque shuffled ids, stripped metadata, no filenames/labels/network/fingerprint-lookup (any = attempt void)",
            "violation": "out-of-order/duplicate/hash-mismatch = attempt void, reported as such, set burned anyway",
            "bound": "blindness is procedural/mechanical, not cryptographic against a cheating operator",
        },
        "ear_protocol": {
            "subset": "24 clips, 3 per stratum, drawn by owner seed from set A (subset of A by design; disjoint from B and calibration)",
            "owner_names_first": "own words, before machine or sealed labels shown; one-by-one; identity echo-back per clip; no 'rest are X' default; calibration separate+labelled+never scored",
            "loudness": "achieved level verified per delivered clip and recorded; no limiter-by-default on ear material; deviation stated, not assumed (U53)",
            "burden": "hash approval minutes + one seed seconds (later gates) + ear 24 scored + 8 calibration clips, ~30-45 min total split into sessions <=25 min; zero collection burden",
            "fail_rule": "ear fail = overall NOT PASS; no clip removed to rescue",
        },
        "attempt_governance": {
            "attempts_per_frozen_candidate": 1,
            "seed": "owner seed only, given after amended manifest hash; Muse-picked seed forbidden for this claim; no seed searching/reseed/tuning on scored material",
            "fail": "set burned; new attempt = changed candidate + fresh manifest + fresh pool partition + owner ruling",
            "repair_guard": "post-freeze code change voids attempt unless predeclared non-scoring allowlist + named regression suite passes + repair ledger appended (never overwritten) + no scored material produced or it is burned and attempt restarts",
            "cache_freeze": "producer fingerprint over candidate binary + every imported module + config + pool/draw/predict/score scripts + integrity library; cache key includes audio+producer+config+schema+stage; audio-only hit refused",
        },
        "candidate": {
            "identity": "NOT PINNED in this manifest (M8)",
            "gate_G_a": "before seed: amended manifest pins candidate binary/code hash + config hash + adapter mapping (if any); if confidence/proof fix changes candidate first, that changed candidate is what gets pinned, under the new hash",
        },
        "pre_seed_gates": [
            "G-a candidate identity + adapter mapping pinned (amended hash)",
            "G-b M10 burned-registry consolidation executed + reconciled",
            "G-c fingerprint algorithm/version pinned + positive controls pass",
            "G-d pool built by frozen script, admission checks executed+logged, counts reconciled, pool entry hash owner-shown; any stratum below minima = STOP/NOT ESTABLISHED",
            "G-e owner rules pass-counts-toward-CORA (I6) and approves amended manifest hash + interpretations; only then owner seed",
        ],
        "grammar_gate": "grammar starts only after fresh real-bark ear-before PASS (>=9/12, >=5/6 positives, >=4/6 rivals, all must pass; diag-D1-D4+U09 rulings owed) and ear before+after every gated symbol; this blind manifest neither starts grammar nor substitutes for ear grounding",
        "interpretations_for_owner_approval": [
            "I1 PASS means: this frozen candidate names these 8 FSD50K Tier-A CC0/CC-BY kinds blind at >=80% strict with all floors/ear/chain bars; it does not mean universal hearing, real-world all-audio naming, words, identity, or confidence truth",
            "I2 FAIL means blind naming remains FAIL-known for this candidate; set burned; diagnosis from misses, never tuning on the same set",
            "I3 denominators fixed 160/20/24; UNKNOWN is a miss; no clip/stratum removal after draw for any reason except attempt-void integrity breach (then whole attempt void + burned)",
            "I4 acceptable EN/Bangla lists above are complete for ear scoring; additions after ear = new manifest, never rescore",
            "I5 silence/noise out of scope, speech = kind/presence only, no separate voice-presence claim",
            "I6 [proposal, owner rules before seed] PASS counts toward CORA answers for these 8 kinds only as naming evidence; CORA dataset still needs confidence bars + known-answer dataset bars; PASS alone authorizes no CORA learning",
            "I7 reserve B stays sealed/uninspected for post-grammar re-test; A-informed design disclosed then; if B cannot be filled, re-test acquires fresh material",
            "I8 ear subset is part of set A (owner hears 24 of the 160); owner-vs-sealed checks material/label validity, owner-vs-machine checks ear agreement; both gate",
            "I9 probe counts are upper-bound feasibility, not admission; pool freeze may still STOP on attrition/M10/fingerprint gates",
            "I10 approving this hash approves design+interpretations only; seed requires amended hash closing G-a..G-e",
        ],
        "pinned_source_files": [
            {"path": p, "sha256": sha256_file(p)} for p in PINNED_FILES
        ],
        "checker": {
            "integrity_library": "blind-grammar/integrity/integrity.py (g0g1-integrity-1), 23/23 synthetic-fixture tests pass at card time; synthetic evidence proves checker logic only",
            "adoption": "future programme adopts it via producer fingerprint + freeze; until then old programmes' D-a..D-d defects remain open",
        },
        "rollback": "delete blind-grammar/manifest/; nothing else references it; no commit/push/release",
    }


def canonical_text(manifest):
    return json.dumps(manifest, sort_keys=True, indent=2,
                      ensure_ascii=False) + "\n"


def main(argv):
    text = canonical_text(build())
    out = HERE / "MANIFEST.json"
    if "--check" in argv:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            print("CHECK FAIL: MANIFEST.json differs from reproducible build")
            return 1
        print("CHECK PASS: MANIFEST.json reproducible")
    else:
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out.name}")
    print("sha256:", hashlib.sha256(text.encode("utf-8")).hexdigest())
    print("STOP: manifest only, awaiting owner hash approval; no seed/draw")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

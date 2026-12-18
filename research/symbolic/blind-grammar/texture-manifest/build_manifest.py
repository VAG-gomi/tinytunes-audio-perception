#!/usr/bin/env python3
"""Build amended MANIFEST.json for Design A texture blind exam. Manifest only.

Amendment v9 2026-12-18: owner accepted v8 bound, power gate amended (v8 controls discrimination all PASS, pad hard-negative power NOT ESTABLISHED explicit bound + synthetic hard-negative supplement), pool freeze quarantine v8 authorized, stop seed. Prior v8: fp-waveform-v3 waveform-primary verifier. Prior v6: owner approved v5 e88d1ab6 design,
X1-X6 + E1-E4 folded (A/B exchangeability + canonical identity,
sealed truth/chain artefact verification, seed entropy procedure +
screen mechanics, single-vintage counts, fingerprint control
source/selection, deterministic capped acquisition 738 initial
clips). Burn-risk NOT ruled; acquisition/seed NO until owner
approves v6 + burn + acquisition. Supersedes e88d1ab6...

Owner chose Design A (texture-strata exam) after pre-seed gate G-a FAIL:
candidate outputs 16 texture names, kind manifest strata were 8 real
kinds, adapter cannot create kind information. This manifest designs
the texture exam and STOPS AT HASH.

Deterministic: no timestamps, no absolute paths, no network, no audio,
no seed, no draw, no training. Re-running reproduces MANIFEST.json
byte-for-byte unless a pinned source file changed (which must change
the hash). Vocabulary is verified mechanically against naming.py and
candidate-pin.json; related-kind pool counts are verified against
pool-metadata.json and are NOT texture pool counts.
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
BG = HERE.parent            # blind-grammar/
SYM = BG.parent             # tinytunes-symbolic/
WS = SYM.parent             # workspace/

PINNED_FILES = [
    "tinytunes-symbolic/blind-grammar/texture-manifest/build_manifest.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/programme.py",
    "tinytunes-symbolic/blind-grammar/pre-seed/PRE-SEED-REPORT.md",
    "tinytunes-symbolic/blind-grammar/pre-seed/candidate-pin.json",
    "tinytunes-symbolic/blind-grammar/pre-seed/burned-registry.json",
    "tinytunes-symbolic/blind-grammar/pre-seed/fingerprint-controls.json",
    "tinytunes-symbolic/blind-grammar/pre-seed/pool-metadata.json",
    "tinytunes-symbolic/blind-grammar/manifest/MANIFEST.json",
    "tinytunes-symbolic/blind-grammar/G0-G1-INTEGRITY-POOL-CARD.md",
    "tinytunes-symbolic/blind-grammar/integrity/integrity.py",
    "tinytunes-symbolic/UNKNOWNS-REGISTRY.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/td-probe/TD-PROBE-REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/td-probe/counts.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/AMENDED-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/a1-recount/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/a1-recount/counts.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/pad-probe/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/pad-probe/counts.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/pad-combined/recount_pad_combined.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/pad-combined/counts.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/draw.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/predict.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/score.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/ear.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/fingerprint.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/pool_freeze.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/V3-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/a1-recount/recount_a1.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/pad-combined/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/V4-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/recount_v5.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/counts.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/V5-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/recount_v6.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/counts-v6.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition-scope/REPORT-v6.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/tests_v6.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/FINGERPRINT-V2-CARD.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/FINGERPRINT-V2-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/fingerprint_v2.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/frozen_scripts/fingerprint_v3.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/FINGERPRINT-V3-CARD.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/FINGERPRINT-V3-STRESS-TEST.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/fresh-controls-v8/REPORT.md",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/fresh-controls-v8/controls-result.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/fingerprint-v9/synthetic_hard_negative.py",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/fingerprint-v9/synthetic-hard-negative.json",
    "tinytunes-symbolic/blind-grammar/texture-manifest/acquisition/fingerprint-v9/SYNTHETIC-HARD-NEGATIVE.md",
    "tinytunes-connections-clean/ministries/naming.py",
]

# Exact candidate vocabulary, verified below against naming.py text and
# candidate-pin.json raw_vocabulary. Do not invent or rename.
RAW_VOCABULARY = [
    "DC offset, no audible oscillation",
    "antiphase stereo, mono content UNKNOWN",
    "dense bass-heavy sound",
    "high-frequency noise-like sound above core bound",
    "high-frequency tonal sound above core bound",
    "mixed sound, texture only",
    "noise-like sound, no stable pitch",
    "percussive / rhythmic hits",
    "silence / below audibility gate",
    "sparse events in silence",
    "sustained pitched source, voice-like",
    "sustained pitched source, voice-like range",
    "sustained tonal bed / pad, no single pitch",
    "tonal layered sound with rhythmic layer",
    "too short to name, content UNKNOWN",
    "ultrasonic content above audibility gate",
]
GATE_UNKNOWN = [
    "DC offset, no audible oscillation",
    "antiphase stereo, mono content UNKNOWN",
    "silence / below audibility gate",
    "too short to name, content UNKNOWN",
    "ultrasonic content above audibility gate",
]
RESIDUAL = ["mixed sound, texture only"]

# 8 texture strata covering 10 content names. Two strata group a pair
# of candidate names (disclosed; the within-pair distinction is then
# NOT tested): voice-like pair differs only by pitch/onset thresholds
# on the same source families; high-frequency pair differs only by
# partial_frac>0.88 inside the above-core gate and source families do
# not cleanly pre-separate tonal vs noise-like HF content. Grouping
# keeps every inherited count/bar exact (8x20=160, ear 24).
# source_family_proposal: examples only. Exact FSD50K label strings,
# required-label + allowed-family Tier-A sets are pinned mechanically
# at pre-seed gate T-d from local metadata vocabulary; a family whose
# label does not exist is re-ruled there, never silently substituted.
# related_kind_evidence: kind-pool metadata counts (pre-seed G-d) for
# the nearest kind stratum. Evidence a related source exists; NOT a
# texture-stratum count and NOT feasibility of the texture stratum.
STRATA = [
    {
        "id": "sparse_events",
        "acceptable_candidate_names": ["sparse events in silence"],
        "source_family_pinned": ["Bark", "Knock"],
        "source_family_excluded": ["woodpecker: no FSD50K label; "
            "drumming bursts onset >>3/s route percussive, not sparse "
            "(M4 canonical counterexample removed)"],
        "related_kind_evidence": {"kind": "dog_bark", "admitted": 64,
                                  "uploaders": 58},
        "feasibility_risk": "CLEARED at metadata level (v6 recount: "
            "eligible allocated 264/189/cap2-230, capped 96/96; "
            "A1 271/194 historical superseded). Mapping risk remains: continuous barking/"
            "knocking breaks quiet_fraction>=0.5/onset<=3 and routes "
            "percussive (M4 attainability).",
        "ear_acceptable_en": ["sparse events", "single barks with "
            "silence between", "knocking with gaps", "dog barking",
            "dog bark", "barking with silence between",
            "knocking with silence between", "separate knocks"],
        "ear_acceptable_bn": ["মাঝে মাঝে শব্দ, মাঝখানে নীরবতা",
            "কুকুরের ঘেউ ঘেউ", "কুকুর ডাকছে", "কুকুরের ডাক",
            "ঠক ঠক শব্দ", "মাঝে মাঝে ঠক ঠক"],
    },
    {
        "id": "high_frequency_above_core",
        "acceptable_candidate_names": [
            "high-frequency noise-like sound above core bound",
            "high-frequency tonal sound above core bound"],
        "grouping_reason": "pair differs only by partial_frac>0.88 "
            "inside above-core gate (centroid/majority power above "
            "8 kHz core Nyquist); source families do not cleanly "
            "pre-separate tonal vs noise-like HF. Within-pair "
            "distinction not tested by this exam.",
        "source_family_pinned": ["Bird_vocalization_and_bird_call_"
            "and_bird_song", "Cricket"],
        "source_family_excluded": ["Alarm/beep removed (M4): beeps "
            "~1-3 kHz canonically below 8 kHz core bound; T-d counts "
            "including Alarm (222/134 pre-cross) are superseded for "
            "this stratum and must be recounted without Alarm "
            "before pool freeze"],
        "related_kind_evidence": {"kind": "bird_vocal", "admitted": 388,
                                  "uploaders": 189},
        "feasibility_risk": "v6 eligible allocated 252/168/cap2-208, capped 96/96 (A1 259/172 historical superseded). "
            "(Alarm removed). MEDIUM-HIGH attainability (M4/B1): HF "
            "route needs majority power or centroid >=8 kHz; bird "
            "fundamental ~2-6 kHz and cricket fundamental also "
            "typically below 8 kHz, so many clips route pitched/"
            "layered. Mapping validity measured, not assumed.",
        "ear_acceptable_en": ["high chirping", "bird chirping",
            "insect chirping", "bird song", "cricket chirping",
            "high pitched chirping", "bird sound",
            "cricket sound", "birds chirping", "crickets chirping"],
        "ear_acceptable_bn": ["উঁচু কিচিরমিচির", "পাখির ডাক",
            "পাখি ডাকছে", "ঝিঁঝিঁ পোকার ডাক", "ঝিঁঝিঁ ডাকছে"],
    },
    {
        "id": "noise_like_no_stable_pitch",
        "acceptable_candidate_names": ["noise-like sound, no stable pitch"],
        "source_family_pinned": ["Rain", "Wind", "Stream",
                                   "Frying_(food)", "Mechanical_fan"],
        "related_kind_evidence": {"kind": "rain_water", "admitted": 259,
                                  "uploaders": 177},
        "feasibility_risk": "v6 eligible allocated 561/350/cap2-436, capped 96/96 (A1 historical superseded). "
            "Mapping risk (B1): Mechanical_fan hum is tonal/stable-"
            "pitch and may route voice-like-range/layered, not "
            "noise; poppy noise tripping sparse rule is candidate "
            "behaviour under test.",
        "ear_acceptable_en": ["noise like rain", "rain", "wind noise",
            "water flowing", "frying sound", "fan noise",
            "rain noise", "stream water", "frying", "rain falling"],
        "ear_acceptable_bn": ["বৃষ্টির শব্দ", "বৃষ্টি পড়ছে",
            "বাতাসের শব্দ", "পানির শব্দ", "পানি বইছে",
            "ভাজার শব্দ", "ফ্যানের শব্দ"],
    },
    {
        "id": "percussive_rhythmic_hits",
        "acceptable_candidate_names": ["percussive / rhythmic hits"],
        "source_family_pinned": ["Drum", "Clapping", "Typing"],
        "related_kind_evidence": {"kind": "drum_percussion",
                                  "admitted": 885, "uploaders": 107},
        "feasibility_risk": "v6 eligible allocated 645/295/cap2-370, capped 96/96 (A1 historical superseded). "
            "Mapping risk (B1): sparse Typing/Clapping may route "
            "sparse; noise route runs before percussive, so "
            "flat-spectrum drum/typing can land in noise.",
        "ear_acceptable_en": ["drum hits", "percussion beats",
            "rhythmic hits", "clapping", "rhythmic typing",
            "drumming", "hand claps"],
        "ear_acceptable_bn": ["ঢোলের আঘাত", "ঢোল বাজছে",
            "তালের শব্দ", "হাততালি", "তালে টাইপ করার শব্দ"],
    },
    {
        "id": "sustained_pitched_voice_like",
        "acceptable_candidate_names": [
            "sustained pitched source, voice-like",
            "sustained pitched source, voice-like range"],
        "grouping_reason": "pair differs only by pitch-confidence/"
            "pitch-range/onset thresholds on the same source "
            "families (speech); source label cannot pre-separate "
            "them. Within-pair distinction not tested.",
        "source_family_pinned": ["Speech"],
        "source_family_excluded": ["singing (may be layered "
            "texture)", "Speech_synthesizer (subset-excluded)"],
        "related_kind_evidence": {"kind": "human_speech",
                                  "admitted": 576, "uploaders": 129},
        "feasibility_risk": "v6 eligible allocated 332/111/cap2-145, capped 96/96 (A1 historical superseded); HIGH "
            "attainability risk (M4): voice-like needs pitch<=200 Hz "
            "(excludes most female speech) onset<2/s, range onset<1/s; "
            "normal syllabic speech onsets faster, may route "
            "layered/mixed/percussive. Privacy/child screens owed.",
        "ear_acceptable_en": ["person speaking", "human voice",
            "speech", "talking", "someone speaking", "voice speaking", "person talking", "someone talking", "man speaking", "woman speaking", "man talking", "woman talking"],
        "ear_acceptable_bn": ["মানুষ কথা বলছে", "মানুষের কণ্ঠস্বর",
            "কথা বলা", "কেউ কথা বলছে"],
    },
    {
        "id": "sustained_tonal_bed_pad",
        "acceptable_candidate_names": [
            "sustained tonal bed / pad, no single pitch"],
        "source_family_pinned": ["COMBINED sustained-chord family "
            "(owner ruling 2026-12-17): union of synth-pad "
            "(tag pad|synth-pad|synthpad AND tag chord|chords|"
            "drone|drones|sustained|sustain), organ (tag organ AND "
            "same sustained tags), choir (tag choir|choral AND "
            "sustained tags or humming); sources FSD50K + "
            "BSD35k-CS + BSD10k metadata, dedupe by Freesound ID; "
            "ambient alone is NOT sustained-chord evidence; "
            "exclude AI-generated, one-shot, single-note, "
            "multisample, melody/lead/bass/drum/piano/practice/"
            "shout/clap/child/speech/imitation/cartoon/echo/"
            "reverb/ringtone/privacy keywords; CC0/CC-BY only; "
            "burned 115/75 excluded. Exact mechanics in "
            "pad-combined/recount_pad_combined.py (pinned)."],
        "source_family_excluded": ["organ-any (single-note/melodic "
            "organ is opposite texture)", "piano (percussive-decay, "
            "never pad)", "AI-generated pads", "one-shot pads",
            "single-note/multisample packs", "ambient-only evidence "
            "without chord/drone/sustained tag", "Wikimedia Commons "
            "(0 eligible among returned pages; namespace differs)"],
        "related_kind_evidence": {"kind": "piano_tonal", "admitted": 369,
                                  "uploaders": 63},
        "feasibility_risk": "DRONE RULING owner 2026-12-17 "
            "drone=sustained-chord evidence; historical pad-combined "
            "70 clips drone-only 53/70, chord-required 14/10 STOP "
            "(historical, superseded as count). BINDING v6 recount: "
            "pad 66 clips/35 uploaders/cap2-48, capped=all 66, "
            "reserve 0, cap2 margin 7 over minima 41 cap2/21 "
            "uploaders, partition feasible, metadata upper bound. "
            "Historical counts 70/37/cap66, 67/35/cap2-49, "
            "63/33/cap2-46 are superseded, not binding. Duration/"
            "session/fingerprint/privacy/texture NOT ESTABLISHED "
            "until authorized audio screens; pool freeze NOT "
            "ESTABLISHED. Attainability weak: pad route needs "
            "partial_frac>0.98 AND pitch_confidence<0.6 after "
            "voice-like; confident-pitch sustained chord may route "
            "voice-like/range/layered. Drone can be single pitch; "
            "ear calibration shows distinction.",
        "ear_acceptable_en": ["sustained tonal bed", "organ drone",
            "choir pad", "held chord pad", "sustained organ",
            "held organ chord", "tonal pad", "synth pad",
            "ambient pad", "sustained pad", "pad chord",
            "held chord", "synth drone", "ambient drone", "drone pad", "choir singing", "organ playing", "sustained drone"],
        "ear_acceptable_bn": ["টানা সুরের স্তর", "অর্গানের টানা সুর",
            "সমবেত টানা গলা", "টানা অর্গান", "সিন্থ প্যাড",
            "টানা কর্ড"],
    },
    {
        "id": "dense_bass_heavy",
        "acceptable_candidate_names": ["dense bass-heavy sound"],
        "source_family_pinned": ["Engine"],
        "source_family_excluded": ["Mechanisms/machinery label too "
            "broad to pin as bass texture"],
        "related_kind_evidence": {"kind": "vehicle_engine",
                                  "admitted": 367, "uploaders": 187},
        "feasibility_risk": "v6 eligible allocated 406/210/cap2-280, capped 96/96 (A1 historical superseded); HIGH "
            "attainability risk (M4): steady engine idle (pitch "
            "70-500 Hz, partial_frac>0.9, onset<1/s) is captured "
            "earlier by voice-like-range; bass route fires only if "
            "it escapes both voice routes first.",
        "ear_acceptable_en": ["engine rumble", "bass-heavy rumble",
            "vehicle engine", "deep machinery hum", "engine idling",
            "deep engine sound", "engine sound"],
        "ear_acceptable_bn": ["ইঞ্জিনের গর্জন", "গভীর ভারী শব্দ",
            "গাড়ির ইঞ্জিন", "ইঞ্জিন চলছে"],
    },
    {
        "id": "tonal_layered_rhythmic",
        "acceptable_candidate_names": [
            "tonal layered sound with rhythmic layer"],
        "source_family_pinned": ["Guitar"],
        "source_family_excluded": ["Music label alone too broad "
            "(music ensemble not pinned)"],
        "related_kind_evidence": {"kind": "guitar_plucked",
                                  "admitted": 542, "uploaders": 146},
        "feasibility_risk": "v6 eligible allocated 949/179/cap2-252, capped 96/96 (A1 historical superseded); solo "
            "guitar may route voice-like-range; layered route in "
            "code has no rhythmic requirement despite the name "
            "(B1). Modifier per-family (M2): layered/loop allowed, "
            "synth excluded for Guitar, imitation/echo excluded.",
        "ear_acceptable_en": ["layered music", "guitar music",
            "tonal music with rhythm", "instrumental music",
            "guitar playing", "music with guitar", "guitar sound"],
        "ear_acceptable_bn": ["স্তরযুক্ত সুর", "গিটারের সুর",
            "গিটার বাজছে", "তালসহ সুর"],
    },
]

# W6 ear canonical expansion: predeclared plausible-phrase probe class
# (article/plural/gerund variants, "X sound", "person is talking").
# Single-word rule (D2): a single word is acceptable only when it
# names one stratum's canonical material (rain, clapping, speech,
# talking, voice, engine, guitar, drone, cricket); cross-strata
# words (knock, typing, beeping, music, noise) stay ambiguous and
# agree with no stratum. Zero normalized overlap re-verified at build.
EAR_EXPANSION_W6 = {
    "sparse_events": (["a dog barking", "dogs barking", "barking dog",
        "dog bark sound", "knocking sound", "knock knock",
        "separate barks", "a knock", "knocks with gaps"],
        ["কুকুর ঘেউ ঘেউ করছে", "ঠক ঠক আওয়াজ"]),
    "high_frequency_above_core": (["bird chirp", "birds singing",
        "cricket", "crickets", "insect sound", "high chirp sound",
        "bird chirping sound", "chirping birds"],
        ["পাখির কিচিরমিচির", "ঝিঁঝিঁর ডাক"]),
    "noise_like_no_stable_pitch": (["rain sound", "wind blowing",
        "water sound", "fan sound", "stream sound", "wind",
        "frying pan sound", "rainfall sound"],
        ["বৃষ্টির আওয়াজ", "বাতাস বইছে"]),
    "percussive_rhythmic_hits": (["drumming sound", "drum beat",
        "clapping hands", "hands clapping", "typing on keyboard",
        "keyboard typing", "typing sound", "drum sounds",
        "rhythmic drumming"],
        ["ঢোল বাজানো", "হাতে তালি"]),
    "sustained_pitched_voice_like": (["person is talking",
        "person is speaking", "someone is talking", "human speaking",
        "man is talking", "woman is talking", "voice",
        "speaking voice", "a person talking"],
        ["মানুষের কথা", "কেউ কথা বলছেন"]),
    "sustained_tonal_bed_pad": (["drone sound", "sustained chord",
        "pad sound", "organ sound", "choir sound", "held pad",
        "drone", "sustained sound", "chord pad sound"],
        ["টানা ড্রোন", "অর্গানের আওয়াজ"]),
    "dense_bass_heavy": (["engine running", "engine noise",
        "motor sound", "vehicle sound", "deep rumble", "engine",
        "engine rumble sound"],
        ["ইঞ্জিনের আওয়াজ", "গাড়ির আওয়াজ"]),
    "tonal_layered_rhythmic": (["guitar", "music playing",
        "guitar strumming", "layered guitar", "rhythmic music",
        "instrumental guitar", "guitar music playing"],
        ["গিটার বাজানো", "সুর বাজছে"]),
}
for _st in STRATA:
    _en, _bn = EAR_EXPANSION_W6[_st["id"]]
    _st["ear_acceptable_en"] = _st["ear_acceptable_en"] + _en
    _st["ear_acceptable_bn"] = _st["ear_acceptable_bn"] + _bn


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    pin = json.loads((BG / "pre-seed/candidate-pin.json")
                     .read_text(encoding="utf-8"))
    burned = json.loads((BG / "pre-seed/burned-registry.json")
                        .read_text(encoding="utf-8"))
    finger = json.loads((BG / "pre-seed/fingerprint-controls.json")
                        .read_text(encoding="utf-8"))
    poolmeta = json.loads((BG / "pre-seed/pool-metadata.json")
                          .read_text(encoding="utf-8"))
    naming_text = (WS / "tinytunes-connections-clean/ministries/naming.py") \
        .read_text(encoding="utf-8")

    # Mechanical verification; any failure stops the build.
    assert sorted(pin["raw_vocabulary"]) == sorted(RAW_VOCABULARY), \
        "vocabulary differs from candidate-pin.json"
    for name in RAW_VOCABULARY:
        assert name in naming_text, f"name not in naming.py: {name}"
    # M6: verify EVERY pinned candidate file, not naming.py only.
    for rel, expected in sorted(pin["pinned_files_sha256"].items()):
        actual = sha256(WS / "tinytunes-connections-clean" / rel)
        assert actual == expected, \
            f"pinned candidate file changed: {rel}; re-pin required"
    assert burned["freesound_burned_ids_count"] == 115
    assert burned["burned_uploaders_count"] == 70
    # M3: ESC-known uploaders excluded in addition to burned 70.
    td = json.loads((HERE / "td-probe/counts.json")
                    .read_text(encoding="utf-8"))
    assert td["burned_exclusion"]["total_uploaders_excluded"] == 75
    assert len(td["burned_exclusion"]["esc_uploaders_excluded"]) == 6
    # A1 recount evidence: 7/8 strata, organ-only pad STOP.
    a1 = json.loads((HERE / "a1-recount/counts.json")
                    .read_text(encoding="utf-8"))
    assert a1["strata_meeting_minima_post_cross"] == 7
    a1pad = a1["strata"]["sustained_tonal_bed_pad"]["post_cross"]
    assert (a1pad["clips"], a1pad["uploaders"],
            a1pad["capped_selectable_le5_per_uploader"]) == (40, 14, 30)
    assert a1pad["meets_minima_41selectable_16uploaders"] is False
    # Pad combined sustained-chord recount (owner ruling v3):
    # exclude AI-generated/one-shot/single-note, ambient alone
    # insufficient. Metadata upper bound only.
    padc = json.loads((HERE / "pad-combined/counts.json")
                      .read_text(encoding="utf-8"))
    comb = padc["combined_union"]
    assert (comb["clips"], comb["uploaders"],
            comb["capped_selectable_le5_per_uploader"]) == (70, 37, 66)
    assert comb["meets_41_selectable_16_uploaders"] is True
    assert comb["partition_A20_B20_cal1_uploader_disjoint_le5"] is True
    assert padc["families"]["organ"]["union"][
        "meets_41_selectable_16_uploaders"] is False
    assert padc["families"]["choir"]["union"][
        "meets_41_selectable_16_uploaders"] is False
    # Ear lists: no normalized phrase in two strata (A4).
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "frozen_ear", HERE / "frozen_scripts/ear.py")
    ear_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ear_mod)
    seen_phrases = {}
    for st in STRATA:
        for phrase in st["ear_acceptable_en"] + st["ear_acceptable_bn"]:
            n = ear_mod.normalize(phrase)
            assert n not in seen_phrases, (phrase, st["id"])
            seen_phrases[n] = st["id"]
    # W4 sealed maps inside frozen scripts must equal manifest strata.
    spec2 = importlib.util.spec_from_file_location(
        "frozen_score", HERE / "frozen_scripts/score.py")
    score_mod = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(score_mod)
    for st in STRATA:
        assert score_mod.SEALED_ACCEPTABLE[st["id"]] == \
            st["acceptable_candidate_names"], st["id"]
        assert ear_mod.SEALED_EAR_ACCEPTABLE[st["id"]] == \
            st["ear_acceptable_en"] + st["ear_acceptable_bn"], st["id"]
    # X6 counted capped acquisition (v6 recount, metadata only).
    acq = json.loads((HERE / "acquisition-scope/counts-v6.json")
                     .read_text(encoding="utf-8"))
    assert acq["initial_capped_clips"] == 738
    assert acq["initial_acquisition_clips"] == 810
    assert acq["hard_cumulative_byte_cap"] == 10605168000
    assert acq["duplicate_clip_ids_across_strata_quarantined"] == 0
    for st in STRATA:
        v = acq["strata"][st["id"]]["capped"]
        assert v["meets_minima_41cap2_21uploaders"] is True, st["id"]
        assert v["partition_A20_B20_cal1_cap2"] is True, st["id"]
    pad6 = acq["strata"]["sustained_tonal_bed_pad"]["capped"]
    assert (pad6["clips"], pad6["uploaders"],
            pad6["cap2_selectable"]) == (66, 35, 48)
    for texture, c in acq["fingerprint_control_sources"].items():
        assert c["meets_16"] is True, texture
    assert acq["burned_audio_local"]["present"] == 91
    assert acq["burned_audio_local"]["missing"] == 24
    assert finger["threshold_proposed"] == 0.1
    for s in STRATA:
        ev = s["related_kind_evidence"]
        km = poolmeta["strata"][ev["kind"]]
        assert km["metadata_admitted"] == ev["admitted"], s["id"]
        assert km["uploaders"] == ev["uploaders"], s["id"]
    covered = [n for s in STRATA for n in s["acceptable_candidate_names"]]
    assert len(covered) == 10 and len(set(covered)) == 10
    assert sorted(covered + RESIDUAL + GATE_UNKNOWN) == sorted(RAW_VOCABULARY)

    strata = []
    for s in STRATA:
        d = dict(s)
        d.update({
            "set_a_clips": 20,
            "reserve_b_clips": 20,
            "ear_subset_clips_from_set_a": 3,
            "calibration_clips_separate": 1,
            "pool_min_clips": 41,  # M1: A20+B20+calibration1
            "pool_min_uploaders": 21,  # W1 cap2: 10A+10B+1cal distinct
            "truth_definition": "sealed source-label family -> "
                "acceptable candidate name set above, fixed in this "
                "manifest before any draw; per-clip stratum "
                "assignment sealed by hash before prediction. "
                "Acceptable set cannot widen after draw/ear/reveal.",
        })
        strata.append(d)

    # M6 producer fingerprint: hash every dirty/untracked file in
    # candidate tree (list pinned in manifest; any change changes
    # producer fingerprint and therefore manifest hash on rebuild).
    import subprocess
    tree = WS / "tinytunes-connections-clean"
    dirty = subprocess.run(
        ["git", "-C", str(tree), "status", "--porcelain"],
        capture_output=True, text=True, check=True).stdout.splitlines()
    dirty_files = {}
    for line in dirty:
        status, rel = line[:2], line[3:].strip().strip('"')
        # B2 fail-closed: renames/deletions/untracked directories
        # must stop the build, never be silently skipped.
        assert "R" not in status and "D" not in status, \
            f"dirty rename/deletion not pinnable: {line}"
        fp = tree / rel
        assert fp.is_file(), f"dirty path not a file: {line}"
        dirty_files[rel] = sha256(fp)
    producer_fingerprint = hashlib.sha256(json.dumps(
        {"base_commit": pin["base_commit"],
         "pinned": pin["pinned_files_sha256"],
         "dirty_files_sha256": dirty_files},
        sort_keys=True).encode("utf-8")).hexdigest()

    manifest = {
        "schema": "tinytunes-texture-blind-exam-manifest-v9-power-gate-amended-pool-freeze",
        "date": "2026-12-18",
        "status": "V9_OWNER_ACCEPTED_V8_BOUND_POWER_GATE_AMENDED_POOL_FREEZE_STOP_SEED",
        "design": "Design A v9 power-gate amendment: v8 fresh controls FAIL UNDERPOWERED only (discrimination all PASS transform pad111 noise110 sparse111/112, verified-false/suspect 0; pad wave>=0.40 distinct pairs 0/120 bar>=8); owner 2026-12-18 accepted bound, amended power gate, authorized pool freeze quarantine v8 + owner-shown hashes, stop seed. No refit, controls burned, candidate/bars/ear unchanged. Supersedes v8 6f1c22d0; kind FAIL remains.",
        "owner_rulings": {
            "grouped_8_strata": "DECIDED 2026-12-17: grouped-8 "
                "(voice-like pair + HF pair grouped, within-pair "
                "distinction not tested), not 10 strata",
            "cora_counting": "DECIDED option 1: texture PASS = "
                "texture naming evidence only; not kind/identity/"
                "words/universal; CORA dataset still needs "
                "confidence + known-answer bars; PASS alone "
                "authorizes no CORA learning",
            "pad_family": "DECIDED 2026-12-17 combined sustained-"
                "chord family (synth-pad+organ+choir union); "
                "exclude AI-generated, one-shot, single-note; "
                "ambient alone insufficient; organ-any and piano "
                "forbidden; texture is sound shape, not synth-"
                "source proof",
            "drone_evidence": "DECIDED 2026-12-17 drone=sustained-chord evidence, ear calibration distinction; historical 53/70 drone-only, chord-required STOP; binding pad count v6 66/35/cap2-48",
            "fingerprint_power_bound": "DECIDED 2026-12-18 owner accepted v8 bound, amend power gate, pool freeze: real pad hard-negative power NOT ESTABLISHED (0/120 wave>=0.40, bar>=8) carried as explicit bound; synthetic same-chord re-renders distinct verified0/8 suspect0/8 wave-hard8/8, excerpt bar FAIL as written (landmark omitted); no refit/second controls; quarantine both on verified/suspect so false identity costs pool size not validity",
            "attainability_burn_risk": "DECIDED 2026-12-17 owner approved v6 final + burn risk + acquisition knowing JOINT headline+floors (E1) 8x80% floors 48.4% vs joint 37.5%, 8x85% 83.7% vs 82.6%, 4x85+4x60 0.36% vs joint 0.18%, 7x90+1x50 5.67% floor-bound, 8x70% floors 1.87% joint lower, PLUS ear compounding (per-clip agreement 0.8 => P(>=18/24)~81%, 0.7=>~39%) and exact-phrase bound; seed still last after pool-freeze hashes owner-shown",
        },
        "twin": "Modder v4 governs (baseline/task card/verification/"
                "reversible handover); v5 crucible shadow only, "
                "not proven default (TWIN-JOURNAL.md).",
        "candidate": {
            "tree": pin["tree"],
            "base_commit": pin["base_commit"],
            "entry": pin["entry"],
            "pinned_files_sha256": pin["pinned_files_sha256"],
            "confidence_field": pin["confidence_field"],
            "identity_claims_in_raw": pin["identity_claims_in_raw"],
            "training_or_tuning_on_pool": "none; candidate not run "
                "on any texture pool clip; no adapter (raw names "
                "scored directly against acceptable sets)",
            "scored_field": "whole-file result['name'] from "
                "ministries.naming.naming_audio_file; timeline "
                "windows/segments recorded for diagnosis, never "
                "scored (M6)",
            "decode_config": "naming_audio_file(path, "
                "max_seconds=None) whole file, mono decode at "
                "NAMING_SR=44100, owned decoder first, FFmpeg "
                "fallback; unknown discards (ffmpeg/owned-fallback/"
                "discards None) cap confidence 0.85 in candidate; "
                "antiphase override names mono UNKNOWN",
            "runtime_baseline_C2": "Python 3.12.3 numpy 1.26.4 FFmpeg 8.1.2 in hash; mismatch amended hash/void",
            "runtime_bound_B2": "FFmpeg binary/version + Python "
                "runtime recorded at prediction; mismatch with "
                "pool-freeze record = amended hash before seed "
                "or attempt void; dirty parser fail-closed on "
                "rename/deletion/untracked directory",
            "producer_fingerprint": producer_fingerprint,
            "dirty_files_sha256": dirty_files,
            "dirty_files_count": len(dirty_files),
        },
        "candidate_vocabulary": {
            "raw_names_exact": RAW_VOCABULARY,
            "raw_names_count": 16,
            "covered_content_names": sorted(covered),
            "covered_count": 10,
            "residual_name": RESIDUAL,
            "residual_rule": "'mixed sound, texture only' is the "
                "generic bucket (fixed confidence 0.50, no specific "
                "texture claimed). It is not a stratum: Tier-A "
                "single-family clips have a specific expected "
                "texture, so predicting mixed is a miss and counts "
                "in the UNKNOWN/non-specific cap. Rewarding it "
                "would reward non-naming.",
            "gate_unknown_names": GATE_UNKNOWN,
            "gate_rule": "gate names are not strata (pool is audible "
                "2-30 s Tier-A material; silence/too-short/DC/"
                "ultrasonic/antiphase truth cannot be sourced as "
                "real Tier-A families). Predicting a gate name is "
                "a miss and counts in the UNKNOWN cap. Gate "
                "behaviour itself remains fixture-tested, not "
                "blind-examined here (bound, U52 scope).",
            "out_of_vocabulary_rule": "any other string scored as "
                "UNKNOWN/non-specific miss + logged; identity "
                "claim in token/raw/evidence fails identity bar.",
        },
        "strata": strata,
        "counts": {
            "strata": 8, "set_a_total": 160, "reserve_b_total": 160,
            "ear_subset_total": 24, "calibration_total": 8,
            "pool_min_per_stratum": "41 selectable clips "
                "(A20+B20+calibration1 cap2, W1) and 21 uploaders after "
                "all screens, with constructive A/B/calibration "
                "uploader-disjoint partition certificate (<=2/"
                "uploader/set); any stratum below minima at pool "
                "freeze = STOP + NOT ESTABLISHED, no smaller exam, "
                "no synthetic substitution, no stratum dropped",
            "pad_current_evidence": "BINDING v6 recount "
                "(acquisition-scope/counts-v6.json): pad 66 clips/"
                "35 uploaders/cap2-48, capped=all 66, reserve 0, "
                "cap2 margin 7, partition feasible, metadata upper "
                "bound PASS vs minima 41 cap2/21 uploaders. "
                "Historical superseded: 70/37/cap66, 67/35/cap2-49, "
                "63/33/cap2-46; organ/choir alone STOP historical. "
                "Duration/session/fingerprint/privacy/texture NOT "
                "ESTABLISHED; pool freeze NOT ESTABLISHED",
            "allocation_algorithm": "cross-strata uploader "
                "allocation scarcest-first fixed order "
                "[sustained_tonal_bed_pad, sparse_events, "
                "dense_bass_heavy, noise_like_no_stable_pitch, "
                "high_frequency_above_core, tonal_layered_rhythmic, "
                "sustained_pitched_voice_like, "
                "percussive_rhythmic_hits]; uploader claimed by "
                "earliest stratum where eligible (v6 pool_freeze.allocate_cross_strata, canonical identity, hash-rank texture-cross-v6). Allocation losses E4 (eligible->allocated lost): pad0 sparse1 bass18 noise98 HF235 layered266 voice487 percussive612; need-aware variant not adopted, losses named as false-STOP bound, backfill reserve+reallocation release mitigate post-audio-screen (X6). Draw X1 rank-uniform uploader order + seeded option order + post-partition A/B swap, cap2 distinct>=10/set, exact feasibility DP; infeasible STOP seed burned attempt not consumed",
        },
        "bars_all_must_pass_no_rescue": [
            {"bar": "headline strict texture agreement",
             "value": ">=128/160 (80%) set A; strict = raw candidate "
                      "name in stratum acceptable set; UNKNOWN/"
                      "mixed/gate/out-of-vocab are misses",
             "provenance": "[inherited] >=80% strict texture "
                           "agreement (roadmap/U01 via registry M4)"},
            {"bar": "per-stratum floor",
             "value": "every stratum >=14/20; no stratum at zero "
                      "without named cause",
             "provenance": "[proposal] per-stratum floor value "
                           "(roadmap proposal, M5 corrected; not "
                           "inherited); no-zero-cause U02"},
            {"bar": "UNKNOWN/non-specific cap",
             "value": "<=24/160 total and <=6/20 per stratum "
                      "(gate5 + mixed + out-of-vocabulary)",
             "provenance": "[proposal] UNKNOWN cap values "
                           "(M5 corrected); per-stratum <=6/20 is "
                           "new in this exam"},
            {"bar": "identity claims",
             "value": "0 (token + raw output + evidence fields)",
             "provenance": "[inherited]"},
            {"bar": "ear owner-vs-sealed",
             "value": ">=18/24 owner free naming (EN/Bangla, own "
                      "words first) in sealed acceptable list",
             "provenance": "[proposal] ear bar value (M5 "
                           "corrected); lists texture phrases + "
                           "canonical examples, ear grounds "
                           "material (bound stated)"},
            {"bar": "ear owner-vs-machine",
             "value": ">=15/24 owner naming agrees with machine "
                      "texture (owner name acceptable for the "
                      "stratum the machine named under frozen "
                      "lists; machine mixed/gate/out-of-vocabulary "
                      "= automatic disagreement, A4); scored by "
                      "frozen_scripts/ear.py",
             "provenance": "[proposal] ear bar value (M5); "
                           "agreement rule frozen in ear_protocol "
                           "of this amended manifest (M8)"},
            {"bar": "hash chain",
             "value": "complete + verified; prediction entry hash "
                      "owner-shown before ear and before any reveal",
             "provenance": "[inherited]"},
            {"bar": "executed checks",
             "value": "every registry/pool field backed by executed "
                      "check + log, counts reconciled "
                      "(admitted+excluded-by-reason=candidates)",
             "provenance": "[inherited] U42/U45"},
            {"bar": "confidence null/high-miss SCREEN (SEPARATE, W4 rename)",
             "value": "content_confidence binned beside accuracy "
                      "in fixed bins [0,0.5,0.65,0.75,0.85,0.9,1.0] "
                      "+ null bin, null stays null; null >15% of A "
                      "or high-confidence (>=0.9) misses >2 = "
                      "confidence SCREEN_FAIL (not calibration established). Naming "
                      "PASS and confidence verdict are separate: "
                      "neither flips the other; CORA-bound data "
                      "gated by confidence screen, texture naming "
                      "verdict is not. Attempt consumed at "
                      "prediction-hash owner-showing; confidence-"
                      "only failure permits NO retest same candidate",
             "provenance": "[proposal] split verdicts, A5 semantics "
                           "in verdict_semantics_A5 + frozen score.py"},
        ],
        "pool": {
            "texture_pool_status": "POOL_FREEZE_V9_QUARANTINE_V8_AUTHORIZED_STOP_SEED",
            "honesty": "BINDING v6 recount eligible allocated "
                "(clips/uploaders/cap2): pad 66/35/48, sparse "
                "264/189/230, bass 406/210/280, noise 561/350/436, "
                "HF 252/168/208, layered 949/179/252, voice "
                "332/111/145, percussive 645/295/370; capped "
                "96/96/cap2-96 every stratum except pad 66/35/48; "
                "all meet minima 41 cap2/21 uploaders at metadata "
                "upper bound. A1/pad-combined/v5 counts historical "
                "superseded. Pool freeze NOT ESTABLISHED: duration/"
                "session/fingerprint/privacy/texture audio screens "
                "need authorized acquisition; counts upper bounds",
            "source": "FSD50K already-local metadata for 7 strata; pad "
                      "combined FSD50K + BSD35k-CS + BSD10k "
                      "metadata (pad-combined recount); audio only "
                      "after owner acquisition authorization",
            "licence": "per-clip CC0/CC-BY exact strings only, "
                       "snapshot hashed, attribution generated; "
                       "NC/ESC/UrbanSound excluded from admitted pool",
            "tier_a": "mechanical: 7 FSD50K strata required label "
                      "present AND clip labels subset of allowed "
                      "family set (exact sets in a1-recount/"
                      "recount_a1.py, hash pinned); pad "
                      "tag-token family definition in pad-combined/"
                      "recount_pad_combined.py (pinned); counts "
                      "reconciled per stratum",
            "screens": ["licence exact strings CC0/CC-BY only",
                        "burned ID exclusion (115 IDs)",
                        "burned uploader exclusion (75 uploaders: "
                        "70 real-bark + 6 ESC-known, M3)",
                        "modifier screen per-family (M2, below)",
                        "privacy keyword + child-speech exclusion",
                        "cross-strata uploader exclusion scarcest-"
                        "first fixed order (M1)",
                        "duration 2-30 s pinned; per-stratum "
                        "duration distribution reported at freeze "
                        "(S4 confound bound)",
                        "recording/session disjoint (uploader proxy "
                        "+ fingerprint; no session field - bound)",
                        "near-duplicate fingerprint vs burned and "
                        "within pool, collision disposition pinned "
                        "(M7)",
                        "privacy beyond keywords (audio stage, A2: "
                        "mechanical screens only, no manual "
                        "listening selection; residual bound)",
                        "pad combined exclusions: AI-generated, "
                        "one-shot, single-note (owner ruling v3)"],
            "modifier_screen_per_family_M2": {
                "global_exclude_all_strata": ["imitation", "echo",
                    "reverb", "cartoon", "ringtone"],
                "sustained_tonal_bed_pad": "combined sustained-"
                    "chord family (see stratum pin); synth/pad/"
                    "drone/held/chord/layered/loop keywords "
                    "ALLOWED; ambient alone insufficient; "
                    "AI-generated/one-shot/single-note excluded; "
                    "imitation/echo/reverb excluded",
                "tonal_layered_rhythmic": "layered/loop keywords "
                    "ALLOWED (canonical material); synth excluded "
                    "for Guitar family; imitation/echo excluded",
                "all_other_strata": "synth/layered/loop keywords "
                    "excluded (fake/layered contamination)",
                "keyword_mechanics_X3": "frozen pool_freeze.screen_metadata v6: Tier-A+embedded burned115/75 canonical+licence9+stemmed globals+AI class (ai/a i/artificial intelligence/machine generated)+child/teen/minors/kiddo class+layer* for default strata; underscore/zero-width normalized (ai_generated/one_shot/single_note/A.I./ch<ZWSP>ild rejected); pad labels speech/child rejected; musical minor not excluded; type fail-closed; duplicate canonical clip STOP",
                "rule": "screen must exclude fakes, must not kill "
                    "canonical material; no silent waiver - any "
                    "change is amended hash",
            },
            "pool_freeze_A2": {
                "frozen_pool_size": "deterministic capped pool "
                    "(X6): cap 96/stratum uploader round-robin "
                    "hash-rank, pad all 66 passing, reserve 48/"
                    "stratum (pad 0) not downloaded unless backfill; "
                    "frozen pool = capped survivors + backfill "
                    "replacements passing every audio screen; "
                    "anonymized-list hash over frozen pool "
                    "owner-shown at freeze; never builder-chosen 41",
                "selection": "A20/B20/calibration1 and ear 3/stratum "
                    "from A assigned ONLY by owner seed through "
                    "frozen_scripts/draw.py (hash pinned); "
                    "calibration drawn the same way, separate and "
                    "burned; ear subset never chosen after "
                    "prediction",
                "privacy_audio_screen": "mechanical only: Tier-A "
                    "allowed-label sets exclude speech labels "
                    "outside voice stratum; voice child/privacy "
                    "keyword screen; pad privacy keywords; NO "
                    "manual listening to select/exclude clips; "
                    "every mechanical exclusion logged with reason "
                    "before freeze; residual speech-content "
                    "privacy risk is a named bound, owner ear "
                    "flag after prediction voids affected clip "
                    "scoring only by predeclared rule: clip counts "
                    "as miss, never replaced after prediction",
                "after_freeze": "no manual inspection/selection "
                    "after pool freeze except mechanical logged "
                    "screens in frozen scripts; discretionary "
                    "exclusion voids attempt + burns set",
            },
            "disjointness": "no clip/recording/session/uploader "
                "shared with training/fixtures/calibration/burned; "
                "A/B uploader-disjoint; ear subset of A, disjoint "
                "from B/calibration; <=2 clips/uploader/set, >=10 distinct uploaders/set (W1)",
            "acquisition_scope_route_X6": "COUNTED capped acquisition acquisition-scope/counts-v6.json: initial capped 738 clips (pad66 + 96x7 strata) + 48 fingerprint controls + 24 burned-missing (91/115 burned audio local by filename existence, 24 ESC missing) = 810 initial acquisition clips; reserve 336 not downloaded unless backfill, backfill max 384; hard cumulative byte cap 10605168000 B, per-file HEAD max 10584000 B, planning 5292000 B/clip; HEAD-verify every initial/control/burned URL before any GET (200/https/content-length/content-type), order scarcest-first, FSD50K per-file HF mirror + BSD pad per-ID never whole archive, direct block/HEAD fail/byte-cap hit/partial = STOP-incomplete no freeze no retry under this hash, partial quarantined; backfill reserve order then reallocation release within cap; dedupe passing copy wins; decode ffmpeg -v error -i IN -ac 1 -ar 16000 OUT.wav hashes logged. ALL-passing 3536 historical superseded, not authorized",
            "synthetic_rule": "synthetic/rendered material never "
                "fills a real texture denominator; calibration "
                "also real Tier-A, separate and burned after use",
        },
        "burned_registry": {
            "reference": "pre-seed/burned-registry.json",
            "freesound_burned_ids": 115, "burned_uploaders": 75,
            "burned_uploaders_breakdown": "70 real-bark + 6 "
                "ESC-known (AlaskaRobotics, Electron John, "
                "cmusounddesign, spaceemotion, thedogryan420, "
                "toiletrolltube; 75 unique, M3)",
            "programmes_inventoried": 12,
            "bounds": burned["bounds"],
            "rule": "append-only; texture exam sets burn after "
                    "scoring/ear/reveal; uninventoried programme = "
                    "UNKNOWN contamination blocking affected strata",
        },
        "fingerprint": {
            "algorithm": "fp-waveform-v3 pinned in frozen_scripts/fingerprint_v3.py + supporting fp-landmark-v1 pinned in "
                "frozen_scripts/fingerprint.py (sha256 in "
                "pinned_source_files_sha256); extracted behaviour-"
                "identical from pre-seed/build_pre_seed_gates.py "
                "landmarks()/offset_score() where threshold fitted",
            "score": "offset-consistent landmark votes / min "
                     "landmark count",
            "threshold_proposed": 0.1,
            "v3_verifier": "waveform-primary all-pairs FFT alignment decimate8 top20 peaks refine+-16, no landmark gate; verified coverage>=0.90 overlap>=1s and ((wave>=0.60 spec>=0.35 micro) or (wave>=0.95 weighted>=0.10 micro) or (weighted>=0.50 spec>=0.60 envelope>=0.35)), micro=envelope>=0.35 or spec>=0.65, envelope logRMS4096/512 variance floor0.005; suspect coverage>=0.50 and ((wave>=0.50 spec>=0.20) or weighted>=0.30); thresholds after burned diagnostics disclosed attainability NOT ESTABLISHED",
            "v7_controls_fail": "transform pad97 noise90 sparse95/112 bar107 crop/combined7-10/16 quantize12-15/16 gain/codec/lowpass16/16, pad verified false1/120 wave0.978 likely same recording, landmark-positive3/120 underpowered; controls burned no refit",
            "v6_controls_fail": "transforms288/288, noise/sparse distinct0/120, cross0/768, pad distinct false-fire 8/120 max0.2165; pool diagnostic minima pass all8, NOT frozen, seed blocked; generic sustained-chord token collision diagnosis in FINGERPRINT-V2-CARD.md",
            "fresh_controls_v8_gate": "NEW 16/texture disjoint v6+v7 controls/pool/burned, supply metadata-first, pad hard-negative <8 wave>=0.40 pairs UNDERPOWERED STOP, 7 transforms verified>=107/112 + >=14/16/variant, verified false0/120+0/768, suspect<=3/120/texture + <=12/768 cross, one run burned failure STOP no refit, redesign cap third design",
            "v8_controls_result": "FAIL UNDERPOWERED only: transform verified pad111/112 noise110/112 sparse111/112 per-variant>=14/16, within verified-false0/120 suspect0/120 each texture, cross verified-false0/768 suspect0/768; pad wave>=0.40 distinct pairs0/120 bar>=8 power NOT ESTABLISHED; controls burned, no refit (acquisition/fresh-controls-v8/REPORT.md)",
            "power_gate_amendment_v9": "owner accepted bound 2026-12-18: hard-negative power bar replaced by explicit NOT-ESTABLISHED bound + synthetic hard-negative supplement (distinct same-chord verified0/8 suspect0/8 wave-hard8/8; excerpt0/8 bar FAIL as written landmark-omitted, recorded no re-run); discrimination bars unchanged and passed; same-preset real re-render verify/suspect rate UNKNOWN, disposition quarantine-both costs pool size/minima not validity; pool freeze same-uploader quarantine under fp-waveform-v3 with landmark/IDF corpus pool+burned115, checkpointed, minima41cap2/21 or STOP; drawn-vs-burned/within-drawn quarantine after seed unchanged max3 rounds",
            "controls_existing": "48/48 same-recording transforms "
                        "fire (min 0.136), 0/120 distinct false-fire "
                        "(max 0.050) on burned sparse controls; "
                        "threshold 0.10 fitted on burned controls "
                        "only, disclosed; sparse-only bound",
            "fresh_controls_X5": "48 controls, 16/texture pad/noise/sparse, source non-selectable priority burned-family (pad0 noise0 sparse63 counted) > licence/burned/echo/reverb-excluded family (pad42 noise205 sparse455) > allocation-lost/reserve (pad0 noise146 sparse49); distinct pools pad42/16uploaders noise351 sparse567, all meets16 metadata-counted; controls burned after use never selectable, licence/route HEAD usability skip-in-hash-order else STOP; gain=2 variants, 6/clip, 96 transform pairs/texture fire>=92, 288 total; distinct ALL pairs 1128 (within120/texture false0 explicit + cross768 false0), hardest not omittable; executable transforms fingerprint.apply_transform+commands; fail STOP",
            "pair_scale_bound_X5": "0/1128 rule-of-three ~0.00266/pair; per quarantine round 91348 comparisons ~243 false compatible at upper bound, 3 rounds cumulative 274044 ~729 (correlated magnitude); same-uploader capped-pool pairs sum C(n_u,2) exact at freeze, both quarantined; pad cap2 margin 7, >=4 disjoint pad collision pairs can breach minima STOP no refit; generic-chord bias against pad; burned audio missing STOP never skip (91/115 local, 24 ESC to acquire in scope)",
            "scope_A3": "comparisons: (a) drawn selectable "
                        "328 (A+B+calibration) vs burned 115; "
                        "(b) within drawn selectable all pairs; "
                        "(c) same-uploader pairs in full frozen "
                        "pool. Full-pool all-pairs is NOT run "
                        "(pair explosion + false-collision bias "
                        "bound stated); near-duplicate across "
                        "uploaders outside drawn set is residual "
                        "bound",
            "collision_disposition_A3": "v8: verified within-drawn both quarantined; verified/suspect vs burned drawn excluded; suspect within-drawn both quarantined (validity over cost); hub degree>4 STOP; suspect pairs>5000/round STOP; graph+scores logged; deterministic, no "
                        "discretion: drawn clip colliding with "
                        "burned = excluded; within-selectable "
                        "colliding pair = BOTH quarantined; "
                        "replacements by re-running frozen draw.py "
                        "same seed on frozen pool minus quarantined, "
                        "max 3 quarantine rounds, all logged; "
                        "below 41cap2/21 after quarantine = STOP; no "
                        "manual listening; collisions after 3 rounds/below41 STOP seed burned attempt not consumed; same-uploader full-pool both quarantined pre-draw; cross-uploader outside drawn residual; burned audio logged missing ID+uploader only",
            "bound": "v9 explicit: real pad hard-negative power NOT ESTABLISHED; no landmark ceiling all-pairs waveform; ceiling overlap<1s/coverage<0.90/pitch-time-EQ-reverb outside identity; same-preset re-render rate UNKNOWN quarantine-both; 0/120 upper ~2.5%/pair; suspect quarantine can STOP below minima; adjudication lottery accepted no reclassification",
        },
        "hash_chain": {
            "stages_in_order": ["manifest", "pool",
                                "anonymized_list", "seed",
                                "sealed_labels", "prediction", "ear",
                                "score"],
            "frozen_scripts_M9": "draw/predict/score/ear/fingerprint/pool_freeze "
                      "scripts EXIST and hashes are pinned in "
                      "frozen_scripts_sha256 + "
                      "pinned_source_files_sha256 of THIS hash; "
                      "any script change = amended hash before "
                      "seed; anonymized clip-list hash owner-shown "
                      "at pool freeze; no manual inspection/"
                      "selection after pool freeze except "
                      "mechanical logged screens; discretionary "
                      "exclusion after freeze voids attempt",
            "entry_hash": "v6 constructions: canonical identity NFC+casefold, pool-entry screens every record + hash-format/schema fail-closed, sealed {A160,B160,cal8} schema validated, anon 32-hex pinned order, seed CSPRNG/dice procedure weak rejected, predict chain hashes 64-hex validated, score/ear derive truth from sealed artefact + verify ear/chain artefacts (no caller truth/booleans); owner-shown every stage hash",
            "prediction_rule": "prediction entry hash owner-shown "
                "BEFORE ear and BEFORE any reveal of sealed labels",
            "ear_artefact": "binds owner answers + loudness "
                            "verification record + ear package hash",
            "violation": "attempt void + set burned; no reseed, no "
                         "seed searching, no tuning after scoring",
            "bound": "procedural/mechanical blindness, not "
                     "cryptographic; builder is Muse, owner holds "
                     "seed + entry hashes + ear",
        },
        "frozen_scripts_sha256": {
            "frozen_scripts/draw.py": sha256(
                HERE / "frozen_scripts/draw.py"),
            "frozen_scripts/predict.py": sha256(
                HERE / "frozen_scripts/predict.py"),
            "frozen_scripts/score.py": sha256(
                HERE / "frozen_scripts/score.py"),
            "frozen_scripts/ear.py": sha256(
                HERE / "frozen_scripts/ear.py"),
            "frozen_scripts/fingerprint.py": sha256(
                HERE / "frozen_scripts/fingerprint.py"),
            "frozen_scripts/pool_freeze.py": sha256(
                HERE / "frozen_scripts/pool_freeze.py"),
            "frozen_scripts/fingerprint_v2.py": sha256(
                HERE / "frozen_scripts/fingerprint_v2.py"),
            "frozen_scripts/fingerprint_v3.py": sha256(
                HERE / "frozen_scripts/fingerprint_v3.py"),
            "rule": "pure/STOP scripts, synthetic-fixture tested; "
                    "operational stages refuse exit 2 at manifest "
                    "stage; change = amended hash before seed",
        },
        "verdict_semantics_A5": {
            "naming_vs_confidence": "separate verdicts; naming "
                "PASS requires headline/floors/caps/identity/ear/"
                "chain bars; confidence SCREEN_PASS (null/high-miss only, not calibration) requires "
                "null<=15% and high-confidence misses<=2; "
                "neither flips the other; all-must-pass title "
                "applies within naming verdict, confidence "
                "reported beside it never averaged in",
            "attempt_consumed": "when prediction entry hash is "
                "owner-shown; set A burns on any reveal/scoring; "
                "confidence-only failure permits no retest of "
                "same candidate on A or reserve B",
            "changed_candidate": "behaviour-affecting change to "
                "any pinned candidate file or decode config, "
                "ruled material by owner before retest; "
                "comment/docs/cosmetic byte change is NOT "
                "changed candidate and cannot unlock reserve B",
            "denominator_guards_X2": "score160/8/20 truth derived from sealed artefact verified vs hash, ear24 3/stratum truth/machine derived + prediction hash recomputed, naming_pass ear/chain/executed artefacts hash-verified not booleans, identity lexical bound E3 examples, confidence SCREEN bins [0.9,1.0] inclusive, abandonment FAIL burned",
            "reserve_b": "future attempt only: changed candidate "
                "+ fresh manifest + fresh partition + owner "
                "ruling; B blindness bound disclosed",
        },
        "ear_protocol": {
            "ear_before": "calibration 8 (1/stratum drawn by seed, "
                "separate, never scored, burned): owner names "
                "first in own words one-by-one, category shown "
                "only after naming, acceptable phrases not shown; "
                "separate session from scored ear; identity "
                "echo-back, no 'rest are X' default, loudness "
                "verified per clip, no limiter-by-default",
            "scored_ear": "24 clips (3/stratum drawn from A by "
                "seed via frozen draw.py, A2) after prediction "
                "hash owner-shown, before reveal/score; owner "
                "names texture/material in own words EN/Bangla "
                "one-by-one, identity echo-back",
            "ear_after": "after scoring, owner may listen to "
                "misses/disagreements for diagnosis; no rescore, "
                "no acceptable-list widening; misses are diagnosis, "
                "never tuning material for this candidate",
            "scoring_rule_frozen_X2_E2": "exactly24 3/stratum sealed phrases in ear.py, truth/machine derived from sealed+prediction artefacts, missing/empty disagreement, answered non-empty normalized only (E2), generic single-word false-agreement bound (voice/drone/engine/guitar/sustained sound can agree for wrong material); " + "mechanical via frozen_scripts/"
                          "ear.py (hash pinned), no semantic judge: "
                          "normalization NFC lowercase ZWNJ/ZWJ removed possessive/apostrophe, "
                          "hyphen/underscore/slash->space, "
                          "punctuation/symbol categories incl "
                          "Bangla danda and commas->space, letters/"
                          "marks/digits kept, collapse spaces; "
                          "agreement iff normalized answer exactly "
                          "equals normalized sealed acceptable "
                          "phrase; unlisted near-synonym = no "
                          "agreement; ambiguous unqualified words "
                          "(knock, typing, beeping, music, noise) "
                          "agree with NO stratum; voice/drone/engine/"
                          "guitar single words agree only for their "
                          "stratum with false-agreement bound E2; lists "
                          "verified zero normalized overlap at build; "
                          "transcription verbatim correction before reveal logged, paraphrase forbidden/void, canonical V6 phrases, abandonment FAIL; owner-vs-machine iff "
                          "acceptable for machine-named stratum, "
                          "mixed/gate/out-of-vocabulary automatic "
                          "disagreement, no canonical-example "
                          "clause; ear order hash-rank from "
                          "prediction hash; calibration shows "
                          "category AFTER naming, acceptable phrases "
                          "NOT shown before scored ear (no phrase "
                          "recall); balanced 3/stratum + priming "
                          "bound disclosed",
            "grammar_gate_unchanged": "grammar only after fresh "
                "real-bark ear-before PASS (>=9/12, >=5/6, >=4/6; "
                "diag-D1-D4+U09 owed); texture PASS does not open "
                "grammar; ear before+after every gated symbol",
        },
        "pre_seed_gates": [
            {"gate": "T-a candidate re-pin",
             "rule": "candidate tree/files re-hashed; any change "
                     "from candidate-pin.json = new pin + amended "
                     "hash; vocabulary re-extracted mechanically; "
                     "no adapter, no tuning on pool"},
            {"gate": "T-b burned registry",
             "rule": "115 IDs / 75 uploaders (70+6 ESC-known, M3) "
                     "re-verified + any new programme appended "
                     "before pool build"},
            {"gate": "T-c fingerprint",
             "rule": "v8 controls discrimination PASS + power NOT ESTABLISHED bound accepted owner 2026-12-18 (v9 amendment); synthetic hard-negative distinct0/8; no refit/second controls; pool-freeze same-uploader quarantine fp-waveform-v3, drawn quarantine after seed"},
            {"gate": "T-d texture pool",
             "rule": "metadata evidence pinned: A1 recount 7/8 "
                     "strata v6 recount capped738 pad66/35/cap2-48, all "
                     "metadata upper bound; owner-authorized audio "
                     "acquisition then duration/session/"
                     "fingerprint/privacy/texture screens, "
                     "integrated cross-strata recount under "
                     "combined pad claiming, pool freeze = ALL "
                     "capped survivors+backfill (X6), anonymized-list hash "
                     "owner-shown, minima 41 cap2-selectable/21 uploaders + exact "
                     "partition certificate every stratum or STOP "
                     "NOT ESTABLISHED; frozen script hashes "
                     "already pinned in this hash"},
            {"gate": "T-e owner rulings",
             "rule": "owner approved v6+burn+acquisition, v8 hash+controls, 2026-12-18 accepted v8 bound + power-gate amendment + pool freeze; owner-shown freeze hashes next, seed last CSPRNG only after hashes shown"},
        ],
        "cora_counting": {
            "status": "DECIDED option 1 by owner 2026-12-17: "
                      "texture evidence only",
            "options": [
                "1. DECIDED: Texture PASS = texture naming "
                "evidence only (these 8 texture strata, Tier-A "
                "CC0/CC-BY, this candidate); NOT kind/identity/"
                "words/universal hearing evidence. CORA dataset "
                "still needs confidence bars + known-answer "
                "dataset bars (>=100 known-answer items, U47); "
                "PASS alone authorizes no CORA learning."],
            "recommendation": "option 1: confidence still parked/"
                "uncalibrated for some kinds and producer proof "
                "uncalibrated; option 2 would admit uncalibrated-"
                "confidence items into CORA-bound data",
        },
        "interpretations_for_owner_approval": [
            "T-I1 Naming PASS means: this pinned candidate names these "
            "8 texture strata blind >=80% strict against the "
            "sealed source-family->texture mapping on the clean "
            "pool only (Tier-A, CC0/CC-BY, 2-30 s, modifier-"
            "screened; pad combined sustained-chord family), "
            "with all floors/caps/identity/ear/chain bars. "
            "Confidence verdict is SEPARATE (A5): naming PASS "
            "does not establish confidence, confidence failure "
            "does not flip naming PASS. Texture evidence only; "
            "nothing about mixed real-world audio.",
            "T-I2 PASS does NOT mean kind naming, source identity, "
            "words, voice presence as separate claim, universal "
            "hearing, or confidence calibration. Kind naming "
            "remains FAIL-known/unproven (G-a mismatch stands).",
            "T-I3 Truth is a predeclared mapping proxy: source "
            "family label -> acceptable texture set. A clip whose "
            "actual texture differs from its family canonical "
            "texture scores against the mapping; ear subset "
            "grounds material but cannot relabel scored clips. "
            "Pad historical drone 53/70 chord-required STOP; binding v6 pad 66/35/cap2-48; mapping validity measured.",
            "T-I4 Grouped pairs (voice-like, high-frequency) test "
            "the pair, not the within-pair distinction; mixed and "
            "gate names are misses, not strata (bounds stated).",
            "T-I5 FAIL means FAIL-known stands for blind texture "
            "naming too; set burned; misses diagnosis, never "
            "tuning; no bar lowered, no stratum dropped, no "
            "reserve-B rescue. Attempt consumed at prediction-"
            "hash owner-showing; confidence-only failure permits "
            "no retest same candidate. Changed candidate = "
            "behaviour-affecting pinned-file/decode change "
            "owner-ruled material; cosmetic change cannot "
            "unlock B. B blindness bound disclosed at re-test.",
            "T-I6 Denominators fixed 160/20/24; acceptable sets and "
            "ear lists complete as sealed; widening after draw/"
            "ear/reveal voids the attempt.",
            "T-I7 Reserve B sealed for future attempt only with "
            "materially changed candidate (A5 definition) + "
            "fresh manifest + fresh partition + owner ruling; "
            "not a second chance inside this attempt.",
            "T-I8 Metadata counts are upper-bound feasibility only: "
            "v6 capped recount 738 initial clips, pad 66/35/cap2-48; pool freeze v9 quarantine v8 authorized stop seed; approving hash approves no seed/draw/training/claim.",
            "T-I9 CORA counting DECIDED option 1: texture "
            "evidence only, dataset bars still owed, PASS alone "
            "authorizes no CORA learning.",
            "T-I10 Grammar unchanged: only after fresh real-bark "
            "ear-before PASS; texture result neither opens nor "
            "blocks grammar except as evidence owner may weigh.",
        ],
        "attainability_M4": {
            "rule_order": "gates -> sparse -> HF -> noise -> "
                "percussive -> voice-like -> pad -> voice-like-"
                "range -> bass -> layered -> mixed",
            "binomial_bound": "JOINT headline+floors E1 (exact "
                "convolution): 8x70% floors1.87% joint<1.87%; "
                "8x80% floors48.4% joint37.5%; 8x85% floors83.7% "
                "joint82.6%; 4x85+4x60 floors0.36% joint0.18%; "
                "4x80+4x50 floors0.001%; 7x90+1x50 floors5.67% "
                "joint5.67% floor-bound. Ear compounds: per-clip "
                "agreement 0.8 P(>=18/24)~81%, 0.7~39%. Burn "
                "consent is against joint+heterogeneous+ear "
                "together, not floors alone",
            "stratum_routing_risks": "per-stratum feasibility_risk "
                "fields incl B1 counterexamples: cricket/bird "
                "fundamental below 8 kHz, fan hum tonal routes "
                "voice-range/layered, typing/clapping sparse, "
                "noise-before-percussive capture, layered route "
                "no rhythmic requirement, bass stolen by "
                "voice-like-range, pad partial>0.98 + "
                "pitch_conf<0.6 after voice-like, voice pitch/"
                "onset limits vs real speech, sparse quiet/onset "
                "vs continuous events",
            "owner_gate": "BURN-RISK DECIDED owner approved v6+burn+acquisition 2026-12-17; joint 8x80%37.5% 4x85+4x60=0.18% plus ear compounding; seed after freeze hashes owner-shown",
        },
        "owner_burden": {
            "now": "pool freeze machine time zero listening; then owner-shown hashes + one generated seed shown for approval",
            "later": "one seed (seconds); calibration ear 8 + scored "
                     "ear 24 clips honestly ~45-70 min total split "
                     "into <=25 min sessions (clips up to 30 s + "
                     "naming + echo-back + loudness, S6); candidate "
                     "compute set A ~20-55 min; zero collection",
            "not_asked": "no clip collection, no manual proof, no "
                         "decision beyond rulings above",
        },
        "seed_procedure_X3": "seed GENERATED, shown to owner, "
            "never owner-invented: 16 CSPRNG bytes "
            "(secrets.token_bytes(16), 128 bits) rendered 32 hex "
            "via draw.seed_from_entropy_bytes, OR 8 words by "
            "CSPRNG/dice (5 dice/word) from >=7776-word list "
            "(~103 bits); owner copies/approves shown seed, "
            "commitment hash owner-shown before draw; weak/"
            "repeated/common/sequence seeds rejected mechanically "
            "in draw+pool_freeze validate_seed; one seed only, "
            "no searching/reseed",
        "x1_x6_e1_e4_fold": {
            "X1": "rank-uniform uploader order + seeded option "
                  "order + post-partition A/B swap; canonical "
                  "NFC+casefold identity draw/allocation/burned/"
                  "screen/hash; synthetic A~B per size class",
            "X2": "sealed truth/chain artefacts verified in frozen "
                  "score/ear/predict; burned embedded hash-bound; "
                  "pool/sealed hash schema fail-closed",
            "X3": "seed entropy procedure + widened screen "
                  "underscore/zero-width/A.I./artificial "
                  "intelligence/machine generated/teen/minor/"
                  "kiddo/layering; pad speech/child labels fail",
            "X4": "single-vintage minima 41 cap2/21 everywhere; "
                  "pad binding 66/35/cap2-48, historical labelled; "
                  "smoke checks current numbers",
            "X5": "control source counted pad42/noise351/sparse567 "
                  "pools meets16; all-pairs1128 within false0; "
                  "gain 2 variants 288 pairs; quarantine 3-round "
                  "274044 comparisons; pad margin 7",
            "X6": "capped acquisition 738+48+24=810 initial, "
                  "reserve336 backfill max384, byte cap "
                  "10605168000, HEAD route verification, "
                  "scarcest-first, partial STOP no freeze/retry, "
                  "burned91 local/24 missing, dedupe passing wins",
            "E1": "joint headline+floors+ear burn statement",
            "E2": "ear generic single-word false-agreement bound; "
                  "answered non-empty only",
            "E3": "identity examples voice belongs to Maria / "
                  "this is John Smith singing fire, artist unknown "
                  "negation no fire; bin [0.9,1.0] inclusive",
            "E4": "allocation losses pad0 sparse1 bass18 noise98 "
                  "HF235 layered266 voice487 percussive612 named",
        },
        "authorization_boundary": {
            "authorized_by_this_manifest": ["pool freeze same-uploader quarantine fp-waveform-v3 checkpointed", "owner-shown pool/anonymized freeze hashes", "stop before seed"],
            "not_authorized": ["seed", "draw", "pool audio download",
                               "prediction", "ear package",
                               "training", "tuning", "commit",
                               "push", "release", "claim upgrade",
                               "CORA learning", "grammar start"],
        },
        "proof_state_unchanged": "tuned-on-known / "
            "calibrated-on-fixtures (+U31 debt); published "
            "v0.28.2.0 unchanged; blind naming FAIL-known "
            "(pilot 2/6, corpus seed7 5/24, FIX2/FIX3 failed)",
        "pinned_source_files_sha256": {
            p: sha256(WS / p) for p in PINNED_FILES},
    }
    return manifest


def render(manifest):
    return json.dumps(manifest, indent=1, sort_keys=True,
                      ensure_ascii=False) + "\n"


def main(argv):
    text = render(build())
    out = HERE / "MANIFEST.json"
    if argv == ["--check"]:
        ok = out.exists() and out.read_text(encoding="utf-8") == text
        print("CHECK PASS byte-identical" if ok else "CHECK FAIL")
        return 0 if ok else 1
    if argv:
        print(f"unknown args {argv}; use --check or no args")
        return 2
    out.write_text(text, encoding="utf-8")
    print("wrote MANIFEST.json sha256 "
          + hashlib.sha256(text.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Symbolic sound-world shadow prototype v1.

Implements RULES-v1.md exactly (sha256 recorded in RULES-v1.sha256).
Shadow only: consumes existing ministry features, never modifies repo code.
"""
from __future__ import annotations

LABELS = {
    "voice": "sustained pitched source, voice-like",
    "voice_range": "sustained pitched source, voice-like range",
    "percussive": "percussive / rhythmic hits",
    "sparse": "sparse events in silence",
    "noise": "noise-like sound, no stable pitch",
    "bass": "dense bass-heavy sound",
    "layered": "tonal layered sound with rhythmic layer",
    "pad": "sustained tonal bed / pad, no single pitch",
    "hf_tonal": "high-frequency tonal sound above core bound",
    "hf_noise": "high-frequency noise-like sound above core bound",
    "mixed": "mixed sound, texture only",
}
LABEL_TO_STORY = {v: k for k, v in LABELS.items()}

STORIES = [
    ("voice", {"pitched_body","formant_body","syllabic_action","event_train","discrete_decay","tonal_body","sweep_action"},
     {"stable_machine","broadband","bass_body","digital_padding"}),
    ("voice_range", {"pitched_body","formant_body","syllabic_action","event_train","discrete_decay","tonal_body","sweep_action","hf_body"},
     {"stable_machine","broadband","bass_body","digital_padding"}),
    ("percussive", {"event_train","discrete_decay","regular_repeater","broadband","bass_body"},
     {"formant_body","syllabic_action","continuous_bed","sweep_action"}),
    ("sparse", {"discrete_decay","quiet_scene","event_train"},
     {"continuous_bed","broadband","digital_padding","regular_repeater"}),
    ("noise", {"continuous_bed","broadband","event_train","bass_body"},
     {"pitched_body","formant_body","tonal_body","discrete_decay"}),
    ("bass", {"bass_body","continuous_bed","regular_repeater","event_train","broadband"},
     {"formant_body","hf_body","quiet_scene"}),
    ("layered", {"tonal_body","pitched_body","bass_body","event_train","regular_repeater","continuous_bed","formant_body","syllabic_action"},
     {"digital_padding","quiet_scene"}),
    ("pad", {"tonal_body","pitched_body","continuous_bed","sweep_action"},
     {"event_train","discrete_decay","broadband","syllabic_action"}),
    ("hf_tonal", {"hf_body","tonal_body","pitched_body","sweep_action","continuous_bed"},
     {"bass_body","broadband","event_train"}),
    ("hf_noise", {"hf_body","broadband","continuous_bed","event_train"},
     {"tonal_body","pitched_body","bass_body"}),
]
STORY_MAP = {name: (explains, contradicts) for name, explains, contradicts in STORIES}

def _g(f, k, default=0.0):
    v = f.get(k, default)
    return default if v is None else float(v)

def atoms(f: dict) -> set[str]:
    bands = f.get("bands") or {}
    bass = float(bands.get("bass", 0.0) or 0.0)
    presence, partial = _g(f, "pitch_presence"), _g(f, "partial_frac")
    onset, env = _g(f, "onset_rate_per_sec"), _g(f, "env_cv")
    quiet = _g(f, "quiet_fraction")
    aq = _g(f, "active_quiet_fraction", quiet)
    flat, residual = _g(f, "flatness"), _g(f, "residual_frac", 1 - partial)
    formant, syllabic = _g(f, "vt_formant"), _g(f, "syllabic_share")
    movement = _g(f, "vt_movement")
    continuous = quiet <= 0.35 and env <= 1.10
    a = set()
    if presence >= 0.50 and partial >= 0.55: a.add("pitched_body")
    if formant >= 0.30: a.add("formant_body")
    if syllabic >= 0.35: a.add("syllabic_action")
    if onset >= 0.80 and env >= 0.60: a.add("event_train")
    if aq >= 0.25 and env >= 0.80: a.add("discrete_decay")
    if continuous: a.add("continuous_bed")
    if flat >= 0.35 or residual >= 0.35: a.add("broadband")
    if bass >= 0.50: a.add("bass_body")
    if partial >= 0.70 and presence >= 0.50: a.add("tonal_body")
    if movement >= 0.25 or _g(f, "pitch_movement_cents") >= 300: a.add("sweep_action")
    if _g(f, "onset_regularity") >= 0.50 and onset >= 0.80: a.add("regular_repeater")
    if quiet >= 0.50: a.add("quiet_scene")
    if _g(f, "bed_level_db", 0.0) <= -90 and quiet >= 0.50: a.add("digital_padding")
    if _g(f, "above_core_share") >= 0.50 or _g(f, "hf_tonal_share") >= 0.50: a.add("hf_body")
    if continuous and _g(f, "onset_regularity") >= 0.50 and movement < 0.25 \
            and formant < 0.30 and syllabic < 0.35:
        a.add("stable_machine")
    return a

def forbidden(a: set[str]) -> dict[str, str]:
    """story -> law that forbids it, per RULES-v1."""
    out = {}
    if {"tonal_body", "sweep_action", "continuous_bed"} <= a:
        out["percussive"] = "L1/L2 causality+decay: continuous swept resonance, no strike story"
    if "stable_machine" in a:
        law = "L1 exciter: stable machine, no breath/formant/syllabic exciter"
        out["voice"] = law; out["voice_range"] = law
    independent = (("tonal_body" in a or "formant_body" in a)
                   and ("bass_body" in a or "regular_repeater" in a)
                   and "continuous_bed" in a)
    if not independent:
        out["layered"] = "L3 one-body-one-resonance: no two independent causes over a bed"
    if "regular_repeater" in a and "continuous_bed" in a:
        out["sparse"] = "L4 repeater: regular train over bed, not isolated events"
    if "digital_padding" in a:
        out["sparse"] = "L5 bed/padding: digital silence floor is padding, not scene silence"
    return out

def residue_for(story: str, a: set[str]) -> float:
    if not a or story == "mixed":
        return 1.0
    explains, _ = STORY_MAP[story]
    return round(len(a - explains) / len(a), 4)

def infer(f: dict) -> dict:
    a = atoms(f)
    forb = forbidden(a)
    ranked = []
    for idx, (name, explains, contradicts) in enumerate(STORIES):
        if name in forb:
            continue
        explained = len(a & explains)
        contra = len(a & contradicts)
        consistency = (explained / len(a) if a else 0.0) - 0.15 * contra \
            - (0.03 if name == "layered" else 0.0)
        ranked.append({
            "story": name, "label": LABELS[name],
            "consistency": round(consistency, 4),
            "explained": sorted(a & explains),
            "contradictions": sorted(a & contradicts),
            "residue": residue_for(name, a), "_idx": idx,
        })
    ranked.sort(key=lambda r: (-r["consistency"], len(r["contradictions"]), r["_idx"]))
    for r in ranked:
        del r["_idx"]
    best = ranked[0] if ranked else None
    if best is None or best["consistency"] < 0.35 or best["residue"] > 0.65:
        story, label, conf, residue = "mixed", LABELS["mixed"], 0.50, 1.0
    else:
        story, label = best["story"], best["label"]
        conf = round(max(0.50, min(0.95, 0.50 + 0.45 * best["consistency"])), 2)
        residue = best["residue"]
    return {
        "story": story, "label": label, "confidence": conf,
        "atoms": sorted(a), "ranked_legal": ranked[:3],
        "forbidden": [{"story": s, "label": LABELS[s], "law": law}
                      for s, law in sorted(forb.items())],
        "unknown_residue": residue,
        "unknown": ["exact identity", "words", "SPACE (no v1 obligation)",
                    "L8 continuity (whole-file shadow)"],
        "identity_claims": 0,
    }

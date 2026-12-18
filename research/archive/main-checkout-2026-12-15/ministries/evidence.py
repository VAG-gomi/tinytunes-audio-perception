"""Evidence channels ministry: instrument-family and voice evidence.

Job 4 part A (v0.28.1.0 fixes, 2026-12-14). Naming gives a
texture name and the fingerprint gives a harmonic profile, but
neither answers "what family does this evidence resemble, and
is a voice present?" as ranked, inspectable evidence. This
ministry adds those two channels on top of the existing
measurements only: ``fingerprint()`` (pitch, H1-H10 relative
harmonics, odd/even ratio, brightness, formant peak, pitch
movement) and ``naming_features()`` (bands, centroid, flatness,
partial/residual fractions, envelope variation, onset rate,
crest, pitch confidence, level/DC/ultrasonic gates). An
optional melody dict (the core melody channel's output shape:
``pitch_hz`` / ``contested`` / ``median_pitch_hz``; pitch values
are Hz, so the core's 16 kHz origin does not matter here) adds
voiced/contested/movement evidence when the caller has it.

Honesty bounds, stated in every result:

- Family scores are independent evidence strengths in [0, 1]
  from transparent templates, not probabilities and not an
  identity claim. They do not sum to 1. Exact instrument/voice
  identity is UNKNOWN; words are UNKNOWN.
- On a mixture the fingerprint is a blend (harmonics can
  exceed 1.0 when the tracked pitch is not one true
  fundamental), so every result carries a mixture-blend
  warning, stronger when blend/contested/low-margin evidence
  is actually measured.
- Templates were tuned on known synthetic fixtures
  (research/tools/evidence_calibration.py, bars and results in
  docs/evidence-channels.md), so proof_state is
  "tuned-on-known": a blind test on real recordings is owed
  before any stronger claim.

Pure Python stdlib, mono 44.1 kHz samples (the naming/
fingerprint rate). Cost is one fingerprint + one
naming_features pass per call; ``evidence_samples`` /
``evidence_audio_file`` compute both channels from that single
pass.
"""
from __future__ import annotations

import math
import statistics
from pathlib import Path

from ministries.fingerprint import fingerprint
from ministries.measure import NAMING_SR, naming_features
from ministries.naming import _decode_mono

PROOF_STATE = "tuned-on-known"
PROOF_DETAIL = ("family/voice evidence templates tuned on known "
                "synthetic fixtures (docs/evidence-channels.md); "
                "blind test on real recordings owed; exact "
                "identity and words UNKNOWN")

# Voice-presence thresholds, stated in every result.
VOICE_PRESENT_AT = 0.55
VOICE_ABSENT_AT = 0.35

FAMILIES = (
    "pure-tone/flute-like",
    "reed-like odd-harmonic",
    "brass-like bright harmonic",
    "string-like saw harmonic",
    "percussive",
    "noise",
    "pad/bed",
    "bass-heavy",
)

# A harmonic above this relative to H1 means the tracked pitch
# is not a single true fundamental (chord GCD, mixture blend):
# the fingerprint docstring's blend case. Measured on the
# calibration fixtures: chord blends read 30x-100000x (the GCD
# fundamental carries ~no energy), while a voice's formant
# harmonics legitimately reach ~6x H1. 10x separates those;
# an octave chord whose GCD is a real note still hides, which
# the mixture warning states.
BLEND_HARMONIC = 10.0
# Below this top score no family is named as top.
TOP_MIN_SCORE = 0.2


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _melody_summary(melody) -> dict:
    """Voiced/contested/movement summary of a melody dict.

    Accepts the core melody shape; anything else (None, a dict
    without pitch_hz) summarises as no melody evidence."""
    out = {"present": False, "voiced_fraction": 0.0,
           "contested_fraction": 0.0, "median_pitch_hz": None,
           "movement_cents_std": None}
    if not isinstance(melody, dict):
        return out
    pitches = melody.get("pitch_hz") or []
    voiced = [p for p in pitches
              if isinstance(p, (int, float)) and p and p > 0]
    if not pitches and not melody.get("median_pitch_hz"):
        return out
    out["present"] = True
    out["voiced_fraction"] = (len(voiced) / len(pitches)
                              if pitches else 0.0)
    contested = melody.get("contested") or []
    if contested:
        out["contested_fraction"] = (
            sum(1 for c in contested if c) / len(contested))
    median = melody.get("median_pitch_hz")
    if not median and voiced:
        median = statistics.median(voiced)
    out["median_pitch_hz"] = median
    if len(voiced) > 1 and median:
        out["movement_cents_std"] = statistics.pstdev(
            [1200 * math.log2(p / median) for p in voiced])
    return out


def _measure(samples, melody) -> dict:
    """One fingerprint + naming pass, plus derived evidence terms."""
    samples = list(samples)
    fp = fingerprint(samples)
    nf = naming_features(samples)
    mel = _melody_summary(melody)
    duration = len(samples) / NAMING_SR

    harmonics = fp.get("harmonics_rel") or []
    # Cap for scoring: a blend harmonic of 140000 must not
    # saturate every template; the blend itself is the evidence.
    capped = [min(h, 2.0) for h in harmonics]
    capped10 = [min(h, BLEND_HARMONIC) for h in harmonics]
    while len(capped) < 10:
        capped.append(0.0)
    while len(capped10) < 10:
        capped10.append(0.0)
    blend = bool(harmonics) and max(harmonics[1:] or [0.0]) > BLEND_HARMONIC
    pitch = fp.get("pitch_hz")
    centroid = nf.get("centroid_hz")
    # A true fundamental cannot sit far above the power
    # centroid (harmonics only add power above it); when it
    # does, the pitch tracker aliased (a 55 Hz sine reads
    # ~800 Hz) and the harmonic profile is not evidence about
    # that pitch.
    pitch_suspect = bool(pitch and centroid
                         and centroid < 0.5 * pitch)

    silent = (nf["peak_db"] <= -60.0
              or (nf["rms_db"] <= -60.0 and nf["crest"] <= 15.0))
    dc = nf["dc_share"] >= 0.99 and abs(nf["dc_offset"]) >= 1e-3
    ultrasonic = nf["ultrasonic_share"] >= 0.9
    above_core = (nf["above_core_share"] >= 0.5
                  or (centroid or 0) >= 8000)
    too_short = duration < 4096 / NAMING_SR
    # Audible gates: pitch/harmonic/voice evidence about
    # aliased or inaudible content must not name a family or
    # a voice, so it scales down above the core bound and
    # stops at ultrasonic. Texture families (noise,
    # percussive, pad, bass) measure what is there even when
    # it sits high -- white noise is mostly above 8 kHz and
    # is still noise -- so they stop only at silence/DC/
    # too-short.
    if silent or dc or ultrasonic or too_short:
        audible = 0.0
    elif above_core:
        audible = 0.3
    else:
        audible = 1.0
    texture_audible = 0.0 if (silent or dc or too_short) else 1.0

    pitched_gate = 0.0
    if pitch and not pitch_suspect:
        pitched_gate = (_clamp((nf["pitch_confidence"] - 0.3) / 0.5)
                        * _clamp((nf["partial_frac"] - 0.7) / 0.25))
        if blend:
            pitched_gate *= 0.25
    elif pitch and pitch_suspect:
        pitched_gate = 0.4 * _clamp(
            (nf["pitch_confidence"] - 0.3) / 0.5)

    harm_energy = sum(h * h for h in capped[1:])
    odd_ex = sum(capped[i] ** 2 for i in (2, 4, 6, 8))   # H3,H5,H7,H9
    even_ex = sum(capped[i] ** 2 for i in (1, 3, 5, 7, 9))
    odd_share = odd_ex / (odd_ex + even_ex) if (odd_ex + even_ex) > 1e-9 else 0.0
    brightness = min(fp.get("brightness_h5plus") or 0.0, 4.0)
    # Saw-profile fit: mean |Hk - 1/k| relative to mean 1/k.
    saw_err = (sum(abs(capped[k - 1] - 1.0 / k) for k in range(2, 11))
               / sum(1.0 / k for k in range(2, 11)))
    saw_fit = _clamp(1.0 - saw_err)
    # Monotonic harmonic decay (brass/string bodies decay
    # smoothly; formant peaks and odd-harmonic reeds do not).
    pairs = [(capped[i], capped[i + 1]) for i in range(7)]
    mono = (sum(1 for a, b in pairs if b <= a + 0.02) / len(pairs)
            if pairs else 0.0)

    return {
        "fp": fp, "nf": nf, "mel": mel, "duration": duration,
        "harmonics": capped, "harmonics10": capped10, "blend": blend, "pitch": pitch,
        "centroid": centroid, "pitch_suspect": pitch_suspect,
        "silent": silent, "dc": dc, "ultrasonic": ultrasonic,
        "above_core": above_core, "too_short": too_short,
        "audible": audible, "texture_audible": texture_audible, "pitched_gate": pitched_gate,
        "harm_energy": harm_energy, "odd_share": odd_share,
        "brightness": brightness, "saw_fit": saw_fit, "mono": mono,
    }


def _gate_note(m: dict) -> str | None:
    if m["silent"]:
        return ("silence / below the -60 dBFS audibility gate "
                f"(peak {m['nf']['peak_db']} dBFS, RMS "
                f"{m['nf']['rms_db']} dBFS): no family or voice "
                "evidence can sound")
    if m["dc"]:
        return (f"DC offset carries {m['nf']['dc_share']:.1%} of "
                "the power: offset, not sound")
    if m["too_short"]:
        return (f"duration {m['duration']:.3f} s is under one "
                "naming frame: texture not established")
    if m["ultrasonic"]:
        return (f"{m['nf']['ultrasonic_share']:.1%} of power above "
                "16 kHz: ultrasonic content, pitch there is alias "
                "evidence, not a family or a voice")
    if m["above_core"]:
        return (f"{m['nf']['above_core_share']:.1%} of power above "
                "the 8 kHz core Nyquist: scores scaled down, "
                "pitch evidence there is alias-prone")
    return None


def _mixture(m: dict, margin: float | None) -> tuple[bool, str]:
    reasons = []
    if m["blend"]:
        reasons.append(
            "a harmonic exceeds 10x the tracked fundamental, so "
            "the tracked pitch is not one true fundamental "
            "(chord/mixture blend fingerprint)")
    if m["mel"]["contested_fraction"] >= 0.2:
        reasons.append(
            f"melody contested in "
            f"{m['mel']['contested_fraction']:.0%} of frames "
            "(a rival pitched line is present)")
    if margin is not None and margin < 0.12:
        reasons.append(
            f"top two family scores are within {margin:.2f}: "
            "the evidence does not separate one family")
    if (m["nf"]["partial_frac"] > 0.9
            and m["nf"]["pitch_confidence"] < 0.5
            and not m["silent"]):
        reasons.append(
            f"tonal partials carry {m['nf']['partial_frac']:.0%} "
            "of power but no single pitch tracks confidently "
            f"(confidence {m['nf']['pitch_confidence']}): more "
            "than one pitched source, or chorus/detune, is likely")
    mel_pitch = m["mel"]["median_pitch_hz"]
    if (mel_pitch and m["pitch"] and not m["pitch_suspect"]
            and abs(1200 * math.log2(mel_pitch / m["pitch"])) > 100):
        reasons.append(
            f"melody median {mel_pitch:.0f} Hz and fingerprint "
            f"pitch {m['pitch']} Hz disagree by over a semitone")
    if reasons:
        return True, ("mixture blend suspected: "
                      + "; ".join(reasons)
                      + ". Family/voice scores describe the blend, "
                        "not a separated source.")
    return False, ("no blend measured in these channels, but a "
                   "mixture can still hide here: scores describe "
                   "the whole sound, not a separated source.")


def _instrument(m: dict) -> dict:
    nf, fp, h = m["nf"], m["fp"], m["harmonics"]
    gate = m["pitched_gate"] * m["audible"]
    bands = nf["bands"]
    sustained = (_clamp(1.0 - nf["env_cv"] / 0.8)
                 * _clamp(1.0 - nf["onset_rate_per_sec"] / 4.0))

    pure = gate * (0.7 * math.exp(-6.0 * m["harm_energy"])
                   + 0.3 * _clamp((nf["partial_frac"] - 0.8) / 0.18))
    reed = gate * (0.45 * m["odd_share"]
                   + 0.35 * _clamp(h[2] / 0.35)
                   + 0.2 * (1.0 - _clamp(h[1] / 0.4)))
    brass = gate * (0.6 + 0.4 * m["mono"]) * (
        0.4 * _clamp(m["brightness"] / 0.8)
        + 0.3 * _clamp(h[1] / 0.8)
        + 0.3 * _clamp(statistics.mean(h[3:8]) / 0.5))
    string = gate * (0.55 * m["saw_fit"]
                     + 0.25 * _clamp(h[1] / 0.5)
                     * (1.0 - _clamp((h[1] - 0.6) / 0.4))
                     + 0.2 * _clamp(m["brightness"] / 0.15)
                     * (1.0 - _clamp((m["brightness"] - 0.4) / 0.6)))
    percussive = m["texture_audible"] * (
        0.3 * _clamp(nf["onset_rate_per_sec"] / 3.0)
        + 0.35 * _clamp(nf["env_cv"] / 1.5)
        + 0.35 * _clamp((nf["crest"] - 2.0) / 8.0))
    if nf["env_cv"] < 0.3 and nf["crest"] < 2.5:
        # Sustained sound: onset jumps there are envelope
        # artefacts (a 55 Hz period vs the 10 ms envelope
        # window reads ~20 onsets/s), not hits.
        percussive *= 0.5
    noise = m["texture_audible"] * (
        0.4 * _clamp((nf["flatness"] or 0.0) / 0.6)
        + 0.35 * _clamp(nf["residual_frac"] / 0.5)
        + 0.25 * (1.0 - nf["pitch_confidence"]))
    # Burst noise is percussive evidence; the noise family is
    # a sustained noise bed, so envelope variation discounts it.
    noise *= 1.0 - 0.5 * _clamp(nf["env_cv"] / 1.5)
    blend_or_unpitched = (1.0 if m["blend"] else
                          1.0 - _clamp((nf["pitch_confidence"] - 0.3) / 0.5))
    if m["mel"]["contested_fraction"] >= 0.2:
        blend_or_unpitched = max(blend_or_unpitched, 0.7)
    partial_factor = _clamp((nf["partial_frac"] - 0.8) / 0.18)
    # Pad/bass are tonal families: ultrasonic tonal content
    # must not name them (an 18 kHz sine is not a pad).
    tonal_audible = 0.0 if m["ultrasonic"] else m["texture_audible"]
    pad = tonal_audible * (
        0.2 * partial_factor
        + 0.5 * blend_or_unpitched * partial_factor
        + 0.15 * sustained * partial_factor
        + 0.1 * _clamp(bands["mid"] / 0.8) * partial_factor)
    centroid = m["centroid"] or 0
    bass = tonal_audible * (
        _clamp(math.log2(300.0 / centroid) / 1.8) if centroid else 0.0
    ) * _clamp(bands["bass"] / 0.8) * _clamp(
        (nf["partial_frac"] - 0.6) / 0.35)

    pitch_txt = (f"pitch {m['pitch']} Hz (confidence "
                 f"{nf['pitch_confidence']})" if m["pitch"]
                 else "no stable pitch")
    if m["pitch_suspect"]:
        pitch_txt += (f", but centroid {centroid} Hz sits far "
                      "below it: pitch tracker alias, harmonic "
                      "profile discounted")
    harm_txt = ("harmonics H1-H10 rel. " + "/".join(f"{v:.2f}" for v in h)
                if m["pitch"] else "no harmonic profile")
    entries = [
        ("pure-tone/flute-like", pure, [
            harm_txt,
            f"harmonic energy beyond H1 is {m['harm_energy']:.3f}; "
            f"partials carry {nf['partial_frac']:.1%} of power",
            pitch_txt]),
        ("reed-like odd-harmonic", reed, [
            f"odd harmonics carry {m['odd_share']:.0%} of the "
            f"H2-H10 energy; H3/H1 {h[2]:.2f}, H2/H1 {h[1]:.2f}",
            harm_txt]),
        ("brass-like bright harmonic", brass, [
            f"brightness (H5+ power rel. H1) {m['brightness']:.2f}; "
            f"H2/H1 {h[1]:.2f}; mean H4-H8 "
            f"{statistics.mean(h[3:8]):.2f}; decay monotonicity "
            f"{m['mono']:.0%}",
            f"centroid {centroid} Hz, {pitch_txt}"]),
        ("string-like saw harmonic", string, [
            f"1/k saw-profile fit {m['saw_fit']:.2f}; H2/H1 "
            f"{h[1]:.2f} (saw expects 0.50); brightness "
            f"{m['brightness']:.2f}",
            harm_txt]),
        ("percussive", percussive, [
            f"{nf['onset_rate_per_sec']} onsets/s, envelope "
            f"variation {nf['env_cv']}, crest {nf['crest']}"]),
        ("noise", noise, [
            f"spectral flatness {nf['flatness']}, residual "
            f"{nf['residual_frac']:.1%} of power, pitch "
            f"confidence {nf['pitch_confidence']}"]),
        ("pad/bed", pad, [
            f"partials {nf['partial_frac']:.1%}, pitch confidence "
            f"{nf['pitch_confidence']}, envelope variation "
            f"{nf['env_cv']}, mid-band share {bands['mid']:.0%}"
            + ("; blend fingerprint (harmonic > 2x H1)"
               if m["blend"] else "")]),
        ("bass-heavy", bass, [
            f"centroid {centroid} Hz, bass-band share "
            f"{bands['bass']:.0%}, partials "
            f"{nf['partial_frac']:.1%}"]),
    ]
    families = [{"family": name, "score": round(_clamp(score), 3),
                 "evidence": evidence,
                 "evidence_label": "OBSERVED",
                 "score_label": "INFERRED"}
                for name, score, evidence in entries]
    families.sort(key=lambda e: -e["score"])
    top = families[0]
    margin = round(top["score"] - families[1]["score"], 3)
    suspected, warning = _mixture(
        m, margin if top["score"] >= TOP_MIN_SCORE else None)
    note = _gate_note(m)
    return {
        "families": families,
        "top_family": (top["family"]
                       if top["score"] >= TOP_MIN_SCORE else None),
        "top_score": top["score"],
        "margin": margin,
        "pitch_hz": m["pitch"],
        "pitch_suspect": m["pitch_suspect"],
        "blend_fingerprint": m["blend"],
        "mixture_suspected": suspected,
        "mixture_blend_warning": warning,
        **({"gate": note} if note else {}),
        "identity": "UNKNOWN",
        "identity_label": "UNKNOWN",
        "unknown": ("exact instrument identity; which sources are "
                    "present in a mixture; acoustic vs electronic"),
        "unknown_label": "UNKNOWN",
        "proof_state": PROOF_STATE,
        "proof_detail": PROOF_DETAIL,
        "fingerprint": fp,
        "naming_features": nf,
        "method": ("evidence ministry: transparent family "
                   "templates on fingerprint() harmonics + "
                   "naming_features() texture"
                   + (" + melody contested/voiced evidence"
                      if m["mel"]["present"] else "")
                   + "; scores are evidence strengths, not "
                     "identity or probability"),
    }


def _voice(m: dict) -> dict:
    nf, fp, h = m["nf"], m["fp"], m["harmonics"]
    evidence: list[str] = []
    contested: list[str] = []
    note = _gate_note(m)
    if note and m["audible"] == 0.0:
        return {
            "presence_score": 0.0, "label": "absent",
            "thresholds": {"present_at_least": VOICE_PRESENT_AT,
                           "absent_at_most": VOICE_ABSENT_AT},
            "evidence": [note],
            "contested_evidence": ["content under the gate is "
                                   "UNKNOWN, not proven voiceless"],
            "identity": "UNKNOWN", "words": "UNKNOWN",
            "unknown_label": "UNKNOWN",
            "proof_state": PROOF_STATE,
            "proof_detail": PROOF_DETAIL,
            "method": "evidence ministry: audibility gate first",
        }

    def range_factor(pitch):
        if not pitch:
            return 0.0
        if 70 <= pitch <= 400:
            return 1.0
        if 50 <= pitch < 70 or 400 < pitch <= 600:
            return 0.5
        return 0.0

    # Pitch in voice range, confidently tracked.
    pitch_term = 0.0
    if m["pitch"] and not m["pitch_suspect"] and not m["blend"]:
        pitch_term = nf["pitch_confidence"] * range_factor(m["pitch"])
        evidence.append(
            f"pitch {m['pitch']} Hz at confidence "
            f"{nf['pitch_confidence']} "
            f"({'inside' if range_factor(m['pitch']) == 1.0 else 'at the edge of/outside'} "
            "the 70-400 Hz voice range used here)")
    elif m["blend"]:
        contested.append(
            "blend fingerprint: the tracked pitch is a chord/"
            "mixture artefact, not one voice's pitch")
    elif m["pitch_suspect"]:
        contested.append(
            f"pitch {m['pitch']} Hz is an alias artefact "
            f"(centroid {m['centroid']} Hz far below it)")
    else:
        evidence.append("no stable pitch: a sustained voice "
                        "would usually track")
    mel = m["mel"]
    if mel["present"]:
        mel_term = (0.9 * mel["voiced_fraction"]
                    * range_factor(mel["median_pitch_hz"]))
        if mel_term > pitch_term:
            pitch_term = mel_term
        evidence.append(
            f"melody voiced in {mel['voiced_fraction']:.0%} of "
            f"frames, median {mel['median_pitch_hz']} Hz")
        if mel["contested_fraction"] >= 0.2:
            contested.append(
                f"melody contested in "
                f"{mel['contested_fraction']:.0%} of frames: a "
                "rival pitched line shares the sound, so pitch "
                "evidence is not one voice alone")

    # Formant peakiness: a harmonic in H3-H10 standing above
    # its neighbours, at a vowel-formant frequency. Monotonic
    # brass/string decay scores ~0; odd-harmonic reeds also
    # peak, which is named as contested evidence below.
    formant_term = 0.0
    if m["pitch"] and not m["blend"] and not m["pitch_suspect"]:
        h10 = m["harmonics10"]
        best = (0.0, None)
        for i in range(2, 10):
            neighbours = [h10[i - 1]] + ([h10[i + 1]] if i < 9 else [])
            ratio = h10[i] / (statistics.mean(neighbours) + 1e-9)
            peakiness = (_clamp((ratio - 1.0) / 2.0)
                         * _clamp(h10[i] / 0.4))
            freq = (i + 1) * m["pitch"]
            if not 300 <= freq <= 3500:
                peakiness *= 0.3
            if peakiness > best[0]:
                best = (peakiness, (i + 1, freq, h10[i], ratio))
        # A vowel formant is a broad envelope bump, not only a
        # sharp peak: the harmonic envelope rising well above
        # H1/H2 into the formant region is the same evidence
        # (measured: voice fixtures reach 2-6x H1 there;
        # brass/string/reed envelopes never exceed H1).
        envelope_rise = _clamp(
            (max(h10[2:]) / max(h10[0], h10[1], 1e-9) - 1.0) / 2.0)
        formant_term = max(best[0], envelope_rise)
        if best[1] and formant_term > 0.2:
            k, freq, amp, ratio = best[1]
            evidence.append(
                f"formant-like peak at H{k} (~{freq} Hz, "
                f"{amp:.2f} rel. H1, {ratio:.1f}x its neighbours); "
                f"fingerprint formant peak "
                f"{fp.get('formant_peak_hz')} Hz")
            if m["odd_share"] > 0.7:
                contested.append(
                    f"odd harmonics carry {m['odd_share']:.0%} of "
                    "H2-H10 energy: a reed-like source explains "
                    "the same peaks without a voice")
        else:
            evidence.append(
                "no formant-like harmonic peak above its "
                "neighbours (smooth harmonic decay)")

    # Pitch movement: vibrato / phrase contour, neither frozen
    # (steady synth) nor wild (unstable tracking).
    movement = fp.get("pitch_movement_cents_std")
    if mel["movement_cents_std"] is not None:
        movement = max(movement or 0.0, mel["movement_cents_std"])
    movement_term = 0.0
    if movement is not None and m["pitch"] and not m["blend"]:
        if movement <= 120:
            movement_term = _clamp(movement / 20.0)
        else:
            movement_term = max(0.3, 1.0 - (movement - 120) / 300.0)
        evidence.append(
            f"pitch movement {movement:.0f} cents std "
            "(vibrato/phrase contour evidence)"
            if movement_term > 0.2 else
            f"pitch movement only {movement:.0f} cents std: "
            "frozen pitch, steady-source-like")
        if movement_term <= 0.2:
            contested.append(
                "no vibrato or phrase movement measured: a "
                "steady instrument explains this pitch as well")

    # Syllabic envelope modulation and breath residual.
    env_term = (_clamp(nf["env_cv"] / 0.35)
                * (1.0 - _clamp((nf["env_cv"] - 1.2) / 1.5))
                # A smooth swell has envelope variation but no
                # syllable onsets; modulation must articulate.
                * _clamp(nf["onset_rate_per_sec"] / 0.5))
    evidence.append(
        f"envelope variation {nf['env_cv']}, "
        f"{nf['onset_rate_per_sec']} onsets/s "
        "(syllable-rate modulation evidence)"
        if env_term > 0.3 else
        f"envelope variation {nf['env_cv']}: "
        "steady or percussive envelope, not syllabic")
    breath_term = (_clamp((nf["residual_frac"] - 0.015) / 0.06)
                   * (1.0 - _clamp((nf["residual_frac"] - 0.3) / 0.3)))
    if breath_term > 0.3:
        evidence.append(
            f"residual {nf['residual_frac']:.1%} of power: "
            "breath/noise component beside the partials")
    richness_term = _clamp(m["brightness"] / 0.5)
    if m["brightness"] > 0.4 and m["mono"] > 0.8:
        contested.append(
            f"brightness {m['brightness']:.2f} with smooth "
            "monotonic decay: a brass-like source explains the "
            "harmonic richness without a voice")

    score = (0.15 * pitch_term + 0.25 * formant_term
             + 0.20 * movement_term + 0.15 * env_term
             + 0.15 * breath_term + 0.10 * richness_term)
    score *= m["audible"]
    if pitch_term == 0.0:
        # No voice-range pitch evidence at all: formant/env
        # terms alone must not call noise or hits a voice.
        score = min(score, 0.2)
        if (nf["partial_frac"] > 0.9
                and 0.025 <= nf["residual_frac"] <= 0.3
                and 0.1 <= nf["env_cv"] <= 0.6
                and 0.5 <= nf["onset_rate_per_sec"] <= 2.0):
            # But "absent" would overclaim the other way: a
            # tonal mixture with breath-band residual and
            # syllable-rate envelope, whose pitch does not
            # track, is exactly where a buried voice hides
            # (measured: voice+pad fixture; pad alone has
            # residual <= 0.013 and no syllabic onsets).
            # Neither established nor excluded: unknown.
            score = max(score, 0.4)
            contested.append(
                "tonal mixture with breath-like residual "
                f"({nf['residual_frac']:.1%}) and syllable-rate "
                "envelope but no tracked pitch: a buried voice "
                "is neither established nor excluded")
    score = round(_clamp(score), 3)
    label = ("present" if score >= VOICE_PRESENT_AT
             else "absent" if score <= VOICE_ABSENT_AT
             else "unknown")
    if not contested:
        contested.append(
            "no strong counter-evidence in these channels; "
            "identity and words remain UNKNOWN regardless")
    suspected, warning = _mixture(m, None)
    return {
        "presence_score": score,
        "label": label,
        "thresholds": {"present_at_least": VOICE_PRESENT_AT,
                       "absent_at_most": VOICE_ABSENT_AT,
                       "between": "unknown"},
        "evidence": evidence,
        "contested_evidence": contested,
        "mixture_suspected": suspected,
        "mixture_blend_warning": warning,
        **({"gate": note} if note else {}),
        "identity": "UNKNOWN",
        "words": "UNKNOWN",
        "unknown": "who is singing/speaking, and what words",
        "unknown_label": "UNKNOWN",
        "proof_state": PROOF_STATE,
        "proof_detail": PROOF_DETAIL,
        "pitch_hz": m["pitch"],
        "formant_peak_hz": fp.get("formant_peak_hz"),
        "method": ("evidence ministry: voice-range pitch + "
                   "formant peakiness + pitch movement + "
                   "syllabic envelope + breath residual + "
                   "harmonic richness, weighted transparently "
                   "(0.15/0.25/0.20/0.15/0.15/0.10) on "
                   "fingerprint() + naming_features()"
                   + (" + melody" if mel["present"] else "")),
    }


def instrument_evidence(samples, melody=None) -> dict:
    """Ranked instrument-family evidence for mono 44.1 kHz samples.

    ``melody`` is an optional core-melody dict (pitch_hz /
    contested / median_pitch_hz) used for contested/mixture
    evidence. Returns ranked families with scores in [0, 1]
    and evidence strings; identity stays UNKNOWN."""
    return _instrument(_measure(samples, melody))


def voice_presence(samples, melody=None) -> dict:
    """Voice-presence evidence for mono 44.1 kHz samples.

    Returns presence_score in [0, 1] and label present
    (>= 0.55) / absent (<= 0.35) / unknown (between), with
    evidence and contested evidence; identity and words stay
    UNKNOWN."""
    return _voice(_measure(samples, melody))


def evidence_samples(samples, melody=None) -> dict:
    """Both channels from one fingerprint + naming pass."""
    m = _measure(samples, melody)
    return {
        "instrument_evidence": _instrument(m),
        "voice_presence": _voice(m),
        "duration_sec": round(m["duration"], 3),
        "proof_state": PROOF_STATE,
        "proof_detail": PROOF_DETAIL,
        "method": ("evidence ministry: instrument-family and "
                   "voice-presence evidence channels on "
                   "fingerprint() + naming_features()"
                   + (" + melody" if m["mel"]["present"] else "")),
    }


def evidence_audio_file(path, max_seconds=None, melody=None) -> dict:
    """Both channels for an audio file (mono 44.1 kHz decode).

    ``max_seconds`` bounds the decode; ``melody`` is an
    optional core-melody dict for the same audio."""
    file_path = Path(path).expanduser().resolve()
    if not file_path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {file_path}")
    samples = _decode_mono(file_path, max_seconds)
    result = evidence_samples(samples, melody=melody)
    result["duration_sec"] = round(len(samples) / NAMING_SR, 3)
    return result

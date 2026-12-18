"""Naming ministry: what is sounding, evidence-labelled.

Owner ruling (2026-12-11): Muse is the namer first; the tool
measures, names are labelled OBSERVED / INFERRED / UNKNOWN,
noises first. Built into the tool 2026-12-13 (owner order)
after the partials evidence existed. Since the corpus-blind
fix (2026-12-15), hard gates run first, then eight texture
routes score the shared measurement (ministries/measure.py)
and compete; winner, runner-up, and margin are evidence, and
confidence is margin evidence strength (docs/naming-routing.md).
Texture names only; instrument identity and words stay UNKNOWN
unless evidence separates them. Weights were swept on fixture
families, so they are a stated starting point, not blind proof.
Pure Python.
"""
from __future__ import annotations

from pathlib import Path

from ministries.decoder import decode_audio
from ministries.discards import encoder_shaped_note
from ministries.measure import (  # noqa: F401  (re-exported)
    ABOVE_CORE_SHARE, AUDIBILITY_PEAK_DB, CORE_NYQUIST_HZ,
    DC_MIN_OFFSET, DC_SHARE, FRAME, HOP, NAMING_MIN_SEC,
    NAMING_SR, QUIET_ENV_DB, QUIET_MAX_CREST, QUIET_RMS_DB,
    SPARSE_MIN_QUIET_FRACTION, TOP_K, ULTRASONIC_HZ,
    ULTRASONIC_SHARE, naming_features)
from ministries.proof_state import (NAMING_PROOF_DETAIL,
                                     NAMING_PROOF_STATE)

def _decode_mono(path: Path, max_seconds: float | None) -> list[float]:
    """Mono 44.1 kHz via the shared decoder contract (owned WAV
    first, FFmpeg fallback)."""
    samples, _report = decode_audio(path, NAMING_SR, 1, max_seconds)
    return samples


def _decode_mono_report(path: Path,
                        max_seconds: float | None):
    samples, report = decode_audio(path, NAMING_SR, 1, max_seconds)
    return samples, report


# --- Scored route competition (corpus-blind fix v2) ---
# The ordered gate chain stole territory between families:
# percussive before voice made repeated pitched calls
# unreachable as voice-like, noise before percussive made
# hit trains read as beds (seed 7: 5/24). After the hard
# gates (audibility/DC/ultrasonic/core-bound), 8 texture
# routes now score in [0,1] and compete; winner by score,
# fixed tie priority, evidence names top-2 + margin.
# A5 parity spec: <=6 terms/route, weights multiples of
# 0.05 summing <=1.00, features rounded 6dp before scoring,
# scores rounded 6dp, confidence 2dp round-half-even,
# margin <0.02 contested with confidence capped 0.60,
# mixed only when best score <0.35 at confidence 0.50.
# Weights swept on fixture families
# (research/tools/naming_route_sweep.py), never fitted to
# the burned corpus clips. High-frequency labels remain
# hard-gated only (A6); no vocabulary change.
ROUTE_LABELS = {
    "voice": "sustained pitched source, voice-like",
    "voice_range": "sustained pitched source, voice-like range",
    "percussive": "percussive / rhythmic hits",
    "sparse": "sparse events in silence",
    "noise": "noise-like sound, no stable pitch",
    "bass": "dense bass-heavy sound",
    "layered": "tonal layered sound with rhythmic layer",
    "pad": "sustained tonal bed / pad, no single pitch",
}
ROUTE_UNKNOWN = {
    "voice": "voice vs instrument, words",
    "voice_range": "voice vs instrument, words",
    "percussive": "which drum/instrument",
    "sparse": "what the events are",
    "noise": "exact noise source",
    "bass": "individual sources, acoustic vs electronic",
    "layered": "individual sources",
    "pad": "which instrument",
}
# Fixed tie-break priority (A5).
ROUTE_PRIORITY = ["voice", "voice_range", "percussive", "sparse",
                  "noise", "bass", "layered", "pad"]
MIXED_FLOOR = 0.35
CONTESTED_MARGIN = 0.02


def _ramp(x, lo, hi):
    return max(0.0, min(1.0, (x - lo) / (hi - lo)))


def _inv_ramp(x, lo, hi):
    return 1.0 - _ramp(x, lo, hi)


def _ev2(value):
    """Evidence summary at 2 dp: feature last digits are
    FFT-implementation noise on flat spectra (click partials
    0.181 Python vs 0.178 Rust); the feature dict keeps full
    precision, the evidence string does not claim it."""
    return "None" if value is None else f"{value:.2f}"


def route_scores(f: dict) -> dict:
    """Per-route scores in [0,1]; missing features default 0.

    Every term is a normalized feature with stated anchors;
    every weight serves a named mechanism (docs/naming-
    routing.md). Summation order is the order written here
    and mirrored in Rust step6.rs.
    """
    g = lambda k, d=0.0: round(float(f.get(k, d) or 0.0), 6)
    bands = f.get("bands") or {}
    bass = round(float(bands.get("bass", 0.0) or 0.0), 6)
    mid = round(float(bands.get("mid", 0.0) or 0.0), 6)
    partial = g("partial_frac")
    residual = g("residual_frac", 1.0 - partial)
    flatness = g("flatness")
    pitch_conf = g("pitch_confidence")
    pitch = f.get("pitch_median_hz") or 0
    onset = g("onset_rate_per_sec")
    env_cv = g("env_cv")
    quiet = g("quiet_fraction")
    active_quiet = g("active_quiet_fraction", quiet)
    relative_quiet = g("relative_quiet_fraction", quiet)
    presence = g("pitch_presence")
    bin_share = g("pitch_bin_share")
    centroid = float(f.get("centroid_hz") or 0)
    hf_share = g("hf_tonal_share")
    vt_pitch = g("vt_pitch")
    vt_formant = g("vt_formant")
    vt_movement = g("vt_movement")
    # Voice-like is the low-pitch route; voice-range the
    # broader one. Pitch factor anchors: full at <=220 Hz
    # (voice) / 70-500 Hz (range), fading outside.
    low_factor = _inv_ramp(pitch, 220, 420) if pitch else 0.0
    regularity = g("onset_regularity")
    syllabic = g("syllabic_share")
    scores = {}
    # Sparse: quiet share + quiet inside the active span.
    # Side terms gated by quiet evidence and by onset rate:
    # a hit train at 2-5 onsets/s is percussive texture, not
    # sparse events, however quiet between hits (clap trains).
    # Residual band-pass favours event-like residual over
    # pure noise residue (pouring) and pure tone (horn).
    # Two composite terms (quiet evidence; event texture),
    # each normalized to [0,1] (A5 term bound).
    scores["sparse"] = (
        0.50 * (0.40 * _ramp(quiet, 0.55, 0.85)
                + 0.10 * _ramp(relative_quiet, 0.50, 0.85)
                + 0.50 * _ramp(active_quiet, 0.30, 0.70))
        + (0.15 * _inv_ramp(onset, 0.6, 2.5)
           + 0.10 * _ramp(env_cv, 0.8, 1.8)
           + 0.10 * _inv_ramp(flatness, 0.15, 0.45)
           + 0.15 * _ramp(residual, 0.05, 0.18)
           * _inv_ramp(residual, 0.25, 0.45))
        * _ramp(max(quiet, relative_quiet), 0.25, 0.55)
        # Onset gate applies to broadband hit trains; tonal
        # sparse bursts (flatness ~0) keep side evidence
        # however the onset detector counts their edges.
        * max(_inv_ramp(onset, 1.0, 2.2),
              _inv_ramp(flatness, 0.15, 0.45)
              * _inv_ramp(onset, 2.5, 4.0))) * (
        # Regular syllabic hit trains are percussive texture,
        # not sparse events, however quiet between hits:
        # regularity + syllabic share at hit rate discount
        # sparse directly (slow clap trains, FIX2).
        1.0 - 0.35 * _ramp(regularity, 0.15, 0.50)
        * _ramp(syllabic, 0.20, 0.50) * _ramp(onset, 0.8, 1.5))
    # Noise: flat spectrum and/or extreme residual, no
    # stable pitch, sounding bed, steady-ish envelope.
    # Bed-continuity terms are gated by spectral evidence:
    # a harmonic kind with low flatness and low residual
    # (train) must not accumulate noise score from
    # continuity terms alone.
    scores["noise"] = (
        0.25 * _ramp(flatness, 0.08, 0.35)
        + 0.15 * _ramp(residual, 0.03, 0.20)
        + 0.10 * _inv_ramp(pitch_conf, 0.35, 0.75)
        + 0.15 * _inv_ramp(active_quiet, 0.30, 0.70)
        + 0.10 * _inv_ramp(env_cv, 0.35, 0.90)
        + 0.25 * _ramp(residual, 0.65, 0.90)) * max(
        _ramp(flatness, 0.05, 0.20), _ramp(residual, 0.20, 0.50)) * max(
        _inv_ramp(active_quiet, 0.65, 0.90),
        _inv_ramp(env_cv, 0.50, 1.00)) * _inv_ramp(bass, 0.85, 0.98) * (
        # A flat-spectrum bed whose envelope bursts at hit
        # rate is event texture (boom/crackle claps), not a
        # steady noise bed (FIX2).
        1.0 - 0.30 * _ramp(env_cv, 0.70, 1.10)
        * _ramp(flatness, 0.55, 0.70) * _ramp(onset, 3.0, 6.0))
    # Percussive: fast onsets (chirp texture discounted),
    # envelope variation in the hit band (calls/sparse
    # events burst harder, beds steadier), low presence,
    # partials not near-pure, non-flat spectrum, syllabic
    # articulation, regular pulse trains, and the hit-train
    # composite (onsets + quiet between hits + bursty
    # envelope). Syllabic term discounted by HF share:
    # chirp beds articulate too, but above the core bound
    # texture they are pad/noise, not hits.
    # Hit composite also carries fast-hit evidence (onset
    # 4-7/s, bursty envelope, not bass-dominated: snore/thunder
    # bursts are not hits) and rhythmic-bass evidence (onset
    # 2.5-4.5/s, env 0.75-0.9, bass-dominated pulse trains).
    hit_composite = max(
        _ramp(onset, 1.0, 2.0) * _ramp(active_quiet, 0.20, 0.55)
        * _ramp(env_cv, 0.80, 1.60) * _inv_ramp(presence, 0.50, 0.90),
        _ramp(onset, 4.0, 7.0) * _ramp(env_cv, 0.45, 0.75)
        * _inv_ramp(bass, 0.30, 0.60),
        _ramp(onset, 3.0, 5.0) * _ramp(env_cv, 0.42, 0.62)
        * _ramp(bass, 0.75, 0.92))
    scores["percussive"] = (
        0.20 * _ramp(onset, 0.5, 2.0) * _inv_ramp(hf_share, 0.15, 0.50)
        + 0.15 * _ramp(env_cv, 0.35, 0.65) * _inv_ramp(env_cv, 0.85, 1.3)
        + 0.15 * (_inv_ramp(presence, 0.35, 0.80)
                  + _inv_ramp(partial, 0.82, 0.95)
                  + _inv_ramp(flatness, 0.15, 0.45)) / 3.0
        + 0.15 * _ramp(syllabic, 0.20, 0.50)
        * _inv_ramp(hf_share, 0.15, 0.50)
        * _ramp(env_cv, 0.30, 0.55)
        + 0.15 * _ramp(regularity, 0.15, 0.50)
        * _ramp(onset, 0.5, 1.5)
        + 0.20 * hit_composite)
    # Voice routes: pitch in range + formant + pitch
    # presence through events + pitch-partial conjunction +
    # movement + low treble share. Common evidence is gated
    # by bass share: a bass-dominated pitched decay (drum,
    # motor hum) is not voice texture however clean its
    # pitch; real calls sit in the mid band. Harmonic
    # richness is NOT used: on real audio it is alias
    # artefact (stage-0 audit).
    treble = round(float(bands.get("treble", 0.0) or 0.0), 6)
    voice_common = (
        0.20 * vt_formant
        + 0.15 * (2.0 * _ramp(presence, 0.30, 0.80)
                  + _ramp(bin_share, 0.25, 0.75)) / 3.0
        + 0.30 * _ramp(partial, 0.80, 0.95)
        * _ramp(pitch_conf, 0.50, 0.85)
        + 0.05 * vt_movement
        + 0.05 * _inv_ramp(treble, 0.03, 0.15)
        ) * max(_inv_ramp(bass, 0.50, 0.80),
                _ramp(partial, 0.95, 0.99)
                * _inv_ramp(env_cv, 0.10, 0.30))
    # Voice-like is the low-pitch label: common evidence is
    # scaled by the low factor so a 678 Hz alarm beep cannot
    # tie voice-like with voice-like-range and win on tie
    # priority; above the low band only the range label fires.
    # Sung voice over a rhythmic mixture (onsets 0.8-2+/s,
    # steady-ish envelope) is mixture texture, not a solo
    # voice: discount both voice routes there. Bursty
    # envelope (env > 0.9: pitched calls, snore bursts)
    # keeps full voice evidence. Solo sustained voice
    # (few onsets, not bass-dominated) is boosted: a steady
    # pitched source with formant evidence is voice texture
    # even when a pad bed scores nearby. Motor hum is
    # bass-dominated, so the boost cannot fire there.
    voice_factor = (
        1.0 - 0.80 * _ramp(onset, 0.8, 2.0)
        * _inv_ramp(env_cv, 0.50, 0.90)) * (
        1.0 + 0.15 * _inv_ramp(onset, 0.6, 1.2)
        * _inv_ramp(bass, 0.50, 0.80))
    # Voice-like (low label) also needs pitch confidence and
    # near-pure partials; otherwise the range label carries
    # the same evidence without claiming the low band.
    low_factor = low_factor * _ramp(pitch_conf, 0.60, 0.80) \
        * _ramp(partial, 0.90, 0.95)
    scores["voice"] = (0.25 * vt_pitch + voice_common) \
        * low_factor * voice_factor
    scores["voice_range"] = (0.25 * vt_pitch + voice_common) \
        * voice_factor
    # Pad: near-pure partials with few onsets, no voice-range
    # pitch, not bass-dominated, non-flat spectrum. Gated
    # down when the material is a bass+mid mixture with a
    # steady envelope (layered music, not a single bed) and
    # when quiet dominates the active span (sparse tonal
    # events are sparse texture, not a bed).
    mixture = min(_ramp(mid, 0.30, 0.65), _ramp(bass, 0.03, 0.09))
    scores["pad"] = (
        0.30 * _ramp(partial, 0.70, 0.90) * _inv_ramp(onset, 1.0, 2.5)
        * _inv_ramp(flatness, 0.30, 0.50)
        + (0.20 * _inv_ramp(vt_pitch, 0.20, 0.60)
           + 0.15 * _inv_ramp(onset, 0.5, 2.5)
           + 0.10 * _inv_ramp(bass, 0.08, 0.25)
           + 0.15 * _inv_ramp(flatness, 0.15, 0.45)
           + 0.10 * _ramp(hf_share, 0.0, 0.30))
        * _ramp(partial, 0.60, 0.85)) * (
        1.0 - 0.20 * mixture * _inv_ramp(env_cv, 0.30, 0.80)) * (
        _inv_ramp(active_quiet, 0.65, 0.85)) * (
        # A confident pitched source present through the
        # window is voice texture, not a pad bed, unless the
        # envelope bursts (horn) or treble dominates (chirps).
        1.0 - 0.65 * _ramp(pitch_conf, 0.60, 0.85) * presence
        * _inv_ramp(treble, 0.10, 0.30)
        * _inv_ramp(env_cv, 0.70, 1.10))
    # Bass-heavy: bass share + partial strength + low
    # centroid + steady envelope + sounding continuity.
    # Bass-share term gated by envelope steadiness: bursty
    # bass hits (drum) are percussive texture. Partial term
    # gated by onset rate for the same reason. Whole route
    # gated by flatness: a flat-spectrum fan bed with bass
    # share is noise texture, not bass-heavy tonal material.
    # Pitch factor fades only the pure-tone band 180-500 Hz
    # (a 220 Hz sine sits in the bass band); ceiling-alias
    # pitches (802 Hz) do not fade bass evidence.
    # Pitch factor fades only the narrow pure-tone band
    # around 220 Hz (a sine there sits in the bass band);
    # music pitch at 280-350 Hz over bass material must not
    # fade bass evidence, and ceiling-alias 802 Hz does not.
    bass_pitch_factor = (1.0 - _ramp(pitch, 200, 220)
                         * _inv_ramp(pitch, 220, 240)) if pitch else 1.0
    # Bass-share anchor is sharp at the layered/bass
    # boundary (bass share ~0.33-0.38) and gated by partial
    # strength: bass share without harmonic body (fan bed,
    # chirp alias) is not bass-heavy tonal material. Main
    # term discounted when envelope varies but onsets are
    # few (solo voice over bass), not for steady hum/rumble.
    bass_main_factor = bass_pitch_factor * _inv_ramp(env_cv, 0.65, 0.95) * (
        1.0 - (1.0 - _ramp(onset, 0.5, 1.5))
        * _ramp(env_cv, 0.25, 0.45)
        * _inv_ramp(env_cv, 0.55, 0.85))
    scores["bass"] = (
        0.35 * _ramp(bass, 0.33, 0.38) * _ramp(partial, 0.40, 0.65)
        * bass_main_factor
        + (0.15 * _ramp(partial, 0.70, 0.92)
           * _inv_ramp(onset, 2.0, 5.0)
           + 0.20 * _inv_ramp(centroid, 250, 700)
           + 0.15 * _inv_ramp(env_cv, 0.35, 0.70)
           + 0.10 * _inv_ramp(active_quiet, 0.05, 0.30)
           + 0.05 * _inv_ramp(onset, 2.5, 5.0))
        * _ramp(bass, 0.08, 0.25)
        ) * _inv_ramp(flatness, 0.30, 0.50) * bass_pitch_factor
    # Layered: partial strength + bass-and-mid mixture (a
    # single mid tone is not layered) + rhythmic layer +
    # non-flat spectrum + no single-voice evidence. Side
    # terms gated by the mixture itself and by partial
    # strength: alarm beeps and chirps (bass share zero)
    # must not accumulate layered score from side terms.
    # Partial anchor 0.85-0.95: layered music partials sit
    # there, not only near-pure. Rhythmic term gated by
    # envelope: burst-rate onsets with huge envelope swing
    # (snoring) are events, not a rhythmic layer. Whole
    # route fades as bass share passes the layered/bass
    # boundary: bass-dominated material is bass texture.
    scores["layered"] = (
        0.35 * _ramp(partial, 0.85, 0.95)
        + 0.15 * mixture
        + (0.10 * _ramp(onset, 2.0, 4.5)
           * _inv_ramp(env_cv, 0.70, 1.10)
           + 0.20 * _inv_ramp(flatness, 0.10, 0.35)
           + 0.20 * _inv_ramp(max(vt_formant, vt_movement), 0.20, 0.60))
        * mixture * _ramp(partial, 0.80, 0.90)) * (
        1.0 - 0.70 * _ramp(bass, 0.32, 0.45))
    # FIX3 candidate (stage-1 probe, seed 99): bounded terms.
    # Sparse regularity discount strengthened (swing 0.05);
    # percussive counter-evidence for pitched harmonic body
    # without bass (0.10) and core-band pitched train (0.05);
    # pad sustained pitched train without bass (0.10).
    scores["sparse"] *= 1.0 - 0.05 * _ramp(regularity, 0.15, 0.50) \
        * _ramp(syllabic, 0.20, 0.50) * _ramp(onset, 0.8, 1.5)
    scores["percussive"] -= 0.10 * _ramp(presence, 0.70, 0.90) \
        * _ramp(partial, 0.70, 0.90) * _inv_ramp(bass, 0.30, 0.50)
    scores["percussive"] -= 0.05 * _ramp(centroid, 800, 1200) \
        * _ramp(presence, 0.50, 0.90) * _ramp(partial, 0.70, 0.90)
    scores["pad"] += 0.10 * _ramp(presence, 0.50, 0.90) \
        * _ramp(partial, 0.70, 0.90) * _inv_ramp(bass, 0.10, 0.30)
    return {k: round(max(0.0, min(1.0, v)), 6)
            for k, v in scores.items()}


def _compete(f: dict):
    """Winner route, runner-up, margin under A5 tie rules."""
    scores = route_scores(f)
    ranked = sorted(scores.items(),
                    key=lambda kv: (-kv[1],
                                    ROUTE_PRIORITY.index(kv[0])))
    (win, win_score), (run, run_score) = ranked[0], ranked[1]
    return win, win_score, run, run_score, round(win_score - run_score, 6)



def name_from_features(f: dict) -> dict:
    """Transparent rules; name is INFERRED, evidence OBSERVED.

    Audibility/DC gates run first (B4/B5): silence, DC offset
    and ultrasonic content are named as what they are, never
    fall through to noise/layered names. Missing gate features
    (older feature dicts) skip the gates, as before."""
    peak_db = f.get("peak_db")
    rms_db = f.get("rms_db")
    if peak_db is not None and peak_db <= AUDIBILITY_PEAK_DB:
        name = "silence / below audibility gate"
        unknown = "any content below the -60 dBFS peak gate"
        evidence = (f"peak {peak_db} dBFS, RMS {f.get('rms_db')} dBFS: "
                    "nothing sounds above the audibility gate")
    elif f.get("duration_sec") is not None \
            and f["duration_sec"] < NAMING_MIN_SEC:
        # B7: no FFT frame exists; do not fall through to noise.
        name = "too short to name, content UNKNOWN"
        unknown = "what the too-short sound is"
        evidence = (f"duration {f['duration_sec']} s is under one "
                    f"naming frame ({NAMING_MIN_SEC:.3f} s); peak "
                    f"{peak_db} dBFS, RMS {rms_db} dBFS measured, "
                    "texture not established")
    elif (rms_db is not None and rms_db <= QUIET_RMS_DB
            and f.get("crest", 0.0) <= QUIET_MAX_CREST):
        # G5: quiet sound; core bands read 0.0 at
        # this RMS, so naming must not claim tonal either.
        name = "silence / below audibility gate"
        unknown = "any content at or below -60 dBFS RMS"
        evidence = (f"RMS {rms_db} dBFS (peak {peak_db} "
                    f"dBFS, crest {f.get('crest')}): at/below the "
                    "-60 dB RMS gate where core band shares read "
                    "0.0; not named tonal")
    elif (f.get("dc_share", 0.0) >= DC_SHARE
            and abs(f.get("dc_offset", 0.0)) >= DC_MIN_OFFSET):
        name = "DC offset, no audible oscillation"
        unknown = "whether any sound sits under the offset"
        evidence = (f"constant offset {f['dc_offset']} carries "
                    f"{f['dc_share']:.1%} of the power; RMS "
                    f"{f.get('rms_db')} dBFS is offset, not sound")
    elif f.get("ultrasonic_share", 0.0) >= ULTRASONIC_SHARE:
        name = "ultrasonic content above audibility gate"
        unknown = "any audible content under the ultrasonic energy"
        evidence = (f"{f['ultrasonic_share']:.1%} of power above "
                    f"{ULTRASONIC_HZ} Hz, centroid "
                    f"{f['centroid_hz']} Hz: above the audibility "
                    "gate, not an audible sound")
    elif ((f.get("above_core_share", 0.0) >= ABOVE_CORE_SHARE
           or (f.get("centroid_hz") or 0) >= CORE_NYQUIST_HZ)
          and not (f.get("quiet_fraction", 0.0) >= 0.9
                   and f.get("active_quiet_fraction", 0.0) >= 0.9
                   and f.get("crest", 0.0) > QUIET_MAX_CREST)):
        # Sparse-duty exception: isolated loud peaks in
        # silence are sparse events however broadband each
        # peak is; the core bound names sounding beds above
        # the bound, not duty-cycle-tiny impulses.
        # G3 centroid/core gate: majority power (or the
        # centroid) above the 8 kHz core Nyquist. The pitch
        # tracker aliases there (12 kHz -> 324 Hz), so no
        # voice-like name; texture above the bound only.
        tonal = f["partial_frac"] > 0.88
        name = ("high-frequency tonal sound above core bound"
                if tonal else
                "high-frequency noise-like sound above core bound")
        unknown = ("source identity; content the 16 kHz mono "
                   "core cannot hear")
        evidence = (f"{f.get('above_core_share', 0.0):.1%} of power "
                    f"above {CORE_NYQUIST_HZ} Hz, centroid "
                    f"{f['centroid_hz']} Hz, partials "
                    f"{_ev2(f['partial_frac'])}: naming hears 44.1 kHz, "
                    "the core hears mono 16 kHz, so core pitch/"
                    "level there is alias/discarded residue, "
                    "not voice evidence")
    else:
        win, win_score, run, run_score, margin = _compete(f)
        if win_score < MIXED_FLOOR:
            name, unknown = "mixed sound, texture only", "source identity"
            evidence = (f"partials {_ev2(f.get('partial_frac'))}, "
                        f"flatness {_ev2(f.get('flatness'))}; "
                        f"best route {win} "
                        f"{win_score:.3f} below mixed floor "
                        f"{MIXED_FLOOR}, runner-up {run} "
                        f"{run_score:.3f}")
            route_conf = 0.50
            margin_note = "generic bucket; no route reached the floor"
        else:
            name = ROUTE_LABELS[win]
            unknown = ROUTE_UNKNOWN[win]
            evidence = (
                f"route {win} {win_score:.3f} over {run} "
                f"{run_score:.3f} (margin {margin:.3f}); "
                f"partials {_ev2(f.get('partial_frac'))}, flatness "
                f"{_ev2(f.get('flatness'))}, pitch "
                f"{f.get('pitch_median_hz')} Hz conf "
                f"{_ev2(f.get('pitch_confidence'))}, presence "
                f"{_ev2(f.get('pitch_presence'))}, pitch-bin share "
                f"{_ev2(f.get('pitch_bin_share'))}, onsets "
                f"{_ev2(f.get('onset_rate_per_sec'))}/s, envelope "
                f"variation {_ev2(f.get('env_cv'))}, quiet fraction "
                f"{_ev2(f.get('quiet_fraction'))}, active-span quiet "
                f"{_ev2(f.get('active_quiet_fraction'))}, bass share "
                f"{_ev2((f.get('bands') or {}).get('bass'))}, centroid "
                f"{f.get('centroid_hz')} Hz")
            # Margin confidence (FIX2): separation from the
            # runner-up is the evidence; the ramp saturates at
            # margin 0.20 so strong wins do not pile at the
            # 0.95 clamp, and counter-evidence caps price
            # contradictions the margin cannot see. Near-ties
            # capped at the specific-label floor.
            route_conf = 0.50 + 0.43 * _ramp(margin, 0.0, 0.20)
            if margin < CONTESTED_MARGIN:
                route_conf = min(route_conf, 0.60)
            fired_caps = []
            def _cap(value, mechanism):
                nonlocal route_conf
                route_conf = min(route_conf, value)
                fired_caps.append(mechanism)
            if win == "percussive":
                if (f.get("vt_formant", 0) > 0.30
                        and f.get("syllabic_share", 0) > 0.50
                        and f.get("pitch_presence", 0) > 0.40):
                    # Formant + syllabic pitched source called
                    # hits is contested.
                    _cap(0.62, "formant/syllabic pitched source")
                if ((f.get("bands") or {}).get("bass", 0) > 0.70
                        and (f.get("centroid_hz") or 9999) < 200):
                    # Bass-dominated low-centroid hits may be
                    # rumble texture.
                    _cap(0.60, "bass-dominated low-centroid hits")
                if (f.get("active_quiet_fraction", 1) < 0.02
                        and f.get("env_cv", 9) < 0.70
                        and f.get("quiet_fraction", 1) < 0.02):
                    # Hits with no quiet and a steady envelope
                    # may be a continuous bed.
                    _cap(0.60, "continuous bed, no quiet between hits")
                if (f.get("pitch_presence", 0) > 0.70
                        and f.get("partial_frac", 0) > 0.80
                        and (f.get("bands") or {}).get("bass", 0) < 0.30):
                    # Pitched harmonic body in every frame,
                    # without a bass-drum body, called hits is
                    # contested (chirp texture, FIX2).
                    _cap(0.62, "pitched harmonic body without bass body")
            if win == "pad" and f.get("onset_rate_per_sec", 0) > 2.0:
                # A bed with frequent onsets is contested:
                # pad texture and hit texture overlap there.
                _cap(0.60, "bed with frequent onsets")
            if win in ("voice", "voice_range") \
                    and f.get("onset_rate_per_sec", 0) > 8.0:
                # Burst-rate pitched events (bark/snore
                # bursts) are contested voice texture.
                _cap(0.60, "burst-rate pitched events")
            if win == "layered" and f.get("env_cv", 0) > 0.75 \
                    and f.get("quiet_fraction", 0) > 0.10 \
                    and f.get("pitch_presence", 0) > 0.40:
                # L1 (FIX3, replaces C5): bursty single-source
                # pitched-call texture contested as layered.
                _cap(0.70, "bursty pitched-call texture as layered")
            if win == "sparse" \
                    and f.get("onset_regularity", 0) > 0.60 \
                    and f.get("syllabic_share", 0) > 0.40:
                # Regular syllabic events called sparse may be
                # a slow hit train (FIX2).
                _cap(0.62, "regular syllabic hit train")
            if fired_caps:
                evidence += ("; counter-evidence cap: "
                             + "; ".join(fired_caps))
            route_conf = round(max(0.60, min(0.95, route_conf)), 2)
            margin_note = (f"route margin {margin:.3f} over {run}, "
                           f"winner score {win_score:.3f}")
    # Confidence: hard gates keep their base values; texture
    # routes use competition-margin confidence (above), so a
    # call the runner-up nearly tied cannot report certainty.
    # Calibrated-on-fixtures only; blind test owed.
    # FIX3 hard-gate confidence: evidence-scaled, capped
    # <=0.74 (anchors A=0.85, B=13000, stage-0 manifest).
    gate_conf = None
    if name in ("high-frequency tonal sound above core bound",
                "high-frequency noise-like sound above core bound"):
        _gm_share = _ramp(f.get("above_core_share", 0.0) or 0.0, 0.50, 0.85)
        _gm_cent = _ramp(f.get("centroid_hz") or 0, 8000, 13000)
        gate_margin = max(_gm_share, _gm_cent)
        gate_path = "above-core share" if _gm_share >= _gm_cent else "centroid"
        gate_conf = min(0.74, 0.60 + 0.14 * gate_margin)
        if (f.get("quiet_fraction", 0.0) >= 0.85
                and f.get("active_quiet_fraction", 0.0) >= 0.85):
            gate_conf = min(gate_conf, 0.65)
        gate_conf = round(gate_conf, 2)
        margin_note = (f"hard-gate margin {gate_margin:.3f} "
                       f"via {gate_path} path")
    elif name == "ultrasonic content above audibility gate":
        gate_margin = _ramp(f.get("ultrasonic_share", 0.0) or 0.0, 0.90, 1.0)
        gate_conf = round(min(0.74, 0.60 + 0.14 * gate_margin), 2)
        margin_note = f"hard-gate margin {gate_margin:.3f} via ultrasonic share path"
    conf_value = {
        "silence / below audibility gate": 0.95,
        "too short to name, content UNKNOWN": 0.95,
        "DC offset, no audible oscillation": 0.95,
        "ultrasonic content above audibility gate": 0.90,
        "antiphase stereo, mono content UNKNOWN": 0.95,
        "sparse events in silence": 0.90,
        "noise-like sound, no stable pitch": 0.90,
        "percussive / rhythmic hits": 0.85,
        "sustained pitched source, voice-like": 0.95,
        "sustained tonal bed / pad, no single pitch": 0.85,
        "sustained pitched source, voice-like range": 0.90,
        "dense bass-heavy sound": 0.75,
        "tonal layered sound with rhythmic layer": 0.80,
        "mixed sound, texture only": 0.50,
        "high-frequency tonal sound above core bound": 0.85,
        "high-frequency noise-like sound above core bound": 0.80,
    }.get(name, 0.50)
    if "route_conf" in locals():
        conf_value = route_conf
    elif gate_conf is not None:
        conf_value = gate_conf
    else:
        margin_note = "hard-gate base confidence"
    result = {
        "confidence": {"confidence": conf_value,
                       "level": "high" if conf_value >= 0.75 else "medium" if conf_value >= 0.4 else "low",
                       "basis": ("route-competition margin + counter-evidence cap strength ("
                                 + margin_note + "); calibrated-on-"
                                 "fixtures 2026-12-14, blind test owed"),
                       "proof_state": "calibrated-on-fixtures"},
        "name": name,
        "name_label": "INFERRED",
        "evidence": evidence,
        "evidence_label": "OBSERVED",
        "unknown": unknown,
        "unknown_label": "UNKNOWN",
        "proof_state": NAMING_PROOF_STATE,
        "proof_detail": NAMING_PROOF_DETAIL,
        "features": f,
    }
    if name.endswith("above core bound"):
        # G3 bound surfacing, like encoder_bound: consumers
        # joining naming to the core report must see that the
        # core did not hear this content.
        result["core_bound"] = (
            f"majority/centroid power above {CORE_NYQUIST_HZ} Hz: "
            "the 16 kHz mono core cannot measure it; any core "
            "pitch or level there is alias/discarded residue")
    return result


def naming_timeline(samples: list[float],
                    window_sec: float = 5.0) -> dict:
    """Name each window; merge neighbours with the same name.

    Information-gap 1 (owner, 2026-12-13): one whole-file name
    hides the song's story. The timeline shows when what is
    sounding changes, each window evidence-labelled.
    """
    width = int(window_sec * NAMING_SR)
    windows = []
    for start in range(0, len(samples), width):
        segment = samples[start:start + width]
        if len(segment) < NAMING_SR:
            break
        named = name_from_features(naming_features(segment))
        windows.append({
            "start_sec": round(start / NAMING_SR, 3),
            "end_sec": round((start + len(segment)) / NAMING_SR, 3),
            "name": named["name"],
            "name_label": "INFERRED",
            "evidence": named["evidence"],
            "evidence_label": "OBSERVED",
            "unknown": named["unknown"],
            "unknown_label": "UNKNOWN",
            "proof_state": NAMING_PROOF_STATE,
            "confidence": named["confidence"],
            **({"core_bound": named["core_bound"]}
               if "core_bound" in named else {}),
        })
    segments = []
    for win in windows:
        if segments and segments[-1]["name"] == win["name"]:
            segments[-1]["end_sec"] = win["end_sec"]
            segments[-1]["windows"] += 1
        else:
            segments.append({
                "start_sec": win["start_sec"],
                "end_sec": win["end_sec"],
                "name": win["name"],
                "name_label": "INFERRED",
                "windows": 1,
            })
    # B9: say explicitly when no segment could form, so a
    # section story never has to guess "not run".
    return {"window_sec": window_sec, "windows": windows,
            "segments": segments,
            "min_segment_sec": 1.0,
            "too_short": not windows,
            "duration_sec": round(len(samples) / NAMING_SR, 3)}


def naming_audio_file(audio_path: str,
                      max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples, report = _decode_mono_report(path, max_seconds)
    result = name_from_features(naming_features(samples))
    # B4/G8: antiphase stereo cancels in this mono decode.
    # The decoder names the bound in its discards; naming
    # must surface it as UNKNOWN content, not name the
    # cancelled mono residue as noise/silence.
    antiphase = next(
        (d for d in (report.get("discards") or [])
         if d.get("kind") == "stereo-cancellation"), None)
    if antiphase is not None:
        result["name"] = "antiphase stereo, mono content UNKNOWN"
        result["evidence"] = antiphase["detail"]
        result["unknown"] = ("what is sounding in either channel; "
                             "mono hearing cancels it")
        result["confidence"] = {
            "confidence": 0.95, "level": "high",
            "basis": "measured channel correlation near -1 with "
                     "both channels sounding; mono bound, not a "
                     "texture guess",
            "proof_state": "calibrated-on-fixtures"}
        result["stereo_cancellation"] = antiphase
    # REPORT integration: name unchanged; evidence carries the
    # encoder-shaped bound when discards say it applies.
    note = encoder_shaped_note(
        {"decoder": report.get("decoder"),
         "discards": report.get("discards"),
         "decoder_report": report})
    if note:
        result["evidence"] = result["evidence"] + "; " + note
        result["encoder_bound"] = note
    result["timeline"] = naming_timeline(samples)
    if antiphase is not None:
        # Whole-file bound: every timeline window heard the
        # same cancelled mono, so no window keeps a texture
        # name for residue.
        for win in result["timeline"]["windows"]:
            win["name"] = result["name"]
            win["evidence"] = antiphase["detail"]
            win["unknown"] = result["unknown"]
            win["confidence"] = result["confidence"]
        for seg in result["timeline"]["segments"]:
            seg["name"] = result["name"]
    result["method"] = ("naming ministry: hard gates then scored "
                        "route competition on shared measurement "
                        "(docs/naming-routing.md); texture "
                        "names only, identity UNKNOWN where evidence "
                        "does not separate it; pure Python (B12 bound: "
                        "~0.35 s per second of audio for whole-file "
                        "features plus the same again for the 5 s "
                        "timeline windows, measured 2026-12-14; the "
                        "Rust naming path is the fast path)")
    result["duration_sec"] = round(len(samples) / NAMING_SR, 3)
    return result

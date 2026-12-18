"""Proof-state ministry: how proven is each label/number?

Owner law (2026-12-14): answers before CORA/ML learns; if
gaps stay, an AI learns only questions not answers. Every
exported label/name/confidence therefore carries its proof
state so no ML consumer can trust unproven labels as ground
truth.

Stage-2 confidence/proof fix (2026-12-17, schema v2):
``estimated`` and ``unknown`` join the taxonomy. ``measured``
is reserved for deterministic transforms of decoded samples
with no threshold inference or selection dependence;
selection-dependent quantized values are ``estimated`` (being
quantized does not upgrade them), and deterministic stereo
transforms stay ``measured`` (the silent-window 0.0 value
problem is named in the detail, not hidden by a relabel).
Absent evidence is ``unknown`` with JSON-null confidence,
never a numeric floor. Every ``estimated``/``unknown`` claim
carries its method/reason in a detail carrier:
``tensor_proof_details_json`` here, per-field ``grade_detail``
in connections, ``proof_detail`` on confidence entries.

Confidence proof disposition: the stage-2 formulas are new,
so numeric confidence parks ``uncalibrated`` until the
expanded calibration run (fit/score split, absent-evidence
matrix) earns ``calibrated-on-fixtures`` per field/name/input
class. Constants do not creep back by inheritance from the
2026-12-14 run.
"""
from __future__ import annotations

import json

PROOF_STATES = ("measured", "estimated", "unknown",
                "tuned-on-known", "uncalibrated",
                "calibrated-on-fixtures", "blind-tested")

AUDIO_PERCEPTION_SCHEMA = "tinytunes.audio-perception/v2"
PROOF_STATE_SCHEMA = "tinytunes.proof-state/v2"

# Level thresholds, stated once (stage-2 plan §2): high
# >= 0.85, medium >= 0.60, low < 0.60, unknown = null only.
LEVEL_HIGH_MIN = 0.85
LEVEL_MEDIUM_MIN = 0.60


def confidence_level(value) -> str:
    """Level for a confidence value; None is ``unknown``."""
    if value is None:
        return "unknown"
    if value >= LEVEL_HIGH_MIN:
        return "high"
    if value >= LEVEL_MEDIUM_MIN:
        return "medium"
    return "low"


NAMING_PROOF_STATE = "tuned-on-known"
NAMING_PROOF_DETAIL = (
    "texture-only names; rules tuned on known kinds/songs; "
    "blind naming test owed (docs/blind-naming-protocol.md); "
    "identity/words UNKNOWN; gate confidence and content "
    "confidence are separate claims (content_confidence is "
    "null/unknown where content is UNKNOWN); antiphase naming "
    "is Python-door only, excluded from Rust parity (naming "
    "divergence by door)")
# Numeric naming/confidence values: parked until the stage-2
# calibration expansion earns calibrated-on-fixtures.
NAMING_CONFIDENCE_PROOF_STATE = "uncalibrated"
NAMING_CONFIDENCE_PROOF_DETAIL = (
    "margin-aware rule evidence strength; stage-2 margin "
    "formulas not yet calibrated on the expanded fixture set; "
    "blind naming test owed")
CONFIDENCE_PROOF_STATE = "uncalibrated"
CONFIDENCE_PROOF_DETAIL = (
    "stage-2 evidence-strength formulas; parked uncalibrated "
    "until the expanded calibration run earns "
    "calibrated-on-fixtures per field/input class; not "
    "blind-tested probability")
UNKNOWN_PROOF_DETAIL = (
    "absent evidence: confidence is null/unknown, not a "
    "numeric floor; basis_token names the missing evidence")
MEASURED_PROOF_DETAIL = "direct measurement from decoded samples"

# Per-tensor provenance for .ttml export, per column/subfield
# (stage-2 plan §4). Detail strings are the method registry;
# each is capped at 240 chars at the point of consumption.
TENSOR_PROOF_STATES = {
    "picture_db": "measured",
    "picture_frequencies_hz": "measured",
    "melody_pitch_hz": "estimated",
    "timeline": "measured",
    "naming_label_ids": NAMING_PROOF_STATE,
    "confidence": CONFIDENCE_PROOF_STATE,
    "confidence_unknown_mask": "measured",
    "stereo": "measured",
    "fingerprint_harmonics": "estimated",
    "partial_bin": "estimated",
    "partial_amp_q": "estimated",
    "partial_phase_q": "estimated",
    "partial_neigh_q": "estimated",
    "residual_band_q": "estimated",
}

TENSOR_PROOF_DETAILS = {
    "picture_db": (
        "measured: deterministic 64-bin picture from decoded "
        "samples; floor clipping at -140 dB is a stated bound, "
        "clipped bins are floor values, not measured levels"),
    "picture_frequencies_hz": (
        "measured: deterministic log-spaced bin centre "
        "frequencies (constants of the picture geometry)"),
    "melody_pitch_hz": (
        "estimated: Viterbi line-following over harmonic-"
        "lattice/YIN/autocorrelation candidates; selection-"
        "dependent; null-pitch frames encode 0 Hz in the "
        "tensor (value-absence bound, not a measured pitch)"),
    "timeline": (
        "measured: deterministic window RMS/band transforms; "
        "band shares gated to 0.0 on silent windows are "
        "estimated/gated values, not measured shares"),
    "naming_label_ids": (
        "tuned-on-known: texture rule labels; blind naming "
        "test owed; identity/words UNKNOWN"),
    "confidence": (
        "uncalibrated: stage-2 evidence-strength values; "
        "per-field proof_state in analysis JSON; null slots "
        "are unknown and identified by "
        "confidence_unknown_mask"),
    "confidence_unknown_mask": (
        "measured: deterministic encoding of JSON null vs "
        "numeric confidence (1=null/absent/not-run, "
        "0=numeric including measured 0.0)"),
    "stereo": (
        "measured: deterministic balance/correlation/width/"
        "centroid transforms of decoded channels; silent-"
        "window 0.0 values are a value bound, not absence "
        "encoding"),
    "fingerprint_harmonics": (
        "estimated: harmonic fingerprint selection relative "
        "to a chosen fundamental"),
    "partial_bin": (
        "estimated: top-K spectral peak selection (bin "
        "choice is selection-dependent)"),
    "partial_amp_q": (
        "estimated: quantized amplitude of selected partials "
        "(quantized value of a selected bin)"),
    "partial_phase_q": (
        "estimated: quantized phase of selected partials"),
    "partial_neigh_q": (
        "estimated: quantized neighbour ratios of selected "
        "partials"),
    "residual_band_q": (
        "estimated: residual after selected-partial removal, "
        "quantized; selection-dependent like partial_*"),
}

_DETAIL_CAP = 240


def proof_state_metadata() -> dict:
    """Metadata block shared by JSON and .ttml export."""
    return {
        "proof_state_schema": PROOF_STATE_SCHEMA,
        "label_proof_state": NAMING_PROOF_STATE,
        "label_proof_detail": NAMING_PROOF_DETAIL,
        "confidence_calibration": CONFIDENCE_PROOF_STATE,
        "confidence_proof_detail": CONFIDENCE_PROOF_DETAIL,
        "tensor_proof_states_json": json.dumps(
            TENSOR_PROOF_STATES, sort_keys=True),
        "tensor_proof_details_json": json.dumps(
            {name: detail[:_DETAIL_CAP]
             for name, detail in TENSOR_PROOF_DETAILS.items()},
            sort_keys=True),
        "proof_state_law": "unproven labels must not be trusted "
                           "as ground truth by ML consumers",
    }

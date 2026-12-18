"""Proof-state ministry: how proven is each label/number?

Owner law (2026-12-14): answers before CORA/ML learns; if
gaps stay, an AI learns only questions not answers. Every
exported label/name/confidence therefore carries its proof
state so no ML consumer can trust unproven labels as ground
truth. States: measured (direct measurement), tuned-on-known
(rules tuned on known cases, blind test owed), uncalibrated
(documented constants, not measured probability),
blind-tested (reserved: only after blind protocol passes).
"""
from __future__ import annotations

PROOF_STATES = ("measured", "tuned-on-known", "uncalibrated",
                "calibrated-on-fixtures", "blind-tested")

NAMING_PROOF_STATE = "tuned-on-known"
NAMING_PROOF_DETAIL = ("texture-only names; rules tuned on known "
                       "kinds/songs; blind naming test owed "
                       "(docs/blind-naming-protocol.md); identity/"
                       "words UNKNOWN")
CONFIDENCE_PROOF_STATE = "calibrated-on-fixtures"
CONFIDENCE_PROOF_DETAIL = ("calibrated on known-truth synthetic fixtures "
                           "2026-12-14 (docs/confidence-calibration.md); "
                           "not blind-tested probability")
MEASURED_PROOF_DETAIL = "direct measurement from decoded samples"

# Per-tensor provenance for .ttml export.
TENSOR_PROOF_STATES = {
    "picture_db": "measured",
    "picture_frequencies_hz": "measured",
    "melody_pitch_hz": "measured",
    "timeline": "measured",
    "naming_label_ids": NAMING_PROOF_STATE,
    "confidence": CONFIDENCE_PROOF_STATE,
    "stereo": "measured",
    "fingerprint_harmonics": "measured",
    "partial_bin": "measured",
    "partial_amp_q": "measured",
    "partial_phase_q": "measured",
    "partial_neigh_q": "measured",
    "residual_band_q": "measured",
}


def proof_state_metadata() -> dict:
    """Metadata block shared by JSON and .ttml export."""
    return {
        "label_proof_state": NAMING_PROOF_STATE,
        "label_proof_detail": NAMING_PROOF_DETAIL,
        "confidence_calibration": CONFIDENCE_PROOF_STATE,
        "confidence_proof_detail": CONFIDENCE_PROOF_DETAIL,
        "tensor_proof_states_json": __import__("json").dumps(
            TENSOR_PROOF_STATES, sort_keys=True),
        "proof_state_law": "unproven labels must not be trusted "
                           "as ground truth by ML consumers",
    }

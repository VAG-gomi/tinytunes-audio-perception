"""Fit-half only stereo cap derivation per
STEREO-CALIBRATION-PLAN.md section 4.  Score fixtures are not
constructed/run here."""
import json, math, sys, tempfile
from pathlib import Path
ROOT = Path.home() / "workspace/tinytunes-connections-clean"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "tools"))
from audio_perception import analyze_audio
from ministries.stereo import stereo_audio_file
from confidence_calibration import (stereo_correct, stereo_fixtures,
                                    write_stereo_wav)

rows = []
with tempfile.TemporaryDirectory() as td:
    for fx in stereo_fixtures():
        if fx["split"] != "fit" or fx["truth"].get("absent"):
            continue
        p = Path(td) / f"{fx['name']}.wav"
        write_stereo_wav(p, fx["left"], fx["right"])
        r = analyze_audio(p)
        s = stereo_audio_file(str(p))["summary"]
        median = {"balance": s["median_balance"],
                  "correlation": s["median_correlation"],
                  "width_side_share": s["median_width_side_share"]}
        rms = [f["rms_db"] for f in r["timeline"]]
        sounding_share = sum(1 for v in rms if v > -60.0) / len(rms)
        rows.append({
            "fixture": fx["name"],
            "correct": stereo_correct(median, fx["truth"]),
            "median": median, "truth": fx["truth"],
            "sounding_share": sounding_share,
            "evidence_factor": 0.85 + 0.15 * sounding_share,
            "stated_before_fit":
                r["confidence"]["stereo_space"]["confidence"],
        })
        print(rows[-1], flush=True)
measured = sum(r["correct"] for r in rows) / len(rows)
mean_ef = sum(r["evidence_factor"] for r in rows) / len(rows)
raw = measured / mean_ef
cap = math.floor(min(0.95, max(0.65, raw)) * 100) / 100
print(json.dumps({"n_fit": len(rows), "measured_fit": measured,
                  "mean_evidence_factor_fit": mean_ef,
                  "raw_cap": raw, "fitted_cap": cap}, indent=2))

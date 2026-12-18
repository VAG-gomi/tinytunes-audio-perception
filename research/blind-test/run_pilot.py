#!/usr/bin/env python3
"""TinyTunes 6-clip blind naming pilot runner.

Frozen code commit 052e9ee0d3ec6a82e31f46398e8941cfcf542e41.
Pilot bar (owner amended 2026-12-14, before run): pass = >=5/6
texture matches AND zero identity claims. Pilot only, not
blind-tested proof. Long clips kept whole as submitted (owner ruling).
Predictions are written and hashed before truth reveal.
"""
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "workspace" / "tinytunes-audio-perception"
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))

from ministries.naming import naming_audio_file  # noqa: E402

CLIPS = [
    ("clip_1", "clip_1_0_h73b.wav",
     "2618866c50b793af4a5ce0da93565a175966d97402b988a9571460ebd09f2cb3"),
    ("clip_2", "clip_2_0_26d1.wav",
     "dbfb445687288905d0b848b9605b380c8a228cb75ed1656aecf25b0f814d75bc"),
    ("clip_3", "clip_3_1_suc7.wav",
     "ba3caf0dd93c8be8f7abfed0e49b9cdb4ec8b21c9172230fd5be08fde2e16f19"),
    ("clip_4", "clip_4_2_7wu7.wav",
     "fdd3312da6aac1ec1ffabad1e4d8a52b7898fd53afcc1c293feee3d00086b55f"),
    ("clip_5", "clip_5_0_ij96.mp3",
     "a9d2eaf84cd3b3bbb3e927e10091ba502294ce674bef67a9bb2965be6ad3bd27"),
    ("clip_6", "clip_6_1_d5zw.wav",
     "7c716056386d3f95bf5aed9d7c6fb203754c90574a2c68bc17f70fb157005c4c"),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    started = datetime.now(timezone.utc)
    predictions = []
    for label, filename, expected in CLIPS:
        path = ROOT / "workspace" / "user" / "files" / filename
        actual = sha256(path)
        if actual != expected:
            print(f"ABORT hash mismatch {label}: {actual} != {expected}",
                  flush=True)
            return 2
        print(f"[{label}] hash verified, naming whole file...", flush=True)
        t0 = time.time()
        result = naming_audio_file(str(path))
        elapsed = round(time.time() - t0, 2)
        print(f"[{label}] {result['name']} "
              f"(confidence {result['confidence']['confidence']}, "
              f"{elapsed}s)", flush=True)
        predictions.append({
            "clip": label,
            "submitted_filename": filename,
            "sha256": actual,
            "duration_sec": result.get("duration_sec"),
            "name": result["name"],
            "name_label": result["name_label"],
            "evidence": result["evidence"],
            "evidence_label": result["evidence_label"],
            "unknown": result["unknown"],
            "unknown_label": result["unknown_label"],
            "confidence": result["confidence"],
            "proof_state": result["proof_state"],
            "proof_detail": result.get("proof_detail"),
            "features": result.get("features"),
            "timeline_segments": result["timeline"]["segments"],
            "timeline_windows": result["timeline"]["windows"],
            "method": result.get("method"),
            "run_seconds": elapsed,
        })

    doc = {
        "test": "TinyTunes blind naming pilot (6 clips)",
        "bar": "pass = >=5/6 texture matches AND zero identity claims",
        "proof_label": "pilot only, NOT blind-tested proof; "
                       "proof_state stays tuned-on-known",
        "frozen_commit": "052e9ee0d3ec6a82e31f46398e8941cfcf542e41",
        "long_clips": "kept whole as submitted (owner ruling 2026-12-14)",
        "run_started_utc": started.isoformat(),
        "run_finished_utc": datetime.now(timezone.utc).isoformat(),
        "predictions": predictions,
    }
    json_path = OUT / "PREDICTIONS.json"
    json_path.write_text(json.dumps(doc, indent=2) + "\n")
    digest = sha256(json_path)
    (OUT / "PREDICTIONS.sha256").write_text(
        f"{digest}  PREDICTIONS.json\n")

    lines = [
        "# TinyTunes blind naming pilot — predictions (pre-reveal)",
        "",
        f"Bar: >=5/6 texture matches AND zero identity claims. "
        f"Pilot only, not blind-tested proof.",
        f"Frozen commit: `052e9ee0d3ec6a82e31f46398e8941cfcf542e41`",
        f"Predictions JSON SHA-256: `{digest}`",
        "",
        "| Clip | Duration | Predicted texture name | Confidence | Unknown |",
        "|---|---|---|---|---|",
    ]
    for p in predictions:
        lines.append(
            f"| {p['clip']} | {p['duration_sec']} s | {p['name']} | "
            f"{p['confidence']['confidence']} | {p['unknown']} |")
    lines += ["", "## Evidence and timeline segments", ""]
    for p in predictions:
        lines.append(f"### {p['clip']} — {p['name']}")
        lines.append(f"- Evidence (OBSERVED): {p['evidence']}")
        lines.append(f"- Unknown (UNKNOWN): {p['unknown']}")
        segs = "; ".join(
            f"{s['start_sec']}–{s['end_sec']}s {s['name']}"
            for s in p["timeline_segments"])
        lines.append(f"- Timeline segments: {segs}")
        lines.append("")
    (OUT / "PREDICTIONS.md").write_text("\n".join(lines) + "\n")
    print(f"PREDICTIONS_SHA256 {digest}", flush=True)
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

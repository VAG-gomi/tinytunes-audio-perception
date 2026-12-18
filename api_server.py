"""TinyTunes Audio Perception HTTP API.

The server is intentionally stdlib-only and binds to localhost by default.
Callers must provide an audio path that the local process is authorized to read.

Parity with the CLI (``audio_perception.py --naming --stereo
--fingerprint --evidence --ml-export-prefix PREFIX``): ``analyze_audio``
itself is core-only, so this layer attaches the same ministry fields the
CLI would, in the same order (stereo, fingerprint, naming + sections
story + confidence join, evidence, ML export last).

Options (POST JSON, canonical form is the ``options`` object; the same
names are also accepted as top-level flags, and as ``true``/``false``
query parameters on GET)::

    {"audio_path": "...", "max_seconds": 30,
     "options": {"naming": true, "stereo": true, "fingerprint": true,
                 "evidence": true, "ml_export": false},
     "ml_export_prefix": "/local/path/prefix"}

Defaults are full parity: naming/stereo/fingerprint/evidence default
ON; ML export defaults OFF because it writes a file. ``ml_export: true``
without ``ml_export_prefix`` writes ``<tempdir>/analysis-ml.ttml`` on
this machine (local only; the caller owns cleanup) and the returned
``ml_export.ml_file`` names it. A non-empty ``ml_export_prefix`` alone
also enables the export. Explicit ``ml_export: false`` wins over a
prefix. Unknown option names are refused (400), never silently ignored.

Evidence is honest about absence: if the evidence ministry is not
importable, the result carries ``evidence_bound`` saying so instead of
invented ``instrument_evidence``/``voice_presence`` fields. If the core
result already carries those fields they pass through untouched and the
ministry is not re-run.
"""

from __future__ import annotations

import argparse
import inspect
import json
import os
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from audio_perception import SAMPLE_RATE, analyze_audio
from ministries.decoder import decode_plan, shared_decode_cache
from ministries.fingerprint import fingerprint_audio_file
from ministries.ml_export import ml_export_audio_file
from ministries.naming import NAMING_SR, naming_audio_file
from ministries.partials import STEREO_SR
from ministries.stereo import stereo_audio_file
from ministries.connections import connections_audio_file, parse_connections
from ministries.structure import join_naming_story

try:  # Evidence ministry may land after this layer; absence is a bound.
    from ministries.evidence import evidence_audio_file
except Exception:  # noqa: BLE001 - any import failure means "not available"
    evidence_audio_file = None  # type: ignore[assignment]

MAX_REQUEST_BYTES = 1_048_576
SERVICE_VERSION = "0.2.0"
SCHEMA_VERSION = "tinytunes.audio-perception/v2"
HISTORICAL_SCHEMA_VERSION = "tinytunes.audio-perception/v1"
PROOF_STATE_SCHEMA = "tinytunes.proof-state/v2"

OPTION_DEFAULTS: dict[str, bool] = {
    "naming": True,
    "stereo": True,
    "fingerprint": True,
    "evidence": True,
    "ml_export": False,
    "connections": False,
}
OPTION_FIELDS: dict[str, list[str]] = {
    "naming": ["naming"],
    "stereo": ["stereo"],
    "fingerprint": ["fingerprint"],
    "evidence": ["instrument_evidence", "voice_presence"],
    "ml_export": ["ml_export"],
    "connections": ["connections"],
}
_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off"}


def _json_bytes(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, separators=(",", ":")).encode("utf-8")


def _parse_bool(value: Any, name: str) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in _TRUE:
            return True
        if lowered in _FALSE:
            return False
    raise ValueError(f"option {name!r} must be a boolean")


def resolve_options(payload: dict[str, Any]) -> tuple[dict[str, bool], str | None]:
    """Merge top-level flags + ``options`` object over the defaults.

    ``options`` wins over a top-level flag of the same name. Returns the
    resolved booleans and the validated ``ml_export_prefix`` (or None).
    """
    options = dict(OPTION_DEFAULTS)
    specified: set[str] = set()
    for name in OPTION_DEFAULTS:
        if name in payload:
            options[name] = payload[name] if name == "connections" and isinstance(payload[name], (str, list)) else _parse_bool(payload[name], name)
            specified.add(name)
    nested = payload.get("options")
    if nested is not None:
        if not isinstance(nested, dict):
            raise ValueError("options must be a JSON object")
        unknown = sorted(set(nested) - set(OPTION_DEFAULTS))
        if unknown:
            raise ValueError(
                f"unknown option(s): {', '.join(unknown)}; "
                f"known options: {', '.join(sorted(OPTION_DEFAULTS))}")
        for name, value in nested.items():
            options[name] = value if name == "connections" and isinstance(value, (str, list)) else _parse_bool(value, name)
            specified.add(name)
    prefix = payload.get("ml_export_prefix")
    if prefix is not None:
        if not isinstance(prefix, str) or not prefix.strip():
            raise ValueError("ml_export_prefix must be a non-empty string")
        prefix = prefix.strip()
        if "ml_export" not in specified:
            options["ml_export"] = True
    return options, prefix


def _attach_evidence(result: dict[str, Any], audio_path: str,
                     max_seconds: float | None) -> None:
    if "instrument_evidence" in result or "voice_presence" in result:
        return  # Core already supplied them; pass through, do not re-run.
    if evidence_audio_file is None:
        result["evidence_bound"] = (
            "evidence ministry (ministries.evidence) is not available in "
            "this build; instrument_evidence/voice_presence UNKNOWN, "
            "not measured")
        return
    kwargs: dict[str, Any] = {}
    try:
        params = inspect.signature(evidence_audio_file).parameters
    except (TypeError, ValueError):
        params = {}
    if "melody" in params:
        kwargs["melody"] = result.get("melody")
    evidence = evidence_audio_file(audio_path, max_seconds, **kwargs)
    if isinstance(evidence, dict) and (
            "instrument_evidence" in evidence or "voice_presence" in evidence):
        # Same split the CLI performs.
        if "instrument_evidence" in evidence:
            result["instrument_evidence"] = evidence["instrument_evidence"]
        if "voice_presence" in evidence:
            result["voice_presence"] = evidence["voice_presence"]
        if "evidence_bound" in evidence:
            result["evidence_bound"] = evidence["evidence_bound"]
    else:
        result["evidence"] = evidence


def analyze_with_options(audio_path: str, max_seconds: float | None,
                         options: dict[str, bool],
                         ml_export_prefix: str | None) -> dict[str, Any]:
    """Core analysis plus the CLI-parity ministry fields, CLI order.

    A5 shared decode: one cache scope per request (contextvar,
    so concurrent requests never share samples), opened only
    when a ministry beyond the core will decode; the plan
    evicts each view after its last ministry. Full-parity
    defaults decode 3 views (16 kHz mono core, 44.1 kHz mono
    fingerprint/naming/evidence, 44.1 kHz stereo stereo/ML)
    instead of once per ministry."""
    core_limit = (max(1.0, float(max_seconds))
                  if max_seconds is not None else None)
    views = [(SAMPLE_RATE, 1, core_limit)]
    if options["stereo"]:
        views.append((STEREO_SR, 2, max_seconds))
    if options["fingerprint"]:
        views.append((NAMING_SR, 1, max_seconds))
    if options["naming"]:
        views.append((NAMING_SR, 1, max_seconds))
    if options["evidence"] and evidence_audio_file is not None:
        views.append((NAMING_SR, 1, max_seconds))
    if options["ml_export"]:
        views.append((STEREO_SR, 2, max_seconds))
    if options.get("connections"):
        views.append((SAMPLE_RATE, 1, max_seconds))
        if "stereo" in (parse_connections(options["connections"]) or []):
            views.append((STEREO_SR, 2, max_seconds))
    if len(views) == 1:
        return _analyze_with_options(audio_path, max_seconds,
                                     options, ml_export_prefix)
    with shared_decode_cache(decode_plan(audio_path, views)):
        return _analyze_with_options(audio_path, max_seconds,
                                     options, ml_export_prefix)


def _analyze_with_options(audio_path: str,
                          max_seconds: float | None,
                          options: dict[str, bool],
                          ml_export_prefix: str | None
                          ) -> dict[str, Any]:
    result = analyze_audio(audio_path, max_seconds)
    # Schema-v2 assembly door: stamp the v2 identifiers before
    # ministry joins / ML export so every consumer sees one
    # contract.  Confidence values themselves come from the
    # producer; null means UNKNOWN and is never converted here.
    result["schema_version"] = SCHEMA_VERSION
    result["proof_state_schema"] = PROOF_STATE_SCHEMA
    if options.get("connections"):
        result["connections"] = connections_audio_file(
            audio_path, options["connections"],
            result["picture"]["windows_db"], max_seconds,
            picture_duration=result["source"]["duration_sec"])
    if options["stereo"]:
        result["stereo"] = stereo_audio_file(audio_path, max_seconds)
    if options["fingerprint"]:
        result["fingerprint"] = fingerprint_audio_file(audio_path, max_seconds)
    if options["naming"]:
        result["naming"] = naming_audio_file(audio_path, max_seconds)
        join_naming_story(result["sections"], result["naming"])
        if "confidence" in result["naming"] and isinstance(
                result.get("confidence"), dict):
            result["confidence"]["naming"] = result["naming"]["confidence"]
    if options["evidence"]:
        _attach_evidence(result, audio_path, max_seconds)
    if options["ml_export"]:
        prefix = ml_export_prefix
        if prefix is None:
            prefix = str(Path(tempfile.mkdtemp(prefix="tinytunes-ml-"))
                         / "analysis")
        result["ml_export"] = ml_export_audio_file(
            result, audio_path, prefix, max_seconds)
    return result


class AudioPerceptionHandler(BaseHTTPRequestHandler):
    server_version = "TinyTunesAudioPerception/0.2"

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = _json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "http://localhost")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length", "0")
        try:
            content_length = int(raw_length)
        except ValueError as error:
            raise ValueError("Content-Length must be an integer") from error
        if content_length <= 0:
            raise ValueError("Request body is required")
        if content_length > MAX_REQUEST_BYTES:
            raise OverflowError("Request body exceeds the 1 MB limit")
        try:
            payload = json.loads(self.rfile.read(content_length))
        except json.JSONDecodeError as error:
            raise ValueError("Request body must be valid JSON") from error
        if not isinstance(payload, dict):
            raise ValueError("Request body must be a JSON object")
        return payload

    def do_OPTIONS(self) -> None:  # noqa: N802 - stdlib handler API
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "http://localhost")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(200, {"ok": True, "service": "tinytunes-audio-perception", "version": SERVICE_VERSION})
            return
        if parsed.path == "/v1/capabilities":
            self._send_json(200, {
                "ok": True,
                "schema_version": SCHEMA_VERSION,
                "proof_state_schema": PROOF_STATE_SCHEMA,
                "historical_schema_versions": [HISTORICAL_SCHEMA_VERSION],
                "confidence_contract": {
                    "type": "number|null",
                    "null_meaning": "UNKNOWN: absent evidence, "
                                    "level=unknown, proof_state=unknown",
                    "measured_zero": "numeric 0.0 is distinct from null",
                    "ml_encoding": "tinytunes-ml/v3 confidence F32[8] "
                                   "+ confidence_unknown_mask F32[8]",
                },
                "max_seconds": None,
                "max_file_size_bytes": 512 * 1024 * 1024,
                "endpoints": ["GET /health", "GET /v1/capabilities",
                              "POST /v1/analyze", "GET /v1/analyze"],
                "options": {
                    name: {
                        "type": ("boolean|string|array" if name == "connections" else "boolean"),
                        "default": OPTION_DEFAULTS[name],
                        "result_fields": OPTION_FIELDS[name],
                        **({"available": evidence_audio_file is not None}
                           if name == "evidence" else {}),
                        **({"note": "true/all or comma list/array: formant,independence,lattice,split,phase,stereo; docs/connections-schema.md"}
                           if name == "connections" else {}),
                        **({"note": "writes PREFIX-ml.ttml on this machine; "
                                    "without ml_export_prefix a temp-dir "
                                    "file is written and named in "
                                    "ml_export.ml_file"}
                           if name == "ml_export" else {}),
                    }
                    for name in OPTION_DEFAULTS
                },
                "ml_export_prefix": {
                    "type": "string",
                    "default": None,
                    "note": "local path prefix; supplying it enables "
                            "ml_export unless ml_export is explicitly false",
                },
                "options_form": "POST {\"options\": {...}} or top-level "
                                "flags; GET query parameters "
                                "naming/stereo/fingerprint/evidence/"
                                "ml_export=true|false",
            })
            return
        if parsed.path == "/v1/analyze":
            query = parse_qs(parsed.query)
            audio_path = query.get("audio_path", [None])[0]
            if not audio_path:
                self._send_json(400, {"ok": False, "error": "audio_path query parameter is required"})
                return
            payload: dict[str, Any] = {
                "audio_path": audio_path,
                "max_seconds": query.get("max_seconds", [None])[0],
            }
            for name in OPTION_DEFAULTS:
                if name in query:
                    payload[name] = query[name][0]
            if "ml_export_prefix" in query:
                payload["ml_export_prefix"] = query["ml_export_prefix"][0]
            self._analyze(payload)
            return
        self._send_json(404, {"ok": False, "error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
        if urlparse(self.path).path != "/v1/analyze":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return
        try:
            payload = self._read_json()
        except OverflowError as error:
            self._send_json(413, {"ok": False, "error": str(error)})
            return
        except ValueError as error:
            self._send_json(400, {"ok": False, "error": str(error)})
            return
        self._analyze(payload)

    def _analyze(self, payload: dict[str, Any]) -> None:
        audio_path = payload.get("audio_path")
        if not isinstance(audio_path, str) or not audio_path.strip():
            self._send_json(400, {"ok": False, "error": "audio_path must be a non-empty string"})
            return
        try:
            options, ml_export_prefix = resolve_options(payload)
        except ValueError as error:
            self._send_json(400, {"ok": False, "error": str(error)})
            return
        try:
            raw_max = payload.get("max_seconds")
            max_seconds = None if raw_max is None else float(raw_max)
            result = analyze_with_options(
                audio_path, max_seconds, options, ml_export_prefix)
        except (FileNotFoundError, ValueError) as error:
            self._send_json(422, {"ok": False, "error": str(error)})
            return
        except Exception as error:  # Keep unexpected failures machine-readable without a traceback response.
            self._send_json(500, {"ok": False, "error": str(error)})
            return
        self._send_json(200, {"ok": True, "result": result})

    def log_message(self, format: str, *args: object) -> None:
        # Keep normal request logs useful for a local connector without leaking payloads.
        print(f"[audio-api] {format % args}")


def build_server(host: str, port: int) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), AudioPerceptionHandler)


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve TinyTunes audio perception over localhost HTTP")
    parser.add_argument("--host", default=os.environ.get("AUDIO_PERCEPTION_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("AUDIO_PERCEPTION_PORT", "8787")))
    args = parser.parse_args()
    server = build_server(args.host, args.port)
    print(f"[audio-api] listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

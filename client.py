"""Python client SDK for the TinyTunes Audio Perception HTTP API."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class AudioPerceptionClientError(RuntimeError):
    """Base error raised by the SDK."""


class AudioPerceptionHTTPError(AudioPerceptionClientError):
    def __init__(self, status: int, message: str, payload: Mapping[str, Any] | None = None):
        super().__init__(f"Audio perception API returned HTTP {status}: {message}")
        self.status = status
        self.payload = dict(payload or {})


class AudioPerceptionConnectionError(AudioPerceptionClientError):
    """Raised when the API cannot be reached after retries."""


@dataclass(frozen=True)
class AudioAnalysis:
    """Typed convenience wrapper around the API's versioned result object."""

    data: Mapping[str, Any]

    @property
    def schema_version(self) -> str:
        return str(self.data.get("schema_version", ""))

    @property
    def source(self) -> Mapping[str, Any]:
        return self.data.get("source", {})

    @property
    def summary(self) -> Mapping[str, Any]:
        return self.data.get("summary", {})

    @property
    def timeline(self) -> list[Mapping[str, Any]]:
        return list(self.data.get("timeline", []))

    @property
    def sections(self) -> list[Mapping[str, Any]]:
        return list(self.data.get("sections", []))

    @property
    def naming(self) -> Mapping[str, Any]:
        return self.data.get("naming", {})

    @property
    def stereo(self) -> Mapping[str, Any]:
        return self.data.get("stereo", {})

    @property
    def fingerprint(self) -> Mapping[str, Any]:
        return self.data.get("fingerprint", {})

    @property
    def instrument_evidence(self) -> Any:
        """Evidence channel, or None when not run / bound (see data)."""
        return self.data.get("instrument_evidence")

    @property
    def voice_presence(self) -> Any:
        return self.data.get("voice_presence")

    @property
    def ml_export(self) -> Mapping[str, Any]:
        return self.data.get("ml_export", {})

    @property
    def confidence(self) -> Mapping[str, Any]:
        """Per-field confidence; v2 null means UNKNOWN.

        Entries are ``{confidence: number|null, level, basis,
        proof_state}``.  Never coerce null to 0.0: a measured
        0.0 and absent evidence are different claims.
        """
        value = self.data.get("confidence", {})
        return value if isinstance(value, Mapping) else {}

    @property
    def proof_state_schema(self) -> str:
        return str(self.data.get("proof_state_schema", ""))

    @property
    def is_historical_v1(self) -> bool:
        """Old v1 result: stored floors are history, not v2 UNKNOWN."""
        return self.schema_version == "tinytunes.audio-perception/v1"

    @property
    def confidence_unknown_fields(self) -> list[str]:
        return sorted(
            name for name, entry in self.confidence.items()
            if isinstance(entry, Mapping)
            and entry.get("confidence") is None)

    def to_dict(self) -> dict[str, Any]:
        return dict(self.data)

    def agent_context(self, max_sections: int = 8) -> str:
        """Create concise factual context suitable for an LLM tool result."""
        duration = self.source.get("duration_sec", "unknown")
        average_db = self.summary.get("average_rms_db", "unknown")
        tempo = self.summary.get("estimated_tempo_bpm") or "not estimated"
        onset_count = self.summary.get("onset_count", 0)
        section_text = ", ".join(
            f"{section.get('label', 'unknown')} {section.get('start_sec', 0)}-{section.get('end_sec', 0)}s"
            for section in self.sections[:max_sections]
        ) or "none detected"
        naming_text = ""
        if self.naming.get("name"):
            naming_text = (
                f" Naming (texture, evidence-labelled): {self.naming['name']}; "
                f"unknown: {self.naming.get('unknown', 'not stated')}."
            )
        evidence_text = ""
        if self.instrument_evidence is not None or self.voice_presence is not None:
            evidence_text = (
                " Instrument-evidence and voice-presence channels are "
                "present in the result (ranked evidence, identity UNKNOWN)."
            )
        elif self.data.get("evidence_bound"):
            evidence_text = f" Evidence bound: {self.data['evidence_bound']}."
        unknown_fields = self.confidence_unknown_fields
        confidence_text = ""
        if unknown_fields:
            confidence_text = (
                " Confidence UNKNOWN (absent evidence, not 0.0) for: "
                + ", ".join(unknown_fields) + ".")
        if self.is_historical_v1:
            confidence_text += (
                " Historical schema v1: stored numeric confidence "
                "is not v2 honest UNKNOWN.")
        return (
            f"Signal observations: duration {duration}s; average RMS {average_db} dB; "
            f"estimated tempo {tempo} BPM; onset cues {onset_count}; "
            f"energy sections: {section_text}."
            f"{naming_text}{evidence_text}{confidence_text} "
            "These are bounded signal features, not lyrics, identity, emotion, or semantic meaning."
        )


ANALYZE_AUDIO_TOOL_SCHEMA: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "analyze_audio",
        "description": "Analyze an authorized local audio file and return bounded signal-level observations. Schema v2 confidence may be null (UNKNOWN/absent evidence); null is distinct from measured 0.0.",
        "parameters": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "audio_path": {"type": "string", "description": "Absolute or local path readable by the API process."},
                "max_seconds": {"type": "number", "minimum": 1, "description": "Optional limit in seconds from the start; omit to analyse the full file."},
                "options": {
                    "type": "object",
                    "additionalProperties": False,
                    "description": "Ministry options. naming/stereo/fingerprint/evidence default true (CLI parity); ml_export defaults false because it writes a .ttml file.",
                    "properties": {
                        "naming": {"type": "boolean"},
                        "stereo": {"type": "boolean"},
                        "fingerprint": {"type": "boolean"},
                        "evidence": {"type": "boolean", "description": "instrument_evidence + voice_presence channels, or an honest evidence_bound when unavailable."},
                        "ml_export": {"type": "boolean"},
                    },
                },
                "ml_export_prefix": {"type": "string", "description": "Local path prefix for PREFIX-ml.ttml; supplying it enables ml_export. Omit with ml_export true to write a temp-dir file named in the result."},
            },
            "required": ["audio_path"],
        },
    },
}


class AudioPerceptionClient:
    """Small stdlib-only client for the local or privately hosted API."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8787",
        *,
        timeout: float = 30.0,
        retries: int = 2,
        backoff_seconds: float = 0.25,
        opener: Callable[..., Any] = urlopen,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = max(0, retries)
        self.backoff_seconds = max(0.0, backoff_seconds)
        self._opener = opener

    def _request(self, method: str, path: str, payload: Mapping[str, Any] | None = None) -> dict[str, Any]:
        body = None if payload is None else json.dumps(dict(payload)).encode("utf-8")
        headers = {"Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = Request(self.base_url + path, data=body, headers=headers, method=method)
        retryable_statuses = {408, 429, 500, 502, 503, 504}
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                with self._opener(request, timeout=self.timeout) as response:
                    response_payload = json.loads(response.read().decode("utf-8"))
                if not isinstance(response_payload, dict):
                    raise AudioPerceptionClientError("API response must be a JSON object")
                return response_payload
            except HTTPError as error:
                raw = error.read().decode("utf-8", errors="replace")
                try:
                    payload_error = json.loads(raw)
                except json.JSONDecodeError:
                    payload_error = {"error": raw or error.reason}
                message = str(payload_error.get("error", error.reason)) if isinstance(payload_error, dict) else str(error.reason)
                if error.code not in retryable_statuses or attempt >= self.retries:
                    raise AudioPerceptionHTTPError(error.code, message, payload_error) from error
                last_error = error
            except (URLError, TimeoutError, OSError) as error:
                last_error = error
                if attempt >= self.retries:
                    raise AudioPerceptionConnectionError(f"Could not reach audio perception API: {error}") from error
            if self.backoff_seconds:
                time.sleep(self.backoff_seconds * (2**attempt))
        raise AudioPerceptionConnectionError(f"Could not reach audio perception API: {last_error}")

    @staticmethod
    def _unwrap(response: Mapping[str, Any]) -> dict[str, Any]:
        if response.get("ok") is not True:
            raise AudioPerceptionClientError(str(response.get("error", "API returned ok=false")))
        return dict(response.get("result", response))

    def health(self) -> dict[str, Any]:
        return self._unwrap(self._request("GET", "/health"))

    def capabilities(self) -> dict[str, Any]:
        return self._unwrap(self._request("GET", "/v1/capabilities"))

    #: Ministry options the API accepts; None means "server default"
    #: (naming/stereo/fingerprint/evidence on, ml_export off).
    OPTION_NAMES = ("naming", "stereo", "fingerprint", "evidence", "ml_export")

    def analyze(
        self,
        audio_path: str | Path,
        max_seconds: float | None = None,
        *,
        naming: bool | None = None,
        stereo: bool | None = None,
        fingerprint: bool | None = None,
        evidence: bool | None = None,
        ml_export: bool | None = None,
        ml_export_prefix: str | Path | None = None,
        options: Mapping[str, bool] | None = None,
    ) -> AudioAnalysis:
        """Analyze with CLI-parity options (see OPTION_NAMES).

        Bound: default-full runs naming/stereo/fingerprint/evidence
        ministries server-side, each re-decoding the file, so it is
        much slower than core-only. For long files raise ``timeout``
        on the client (and consider ``retries=0`` so a timeout does
        not re-run the whole analysis), or turn ministries off.
        """
        path = str(audio_path)
        if not path.strip():
            raise ValueError("audio_path must be a non-empty path")
        payload: dict[str, Any] = {"audio_path": path}
        if max_seconds is not None:
            if max_seconds < 1:
                raise ValueError("max_seconds must be at least 1")
            payload["max_seconds"] = max_seconds
        merged: dict[str, bool] = {}
        if options is not None:
            unknown = sorted(set(options) - set(self.OPTION_NAMES))
            if unknown:
                raise ValueError(
                    f"unknown option(s): {', '.join(unknown)}; "
                    f"known options: {', '.join(self.OPTION_NAMES)}")
            merged.update(options)
        for name, value in (("naming", naming), ("stereo", stereo),
                            ("fingerprint", fingerprint),
                            ("evidence", evidence), ("ml_export", ml_export)):
            if value is not None:  # explicit kwarg wins over options dict
                merged[name] = value
        for name, value in merged.items():
            if not isinstance(value, bool):
                raise ValueError(f"option {name!r} must be a boolean")
        if merged:
            payload["options"] = merged
        if ml_export_prefix is not None:
            prefix = str(ml_export_prefix)
            if not prefix.strip():
                raise ValueError("ml_export_prefix must be a non-empty path")
            payload["ml_export_prefix"] = prefix
        return AudioAnalysis(self._unwrap(self._request("POST", "/v1/analyze", payload)))

    def analyze_file(self, audio_path: str | Path, max_seconds: float | None = None,
                     **options: Any) -> AudioAnalysis:
        """Alias emphasizing that the API reads a local file rather than uploading bytes."""
        return self.analyze(audio_path, max_seconds, **options)

    def dispatch_tool_call(self, name: str, arguments: Mapping[str, Any]) -> dict[str, Any]:
        """Dispatch an OpenAI-style function-tool call and return JSON-safe data."""
        if name != "analyze_audio":
            raise ValueError(f"Unknown audio perception tool: {name}")
        kwargs: dict[str, Any] = {}
        if arguments.get("options") is not None:
            kwargs["options"] = arguments["options"]
        for option in self.OPTION_NAMES:  # top-level flags also accepted
            if option in arguments:
                kwargs[option] = arguments[option]
        if arguments.get("ml_export_prefix") is not None:
            kwargs["ml_export_prefix"] = arguments["ml_export_prefix"]
        return self.analyze(
            arguments["audio_path"], arguments.get("max_seconds"), **kwargs
        ).to_dict()

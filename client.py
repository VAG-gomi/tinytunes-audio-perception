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
        return (
            f"Signal observations: duration {duration}s; average RMS {average_db} dB; "
            f"estimated tempo {tempo} BPM; onset cues {onset_count}; "
            f"energy sections: {section_text}. "
            "These are bounded signal features, not lyrics, identity, emotion, or semantic meaning."
        )


ANALYZE_AUDIO_TOOL_SCHEMA: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "analyze_audio",
        "description": "Analyze an authorized local audio file and return bounded signal-level observations.",
        "parameters": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "audio_path": {"type": "string", "description": "Absolute or local path readable by the API process."},
                "max_seconds": {"type": "number", "minimum": 1, "description": "Optional limit in seconds from the start; omit to analyse the full file."},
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

    def analyze(self, audio_path: str | Path, max_seconds: float | None = None) -> AudioAnalysis:
        path = str(audio_path)
        if not path.strip():
            raise ValueError("audio_path must be a non-empty path")
        payload: dict[str, Any] = {"audio_path": path}
        if max_seconds is not None:
            if max_seconds < 1:
                raise ValueError("max_seconds must be at least 1")
            payload["max_seconds"] = max_seconds
        return AudioAnalysis(self._unwrap(self._request("POST", "/v1/analyze", payload)))

    def analyze_file(self, audio_path: str | Path, max_seconds: float | None = None) -> AudioAnalysis:
        """Alias emphasizing that the API reads a local file rather than uploading bytes."""
        return self.analyze(audio_path, max_seconds)

    def dispatch_tool_call(self, name: str, arguments: Mapping[str, Any]) -> dict[str, Any]:
        """Dispatch an OpenAI-style function-tool call and return JSON-safe data."""
        if name != "analyze_audio":
            raise ValueError(f"Unknown audio perception tool: {name}")
        return self.analyze(arguments["audio_path"], arguments.get("max_seconds")).to_dict()

"""TinyTunes Audio Perception HTTP API.

The server is intentionally stdlib-only and binds to localhost by default.
Callers must provide an audio path that the local process is authorized to read.
"""

from __future__ import annotations

import argparse
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from audio_perception import analyze_audio

MAX_REQUEST_BYTES = 1_048_576
SERVICE_VERSION = "0.1.0"


def _json_bytes(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, separators=(",", ":")).encode("utf-8")


class AudioPerceptionHandler(BaseHTTPRequestHandler):
    server_version = "TinyTunesAudioPerception/0.1"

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
                "schema_version": "tinytunes.audio-perception/v1",
                "max_seconds": None,
                "max_file_size_bytes": 512 * 1024 * 1024,
                "endpoints": ["GET /health", "GET /v1/capabilities", "POST /v1/analyze"],
            })
            return
        if parsed.path == "/v1/analyze":
            query = parse_qs(parsed.query)
            audio_path = query.get("audio_path", [None])[0]
            if not audio_path:
                self._send_json(400, {"ok": False, "error": "audio_path query parameter is required"})
                return
            self._analyze({"audio_path": audio_path, "max_seconds": query.get("max_seconds", [None])[0]})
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
            raw_max = payload.get("max_seconds")
            max_seconds = None if raw_max is None else float(raw_max)
            result = analyze_audio(audio_path, max_seconds)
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

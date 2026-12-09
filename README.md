# TinyTunes Audio Perception

A small, local audio-perception tool for AI agents. Give it an authorized audio file and it returns structured signal observations: duration, loudness, bass/mid/treble balance, onset cues, estimated tempo, and coarse energy sections.

This is deterministic DSP, not a transformer or a human-equivalent listener. It does not identify lyrics, people, genre, emotion, or meaning. It does not upload audio.

## Requirements

- Python 3.10 or newer
- FFmpeg and FFprobe on `PATH`

## Install

```bash
python3 -m pip install .
```

The install creates the `tinytunes-audio-perception` command.

## Use once

```bash
tinytunes-audio-perception /authorized/path/song.mp3
```

Limit analysis to a bounded duration when needed:

```bash
tinytunes-audio-perception /authorized/path/song.mp3 --max-seconds 120
```

## Use as an agent connector

Run the JSON-line interface:

```bash
tinytunes-audio-perception --stdio
```

Send one request per line:

```json
{"tool":"analyze_audio","audio_path":"/authorized/path/song.mp3","max_seconds":120}
```

Each response contains `ok: true` and `result`, or `ok: false` and `error`. The result uses schema `tinytunes.audio-perception/v1` and contains `source`, `summary`, `timeline`, `beats_sec`, `sections`, and `limitations`.

Connector hosts can launch the command as a local stdio tool. The caller remains responsible for authorization to read and analyze the audio path.

## HTTP API

Start the localhost API:

```bash
tinytunes-audio-perception-api --host 127.0.0.1 --port 8787
```

Endpoints:

- `GET /health` checks that the service is alive.
- `GET /v1/capabilities` returns the schema and safety bounds.
- `POST /v1/analyze` accepts `{"audio_path":"/authorized/song.mp3","max_seconds":120}` and returns the same structured result as the CLI.
- `GET /v1/analyze?audio_path=/authorized/song.mp3&max_seconds=120` is available for simple local clients.

The API binds to `127.0.0.1` by default. Keep it localhost-only unless you add an authenticated reverse proxy and an explicit network policy. The API performs bounded synchronous analysis for each request; it does not expose a public upload endpoint or stream raw audio.

## Python client SDK

The package includes `AudioPerceptionClient`, typed `AudioAnalysis` results, structured HTTP and connection errors, exponential retry handling for temporary failures, an agent-context formatter, and an OpenAI-style `analyze_audio` tool schema.

```python
from client import AudioPerceptionClient

client = AudioPerceptionClient("http://127.0.0.1:8787", timeout=30, retries=2)
analysis = client.analyze_file("/authorized/path/song.mp3", max_seconds=120)

print(analysis.summary)
print(analysis.agent_context())
```

For a generic function-tool dispatcher:

```python
result = client.dispatch_tool_call(
    "analyze_audio",
    {"audio_path": "/authorized/path/song.mp3", "max_seconds": 120},
)
```

The complete runnable integration is in `examples/agent_integration.py`. It performs a health check, reads capabilities, queries an audio file, prints concise agent context, and shows tool dispatch.

## Development

```bash
python3 -m unittest discover -s tests -v
```

There is no duration cap: by default the whole file is analysed in time order, in a single streaming decode, so a long file is never cut off. Pass `--max-seconds` (or `max_seconds`) only to limit an analysis to that many seconds from the start. The safety bound is 512 MB per file. The timeline uses 250 ms windows. Values such as tempo and onset are estimates and can be wrong for sparse or syncopated audio.

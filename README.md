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

## Development

```bash
python3 -m unittest discover -s tests -v
```

The default safety bounds are 512 MB per file and 300 seconds per analysis. The timeline uses 250 ms windows. Values such as tempo and onset are estimates and can be wrong for sparse or syncopated audio.

"""Minimal AI-agent integration example for the TinyTunes audio API."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from client import ANALYZE_AUDIO_TOOL_SCHEMA, AudioPerceptionClient


def main() -> int:
    parser = argparse.ArgumentParser(description="Query TinyTunes audio perception from an agent integration")
    parser.add_argument("audio_path")
    parser.add_argument("--base-url", default="http://127.0.0.1:8787")
    parser.add_argument("--max-seconds", type=float, default=120)
    args = parser.parse_args()

    client = AudioPerceptionClient(args.base_url)
    print(json.dumps({"service": client.health(), "capabilities": client.capabilities()}, indent=2))

    analysis = client.analyze_file(args.audio_path, args.max_seconds)
    print("\nAgent context:\n" + analysis.agent_context())
    print("\nFull result:\n" + json.dumps(analysis.to_dict(), indent=2))

    tool_result = client.dispatch_tool_call(
        ANALYZE_AUDIO_TOOL_SCHEMA["function"]["name"],
        {"audio_path": args.audio_path, "max_seconds": args.max_seconds},
    )
    print(f"\nTool dispatch returned schema {tool_result['schema_version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

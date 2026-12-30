#!/usr/bin/env python3
"""Return confirmed technical metadata for a local audio or video file."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def as_number(value: Any, cast: type[int] | type[float]) -> int | float | None:
    try:
        return cast(value)
    except (TypeError, ValueError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    args = parser.parse_args()

    media = args.media.resolve()
    if not media.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {media}"}, ensure_ascii=False, indent=2))
        return 2

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        print(json.dumps({"ok": False, "error": "ffprobe is not available"}, ensure_ascii=False, indent=2))
        return 2

    command = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=format_name,duration,start_time,bit_rate:stream=index,codec_type,codec_name,sample_rate,channels,channel_layout,bit_rate",
        "-of",
        "json",
        str(media),
    ]
    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        print(json.dumps({"ok": False, "error": completed.stderr.strip() or "ffprobe failed"}, ensure_ascii=False, indent=2))
        return 2

    try:
        raw = json.loads(completed.stdout)
    except json.JSONDecodeError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2

    format_data = raw.get("format", {})
    streams = raw.get("streams", [])
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]

    normalized_audio = []
    for stream in audio_streams:
        normalized_audio.append(
            {
                "index": as_number(stream.get("index"), int),
                "codec": stream.get("codec_name"),
                "sample_rate_hz": as_number(stream.get("sample_rate"), int),
                "channels": as_number(stream.get("channels"), int),
                "channel_layout": stream.get("channel_layout"),
                "bit_rate_bps": as_number(stream.get("bit_rate"), int),
            }
        )

    result = {
        "ok": bool(audio_streams),
        "file": str(media),
        "file_size_bytes": media.stat().st_size,
        "format": format_data.get("format_name"),
        "duration_seconds": as_number(format_data.get("duration"), float),
        "start_time_seconds": as_number(format_data.get("start_time"), float),
        "container_bit_rate_bps": as_number(format_data.get("bit_rate"), int),
        "audio_streams": normalized_audio,
        "video_stream_count": len(video_streams),
        "scope_note": "Technical metadata only; listening analysis is still required.",
    }
    if not audio_streams:
        result["error"] = "No audio stream found"

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if audio_streams else 1


if __name__ == "__main__":
    sys.exit(main())

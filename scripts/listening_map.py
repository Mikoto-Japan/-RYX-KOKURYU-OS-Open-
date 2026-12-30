#!/usr/bin/env python3
"""Find candidate listening windows in a local compilation. Never identifies songs or lyrics."""
import argparse
import json
import re
import subprocess
from pathlib import Path


def survey(media: Path) -> dict:
    path = str(media.resolve(strict=True))
    duration = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], text=True).strip())
    if not 0 < duration < float("inf"):
        raise ValueError("No finite duration")
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", path,
         "-map", "0:a:0", "-af", "silencedetect=n=-45dB:d=0.15",
         "-f", "null", "-"], stderr=subprocess.PIPE, text=True, check=True)
    # Ignore head and tail padding. A musical pause can still split a single song.
    cuts = [0.0]
    for end, length in re.findall(r"silence_end: ([0-9.]+) [|] silence_duration: ([0-9.]+)", result.stderr):
        end, length = float(end), float(length)
        if end - length > 1 and end < duration - 1:
            cuts.append(end - length / 2)
    cuts.append(duration)
    windows = []
    for a, b in zip(cuts, cuts[1:]):
        length = min(15, b - a)
        starts = [a + (b - a - length) * r for r in (0.0, 0.28, 0.60, 1.0)]
        if b - a < 60:
            starts = [a + (b - a - length) / 2]
        windows.append({"from_s": round(a, 2), "to_s": round(b, 2),
                        "listen_from_s": [round(t, 2) for t in starts],
                        "excerpt_s": round(length, 2)})
    return {"duration_s": round(duration, 2), "candidate_windows": windows,
            "scope": "First audio stream. Quiet gaps only. Listen to verify transitions, lyrics and voice."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(survey(args.media), ensure_ascii=False, indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Listening map unavailable: {exc}\n")

#!/usr/bin/env python3
"""Render one vertical 1080x1920 clip with ffmpeg. Stdlib only.

Modes:
  crop  centre-crop to 9:16 (single speaker, face near centre)
  blur  blurred-canvas layout keeping the full 16:9 frame (two speakers,
        screen content, text on screen that must not be cut off)
Re-encodes instead of stream-copying, so cuts land on the exact frame.
Audio is loudness-normalized for phone playback.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def build_filter(mode: str, captions: str | None) -> str:
    if mode == "crop":
        graph = "[0:v]crop=ih*9/16:ih,scale=1080:1920:flags=lanczos[base]"
    else:
        graph = (
            "[0:v]split=2[bg][fg];"
            "[bg]scale=1080:1920:force_original_aspect_ratio=increase,"
            "crop=1080:1920,gblur=sigma=40,eq=brightness=-0.08[bgv];"
            "[fg]scale=1080:-2:flags=lanczos[fgv];"
            "[bgv][fgv]overlay=(W-w)/2:(H-h)/2[base]"
        )
    if captions:
        # Captions path must be filter-safe: no spaces, quotes or colons.
        graph += f";[base]subtitles={captions}[vout]"
    else:
        graph += ";[base]null[vout]"
    return graph


def probe(path: str) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", "-show_streams", path],
        capture_output=True, text=True, check=True,
    )
    return json.loads(result.stdout)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input")
    parser.add_argument("start", type=float, help="start second")
    parser.add_argument("end", type=float, help="end second")
    parser.add_argument("output")
    parser.add_argument("--mode", choices=["crop", "blur"], default="crop")
    parser.add_argument("--captions", help=".ass file from make_captions.py")
    parser.add_argument("--crf", type=int, default=18)
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        print("error: ffmpeg not found", file=sys.stderr)
        return 1
    if args.end <= args.start:
        print("error: end must be after start", file=sys.stderr)
        return 1
    captions = None
    if args.captions:
        captions = str(Path(args.captions).resolve())
        if any(ch in captions for ch in " ':\\"):
            print("error: captions path must not contain spaces, quotes, colons or backslashes; "
                  "copy it to a simple path first", file=sys.stderr)
            return 1

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(args.start), "-to", str(args.end), "-i", args.input,
        "-filter_complex", build_filter(args.mode, captions),
        "-map", "[vout]", "-map", "0:a?",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
        "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-movflags", "+faststart",
        args.output,
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr[-3000:], file=sys.stderr)
        return result.returncode

    info = probe(args.output)
    video = next(s for s in info["streams"] if s["codec_type"] == "video")
    duration = float(info["format"]["duration"])
    print(f"wrote {args.output}: {video['width']}x{video['height']}, {duration:.1f}s")
    if (video["width"], video["height"]) != (1080, 1920):
        print("error: output is not 1080x1920", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

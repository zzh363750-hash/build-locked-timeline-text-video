#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
from pathlib import Path

AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def natural_key(path):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", path.name)]


def duration(path):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


def transcribe(path, model, language):
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise SystemExit(
            "faster-whisper is required for automatic analysis. "
            "Install it or use the Codex transcribe skill."
        ) from exc
    engine = WhisperModel(model, device="cpu", compute_type="int8", local_files_only=True)
    segments, _ = engine.transcribe(
        str(path), language=language, beam_size=5, vad_filter=True, word_timestamps=True
    )
    return [
        {"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip()}
        for s in segments
    ]


def provisional_timeline(segments, image_count, audio_duration):
    if image_count == 1:
        return [0.0, round(audio_duration, 3)]
    starts = [s["start"] for s in segments if s["start"] > 0]
    points = [0.0]
    for index in range(1, image_count):
        target = audio_duration * index / image_count
        nearest = min(starts, key=lambda value: abs(value - target)) if starts else target
        minimum = points[-1] + min(1.0, audio_duration / image_count / 3)
        points.append(round(max(minimum, nearest), 3))
    points.append(round(audio_duration, 3))
    return points


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--model", default="tiny")
    parser.add_argument("--language", default=None)
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    audio_files = sorted(
        [p for p in project.iterdir() if p.suffix.lower() in AUDIO_EXTENSIONS],
        key=natural_key,
    )
    images = sorted(
        [p for p in project.rglob("*") if p.suffix.lower() in IMAGE_EXTENSIONS],
        key=natural_key,
    )
    if len(audio_files) != 1:
        raise SystemExit(f"Expected exactly one audio file, found {len(audio_files)}")
    if not images:
        raise SystemExit("No slide images found")

    audio = audio_files[0]
    audio_duration = duration(audio)
    segments = transcribe(audio, args.model, args.language)
    timeline = provisional_timeline(segments, len(images), audio_duration)
    output = Path(args.out).expanduser().resolve()
    payload = {
        "mode": "native",
        "project": str(project),
        "audio": str(audio),
        "images": [str(p) for p in images],
        "output": str(project / "output" / "narration-synced-video.mp4"),
        "resolution": [1440, 1080],
        "fps": 30,
        "transition_seconds": 0.4,
        "locked_background_timeline": timeline,
        "timeline_status": "provisional-review-required",
        "boundary_confidence": ["low"] * max(0, len(images) - 1),
        "transcript_segments": segments,
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess


def resolve(value, config_dir):
    path = Path(value).expanduser()
    return path if path.is_absolute() else config_dir / path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()

    config_path = Path(args.config).expanduser().resolve()
    config = json.loads(config_path.read_text(encoding="utf-8"))
    config_dir = config_path.parent

    reference = resolve(config["reference_video"], config_dir)
    audio = resolve(config["audio"], config_dir)
    output = resolve(config["output"], config_dir)
    locked = config["locked_background_timeline"]
    ranges = config["reference_text_effect_ranges"]
    transition = float(config.get("transition_seconds", 0.4))
    width, height = config.get("resolution", [1440, 1080])
    fps = int(config.get("fps", 30))

    if len(locked) != len(ranges) + 1:
        raise ValueError("locked timeline must have one more point than reference ranges")
    if any(b <= a for a, b in zip(locked, locked[1:])):
        raise ValueError("locked timeline must be strictly increasing")
    if any(end <= start for start, end in ranges):
        raise ValueError("each reference range must have end > start")
    for path in (reference, audio):
        if not path.exists():
            raise FileNotFoundError(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    filters = []
    labels = []
    count = len(ranges)
    for i, ((source_start, source_end), target_start, target_end) in enumerate(
        zip(ranges, locked[:-1], locked[1:])
    ):
        source_duration = source_end - source_start
        target_duration = target_end - target_start + (transition if i < count - 1 else 0)
        ratio = target_duration / source_duration
        label = f"v{i}"
        filters.append(
            f"[0:v]trim=start={source_start:.6f}:end={source_end:.6f},"
            f"setpts=(PTS-STARTPTS)*{ratio:.9f},fps={fps},"
            f"scale={width}:{height},setsar=1[{label}]"
        )
        labels.append(label)

    current = labels[0]
    for i in range(1, count):
        out = f"x{i}"
        filters.append(
            f"[{current}][{labels[i]}]xfade=transition=fade:"
            f"duration={transition}:offset={locked[i]:.6f}[{out}]"
        )
        current = out
    filters.append(f"[{current}]format=yuv420p[vout]")

    command = [
        "ffmpeg", "-y",
        "-i", str(reference),
        "-i", str(audio),
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest", str(output),
    ]
    subprocess.run(command, check=True)
    print(output)


if __name__ == "__main__":
    main()

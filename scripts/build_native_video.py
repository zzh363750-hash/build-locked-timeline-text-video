#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config_path = Path(args.config).expanduser().resolve()
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if config.get("timeline_status") != "locked":
        raise ValueError(
            "timeline_status must be 'locked' after semantic review before rendering"
        )

    images = [Path(p).expanduser() for p in config["images"]]
    audio = Path(config["audio"]).expanduser()
    output = Path(config["output"]).expanduser()
    timeline = config["locked_background_timeline"]
    width, height = config.get("resolution", [1440, 1080])
    fps = int(config.get("fps", 30))
    transition = float(config.get("transition_seconds", 0.4))

    if len(timeline) != len(images) + 1:
        raise ValueError("timeline must contain one more point than images")
    if any(b <= a for a, b in zip(timeline, timeline[1:])):
        raise ValueError("timeline must be strictly increasing")
    for path in [audio, *images]:
        if not path.exists():
            raise FileNotFoundError(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    inputs = []
    for i, image in enumerate(images):
        clip_duration = timeline[i + 1] - timeline[i] + (
            transition if i < len(images) - 1 else 0
        )
        inputs += ["-loop", "1", "-t", f"{clip_duration:.3f}", "-i", str(image)]
    inputs += ["-i", str(audio)]

    filters = []
    labels = []
    for i in range(len(images)):
        label = f"v{i}"
        # Stable full slide with a brief clean entrance; no crop movement or blur patches.
        filters.append(
            f"[{i}:v]fps={fps},scale={width}:{height}:"
            f"force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,"
            f"setsar=1,fade=t=in:st=0:d=0.22[{label}]"
        )
        labels.append(label)

    current = labels[0]
    for i in range(1, len(images)):
        out = f"x{i}"
        filters.append(
            f"[{current}][{labels[i]}]xfade=transition=fade:"
            f"duration={transition}:offset={timeline[i]:.6f}[{out}]"
        )
        current = out
    filters.append(f"[{current}]format=yuv420p[vout]")

    command = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", f"{len(images)}:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-profile:v", "high",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", "-shortest", str(output),
    ]
    subprocess.run(command, check=True)
    print(output)


if __name__ == "__main__":
    main()

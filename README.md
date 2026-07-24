# Build Locked Timeline Text Video

A reusable Codex skill for creating narration-synced MP4 videos while preserving a user-approved background timeline.

The skill keeps two concepts strictly separate:

- **Locked background timeline:** the only authority for final slide boundaries.
- **Reference text-effect ranges:** source ranges used only for internal text animation.

This prevents a reference video's scene timing from silently replacing approved image timing.

## Requirements

- Codex
- Python 3
- FFmpeg and FFprobe
- A reference MP4 containing the desired text-animation style
- A separate narration audio file

## Install

Clone the repository into the Codex skills directory:

```bash
git clone https://github.com/zzh363750-hash/build-locked-timeline-text-video.git \
  ~/.codex/skills/build-locked-timeline-text-video
```

Restart Codex if the skill does not appear immediately.

## Use

Invoke the skill explicitly:

```text
Use $build-locked-timeline-text-video to create a narration-synced video
while preserving my approved background timeline.
```

The skill will prepare a JSON configuration, run the bundled renderer, and verify the result.

## Direct script usage

```bash
python3 scripts/build_video.py --config /absolute/path/to/video_workflow.json
```

See [references/config.md](references/config.md) for the configuration format.

## Safety rule

Never derive or replace `locked_background_timeline` using scene detection from the reference video. Reference ranges are animation sources only.

## License

MIT

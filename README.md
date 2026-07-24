# Build Locked Timeline Text Video

A reusable Codex skill for creating narration-synced MP4 videos from only a voiceover and ordered slide images.

The skill keeps two concepts strictly separate:

- **Locked background timeline:** the only authority for final slide boundaries.
- **Reference text-effect ranges:** source ranges used only for internal text animation.

It automatically transcribes the narration, proposes semantic slide boundaries, locks the reviewed timeline, renders a layout-safe native animation, and performs synchronization QA. A reference video is optional.

## Requirements

- Codex
- Python 3
- FFmpeg and FFprobe
- A separate narration audio file
- PNG/JPG/WebP slides ordered with numeric filename prefixes
- `faster-whisper` with a locally available model for automatic transcription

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

The skill will discover the media, transcribe the narration, inspect the slides, review and lock semantic boundaries, run the renderer, and verify the result.

## Automatic mode

```bash
python3 scripts/analyze_project.py \
  --project /absolute/path/to/project \
  --out /absolute/path/to/project/video_analysis.json

python3 scripts/build_native_video.py \
  --config /absolute/path/to/project/video_analysis.json
```

Codex must review the provisional boundaries against the transcript and slide content before rendering.

## Direct script usage

```bash
python3 scripts/build_video.py --config /absolute/path/to/video_workflow.json
```

See [references/native-workflow.md](references/native-workflow.md) for automatic timing rules and [references/config.md](references/config.md) for reference-mode configuration.

## Safety rule

Never replace a reviewed `locked_background_timeline` during rendering. In optional reference mode, reference ranges are animation sources only.

## License

MIT

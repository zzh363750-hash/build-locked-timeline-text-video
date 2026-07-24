---
name: build-locked-timeline-text-video
description: Create narration-synced MP4 videos from only a voiceover audio file and ordered PNG/JPG slide images. Use when Codex must discover project media, transcribe speech, inspect slide content, infer semantic slide boundaries, snap cuts to natural pauses, lock the timeline, generate layout-safe native animation without requiring a reference video, render with FFmpeg, and verify synchronization. Also supports an optional reference-animation mode without adopting reference cut points or audio.
---

# Build Locked Timeline Text Video

Accept a project folder containing one narration file and ordered slide images. Default to native mode; do not require a reference video.

## Automatic workflow

1. Discover one audio file and images ordered by numeric filename prefix.
2. Run `scripts/analyze_project.py` to produce timestamped transcription and a provisional timeline.
3. Inspect every image visually. Compare its title, examples, and conclusion with transcript segments.
4. Move each provisional boundary to the first sentence that introduces the next slide topic.
5. Prefer a nearby pause or sentence boundary within 1.2 seconds. Never cut mid-word.
6. Save the reviewed points as `locked_background_timeline` and set `timeline_status` to `locked`.
7. Render native mode with `scripts/build_native_video.py`.
8. Extract boundary contact sheets and verify every cut against the narration.
9. Decode video and audio streams completely before delivery.

Read [references/native-workflow.md](references/native-workflow.md) when determining automatic boundaries or choosing effects. Read [references/config.md](references/config.md) for configuration fields.

## Commands

Analyze a project:

```bash
python3 scripts/analyze_project.py \
  --project /absolute/path/to/project \
  --out /absolute/path/to/project/video_analysis.json
```

After reviewing its timeline, render:

```bash
python3 scripts/build_native_video.py \
  --config /absolute/path/to/project/video_analysis.json
```

## Timeline rules

- Treat the reviewed `locked_background_timeline` as the only final authority.
- Do not replace reviewed cuts during animation or rendering.
- Keep audio at original speed and start it at zero.
- Use image order from numeric prefixes; ask only if order is genuinely ambiguous.
- Generate the timeline yourself when the user supplies only audio and images.

## Native animation rules

- Keep flattened images stable and readable.
- Use short reveal, line-sweep, card emphasis, or clean dissolve effects.
- Do not move rectangular crops containing baked-in text across the screen.
- Do not blur baked-in text to simulate its removal.
- Do not claim true per-character animation from flattened PNG/JPG files.
- Prefer restrained motion over artifacts. Preserve the original image after the entrance effect.

## Optional reference mode

Use `scripts/build_video.py` only when a reference MP4 is actually supplied. Keep `locked_background_timeline` separate from `reference_text_effect_ranges`; never use reference audio or cut points.

## Deliverables

Return:

- final MP4;
- reviewed analysis/config JSON;
- boundary QA contact sheet;
- duration, resolution, FPS, stream start times, and decode status.

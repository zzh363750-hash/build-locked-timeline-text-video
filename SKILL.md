---
name: build-locked-timeline-text-video
description: Build narration-synced MP4 videos that preserve a user-approved background-image timeline while borrowing only the internal text-animation effect ranges from a reference video. Use when Codex must combine a reference MP4 and a separate MP3, retime nine or more reference animation segments into explicitly locked slide intervals, prevent reference cut points from replacing approved cut points, and verify resolution, duration, start times, and decoding.
---

# Build Locked Timeline Text Video

Keep two timelines strictly separate:

- Treat `locked_background_timeline` as the only authority for final slide boundaries.
- Treat `reference_text_effect_ranges` only as source ranges for internal text animation.
- Never copy or mux the complete reference video track into the deliverable.

## Workflow

1. Resolve the reference MP4, final MP3, output path, locked timeline, and corresponding reference effect ranges.
2. Confirm there are `N+1` locked boundary points and `N` reference ranges.
3. Confirm the user has approved the locked boundary points. Do not infer replacements from the reference video.
4. Create a JSON configuration using the schema in [references/config.md](references/config.md).
5. Run:

   ```bash
   python3 scripts/build_video.py --config /absolute/path/to/video_workflow.json
   ```

6. Inspect the output with `ffprobe`.
7. Decode both streams completely with FFmpeg.
8. Extract frames immediately before and after every locked boundary and visually confirm the intended slide changes there.

## Guardrails

- Do not change the audio speed, trim speech, or use the reference audio.
- Do not derive `locked_background_timeline` from scene detection on the reference.
- Do not present a successful encode as proof of alignment; perform boundary-frame QA.
- Preserve the configured resolution and FPS.
- Keep transitions centered or started exactly according to the approved workflow. State which convention is used.
- If the reference animation segments do not correspond one-to-one with the locked intervals, stop and request mapping rather than guessing.

## Output

Return links to:

- the generated MP4;
- the JSON configuration;
- any boundary contact sheet produced for QA.

Report the final duration, resolution, FPS, audio/video start times, and whether full decoding passed.

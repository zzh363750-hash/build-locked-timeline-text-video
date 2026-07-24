# Configuration

Use this JSON shape:

```json
{
  "reference_video": "/absolute/path/reference.mp4",
  "audio": "/absolute/path/narration.mp3",
  "output": "/absolute/path/output.mp4",
  "resolution": [1440, 1080],
  "fps": 30,
  "transition_seconds": 0.4,
  "locked_background_timeline": [0.0, 2.4, 17.52, 36.24],
  "reference_text_effect_ranges": [
    [0.0, 6.7],
    [6.7, 18.0],
    [18.0, 38.23]
  ]
}
```

Rules:

- For `N` final slides, provide `N+1` locked timeline points.
- Provide exactly `N` reference effect ranges.
- Use absolute paths when the configuration is outside the media directory.
- Times are seconds and must be strictly increasing.
- The final locked point should match the narration duration within normal container rounding.
- The script starts each crossfade at the configured locked boundary.

# Native automatic workflow

## Boundary inference

Use transcription timestamps and slide semantics together:

1. Treat filenames as weak hints only.
2. Read visible slide titles and prominent phrases.
3. Locate the transcript sentence that first introduces each next slide.
4. Select its start time as the provisional boundary.
5. Snap to the nearest preceding silence or sentence boundary when the shift is no more than 1.2 seconds.
6. Enforce monotonic order and enough reading time for every slide.
7. Keep the first point at zero and the last point at the exact audio duration.
8. Set `timeline_status` to `locked` only after completing this review. The native renderer rejects provisional timelines.

If a cover slide has no dedicated spoken content, keep it until the first clear topic introduction rather than dividing time equally.

## Confidence

Record a confidence note for each boundary:

- `high`: slide title or key phrase is spoken directly;
- `medium`: topic transition is clear but wording differs;
- `low`: timing depends mostly on order or equal allocation.

Visually review all low-confidence boundaries before rendering.

## Native effects for flattened images

Choose effects that do not require reconstructing baked-in text:

- short dissolve from the previous slide;
- full-slide reveal from a clean edge;
- subtle underline or border sweep in empty space;
- brief emphasis frame around a card or example;
- static hold after entrance.

Avoid persistent pan/zoom, moving text crops, background blur patches, and duplicated lettering.

## Quality checks

For each locked boundary, capture frames at:

- boundary minus 0.25 seconds;
- boundary plus 0.25 seconds;
- boundary plus 0.75 seconds.

Confirm the new slide topic matches the words spoken at that time.

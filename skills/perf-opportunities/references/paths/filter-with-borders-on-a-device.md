# Filter with borders on a device

Problem: A filter runs over a picture in a compute kernel, and outside the picture the nearest pixel counts.

Search words: clamp to edge, stencil, bounds check

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the position of every load is clamped to the picture; subgroups of 64 lanes
- **B** `ffmpeg-269`: each lane tests once if its whole window lies inside, and clamps only if not; subgroups of 64 lanes
- **C** `ffmpeg-269`: the same test once for each group
- **D** `highway-029`: one dispatch without tests for the inside, four with clamped loads for the rim
- **E** `ffmpeg-180`: the picture was written with a border, and no load is tested; subgroups of 64 lanes. Not if the picture has no border of its own.
- **F**: as A with subgroups of 32 lanes
- **G** `ffmpeg-269`: as B with subgroups of 32 lanes
- **H** `ffmpeg-180`: as E with subgroups of 32 lanes. Not if the picture has no border of its own.
- **I** `ffmpeg-180`: a pass of its own copies the picture into a larger one with a border, then the filter runs without tests
- **J** `ffmpeg-180`: as E, with the bounds checks of the driver switched on. Not if the picture has no border of its own.

## Go straight to

- shape: window of 5x5: **H** (`ffmpeg-180`). Gain over A 1.84x, B 1.51x, C 1.51x, D 1.59x, E 1.51x, F 1.72x, G 1.14x.
  - If the picture has no border of its own: **G** (`ffmpeg-269`). Gain over A 1.62x, B 1.32x, C 1.33x, D 1.39x, F 1.51x.
- shape: window of 5 along the rows: **A**. Gain over B 0.99x, E 0.94x, I 2.5x, J 0.94x.
- Anything else: **B** (`ffmpeg-269`), the best over all measured cases without special needs. Gain over A 1.01-1.22x.

## Notes

- See the path `filter-rows-with-borders` when the code runs on a processor.
- See the path `filter-window-in-a-picture` if the question is how to load the window.

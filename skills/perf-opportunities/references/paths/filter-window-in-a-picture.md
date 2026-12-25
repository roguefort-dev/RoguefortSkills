# Filter window in a picture

Problem: A filter with a square window runs over a picture in a compute kernel, once or several times.

Search words: stencil, blur, tile, groupshared

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each lane loads all items of its window from the buffer
- **B** `ggmlvk-062`: a group copies a tile of 8x8 and its border into shared memory once and reads the windows there
- **C** `ggmlvk-062`: the same with tiles of 16x16
- **D** `ggmlvk-062`: the same with tiles of 32x32
- **E** `ggmlvk-062` + `ffx-048`: tiles of 8x8 with a wide border; four steps of the filter run in shared memory, and the border shrinks
- **F** `ggmlvk-062` + `ffx-048`: the same with tiles of 16x16
- **G** `ggmlvk-062` + `ffx-048`: the same with tiles of 32x32
- **H**: the group copies its tile into shared memory again for each item of the window

## Go straight to

- use: one step of the filter: **D** (`ggmlvk-062`). Gain over A 2.2-6.1x, B 1.18-1.24x, C 1.00-1.23x, H 3.8-11x.
- use: several steps of a 3x3 filter in a row: **C** (`ggmlvk-062`). Gain over A 2.2-2.6x, B 1.18x, D 1.00-1.01x, E 2.2-2.4x, F 1.85-2.0x, G 1.52-1.62x.
- Anything else: **D** (`ggmlvk-062`), the best over all measured cases without special needs. Gain over A 2.2-6.1x.

## Notes

- See the path `filter-with-borders-on-a-device` if the question is how to treat the edge of the picture.
- See the path `convolution-3x3-with-many-channels` if the picture has many channels.

# Search windows that overlap

Problem: Find the cheapest match for a block of pixels in several search windows that may overlap.

Search words: motion estimation, block matching, sad, visited

## Versions

- **A**: every window is searched whole
- **B**: the same, but a window that is equal to an earlier one is left out
- **C** `svtav1-002`: in each row, the part that an earlier window covers is cut out
- **D** `x264-014` + `ffmpeg-006`: one bit for each position says that it was compared already
- **E** `pebble-006`: in each row, the spans of all windows are sorted and joined
- **F**: one rectangle around all windows, if it is not larger than all windows together; else every window whole. Not if the match must lie in one of the windows.

## Go straight to

- shape: windows that hardly overlap: **A**. Gain over B 1.01-1.11x, C 0.99-1.13x, D 1.86-2.2x, E 1.05-1.42x, F 0.99-1.02x.
- shape: windows whose centres lie near each other or are almost equal: **F**. Gain over A 1.29-6.5x, B 1.34-4.7x, C 0.98-1.38x, D 1.73-3.2x, E 1.02-1.53x.
  - If the match must lie in one of the windows: **C** (`svtav1-002`). Gain over A 1.07-5.0x, B 1.17-3.5x, D 1.50-2.4x, E 0.99-1.12x.
- Anything else: **C** (`svtav1-002`), the best over all measured cases without special needs. Gain over A 0.88-5.0x. Slower than A in "6 windows of 8 x 8, centres apart: ns per block" (compiled with AVX-512).

## Notes

- See the path `block-in-a-search-window` if there is one window.
- Only if nobody needs the best place of each single window.
- F may find a cheaper place that lies in no window.
- Without overlap no version is quicker than searching every window; D costs more.
- Not exactly the same result: within the choice among equals: the lowest cost is the same in A to E, the place may be another one with the same cost.

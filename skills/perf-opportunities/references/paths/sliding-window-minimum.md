# Sliding window minimum

Problem: Give the smallest value of every window over an array of 32-bit integers.

Search words: monotonic deque, van herk, sliding window, rolling

## Versions

- **A**: each window is searched anew
- **B** `polars-003`: in blocks as long as the window, running minima from the front and from the back are stored in two arrays; a window is the smaller of two of them. Takes more memory.
- **C** `polars-004`: a queue of the positions that can still be a minimum
- **D**: the array is combined with a shifted copy of itself, for windows of 2, 4, 8 and so on, the last shift fitted to the width
- **E**: the position of the minimum is kept; the window is searched anew only when that position leaves

## Go straight to

- size: a fixed width of about 3: **D**. Gain over A 1.85-3.7x, B 2.1-2.3x, C 3.0-11x, E 2.6-8.7x.
- size: a fixed width of about 16; order: values rise or fall all the way: **B** (`polars-003`). Gain over A 1.19-3.7x, C 1.72-2.7x, D 1.02-1.61x, E 1.39-12x.
  - If memory is tight: **D**. Gain over A 1.16-2.3x, C 1.58-1.92x, E 1.36-8.0x.
- size: a fixed width of about 16; order: any other: **D**. Gain over A 1.05-2.3x, B 1.83-2.8x, C 5.4-7.4x, E 2.6-3.9x.
- size: a fixed width of 100 or more: **B** (`polars-003`). Gain over A 2.1-156x, C 2.0-11x, D 1.04-4.6x, E 1.17-620x.
  - If memory is tight: **D**. Gain over A 2.0-38x, C 0.57-4.3x, E 0.42-163x. Slower than C in "2,000 values, rising, width 1,000" (compiled for plain x86-64), E in "2,000 values, falling, width 1,000" (compiled for plain x86-64).
- shape: the width changes from window to window; order: values rise most of the time: **C** (`polars-004`). Gain over A 1.19-45x, E 1.59-5.4x.
- shape: the width changes from window to window; order: any other: **E**. Gain over A 1.25-53x, C 1.04-1.91x.
- Anything else: **C** (`polars-004`), the best over all measured cases without special needs. Gain over A 0.17-58x. Slower than A in "2,000 values, walk, width 16" (compiled with AVX-512).

## Notes

- See the path `sliding-sum-with-bad-values` if the sum of each window is wanted.
- See the path `rank-of-each-window` if the median or another rank is wanted.
- B and D work only for one fixed width. C and E need windows that are never empty and whose start and end never move back.
- E becomes as slow as A or slower if the values rise, because the minimum then leaves at every step.
- For real numbers decide first where NaN stands in the order.

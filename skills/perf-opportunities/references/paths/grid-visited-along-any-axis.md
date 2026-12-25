# Grid visited along any axis

Problem: Add two grids of whole numbers with three axes, item by item, when the size and the step of each axis are known only at run time.

Search words: ndarray, loop order, numpy

## Versions

- **A**: three nested loops in the order in which the caller names the axes
- **B** `ffmpeg-193`: the axes are sorted at run time by the sum of their steps, so that the smallest step is in the innermost loop
- **C** `eigen-006`: axes that follow each other in memory without a gap are joined into one longer axis; the order of the caller stays
- **D** `ffmpeg-193` + `eigen-006`: the axes are sorted, then joined
- **E** `ffmpeg-193` + `eigen-006`: the same, and if the operands want different inner axes the two inner loops run in square tiles
- **F** `ffmpeg-193`: the axes are sorted by the number of operands that leave their cache line with each step, the fewest inside; the sum of the steps decides between equals

## Go straight to

- shape: no gaps in memory; order: the last axis has the smallest step: **C** (`eigen-006`). Gain over A 0.99-7.0x, B 0.96-7.0x, D 0.87-1.21x, E 0.89-2.0x, F 0.97-7.0x. Slower than D in "100 x 40 x 3, as stored" (compiled with AVX-512), E in "100 x 40 x 3, as stored" (compiled with AVX-512).
- shape: gaps between the rows, or one row used for all; order: the last axis has the smallest step: **A**. Gain over B 0.80-1.07x, C 0.99-1.47x, D 1.00-1.61x, E 1.01-1.82x, F 0.81-1.15x. Slower than B in "100 x 40 x 3, one row for all" (compiled with AVX-512), F in "100 x 40 x 3, one row for all" (compiled with AVX-512).
- shape: gaps between the rows; order: an outer axis has the smallest step: **F** (`ffmpeg-193`). Gain over A 0.80-14x, B 0.89-1.22x, C 0.79-14x, D 0.95-1.49x, E 1.01-1.72x. Slower than A in "4 x 4 x 4, backwards with gaps" (compiled for plain x86-64), B in "4 x 4 x 4, backwards with gaps" (compiled for plain x86-64), C in "4 x 4 x 4, backwards with gaps" (compiled with AVX-512).
- shape: the two inputs have different orders of the axes; size: up to about 32,000 items: **B** (`ffmpeg-193`). Gain over A 0.99-3.4x, C 0.98-3.4x, D 0.86-1.04x, E 1.04-1.80x, F 0.95-4.1x. Slower than D in "100 x 40 x 3, second grid turned" (compiled with AVX-512).
- shape: the two inputs have different orders of the axes; size: millions of items: **F** (`ffmpeg-193`). Gain over A 1.33-1.63x, B 2.4-3.0x, C 1.40-1.83x, D 2.4-3.1x, E 1.98-3.2x.
- shape: no gaps in memory; order: an outer axis has the smallest step: **D** (`ffmpeg-193` + `eigen-006`). Gain over A 2.5-47x, B 0.92-7.6x, C 2.6-56x, E 0.94-1.57x, F 0.89-7.7x. Slower than F in "200 x 200 x 100, backwards" (compiled for plain x86-64).
- Anything else: **D** (`ffmpeg-193` + `eigen-006`), the best over all measured cases without special needs. Gain over A 0.51-47x. Slower than A in "20000 x 50 x 3, second grid turned" (compiled for plain x86-64).

## Notes

- B, D, E and F visit the items in another order. The output must not overlap an input, unless it is exactly the same place with the same steps, and an operation that adds up real numbers over an axis can round differently.
- B, D, E and F look only at the steps. If the axis with the smallest step has very few items, a longer axis can be better inside, unless D can join the short axis with the next one.
- F is poor in small grids whose steps are multiples of 4,096 bytes: the rows then compete for the same places of the cache.

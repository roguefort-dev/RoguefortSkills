# Block sizes along a line

Problem: Cut a line into blocks of 1 to 64 units so that the blocks take the fewest bits.

Search words: dynamic programming, rate-distortion, shortest path

## Versions

- **A**: halving from the top, which stops as soon as one cut does not help. Not if the result must be the smallest or within one percent of it.
- **B**: halving from the top through all sizes
- **C** `libjxl-011`: starts with the smallest blocks and merges two neighbours while it pays, comparing with the best result inside
- **D** `libjxl-011`: the same, but a merge is tried only where both halves are whole
- **E** `zstd-006`: the shortest path over all blocks that begin at a multiple of their size
- **F** `x264-008`: a cheap guess of the size, tried with its two neighbours. Not if the result must be the smallest or within one percent of it.
- **G** `brotli-014`: one walk along the line; each unit joins the current block or starts a new one. Not if the result must be the smallest or within one percent of it.

## Go straight to

- shape: flat or smooth stretches: **G** (`brotli-014`). Gain over A 1.26-3.5x, B 5.4-5.9x, C 3.8-5.7x, D 3.2-4.8x, E 4.5-5.8x, F 1.69-2.4x.
  - If the result must be the smallest or within one percent of it: **D** (`libjxl-011`). Gain over B 1.16-1.74x, C 1.11-1.24x, E 1.15-1.46x.
- shape: noise or a quick change of kinds, where a first cut seldom helps: **A**. Gain over B 8.5-10x, C 6.0-9.8x, D 5.8-8.1x, E 7.1-10x, F 3.9-5.6x, G 2.4-3.9x. The start is quick there because it gives up early, and then its result can be the worst of all.
  - If the result must be the smallest or within one percent of it: **D** (`libjxl-011`). Gain over B 1.06-1.81x, C 1.01-1.29x, E 1.05-1.50x.
- Anything else: **D** (`libjxl-011`), the best over all measured cases without special needs. Gain over A 0.12-1.04x. Slower than A in "text-like: ns per unit of 16 samples" (compiled for plain x86-64).

## Notes

- Not exactly the same result: within the size of the result: B, C and E find the smallest one, D was at most 1% above it with the lines that were tried, A, F and G can be half as large again.

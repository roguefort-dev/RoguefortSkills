# Row repeated over a grid

Problem: Fill a grid with copies of one row whose numbers have to be converted first.

Search words: broadcast, tile, memcpy, conversion, numpy

## Versions

- **A**: each row is converted anew
- **B** `mesen2-168`: the row is converted to a buffer, and the buffer is copied to each row
- **C** `ffmpeg-098`: the first row is converted in its place, and the others are copies of it
- **D** `lz4-001`: everything written so far is copied behind itself, so that the filled part doubles
- **E** `lz4-001`: the same, but no copy is longer than 16 KB

## Go straight to

- size: rows of 1 to 16 numbers: **E** (`lz4-001`). Gain over A 2.1-26x, B 6.7-55x, C 6.6-55x, D 0.99-2.4x.
- size: rows of 100 or 1,000 numbers: **C** (`ffmpeg-098`). Gain over A 0.97-8.9x, B 1.00-1.09x, D 0.91-2.7x, E 0.90-1.12x.
- size: rows of 10,000 numbers; use: a costly conversion, such as a square root: **C** (`ffmpeg-098`). Gain over A 0.97-2.4x, B 1.00-1.16x, D 1.00-1.02x, E 0.99-1.01x.
- size: rows of 10,000 numbers; use: a conversion of one instruction:
  - Compiled for plain x86-64: **E** (`lz4-001`). Gain over A 0.95-1.29x, B 1.03-1.20x, C 1.00-1.02x, D 1.00-1.04x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.18-1.62x, C 1.17-1.28x, D 1.20-1.28x, E 1.16-1.28x.
- Anything else: **E** (`lz4-001`), the best over all measured cases without special needs. Gain over A 0.78-26x. Slower than A in "4 rows of 10000, cheap conversion" (compiled with AVX-512).

## Notes

- Up to 16 KB of output, D and E do the same.
- An empty row must be left out first, or the loops of D and E never end.
- If the reader of the grid accepts the same row again and again, no copy is needed at all.
- From rows of 100 numbers on, C and E differ by no more than two runs of the same version, and C is simpler. With many rows of 1,000 numbers or fewer D is slower, because it reads copies that have left the cache.

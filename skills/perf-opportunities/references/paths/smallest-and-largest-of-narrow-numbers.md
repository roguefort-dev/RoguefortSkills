# Smallest and largest of narrow numbers

Problem: Find the smallest and the largest of a list of numbers of 8 or 16 bits.

Search words: min/max, reduction, widen

## Versions

- **A**: each number is widened to 32 bits and compared with two totals, with a branch for each
- **B**: the same as a plain loop with minimum and maximum, totals of 32 bits
- **C**: 16 totals of 32 bits side by side, for blocks of 16 numbers
- **D** `ffmpeg-149` + `fmt-040`: a plain loop whose totals are as narrow as the numbers; they are widened at the end
- **E** `ffmpeg-149` + `fmt-040`: 64 bytes of narrow totals side by side, for blocks of 64 bytes

## Go straight to

- size: 24 numbers:
  - Compiled for plain x86-64: **D** (`ffmpeg-149` + `fmt-040`). Gain over A 6.5-8.6x, B 1.35-1.70x, C 2.9-4.6x, E 1.18-1.85x.
  - Compiled with AVX-512 allowed: **B**. Gain over A 12-14x, C 1.81-2.2x, D 2.2-2.4x, E 1.37-1.87x.
- size: 300 numbers or more: **E** (`ffmpeg-149` + `fmt-040`). Gain over A 7.8-58x, B 1.12-22x, C 1.17-39x, D 0.69-1.54x. Slower than D in "300 numbers of 8 bits, rising" (compiled for plain x86-64).
- Anything else: **E** (`ffmpeg-149` + `fmt-040`), the best over all measured cases without special needs. Gain over A 3.5-58x.

## Notes

- Only for lists with at least one number. For an empty one the start value comes back, which is another one with narrow totals: test for it first.

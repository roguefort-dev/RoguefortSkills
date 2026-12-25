# Two small sums from tables

Problem: For each of many steps, two small table values are added up over a list of numbers.

Search words: loop interchange, fold

## Versions

- **A**: two tables, two sums
- **B** `x264-066`: both values lie in the halves of one 32-bit entry and are added together. Not if one of the sums may leave 16 bits.
- **C** `x264-066` + `faiss-040`: the same with four sums side by side. Not if one of the sums may leave 16 bits.
- **D** `ffx-024`: the values of two steps lie in four fields of one 64-bit entry. Not if one of the sums may leave 16 bits.
- **E**: two sums, the values fetched by gather instructions. Needs AVX2.
- **F** `x264-066`: packed entries, fetched by a gather instruction. Needs AVX2. Not if one of the sums may leave 16 bits.
- **G** `ffmpeg-071`: the table has one row for each number with the values of all steps; whole rows of 16-bit values are added. Not if one of the sums may leave 16 bits.

## Go straight to

- size: lists of 8 or 16 numbers: **G** (`ffmpeg-071`). Gain over A 2.8-6.6x, B 1.68-3.7x, C 1.69-4.1x, D 1.02-2.7x, E 3.7-6.2x, F 2.4-3.5x.
  - If one of the sums may leave 16 bits: **A**. Gain over E 0.88-1.36x. Slower than E in "8 numbers, any: ns per number and step" (compiled with AVX-512).
- size: lists of 36 or 64 numbers:
  - Compiled for plain x86-64: **D** (`ffx-024`). Gain over A 3.1-3.3x, B 1.82-1.92x, C 1.75-1.80x, E 4.4-4.7x, F 2.3-2.5x, G 1.10-1.18x.
    - If one of the sums may leave 16 bits: **A**. Gain over E 1.39-1.43x.
  - Compiled with AVX-512 allowed: **G** (`ffmpeg-071`). Gain over A 6.3-6.9x, B 3.5-3.8x, C 4.1-4.5x, D 1.95-2.1x, E 5.9-7.2x, F 3.3-4.1x.
    - If one of the sums may leave 16 bits: **A**. Gain over E 0.92-1.08x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The tables must be made in the packed form. The values may be negative: in the low field a constant is added to each and taken off at the end.
- C takes four numbers at a time: add the rest of the list one by one.

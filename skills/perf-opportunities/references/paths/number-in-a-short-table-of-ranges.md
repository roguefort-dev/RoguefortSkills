# Number in a short table of ranges

Problem: Look a number up in a short sorted table of ranges (first number, count, index) and give its index, or say that it lies in no range.

Search words: precompute, bucket

## Versions

- **A**: the table is read from the front, with three tests for each range: end of the table, before the range, inside the range
- **B** `sqlite-103` + `dolphin-045`: a last entry that is larger than every number ends the loop; only the starts are compared, and the range that is found is checked once
- **C** `tantivy-052`: the starts lie in an array of their own; all starts that are not larger are counted, without a branch
- **D** `highway-036` + `tantivy-052`: the same in groups of 8; the array is filled up with the largest number, and the first group that is not full ends the loop
- **E**: a binary search in the array of starts, without branches
- **F** `sqlite-103`: a table with the answer for each number below 256; larger numbers are looked up as in B. Not if most of the numbers are 256 or larger.

## Go straight to

- size: up to about 12 ranges: **F** (`sqlite-103`). Gain over A 1.24-3.8x, B 1.12-4.2x, C 1.18-3.9x, D 1.11-4.7x, E 1.28-4.7x.
  - If most of the numbers are 256 or larger: **A**. Gain over B 0.83-1.29x, C 0.87-1.60x, D 0.88-1.40x, E 1.00-1.39x. Slower than B in "12 ranges, rising by small steps" (compiled for plain x86-64), C in "12 ranges, evenly" (compiled for plain x86-64), D in "12 ranges, rising by small steps" (compiled with AVX-512).
- size: about 40 ranges; hits: mostly the first ranges: **F** (`sqlite-103`). Gain over A 1.55-1.57x, B 1.37-1.40x, C 1.19-1.23x, D 1.71-1.85x, E 1.45-1.49x.
  - If most of the numbers are 256 or larger: **C** (`tantivy-052`). Gain over A 1.28-1.30x, B 1.14-1.16x, D 1.44-1.51x, E 1.21-1.22x.
- size: about 40 ranges; hits: all ranges alike: **C** (`tantivy-052`). Gain over A 1.75-2.1x, B 1.35-1.43x, D 0.89-1.57x, E 1.12-1.21x, F 1.31-1.42x. Slower than D in "40 ranges, rising by small steps" (compiled with AVX-512).
- size: about 200 ranges: **E**. Gain over A 1.91-5.9x, B 1.28-3.3x, C 1.29-2.0x, D 1.28-2.1x, F 1.24-3.3x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.72-5.9x. Slower than A in "4 ranges, rising by small steps" (compiled with AVX-512).

## Notes

- See the path `segment-of-a-curve-made-of-lines` if a value on a line is computed from the piece.
- The largest number of the type may not be asked in B, D and F, because it marks the end.
- E needs at least one range.

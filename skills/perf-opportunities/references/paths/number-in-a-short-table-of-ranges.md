# Number in a short table of ranges

Problem: Look a number up in a short sorted table of ranges (first number, count, index) and give its index, or say that it lies in no range.

Search words: precompute, bucket, binary search

## Versions

- **A**: the table is read from the front, with three tests for each range: end of the table, before the range, inside the range
- **B** `sqlite-103` + `dolphin-045`: a last entry that is larger than every number ends the loop; only the starts are compared, and the range that is found is checked once
- **C** `tantivy-052`: the starts lie in an array of their own; all starts that are not larger are counted, without a branch
- **D** `highway-036` + `tantivy-052`: the same in groups of 8; the array is filled up with the largest number, and the first group that is not full ends the loop
- **E**: a binary search in the array of starts, without branches
- **F** `sqlite-103`: a table with the answer for each number below 256; larger numbers are looked up as in B. Not if most of the numbers are 256 or larger.
- **G** `redis-003`: below 256 ranges as in A, from there on as in H
- **H** `redis-003`: a binary search in the table itself, with a branch in each step

## Go straight to

- size: up to about 12 ranges: **F** (`sqlite-103`). Gain over A 1.25-4.2x, B 1.10-4.2x, C 1.18-3.8x, D 0.99-4.7x, E 1.25-4.6x, G 1.33-4.2x, H 1.11-4.6x.
  - If most of the numbers are 256 or larger: **A**. Gain over B 0.79-1.21x, C 0.87-1.14x, D 0.71-1.22x, E 0.90-1.33x, G 0.97-1.15x, H 0.84-1.35x. Slower than B in "12 ranges, rising by small steps" (compiled with AVX-512), C in "12 ranges, evenly" (compiled with AVX-512), D in "12 ranges, rising by small steps" (compiled with AVX-512), H in "12 ranges, rising by small steps" (compiled with AVX-512).
- size: about 24 to 40 ranges; order: random; hits: mostly the first ranges: **F** (`sqlite-103`). Gain over A 1.52-1.68x, B 1.41-1.54x, C 1.19-1.51x, D 1.69-2.0x, E 1.48-1.86x, G 1.60-1.63x, H 1.87-1.93x.
  - If most of the numbers are 256 or larger: **C** (`tantivy-052`). Gain over A 1.01-1.41x, B 0.98-1.23x, D 1.20-1.52x, E 1.21-1.24x, G 1.06-1.37x, H 1.24-1.62x.
- size: about 24 to 40 ranges; order: random; hits: all ranges alike: **C** (`tantivy-052`). Gain over A 1.41-1.95x, B 1.27-1.53x, D 1.30-1.63x, E 1.20-1.24x, F 1.17-1.39x, G 1.49-1.91x, H 1.70-1.99x.
- size: about 24 to 40 ranges; order: the numbers rise by small steps: **H** (`redis-003`). Gain over A 1.98-2.7x, B 1.33-1.70x, C 0.98-1.23x, D 0.92-1.31x, E 1.16-1.42x, F 1.27-1.64x, G 2.0-2.8x.
- size: 100 ranges or more; order: random: **E**. Gain over A 1.28-13x, B 0.99-6.7x, C 1.05-3.6x, D 1.16-5.0x, F 0.89-6.7x, G 1.28-3.6x, H 1.15-2.1x. Slower than F in "100 ranges, mostly the first ranges" (compiled for plain x86-64).
- size: 100 ranges or more; order: the numbers rise by small steps: **H** (`redis-003`). Gain over A 4.0-22x, B 2.4-11x, C 1.50-6.0x, D 1.46-7.2x, E 1.02-1.43x, F 2.5-12x, G 0.97-8.4x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.75-21x. Slower than A in "12 ranges, mostly the first ranges" (compiled for plain x86-64).

## Notes

- See the path `segment-of-a-curve-made-of-lines` if a value on a line is computed from the piece.
- The largest number of the type may not be asked in B, D and F, because it marks the end.
- E needs at least one range.
- In A and G the first number of a range plus its count must fit into the type, also for the last range.
- The limit of 256 ranges in G is too high: between about 24 and 100 ranges the search overtakes the scan.

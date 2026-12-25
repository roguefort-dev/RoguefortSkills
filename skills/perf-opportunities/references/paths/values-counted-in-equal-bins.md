# Values counted in equal bins

Problem: Count how many values fall into each of many bins of equal width.

Search words: multiplication, reciprocal, bucket, clamp

## Versions

- **A**: for each value a binary search in the list of edges, with a branch at each step
- **B** `folly-044`: the same search without a branch
- **C**: blocks of values are sorted; then the edges are searched in the sorted block
- **D** `numpy-003`: the bin is computed as `(x - low) * bins / width` and compared with the two true edges; a branch moves the value by one bin if it is wrong
- **E** `numpy-003`: the same, but the results of the two comparisons are added to the bin
- **F** `numpy-003`: the same without branches, in blocks: first the bins of 1,024 values, then the counting
- **G** `numpy-003` + `zstd-119`: the bin is corrected by a branch; four tables of counters take turns and are added up at the end
- **H**: the bin is computed and not corrected. Not exact.

## Go straight to

- size: about 10 bins; shape: values spread evenly, or often exactly on an edge: **B** (`folly-044`). Gain over A 5.4-5.6x, C 1.64-8.1x, D 1.01-3.1x, E 1.09-1.79x, F 1.06-1.33x, G 1.01-3.1x.
- size: about 10 bins; shape: most values in a few of the bins: **D** (`numpy-003`). Gain over A 0.84-6.2x, B 1.32-1.74x, C 9.4-11x, E 1.19-1.23x, F 0.98-1.11x, G 0.99-1.01x. Slower than A in "10 bins, nearly all in one bin" (compiled for plain x86-64).
- size: 1,000 bins or more; shape: values seldom exactly on an edge: **D** (`numpy-003`). Gain over A 2.3-42x, B 4.8-15x, C 9.8-53x, E 1.13-1.52x, F 0.97-1.18x, G 0.99-1.32x.
- size: 1,000 bins or more; shape: many values exactly on an edge, such as whole numbers: **F** (`numpy-003`). Gain over A 23-35x, B 5.4-12x, C 7.5-46x, D 2.5-3.9x, E 1.13-1.44x, G 2.8-3.8x.
- size: any; use: a value on an edge may be counted in the bin next to it: **H**. Gain over D 1.10-5.7x.
  - If the result must be exact: **D** (`numpy-003`).
- Anything else: **D** (`numpy-003`), the best over all measured cases without special needs. Gain over A 0.84-42x. Slower than A in "10 bins, nearly all in one bin" (compiled for plain x86-64).

## Notes

- See the path `bytes-counted-into-uneven-bins` if the values are bytes and the bins have different widths.
- See the path `floats-of-a-range-counted-in-bins` if the values are 32-bit floats and many may lie outside of the range.
- Without the correction 24 to 31 in 100 values were counted wrong when all of them lay on or next to an edge, and none in the other lists.
- Take out NaN and values outside the range first. The upper edge belongs to the last bin.
- Not exactly the same result: within one bin: the version without a correction puts a value on or next to an edge into the neighbour now and then; all others count alike.

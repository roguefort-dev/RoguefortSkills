# Quantiles of a stream

Problem: Find the 50%, 99% and 99.9% quantile of a stream of numbers.

Search words: percentile, t-digest, sketch

## Versions

- **A**: all numbers are kept and sorted
- **B** `sqlite-008`: all numbers are kept; for each rank a partition brings the wanted number to its place, and the next rank is looked for behind it
- **C** `sqlite-008` + `polars-005`: a sorted sample gives a lower and an upper bound for the rank; only the numbers between them are copied and partitioned. Takes more memory.
- **D** `folly-008`: a buffer of 512 numbers is sorted when it is full and merged into about 200 weighted groups, narrow near both ends. Not exact.
- **E** `folly-008`: the same with a buffer of 4,096 numbers. Not exact.
- **F** `folly-008`: the same with a buffer of 32 numbers. Not exact.
- **G** `folly-008` + `folly-022`: eight buffers, each with groups of its own; they are joined for the answer. Not exact.
- **H** `tigerbeetle-164`: counters for ranges of values, 32 for each power of two; the answer is worked out inside the range that holds the rank. Not exact. Not if numbers can be negative.

## Go straight to

- order: rising already: **H** (`tigerbeetle-164`). Gain over A 1.46-1.92x, B 3.0-4.5x, C 4.6-5.3x, D 9.8-16x, E 5.7-8.8x, F 97-139x, G 13-16x.
  - If the result must be exact: **A**. Gain over B 2.1-2.4x, C 2.7-3.4x.
- order: any other: **H** (`tigerbeetle-164`). Gain over A 4.7-36x, B 2.9-3.8x, C 3.6-5.9x, D 18-35x, E 9.0-32x, F 110-129x, G 18-40x.
  - If the result must be exact: **B** (`sqlite-008`). Gain over A 1.64-10x, C 1.14-1.77x.
- Anything else: **B** (`sqlite-008`), the best over all measured cases without special needs. Gain over A 0.42-10x. Slower than A in "1500000 numbers, rising" (compiled for plain x86-64).

## Notes

- See the path `several-quantiles-of-one-list` if the whole list is in memory.
- See the path `value-at-sorted-position` if the whole list is in memory and one quantile is wanted.
- A, B and C keep all numbers, C keeps many of them twice. D to H need between six and about ninety KB, however long the stream is.
- The ranks of D to H were off by at most one to two in a thousand. With few different values, H was off by one in a hundred at 99%, because it gives a value inside the range and not one that occurs.
- If numbers can be negative and cannot all be kept, take D or E instead of H; E is faster and keeps about four times as much.
- H adds one to each number before it picks the range, so numbers far below 1 share few ranges. Scale such numbers first. All above 2^64 share the last range.
- "Not a number" must be dropped before, because it has no rank; for D to G infinite numbers, too.
- The counters of H have 32 bits here. Take 64 bits if more than four thousand million numbers can come.
- Not exactly the same result: within a small distance in rank for the versions marked as approximate; A, B and C are exact.

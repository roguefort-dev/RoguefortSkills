# Rows of a triangle in threads

Problem: Share the rows of a lower triangle among threads, though each row is longer than the one before.

Search words: square root, triangular, load balance

## Versions

- **A**: the same number of rows for each thread
- **B** `eigen-122`: the same number of whole groups of 4 rows, the remainder spread over the first threads
- **C**: borders from a square root, so that each thread gets the same area
- **D** `kfr-049`: the same borders, rounded to whole groups of 4 rows
- **E** `eigen-119`: the running total of the items is searched for equal shares
- **F** `ffmpeg-222`: 4 rows at a time from a shared counter
- **G** `ffmpeg-222`: 32 rows at a time from a shared counter

## Go straight to

- size: any: **F** (`ffmpeg-222`). Gain over A 0.85-1.48x, B 0.74-1.47x, C 0.68-1.48x, D 0.79-1.47x, E 0.74-1.47x, G 0.88-1.70x. Slower than A in "4 threads, 100 rows" (compiled with AVX-512), B in "4 threads, 100 rows" (compiled with AVX-512), C in "4 threads, 100 rows" (compiled with AVX-512), D in "4 threads, 100 rows" (compiled with AVX-512), E in "4 threads, 100 rows" (compiled with AVX-512), G in "4 threads, 100 rows" (compiled with AVX-512).

## Notes

- The formula with the square root fits a triangle only; the search in the running total (`eigen-119`) works for rows of any length.
- Not exactly the same result: within rounding: the border decides which rows are worked on together, and with fused multiply-adds the last digits can depend on that.

# Variance of array

Problem: Compute the variance of a column of floats.

Search words: standard deviation, welford, two pass, statistics

## Versions

- **A**: one loop that updates mean and sum with a division for each value
- **B** `polars-058`: mean and squares of blocks of 128 values; the blocks are merged with their counts
- **C**: two loops with vectors: first the mean, then the squares of the differences to it. Not if the data can be read only once.
- **D** `volk-020`: one loop: sum and sum of squares. Not exact.
- **E** `volk-020`: the same after the first value is taken off each value. Not exact.
- **F** `volk-020`: the same after the mean of the first 256 values is taken off. Not exact.

## Go straight to

- size: about 100 numbers: **B** (`polars-058`). Gain over A 10-12x, C 0.92-0.98x, D 1.09-1.14x, E 1.10-1.13x, F 2.7-2.9x.
- size: 20,000 numbers or more: **C**. Gain over A 13-26x, B 0.94-1.71x, D 0.92-1.80x, E 0.92-1.80x, F 0.93-1.87x.
  - If the data can be read only once: **B** (`polars-058`). Gain over A 9.9-16x, D 0.69-1.06x, E 0.69-1.06x, F 0.69-1.10x. Slower than D in "25,000,000 numbers, around zero" (compiled with AVX-512), E in "25,000,000 numbers, around zero" (compiled with AVX-512), F in "25,000,000 numbers, around zero" (compiled with AVX-512).
- Anything else: **B** (`polars-058`), the best over all measured cases without special needs. Gain over A 9.9-16x.

## Notes

- See the path `variance-of-whole-numbers` if the values are whole numbers.
- Sum and sum of squares fail when the mean is large against the spread: the result was wrong by more than its own size. Taking a value off helps only if it is near the mean; with a first value far away the error grew to 1 in 100 million.
- Merged blocks and two loops were never off by more than 1 in a billion. The running update was the least exact of the three.
- With 200 MB the order changed: in the plain build merged blocks were a little ahead of two loops, in the build with all instructions the sums of squares were ahead of both.
- Not exactly the same result: within rounding; the errors are in the notes.

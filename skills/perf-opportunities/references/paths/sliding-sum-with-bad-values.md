# Sliding sum with bad values

Problem: Give the sum of every window of w neighbouring 64-bit floats, and NaN if the window holds a NaN or an infinite value.

Search words: rolling sum, sliding window, moving average, kahan

## Versions

- **A**: each window is added up anew
- **B**: a running sum; when a bad value leaves, the window is added up anew
- **C** `polars-059`: bad values are left out of the running sum and counted; the result is NaN while the count is not zero
- **D** `polars-059`: the same without branches: a mask from the comparison sets a bad value to 0, is subtracted from the count and turns the result into NaN
- **E**: the sum starts again behind each bad value, and the position of the last one says whether the window holds it
- **F**: sums and counts of bad values from the start of the column are stored for each position; a window is the difference of two of them, NaN if the counts differ. Takes more memory.
- **G** `polars-059`: the same without branches, with the masks of D. Takes more memory.

## Go straight to

- rate: bad values are rare or stand in long runs: **E**. Gain over A 1.88-23x, B 0.83-11x, C 1.01-1.33x, D 1.17-1.42x, F 0.82-1.29x, G 1.09-1.45x. Slower than B in "200,000 values, window 50, none bad" (compiled for plain x86-64), F in "200,000 values, window 3,000, 0.1% bad" (compiled for plain x86-64).
- rate: 1 value in 10 is bad:
  - Compiled for plain x86-64: **D** (`polars-059`). Gain over A 2.3-35x, B 1.30-6.5x, C 1.38-1.80x, E 1.14-1.25x, F 1.20-1.69x, G 0.92-0.95x.
  - Compiled with AVX-512 allowed: **F**. Gain over A 1.84-20x, B 1.70-3.5x, C 1.63-1.70x, D 1.14-1.20x, E 1.43-1.52x, G 1.08-1.14x.
    - If memory is tight: **D** (`polars-059`). Gain over A 1.61-16x, B 1.42-2.9x, C 1.39-1.43x, E 1.20-1.30x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.24-30x.

## Notes

- See the path `total-over-a-long-moving-window` if the values are never bad, or the window moves in larger steps.
- See the path `sliding-window-minimum` if the smallest value of each window is wanted.
- The test values were whole numbers, so all versions gave the same sums. For fractions add the window up anew from time to time.
- All versions give NaN for infinite values, where a plain sum may give infinity.
- B gets slow if bad values leave long windows often.
- A sum that itself grows to infinity spoils the windows behind it in all versions but A: in C, D, F and G to the end of the column, in B and E until a bad value has come.
- Make the masks of D and G with the vector instructions of the processor (SSE2 is enough). From masks in plain code the compiler can make branches again.
- Not exactly the same result: within rounding: a running sum of fractions collects rounding errors, and F loses more digits, because it subtracts two large sums.

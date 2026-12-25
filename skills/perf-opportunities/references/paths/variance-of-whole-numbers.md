# Variance of whole numbers

Problem: Compute the variance of a column of 32-bit whole numbers.

Search words: standard deviation, welford, sum of squares, integer sum

## Versions

- **A**: two loops over floats, one value after the other: mean, then squares of the differences. Not if the data can be read only once.
- **B**: the same two loops with vectors. Not if the data can be read only once.
- **C** `polars-058`: mean and squares of blocks of 128 values as floats; the blocks are merged
- **D** `volk-020`: one loop: sum and sum of squares as floats. Not if the numbers may be large against their spread, such as dates or ids.
- **E** `volk-020`: the same after a guess of the mean is taken off each value
- **F** `arrow-081`: sum in 64 bits and sum of squares in 128 bits; only the end is computed with floats
- **G** `arrow-081`: the squares are cut into halves of 32 bits, and each half has a sum of 64 bits, so that vectors can be used

## Go straight to

- size: about 100 numbers: **D** (`volk-020`). Gain over A 3.0-3.1x, B 1.07-1.13x, C 1.10-1.20x, E 1.17-1.24x, F 1.43-1.54x, G 0.99-1.99x.
  - If the numbers may be large against their spread, such as dates or ids: **C** (`polars-058`). Gain over A 2.6-2.8x, B 0.94-0.97x, E 0.98-1.12x, F 1.19-1.39x, G 0.89-1.66x. Slower than G in "100 numbers, 0 to 1000" (compiled with AVX-512).
- size: 10,000 numbers or more:
  - Compiled for plain x86-64: **D** (`volk-020`). Gain over A 4.2-4.3x, B 1.17-1.19x, C 1.35-1.36x, E 1.33x, F 1.27-1.36x, G 1.69-1.70x.
    - If the numbers may be large against their spread, such as dates or ids: **B**. Gain over A 3.6x, C 1.13-1.15x, E 1.12-1.13x, F 1.07-1.15x, G 1.42-1.45x.
      - If the data can be read only once: **F** (`arrow-081`). Gain over C 0.99-1.07x, E 0.98-1.05x, G 1.25-1.35x.
  - Compiled with AVX-512 allowed: **G** (`arrow-081`). Gain over A 9.2-9.6x, B 1.71-1.75x, C 2.8-2.9x, D 2.0-2.2x, E 2.9-3.0x, F 2.4x.
- Anything else: **G** (`arrow-081`), the best over all measured cases without special needs. Gain over A 1.56-9.6x.

## Notes

- See the path `variance-of-array` if the values are floats.
- Both forms with whole sums are exact but for the last rounding. The sums of halves hold for fewer than 2^32 numbers.
- The sum of squares as floats gave nonsense for numbers of 2 billion with a spread of 10, and was as exact as the others for small numbers.
- The guess was the first number. It helps only if that is near the others.
- Not exactly the same result: within rounding; the errors are in the notes.

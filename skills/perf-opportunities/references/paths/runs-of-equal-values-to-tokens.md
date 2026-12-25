# Runs of equal values to tokens

Problem: Turn a row of 16-bit values into tokens: a value, or "repeat the last value n times" for runs of at least 4.

Search words: rle, run-length, movemask, encoder, trailing zeros

## Versions

- **A**: value by value, with a counter for equal ones
- **B** `libdeflate-033`: one compare of four values with the last value says whether a run begins; then the run is followed word by word
- **C** `clickhouse-057`: 64 values are compared with their left neighbours at once, and the loop goes from one change to the next. Needs AVX2. Needs BMI2.
- **D** `libjxl-063`: 16 values are compared with the last value at once: all 16 are part of a run, or all 16 are written as values. Not if the number of tokens counts, or if the format allows only one way to write a row. Needs AVX2.

## Go straight to

- shape: no runs, runs of mostly 1 to 3, or half of the data without runs: **D** (`libjxl-063`). Gain over A 7.1-29x, B 3.7-8.3x, C 4.0-28x.
  - If the number of tokens counts, or if the format allows only one way to write a row: **B** (`libdeflate-033`). Gain over A 1.18-3.6x, C 0.99-3.5x.
- shape: runs of 5 values or more; size: rows of hundreds of values: **D** (`libjxl-063`). Gain over A 2.4-11x, B 1.62-3.0x, C 1.42-3.3x.
  - If the number of tokens counts, or if the format allows only one way to write a row:
    - Compiled for plain x86-64: **B** (`libdeflate-033`). Gain over A 1.46-4.1x, C 0.87-1.24x. Slower than C in "text-like: runs of 5 to 60, rows of 256: ns per value" (compiled for plain x86-64).
    - Compiled with AVX-512 allowed: **C** (`clickhouse-057`). Gain over A 1.67-4.0x, B 1.14-1.18x.
- shape: runs of 5 values or more; size: rows of tens of thousands of values: **C** (`clickhouse-057`). Gain over A 2.5-21x, B 1.61-5.5x, D 1.06-1.64x.
  - On a processor without AVX2: **B** (`libdeflate-033`). Gain over A 1.54-4.6x.
- use: the number of tokens counts (fewest tokens): **A**. Gain over B 1.00x, C 1.00x, D 1.00-8.5x.
- Anything else: **B** (`libdeflate-033`), the best over all measured cases without special needs. Gain over A 1.18-4.6x.

## Notes

- See the path `repeats-of-the-last-value-decoded` if the tokens are read back.
- D misses all runs that do not fill a whole group of 16. On data like text its list was several times longer.
- C reads 64 values at once and needs a plain loop for the rest of a row.
- Not exactly the same result: within a longer list of tokens in D; all lists give the same values again.

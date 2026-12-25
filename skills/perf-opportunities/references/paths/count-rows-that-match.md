# Count rows that match

Problem: Count the numbers of a column that are above a limit.

Search words: threshold, filter, branchless, popcount

## Versions

- **A**: the positions of the matching rows are put on a list, the length of the list is the answer
- **B** `duckdb-095`: the result of the comparison is added as 0 or 1 to a counter of 64 bits
- **C** `highway-073`: four counters side by side in plain code, the mask of the comparison is subtracted
- **D** `highway-073`: the mask is subtracted in lanes as wide as the numbers; narrow lanes are emptied before they can overflow. Needs AVX2.
- **E**: each comparison gives a mask of bits, whose set bits are counted. Needs AVX2.

## Go straight to

- size: numbers of 32 or 64 bits: **D** (`highway-073`). Gain over A 3.5-90x, B 0.92-3.5x, C 1.92-3.9x, E 1.14-1.64x.
  - On a processor without AVX2: **B** (`duckdb-095`). Gain over A 1.20-26x, C 0.88-1.17x. Slower than C in "4000000 rows of 32 bits, 99% match" (compiled for plain x86-64).
- size: numbers of 8 bits: **E**. Gain over A 22-252x, B 3.0-23x, C 4.2-12x, D 1.20-1.37x.
  - On a processor without AVX2: **C** (`highway-073`). Gain over A 3.4-20x, B 1.88-1.94x.
- Anything else: **B** (`duckdb-095`), the best over all measured cases without special needs. Gain over A 1.20-74x.

## Notes

- Lanes of 8 bits must be added to wider counters after at most 255 steps, lanes of 32 bits after 4 billion.
- Compiled for a processor with AVX2, the plain loop of B comes close to D for 32 and 64 bits.
- AVX2 compares whole numbers with a sign only: for numbers without a sign, flip the top bit of both sides first.

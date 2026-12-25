# Sum of whole numbers in floats

Problem: Add up floats that hold whole numbers; the largest possible sum of sizes stays below 2 to the power 24.

Search words: float to int, exact, order-independent, rounding

## Versions

- **A**: one sum, from the first to the last
- **B** `astcenc-104`: four sums, four numbers loaded at a time
- **C** `astcenc-104`: four sums, eight numbers loaded, added as two halves one after the other
- **D** `astcenc-042`: each number rounded to a whole one in the loop, four vectors of eight sums
- **E** `astcenc-042`: four vectors of eight sums, numbers whole already

## Go straight to

- size: about 16 numbers:
  - Compiled for plain x86-64: **A**. Gain over B 1.06x, C 1.06x, D 7.8x, E 1.87x.
  - Compiled with AVX-512 allowed: **C** (`astcenc-104`). Gain over A 1.12x, B 1.25x, D 1.87x, E 1.05x.
- size: 64 numbers or more: **E** (`astcenc-042`). Gain over A 3.0-24x, B 1.17-5.9x, C 1.17-5.9x, D 1.23-2.7x.
- Anything else: **E** (`astcenc-042`), the best over all measured cases without special needs. Gain over A 0.53-24x. Slower than A in "16 whole numbers, equal results" (compiled for plain x86-64).

## Notes

- See the path `sum-of-floats` if the numbers are not whole.
- Above 2 to the power 24 (32-bit floats) partial sums are rounded, and the versions give different results.
- Numbers that are not whole yet: D, which rounds them in the loop. The other versions then do not give the sum of the rounded numbers.

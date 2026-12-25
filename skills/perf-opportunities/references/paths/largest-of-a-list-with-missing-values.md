# Largest of a list with missing values

Problem: The largest number of a list of floats, where NaN stands for a missing value.

Search words: fmax, reduction

## Versions

- **A**: a comparison and a branch for each number, which NaN never takes
- **B**: the maximum function of the library for each number
- **C**: two tests for NaN as masks, 8 lanes. Needs AVX2.
- **D** `sleef-036`: the maximum instruction and one test, 8 lanes. Needs AVX2.
- **E** `sleef-036`: the maximum instruction with the best so far as second operand, which it returns for NaN; no test, 8 lanes. Needs AVX2.

## Go straight to

- size: any: **E** (`sleef-036`). Gain over A 11-14x, B 1.02-3.9x, C 1.32-2.1x, D 1.02-1.35x.
  - On a processor without AVX2: **B**. Gain over A 3.2-3.5x.

## Notes

- See the path `larger-of-two-with-missing-values` if two lists are compared pair by pair.
- See the path `smallest-number-beside-a-mark` if the numbers are whole and the mark is the smallest number.
- See the path `largest-number-of-a-list` if the list has no missing values.
- For a list of nothing but NaN the library (B) gives NaN, the others minus infinity.

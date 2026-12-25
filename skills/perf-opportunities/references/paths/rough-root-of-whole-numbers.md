# Rough root of whole numbers

Problem: Compute the root of a whole number, rounded down.

Search words: isqrt, newton, square root, nth root, cbrt

## Versions

- **A**: the root in 64 bits, converted
- **B**: the root in 32 bits, converted. Not exact.
- **C** `cmsisdsp-002`: the number is shifted until its top bits read a table of 16 roots. Not exact.
- **D** `cmsisdsp-002`: a table read by the top bits, then one Newton step in whole numbers. Not exact.
- **E** `ffx-019`: half of the bits of the number as a float plus a constant. Not exact.
- **F** `ffx-019`: the same with one Newton step. Not exact.

## Go straight to

- use: a list, each number for itself: **E** (`ffx-019`). Gain over A 1.27-2.3x, B 1.28-1.35x, C 1.21x, D 4.1-5.1x, F 1.44-1.49x.
  - If the result must be exact: **A**.
- use: each result is needed for the next: **C** (`cmsisdsp-002`). Gain over A 2.4-2.5x, B 1.81-1.88x, D 2.6-2.7x, E 1.46-1.49x, F 2.6x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `functions-from-small-tables` if e^-x is wanted.
- See the path `integer-square-root` if the result must be exact.
- See the path `square-root-of-64-bit-numbers` if the numbers have more than 32 bits and the result must be exact.
- The numbers have at most 31 bits.
- Not exactly the same result: within about a tenth of the root for C, a few percent for E, below a tenth of a percent for D and F; B can be one off for large numbers, and D gives 1 for 0.

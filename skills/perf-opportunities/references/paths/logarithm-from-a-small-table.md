# Logarithm from a small table

Problem: Compute a rough logarithm of numbers from 1 to 7 with 16 bits behind the point.

Search words: log2, bit scan, fixed point

## Versions

- **A**: the logarithm of the library in 64 bits
- **B**: the logarithm of the library in 32 bits. Not exact.
- **C** `libvips-033`: a table with 32 entries for each whole number, two entries are mixed. Not exact.
- **D**: the same table, the nearest entry is read. Not exact.
- **E** `x264-036`: the highest set bit gives the whole part, the next 7 bits read a table. Not exact.
- **F** `ffmpeg-128`: the bits of the number as a float are taken as its logarithm. Not exact.

## Go straight to

- use: a list, each number for itself: **F** (`ffmpeg-128`). Gain over A 18-49x, B 14-36x, C 3.0-8.1x, D 1.81-4.9x, E 4.1-8.6x.
  - If the result must be exact: **A**.
- use: each result is needed for the next: **D**. Gain over A 7.5x, B 6.7x, C 1.56-1.61x, E 1.67-1.79x, F 1.78x.
  - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `functions-from-small-tables` if e^-x is wanted.
- See the path `cost-in-bits-of-several-symbols` if the costs of several symbols are added up from their chances.
- See the path `pitch-in-octaves-to-a-frequency` for the other way, two to the power of a number.
- The tables of C and D cover only the numbers up to 7. E and F work for all numbers from 1 on; below 1 the logarithm is negative and needs numbers with a sign.
- Not exactly the same result: within a small error: largest in F, then D, E and C.

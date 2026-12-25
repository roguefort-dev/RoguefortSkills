# Corner of a transform

Problem: Transform a block of samples, keep the corner with the low frequencies, and measure the energy of the part that is dropped.

Search words: transpose, dct

## Versions

- **A**: all outputs computed, the result turned, then the corner cut out and the rest added up
- **B** `svtav1-126`: the rest is added up before the turn, and only the corner is turned
- **C** `svtav1-125`: only the outputs of the corner computed; the energy is that of the samples less that of the corner. Not exact.

## Go straight to

- size: any: **C** (`svtav1-125`). Gain over A 1.47-3.4x, B 1.29-3.3x.
  - If the result must be exact: **A**. Gain over B 0.88-0.99x. Slower than B in "16 x 16, noisy, 8 x 8 kept: ns per block" (compiled with AVX-512).

## Notes

- See the path `corner-of-a-transform-without-energy` if nobody needs the energy of the dropped part.
- The energy of the samples must be brought to the scale of the transform. Rounding makes the difference inexact, and it can fall below 0.
- Not exactly the same result: within a few percent of the energy for C; the corner is the same in all.

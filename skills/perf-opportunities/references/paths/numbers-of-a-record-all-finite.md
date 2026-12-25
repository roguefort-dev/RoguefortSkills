# Numbers of a record all finite

Problem: Test whether all floats of a small record (six numbers) are finite.

Search words: nan, isfinite, infinity, magnitude, exponent

## Versions

- **A**: one test after the other, joined with &&
- **B** `snes9x-006`: all six tests, joined with & and without a branch
- **C**: the six numbers are added up in 64 bits, and the sum is tested
- **D**: x - x is added up in 32 bits, and the sum is compared with zero
- **E** `eigen-125`: the largest exponent field of the bit patterns is tested once

## Go straight to

- size: any: **B** (`snes9x-006`). Gain over A 1.04-2.5x, C 0.91-1.53x, D 0.89-1.43x, E 0.89-4.9x. Slower than D in "1000 curves, all finite, counted, ns per curve" (compiled for plain x86-64), E in "100000 curves, 1 in 100 not, counted, ns per curve" (compiled with AVX-512).

## Notes

- A compiler that is told to assume finite numbers (fast-math) removes these tests.

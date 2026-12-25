# Smaller number of pairs with bad ones

Problem: Take the smaller number of each pair of floats; if one is NaN, take the other one.

Search words: fmin, blend

## Versions

- **A**: a chain of tests with an early return for each, as real jumps
- **B** `snes9x-006`: all three tests are computed and joined with bit operations into a mask, one pair at a time
- **C** `ffmpeg-136`: a < b ? a : b is one minimum instruction, then a select for the case that b is NaN, one pair at a time
- **D**: the chain of tests in a plain loop over arrays, which the compiler turns into lanes. Not if the pairs come one at a time and not from two arrays.
- **E** `snes9x-006`: tests joined with bit operations, in a plain loop over arrays. Not if the pairs come one at a time and not from two arrays.
- **F** `ffmpeg-136`: one minimum and one select, in a plain loop over arrays. Not if the pairs come one at a time and not from two arrays.
- **G**: the minimum function of the language, which has this rule for NaN, in a plain loop over arrays. Not if the pairs come one at a time and not from two arrays.

## Go straight to

- size: any: **G**. Gain over A 6.1-86x, B 3.9-7.0x, C 3.8-6.4x, D 0.95-1.15x, E 0.90-1.39x, F 0.95-1.15x. Slower than E in "1000000 pairs, 30% bad, nearly always left" (compiled with AVX-512).
  - If the pairs come one at a time and not from two arrays: **C** (`ffmpeg-136`). Gain over A 1.38-15x, B 0.99-1.36x.

## Notes

- The sign of a zero can differ when both are zero, and the bits of a NaN when both are NaN.
- Read what the function of the language does: some return NaN if one of the two is NaN.
- Look at the machine code: whether the chain of tests becomes jumps or lanes is a choice of the compiler. If it makes jumps, the time depends on the order of the numbers.

# Whole number block divided by steps

Problem: Divide the results of a transform in 16-bit whole numbers by a scale of 8 and by a step for each coefficient, with rounding.

Search words: quantize, dct, reciprocal, multiply-high, jpeg

## Versions

- **A**: a shift for the scale, then a division for each coefficient
- **B** `x264-055`: a shift for the scale, then half a step is added and the sum is multiplied by a 16-bit reciprocal
- **C** `x264-055` + `speexdsp-033`: no shift for the scale: the last shift after the multiplication is longer by it. Not exact.

## Go straight to

- size: any: **B** (`x264-055`). Gain over A 1.17-2.2x, C 0.90-0.97x.

## Notes

- See the path `block-scaled-changed-and-divided` if the transform works in floats.
- The reciprocal is exact only for a limited range: test every step in use with every value that can occur.
- All three were measured compiled with AVX2.
- Not exactly the same result: within one step: C rounds once instead of twice, so less than 1% of the results differ by one from A and B.

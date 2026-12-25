# Power of complex numbers in decibels

Problem: Turn an array of complex numbers into their power in decibels.

Search words: log10, spectrogram, magnitude, log2

## Versions

- **A**: one loop that calls the library's logarithm
- **B**: one loop with a short polynomial for the logarithm. Not exact.
- **C** `volk-058`: four passes over the whole array: squares, scale, logarithm by a polynomial, scale. Not exact.
- **D** `volk-058`: the same four passes on blocks of 4,096 numbers. Not exact.

## Go straight to

- size: any: **B**. Gain over A 4.8-14x, C 0.92-1.31x, D 0.91-1.30x.
  - If the result must be exact: **A**.

## Notes

- The polynomial gives wrong answers for zero, for numbers near zero that have lost digits (denormals), for infinity and for "not a number". Add a small constant to the power or test for them.
- Not exactly the same result: within 0.003 dB.

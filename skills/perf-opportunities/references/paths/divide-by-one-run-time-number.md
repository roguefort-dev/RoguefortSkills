# Divide by one run time number

Problem: Divide many sums by one number that is only known at run time, with rounding to the nearest: the average of blocks of pixels.

Search words: multiply-high, magic number, reciprocal, box filter

## Versions

- **A**: a whole-number division for each sum
- **B** `jpegturbo-041`: times 2^24 / d, rounded up, in 32 bits, then a shift by 24. Not if the divisor is 1 or above 255, or a sum can be above 255 times the divisor.
- **C** `mgba-157`: times 2^32 / d in 64 bits, then a shift by 32
- **D** `mimalloc-028`: times 2^64 / d in 128 bits, the upper half is the result
- **E** `jpegturbo-041`: factor, correction and shift come from a small recipe for the divisor; all in 32 bits. Not if the divisor is 1 or above 255, or a sum can be above 255 times the divisor.
- **F** `liquiddsp-036`: turned into a float, times 1 / d, plus a small number, cut to a whole number. Not if the divisor is 1 or above 255, or a sum can be above 255 times the divisor.
- **G** `highway-048`: turned into a float, divided by d as a float, cut to a whole number. Not if the divisor is 1 or above 255, or a sum can be above 255 times the divisor.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`liquiddsp-036`). Gain over A 8.9-9.1x, B 1.16-1.18x, C 2.0-2.1x, D 3.5-3.6x, E 1.23-1.25x, G 1.20-1.21x.
    - If the divisor is 1 or above 255, or a sum can be above 255 times the divisor: **C** (`mgba-157`). Gain over A 4.4x, D 1.74-1.75x.
  - Compiled with AVX-512 allowed: **E** (`jpegturbo-041`). Gain over A 23-32x, B 0.99-1.01x, C 2.1-2.7x, D 9.8-11x, F 1.26-1.49x, G 1.56-2.0x.
    - If the divisor is 1 or above 255, or a sum can be above 255 times the divisor: **C** (`mgba-157`). Gain over A 11-12x, D 4.0-4.7x.

## Notes

- See the path `quantise-by-one-run-time-step` if signed 16-bit numbers are divided.
- See the path `quotients-rounded-down` if the numbers have a sign and are rounded down.
- See the path `weights-from-average-differences` if the averages are only used to look up a weight.
- See the path `quotients-of-64-bit-numbers` if the numbers have 64 bits.
- See the path `quotients-of-numbers-in-their-full-range` if the numbers may have any value of 32 bits and the remainder is dropped.
- All versions were tested for every divisor from 2 to 255 and every sum up to 255 times the divisor.
- C is right while the sum plus half the divisor, times the divisor, stays below 2^32. D is right for all 32-bit sums and divisors from 2 on; for divisor 1 its factor does not fit in 64 bits.

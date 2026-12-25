# Sizes of complex numbers

Problem: The sizes of many complex numbers, without squares that leave the number range.

Search words: hypot, magnitude

## Versions

- **A**: a call of hypot for each number
- **B**: both parts divided by the larger one, a square root for each number
- **C** `opus-030`: a plain sum of squares and a square root, the largest value checked at the end; the safe way only if the check fails

## Go straight to

- use: values of ordinary size: **C** (`opus-030`). Gain over A 2.6-8.8x, B 1.82-5.9x.
- use: very large values are common; size: a few numbers: **A**. Gain over B 2.0-2.7x, C 1.22-1.31x.
- use: very large values are common; size: about 1,000 numbers or more: **B**. Gain over A 1.45-1.46x, C 1.61-1.82x.
- Anything else: **C** (`opus-030`), the best over all measured cases without special needs. Gain over A 0.76-8.8x. Slower than A in "4 complex sizes added, one of 1e200" (compiled for plain x86-64).

## Notes

- See the path `length-of-long-vector` if one length of the whole vector is wanted.
- C checks only the largest value. If each small size counts, check the smallest one as well.
- If a part is infinite, B gives NaN.
- Not exactly the same result: within a billionth of the sum of all sizes; in C a very small number beside ordinary ones can lose its digits or become 0.

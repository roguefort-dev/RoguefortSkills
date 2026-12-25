# Fractions added and multiplied

Problem: Add or multiply two fractions in lowest terms; the result is again in lowest terms.

Search words: rational, gcd, reduce

## Versions

- **A**: long products, then both parts are divided by their common divisor, found by remainders
- **B** `ffmpeg-118`: the same, with the common divisor found by shifts and subtractions
- **C** `cpython-095`: common factors are divided out before the products are formed
- **D** `cpython-095` + `ffmpeg-118`: the same, with the common divisor found by shifts and subtractions
- **E**: a sum of many terms is kept unreduced and divided once at the end. Not if each partial sum must be in lowest terms.

## Go straight to

- size: parts of about 12 bits: **A**. Gain over B 0.94-0.97x, C 0.83-1.33x, D 0.82-1.29x. Slower than C in "sum, 12 bits, no common factors" (compiled for plain x86-64), D in "sum, 12 bits, no common factors" (compiled for plain x86-64).
- size: parts of about 60 bits: **D** (`cpython-095` + `ffmpeg-118`). Gain over A 1.55-2.3x, B 1.52-2.3x, C 1.07-1.18x.
- size: parts of hundreds of bits: **C** (`cpython-095`). Gain over A 1.28-2.8x, B 1.27-2.8x, D 0.99-1.01x.
- use: a sum of hundreds of fractions: **E**. Gain over A 8.5-9.2x, B 8.5-9.1x, C 1.62-1.68x, D 1.61-1.66x.
  - If each partial sum must be in lowest terms: **C** (`cpython-095`). Gain over A 5.2-5.5x, B 5.2-5.4x, D 0.99x.
- Anything else: **C** (`cpython-095`), the best over all measured cases without special needs. Gain over A 0.75-5.5x. Slower than A in "product, 12 bits, some common factors" (compiled for plain x86-64).

## Notes

- Only positive numbers were tested. The parts are numbers of any length; with fixed words the products of A and B overflow first.
- For parts longer than one word all versions found the common divisor by shifts, so there A equals B and C equals D.

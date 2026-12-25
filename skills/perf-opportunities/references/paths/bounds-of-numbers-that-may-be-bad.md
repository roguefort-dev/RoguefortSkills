# Bounds of numbers that may be bad

Problem: Find the smallest and largest of many floats and say whether one of them is NaN or infinite.

Search words: isnan, min/max, validation

## Versions

- **A**: each number is tested, then compared
- **B** `skia-060`: a product with 0 runs along, one number at a time; it stays 0 only if all numbers are finite
- **C** `skia-060`: the same in 8 lanes
- **D** `sqlite-125`: in 8 lanes the exponent bits get one added, so that a full exponent reaches the top bit; the results are joined with OR
- **E** `opus-030`: the sum is made in 8 lanes; only if it is not finite is every number tested
- **F**: a first loop tests all numbers and stops at a bad one, a second one finds the bounds in 8 lanes

## Go straight to

- size: about 8 numbers: **B** (`skia-060`). Gain over A 1.17-1.31x, C 1.01-1.42x, D 1.07-1.48x, E 1.28-1.97x, F 1.02-1.96x.
- size: a hundred or more; hits: none is bad, or the bad one stands far back:
  - Compiled for plain x86-64: **C** (`skia-060`). Gain over A 3.3-6.4x, B 3.0-8.0x, D 1.54-1.73x, E 1.00-7.4x, F 2.5-4.1x.
  - Compiled with AVX-512 allowed: **D** (`sqlite-125`). Gain over A 1.98-9.9x, B 1.80-12x, C 0.86-1.48x, E 0.87-11x, F 1.81-6.1x. Slower than C in "100 numbers, none bad, ns per number" (compiled with AVX-512), E in "100 numbers, none bad, ns per number" (compiled with AVX-512).
- size: a hundred or more; hits: a bad one stands near the start: **F**. Gain over A 1.22-2.0x, B 8.1-24x, C 2.2-3.2x, D 1.88-4.7x, E 3.1-5.0x.
- Anything else: **C** (`skia-060`), the best over all measured cases without special needs. Gain over A 0.38-6.7x. Slower than A in "100 numbers, bad one near the start, ns per number" (compiled with AVX-512).

## Notes

- The product and the sum are wrong if the compiler may assume that there is no NaN (fast-math).
- The bounds mean nothing once a bad number was found.
- An empty list needs an answer of its own.
- Not exactly the same result: within the sign of zero: 0 and -0 may be exchanged.

# Sum of 4 to 200 terms

Problem: Add 4 to 200 terms, each worked out by itself (a product, or a root).

Search words: pairwise, accumulator, reduction

## Versions

- **A**: one after the other
- **B** `rayon-027`: all terms first, then neighbours added in pairs, then pairs of pairs
- **C** `redis-116`: four sums, joined at the end
- **D** `liquiddsp-058`: four vectors of eight sums, one vector below 32 terms, one after the other below 8
- **E** `eigen-005`: halves down to 16 terms, these in eight sums

## Go straight to

- size: up to about 12 terms; shape: cheap terms (a product); use: sums do not wait for each other: **A**. Gain over B 0.98-8.5x, C 0.88-1.65x, D 0.88-2.1x, E 0.88-1.45x. Slower than C in "12 products, number known, independent sums" (compiled for plain x86-64), D in "12 products, number known, independent sums" (compiled for plain x86-64), E in "12 products, number known, independent sums" (compiled for plain x86-64).
- size: up to about 12 terms; shape: cheap terms; use: a sum goes into the next one: **C** (`redis-116`). Gain over A 0.94-1.52x, B 0.87-3.8x, D 0.94-1.19x, E 0.94-1.18x. Slower than B in "12 products, number known, each sum waits for the last" (compiled with AVX-512).
- size: 50 to 200 terms, number known only at run time; shape: cheap terms: **C** (`redis-116`). Gain over A 1.14-2.4x, B 1.00-3.6x, D 1.00-2.1x, E 1.53-1.82x.
- size: 50 to 200 terms, number known to the compiler; shape: cheap terms:
  - Compiled for plain x86-64: **C** (`redis-116`). Gain over A 2.3-4.4x, B 0.71-2.3x, D 1.37-2.5x, E 1.76-4.5x. Slower than B in "200 products, number known, each sum waits for the last" (compiled for plain x86-64).
  - Compiled with AVX-512 allowed: **B** (`rayon-027`). Gain over A 1.70-6.1x, C 1.13-1.81x, D 1.32-2.4x, E 2.5-4.8x.
- size: up to about 12 terms; shape: costly terms (a root): **C** (`redis-116`). Gain over A 1.06-1.37x, B 1.61-6.5x, D 0.83-1.40x, E 1.06-1.38x. Slower than D in "12 roots, independent sums" (compiled for plain x86-64).
- size: 50 to 200 terms; shape: costly terms (a root): **B** (`rayon-027`). Gain over A 1.01-2.2x, C 1.00-2.2x, D 0.87-1.69x, E 1.07-2.4x. Slower than D in "200 roots, independent sums" (compiled for plain x86-64).
- Anything else: **C** (`redis-116`), the best over all measured cases without special needs. Gain over A 0.61-4.6x. Slower than A in "12 products, number known, independent sums" (compiled with AVX-512).

## Notes

- See the path `sum-of-floats` if the terms are a list in memory, or many more.
- Not exactly the same result: within rounding: the order of the additions differs; the error of B to E is about the same or smaller.

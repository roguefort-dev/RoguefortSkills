# Random number below a bound

Problem: Draw a random whole number below a bound of up to 32 bits.

Search words: rejection sampling, lemire, modulo, multiply-shift, bias

## Versions

- **A**: as many random bits as the bound needs; a result that is too large is drawn again
- **B**: the remainder of a division; numbers above the last whole multiple of the bound are drawn again, and that limit is a second division
- **C** `abseil-066`: the upper half of the product of a random word and the bound; only if the lower half is smaller than the bound, the limit is worked out and tested
- **D** `abseil-066`: the same, but a bound that is a power of two just takes the low bits
- **E**: the upper half of the product, without any test. Not if every number must come equally often.
- **F** `rayon-022`: random bits as many as the bound needs; if the result is too large, the bound is subtracted once. Not if every number must come equally often.

## Go straight to

- shape: bounds far below 2^32 that are not powers of two: **E**. Gain over A 2.3-31x, B 1.47-13x, C 1.03-5.1x, D 1.05-5.6x, F 1.13-4.8x.
  - If every number must come equally often: **D** (`abseil-066`). Gain over A 2.1-5.9x, B 1.37-2.5x, C 0.92-1.24x.
- shape: bounds of any magnitude: **E**. Gain over A 2.6-15x, B 1.60-13x, C 1.23-6.7x, D 1.51-7.6x, F 1.15-3.7x.
  - If every number must come equally often: **C** (`abseil-066`). Gain over A 2.1-2.3x, B 1.02-1.99x, D 1.04-1.23x.
- shape: powers of two: **E**. Gain over A 0.97-4.3x, B 1.49-13x, C 1.03-5.1x, D 0.93-4.5x, F 1.13-1.68x. For a power of two the versions without a second draw are exactly even as well.
  - If every number must come equally often: **A**. Gain over B 1.52-3.1x, C 0.94-1.36x, D 0.95-1.11x.
- shape: bounds of the same magnitude as 2^32: **E**. Gain over A 2.7-17x, B 3.3-25x, C 3.6-28x, D 3.7-29x, F 1.13-4.2x. Here the product without a test gives some numbers clearly more often than others: take it only where that does no harm.
  - If every number must come equally often: **A**. Gain over B 1.11-1.44x, C 1.27-1.62x, D 1.36-1.71x.
- Anything else: **D** (`abseil-066`), the best over all measured cases without special needs. Gain over A 0.59-5.9x. Slower than A in "cheap generator; bound 3 billion, always" (compiled with AVX-512).

## Notes

- See the path `letters-drawn-from-an-alphabet` if random letters are wanted from a costly generator.
- See the path `numbers-below-a-bound-from-a-byte-stream` if the random bytes come as a stream from a hash or a cipher.
- See the path `random-numbers-below-a-limit` if an array is filled with numbers below one limit of at most 16 bits.
- No version works for the bound 0; test it before.
- The product without a test is uneven by about the bound divided by 2^32: nothing to notice for a small bound, much for a large one. The single subtraction makes some numbers up to twice as likely for any bound that is not a power of two.
- The largest gains come from many draws in one loop with a cheap generator that only counts and mixes: the versions without a loop of their own then become vectors. For a draw here and there the gain is that of the plain build.
- Not exactly the same result: within the numbers themselves; some versions give some numbers more often than others.

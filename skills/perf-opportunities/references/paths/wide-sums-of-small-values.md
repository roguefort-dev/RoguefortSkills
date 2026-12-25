# Wide sums of small values

Problem: Compute with an array of 128-bit numbers of which most would fit into 64 bits.

Search words: decimal, uint128, narrow, overflow check, multiplication

## Versions

- **A**: every value is computed in 128 bits
- **B** `sqlite-121`: each value is tested; if it fits, the instruction for 64 bits does the work
- **C** `polars-056`: the values of a block of 256 are joined with OR; if none of them is large, the whole block is computed in 64 bits, or in 32 where that is enough

## Go straight to

- use: a constant is added, and the high and the low halves lie in two arrays; size: millions; hits: at most 1 value in 10,000 is large: **C** (`polars-056`). Gain over A 1.09-1.22x.
- use: a constant is added; shape: one array of 128-bit values, or halves apart with a smaller array or more large values: **A**. Gain over B 1.49-3.1x, C 0.88-2.4x. Slower than C in "2,000,000 numbers of 128 bits, add constant, halves apart, one large in 100" (compiled with AVX-512).
- use: multiplication without a test for overflow; hits: at most 1 value in 10,000 is large:
  - Compiled for plain x86-64: **A**. Gain over B 1.06-1.13x, C 1.46-1.60x.
  - Compiled with AVX-512 allowed: **C** (`polars-056`). Gain over A 1.11-1.24x, B 1.18-1.25x.
- use: multiplication without a test for overflow; hits: 1 value in 100 is large, or all are: **A**. Gain over B 1.02-1.35x, C 1.31-1.87x.
- use: multiplication that has to notice overflow; hits: at most 1 value in 10,000 is large:
  - Compiled for plain x86-64: **B** (`sqlite-121`). Gain over A 1.68-1.75x, C 1.22-1.34x.
  - Compiled with AVX-512 allowed: **C** (`polars-056`). Gain over A 2.0-2.4x, B 1.24-1.46x.
- use: multiplication that has to notice overflow; hits: 1 value in 100 is large: **B** (`sqlite-121`). Gain over A 1.50-1.71x, C 2.2-2.6x.
- use: multiplication that has to notice overflow; hits: all values are large: **A**. Gain over B 0.98-1.18x, C 1.38-1.60x.
- use: division; hits: at most 1 value in 10,000 is large: **C** (`polars-056`). Gain over A 2.3-5.1x, B 0.85-1.14x. Slower than B in "1,000 numbers of 128 bits, divide, one large in 10,000" (compiled for plain x86-64).
- use: division; hits: 1 value in 100 is large: **B** (`sqlite-121`). Gain over A 2.3-5.4x, C 2.2-5.3x.
- use: division; hits: all values are large: **A**. Gain over B 1.09-1.13x, C 1.04-1.07x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `multiply-column-saturating` if the numbers have 64 bits and the product stops at the limit.
- See the path `products-that-may-not-fit` if single products of 64-bit numbers are tested.
- The result of an addition must fit too: the constant was below 2^62.
- A single large value sends its whole block of 256 the slow way.

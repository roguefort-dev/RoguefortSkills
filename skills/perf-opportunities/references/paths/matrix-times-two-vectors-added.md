# Matrix times two vectors added

Problem: Multiply one 4 x 4 matrix with two vectors and add the two results.

Search words: matrix multiply

## Versions

- **A**: two products of matrix and vector, then the sum
- **B** `skia-072`: the vectors added first, then one product

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`skia-072`). Gain over A 1.18-1.23x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.18-1.23x.

## Notes

- See the path `constants-along-a-chain-of-steps` for scales and offsets of single numbers.
- Not exactly the same result: within rounding; more digits differ where the two vectors nearly cancel.

# Formula with products of three numbers

Problem: Compute a*a + b*b + c*c + a*b + a*c + b*c for 32-bit floats.

Search words: fma, multiply-add

## Versions

- **A**: six products as they are written
- **B** `duckstation-299`: factored: a * (a + t) + b * t + c * c with t = b + c
- **C**: half of the sum of the squares of a + b, a + c and b + c
- **D** `flycast-157`: as written, each product and sum as one fused step. Not if the processor has no fused multiply-add.
- **E** `duckstation-299` + `flycast-157`: the factored form with fused steps. Not if the processor has no fused multiply-add.

## Go straight to

- use: a list, each item for itself: **B** (`duckstation-299`). Gain over A 1.01-1.34x, C 0.91-1.17x, D 0.88-0.99x, E 0.87-0.99x. Slower than D in "six products, 1000 items" (compiled with AVX-512), E in "six products, 1000 items" (compiled with AVX-512).
- use: each result is an input of the next:
  - Compiled for plain x86-64: **B** (`duckstation-299`). Gain over A 1.41x, C 1.21x.
  - Compiled with AVX-512 allowed: **E** (`duckstation-299` + `flycast-157`). Gain over A 2.1x, B 1.51x, C 1.83x, D 2.6x.
    - If the processor has no fused multiply-add: **B** (`duckstation-299`). Gain over A 1.40x, C 1.21x.
- Anything else: **B** (`duckstation-299`), the best over all measured cases without special needs. Gain over A 1.01-1.41x.

## Notes

- See the path `products-with-a-common-factor` if all products share one factor.
- See the path `constants-along-a-chain-of-steps` if the factors are constants of a chain of steps.
- C can overflow earlier than the others. Very large inputs give infinity in all.
- Not exactly the same result: within rounding.

# Products with a common factor

Problem: Compute g*x1 + g*x2 + ... for 2, 4 or 8 terms, with another g for each item.

Search words: fma, dot product, matrix vector, rounding

## Versions

- **A**: a product for each term
- **B** `duckstation-299`: the terms are added first, then multiplied once
- **C** `flycast-157`: a fused step for each term. Not if the processor has no fused multiply-add.

## Go straight to

- size: 2 terms: **A**. Gain over B 1.02-1.20x, C 1.07x.
- size: 4 to 8 terms: **B** (`duckstation-299`). Gain over A 1.00-1.62x, C 1.11-1.17x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `formula-with-products-of-three-numbers` if the products share their factors only in pairs.
- The sum of the terms can overflow where the single products do not.
- Not exactly the same result: within rounding.

# Few items of a matrix product

Problem: Read some items of the product of two square matrices.

Search words: matrix multiply, dot product

## Versions

- **A**: the whole product is formed, then the items are read
- **B** `eigen-027`: only the items that are read are formed, each as the sum over one row and one column

## Go straight to

- size: matrices of about 8 x 8; rate: up to half of the items are read: **B** (`eigen-027`). Gain over A 1.00-2.7x.
- size: matrices of 64 x 64 or more; rate: a sixteenth of the items or fewer, such as the diagonal: **B** (`eigen-027`). Gain over A 1.39-59x.
- rate: a quarter of the items or more; size: 64 x 64 or more, or all items of a small one: **A**. Gain over B 1.17-15x.
- Anything else: **B** (`eigen-027`), the best over all measured cases without special needs. Gain over A 0.07-59x. Slower than A in "product 400 x 400, 160000 items read" (compiled with AVX-512).

## Notes

- See the path `matrices-with-structure` if equations are solved.
- Not exactly the same result: within rounding.

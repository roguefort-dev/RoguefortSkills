# Solve inside a chain of products

Problem: Compute s * inverse(r) * w, where s and r are small square matrices, r is a triangle and w may be wide.

Search words: triangular, matrix multiply, associativity, blocking

## Versions

- **A**: as written: the triangle is solved with all columns of w, then s times the result
- **B** `eigen-015`: the triangle is solved with s first, then one product with the wide w

## Go straight to

- size: w has hundreds of columns or more: **B** (`eigen-015`). Gain over A 1.31-3.3x.
- size: w has up to about 64 columns: **A**. Gain over B 0.91-5.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `difference-of-a-matrix-and-a-product` if a product is subtracted from a matrix.
- No version tests whether the triangle has a zero on its diagonal.
- Not exactly the same result: within rounding, which grows if the triangle is nearly singular.

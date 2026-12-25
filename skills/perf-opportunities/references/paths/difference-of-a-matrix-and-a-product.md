# Difference of a matrix and a product

Problem: Compute a matrix minus the product of two others.

Search words: matrix multiply, gemm, schur

## Versions

- **A**: the product goes to a new temporary matrix, then the subtraction
- **B**: the same, the temporary matrix is kept between calls
- **C** `eigen-025`: the first matrix is copied to the result, and the kernel of the product subtracts from it
- **D** `eigen-025`: the result is the first matrix itself: the kernel subtracts from it, nothing is copied

## Go straight to

- shape: the result is another matrix: **C** (`eigen-025`). Gain over A 1.03-1.70x, B 1.00-1.08x.
- shape: the result replaces the first matrix: **D** (`eigen-025`). Gain over B 1.00-1.95x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.01-1.57x.

## Notes

- See the path `solve-inside-a-chain-of-products` if a chain of products contains the inverse of a matrix.
- See the path `updates-that-only-one-column-needs` if each update is made from the current state of one column.
- The result must not overlap one of the two factors.
- The gain is large only for small matrices; from about 200 rows on the product itself takes nearly all the time.
- Not exactly the same result: within rounding.

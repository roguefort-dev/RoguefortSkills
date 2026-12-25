# Kronecker product times a vector

Problem: Multiply the Kronecker product of two square matrices by a vector.

Search words: matrix multiply, tensor, transpose, vec trick

## Versions

- **A**: the whole matrix is built, then multiplied
- **B**: the whole matrix is kept from before and multiplied. Takes more memory. Not if the two matrices change with each product.
- **C** `eigen-018`: the vector is read as a small matrix and multiplied by one factor, then by the other

## Go straight to

- size: factors of up to 4 x 4: **B**. Gain over A 2.5-8.9x, C 1.17-2.2x.
  - If memory is tight: **C** (`eigen-018`). Gain over A 1.24-5.8x.
- size: factors of 8 x 8 or more: **C** (`eigen-018`). Gain over A 30-463x, B 2.2-24x.
- Anything else: **C** (`eigen-018`), the best over all measured cases without special needs. Gain over A 1.24-463x.

## Notes

- See the path `matrices-with-structure` if equations are solved.
- Not exactly the same result: within rounding.

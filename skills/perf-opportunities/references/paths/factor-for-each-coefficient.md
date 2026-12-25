# Factor for each coefficient

Problem: Multiply each coefficient of a block with a factor from a table by its position, when many coefficients are zero.

Search words: nonzero, dequantize, quantization, sparse

## Versions

- **A**: the factor is read first, then a test for zero skips the product
- **B** `sqlite-046`: the test for zero comes first, the factor is read only for the others
- **C**: no test; every number is multiplied

## Go straight to

- rate: about 2% of the numbers are not zero: **C**. Gain over A 1.39-1.71x, B 1.35-1.39x.
- rate: 20% or more are not zero: **C**. Gain over A 2.6-5.2x, B 2.4-5.0x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 1.39-5.2x.

## Notes

- See the path `inverse-transform-of-few-numbers` for the transform that follows.
- Do not add a test for zero where the work behind it is one table read and one product.

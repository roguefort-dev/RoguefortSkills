# Dot product with twice the digits

Problem: Add up the products of two lists of 64-bit floats as if with twice the digits, and round only at the end.

## Versions

- **A**: four lanes; the rounding error of each product comes from halves of the factors, that of each sum from additions. Needs AVX2.
- **B** `eigen-065`: the rounding error of each product comes from one fused step. Not if the processor has no fused multiply-add. Needs AVX2.

## Go straight to

- size: any: **B** (`eigen-065`). Gain over A 2.0-2.1x.
  - If the processor has no fused multiply-add: **A**.

## Notes

- See the path `product-with-its-rounding-error` if each product needs its own error.
- Halves that are cut by a mask on the bits are faster than A, but some errors of products come out wrong, and the sum of a million products was off by about one unit in the last place.
- A plain sum is still faster, but its last digits are wrong. Keep it where that does no harm.
- The error grows if large terms cancel each other. Test with your own data.
- Not exactly the same result: within one unit in the last place.

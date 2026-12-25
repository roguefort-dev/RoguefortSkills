# Recursive filter in fixed point

Problem: Run a recursive filter with 32-bit fixed-point numbers, in which each output needs the one before.

Search words: iir, biquad, multiply-high, fixed point

## Versions

- **A**: each product of 32 by 16 bits is put together from two products of 16-bit halves
- **B** `opus-117`: each product is one wide multiplication (32 by 32 to 64 bits) and a shift

## Go straight to

- size: any: **B** (`opus-117`). Gain over A 2.2x.

## Notes

- Look at the rounding: put together from halves, a product can differ in the last bit if the lower half is cut off in another place.

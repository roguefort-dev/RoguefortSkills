# Power with an exact product

Problem: Raise one number to many powers in 32-bit floats, as 2 to the power of (y times log2 x).

Search words: exp2, powf, precision, double

## Versions

- **A**: the function powf of the library for each value
- **B**: the product is rounded to 32 bits, then the power of two. Not if an error of tens of units in the last place is too large. Not exact.
- **C** `eigen-065`: the rounding error of the product is worked out as well and corrects the result. Not exact.
- **D** `highway-054`: the product is made in 64 bits, the rest in 32. Not exact.

## Go straight to

- size: any: **B**. Gain over A 8.6-62x, C 0.62-1.75x, D 1.53-4.3x. Slower than C in "results near 1, 8192 items" (compiled with AVX-512).
  - If an error of tens of units in the last place is too large:
    - Compiled for plain x86-64: **D** (`highway-054`). Gain over A 5.6-9.4x, C 1.10-1.14x.
      - If the result must be exact: **A**.
    - Compiled with AVX-512 allowed: **C** (`eigen-065`). Gain over A 26-51x, D 1.86-7.0x.
      - If the result must be exact: **A**.

## Notes

- Without a fused multiply-add the error of the product (`eigen-065`) takes several steps more.
- B, C and D hold only while the result is a normal number (checked from 2^-120 to 2^120): test the range first.
- Not exactly the same result: within the error of each version: B can be off by tens of units in the last place, C and D by a few, A by less than one.

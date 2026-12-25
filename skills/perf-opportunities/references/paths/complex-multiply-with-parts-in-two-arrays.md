# Complex multiply with parts in two arrays

Problem: Multiply two arrays of complex numbers whose real and imaginary parts stand in arrays of their own.

Search words: soa, planar

## Versions

- **A**: a loop over blocks of four numbers, compiled for 128-bit registers
- **B** `duckstation-190`: the same source with the width as a constant, set to eight and compiled for AVX2. Needs AVX2.

## Go straight to

- size: any (fewest ns): **B** (`duckstation-190`). Gain over A 0.85-1.67x. Slower than A in "32,768 complex numbers, real and imaginary parts in arrays of their own" (compiled for plain x86-64).
  - On a processor without AVX2: **A**.

## Notes

- See the path `complex-array-multiply` if the two parts of a number stand side by side.
- See the path `sum-of-complex-products-with-parts-apart` if the products are added up.
- The rest that does not fill a block needs the plain form.

# Product with its rounding error

Problem: Find the exact rounding error of each product of two 64-bit floats, so that product and error together are exact.

Search words: fma, fused multiply-add, dot product, two product

## Versions

- **A**: both factors are cut in halves by a product with 2^27 + 1; the error is put together from four products of halves
- **B**: the factors are taken apart and multiplied as whole numbers with 128 bits. Not if a factor can be zero or smaller than the smallest normal number.
- **C**: as A, four at once. Needs AVX2.
- **D** `eigen-065`: one fused step: a * b - p without rounding in between; the function is compiled for the instruction. Not if the processor has no fused multiply-add.
- **E** `eigen-065`: the same, written for four at once. Not if the processor has no fused multiply-add. Needs AVX2.

## Go straight to

- size: any: **D** (`eigen-065`). Gain over A 1.03-4.4x, B 3.2-12x, C 1.12-2.2x, E 0.95-1.03x.
  - If the processor has no fused multiply-add: **C**. Gain over A 0.91-2.0x, B 2.8-5.5x.
    - On a processor without AVX2: **A**. Gain over B 2.6-2.7x.

## Notes

- See the path `dot-product-with-twice-the-digits` if the products and their errors are added up.
- Do not cut the halves with a mask on the bits, although that is faster than A. One half then has 27 bits, the product of two such halves can need one bit more than a float has, and the error came out wrong for about one product in eight.
- The product must not overflow, and it must not be so small that its error is no normal number. A and C also overflow for factors near the end of the range, because of the product that cuts the halves.
- A compiler that may reorder floats deletes the error.
- Do not write the fused step of the language in a build that was not told that the processor has the instruction: it becomes a call of the library for each product, slower than A.
- D is as fast as E only where the compiler turns its loop into vectors, as it did here.

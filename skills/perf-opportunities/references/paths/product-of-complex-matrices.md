# Product of complex matrices

Problem: Multiply two square matrices of complex numbers in 64-bit floats.

Search words: zgemm, complex multiply, gemm, micro-kernel

## Versions

- **A**: four products of real matrices
- **B** `openblas-003`: three real products; the sums of real and imaginary parts are made first, in matrices of their own. Not if small imaginary parts must keep all their digits.
- **C** `openblas-003`: three real products; the sums are made while the blocks are packed, and each product is added to both results at once. Not if small imaginary parts must keep all their digits.
- **D** `volk-022` + `liquiddsp-062`: one product on pairs (real, imaginary): each row is multiplied by the real and by the imaginary part into two sums, which are joined after the loop. Needs a storage order of its own.

## Go straight to

- size: 8 to 16 rows: **D** (`volk-022` + `liquiddsp-062`). Gain over A 1.26-2.0x, B 1.07-1.94x, C 1.00-1.62x.
  - If the storage order is given: **C** (`openblas-003`). Gain over A 1.23-1.27x, B 1.07-1.19x.
    - If small imaginary parts must keep all their digits: **A**.
- size: 32 rows or more: **C** (`openblas-003`). Gain over A 1.23-1.31x, B 0.99-1.08x, D 1.08-1.36x.
  - If small imaginary parts must keep all their digits: **A**. Gain over D 0.88-1.04x. Slower than D in "32 x 32" (compiled for plain x86-64).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `multiply-large-matrices` if the numbers are real.
- See the path `complex-array-multiply` if arrays are multiplied number by number.
- See the path `sum-of-complex-products` if one sum of products of two lists is wanted.
- See the path `multiply-small-matrices` if the numbers are real.
- Three products find the imaginary part as a difference of larger numbers. If it is much smaller than the real part, it loses digits.
- The time to change between pairs and two matrices is not measured: with stored pairs the product on pairs needs no change, with two matrices the others need none.
- With infinity, or with numbers close to the largest float, three products can give NaN or infinity where four give a number.
- Not exactly the same result: within rounding.

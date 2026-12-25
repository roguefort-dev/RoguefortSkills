# Sum of complex products

Problem: Add up the products of two lists of complex numbers that are stored as pairs (real, imaginary) of 32-bit floats.

Search words: complex multiply, dot product, fma, interleave

## Versions

- **A**: one by one: each product is formed and added to the sum
- **B** `volk-022`: a vector at a time: the parts of one number are doubled, the other is swapped, then an instruction or a sign change that subtracts and adds in turn; one running vector
- **C** `volk-022`: the same with four running vectors
- **D** `volk-023`: as B, with the second product fused with that step. Needs AVX2.
- **E** `volk-023`: the same with four running vectors. Needs AVX2.
- **F** `liquiddsp-062`: the products with the real and with the imaginary part go into two sums, which are joined after the loop; one pair of vectors
- **G** `liquiddsp-062`: the same with four pairs of vectors
- **H** `liquiddsp-061` + `liquiddsp-062`: the same with four pairs, and the parts of one list are doubled beforehand. Needs a storage order of its own.
- **I** `liquiddsp-061` + `volk-022`: as C, with the parts of one list doubled beforehand. Needs a storage order of its own.

## Go straight to

- size: about 16 numbers:
  - Compiled for plain x86-64: **B** (`volk-022`). Gain over A 1.93x, C 1.06x, F 1.06x, G 1.39x, H 1.37x, I 1.13x.
  - Compiled with AVX-512 allowed: **C** (`volk-022`). Gain over A 1.73x, B 1.04x, D 1.15x, E 0.96x, F 1.07x, G 1.10x, H 1.08x, I 0.93x.
- size: 128 numbers or more:
  - Compiled for plain x86-64: **F** (`liquiddsp-062`). Gain over A 3.1-3.8x, B 1.18-1.33x, C 1.20-1.32x, G 1.29-1.44x, H 1.04-1.23x, I 1.02-1.24x.
  - Compiled with AVX-512 allowed: **G** (`liquiddsp-062`). Gain over A 4.8-9.0x, B 1.21-2.3x, C 0.96-1.80x, D 1.21-2.3x, E 0.96-1.60x, F 1.47-3.0x, H 1.01-2.3x, I 1.04-2.3x.
- Anything else: **G** (`liquiddsp-062`), the best over all measured cases without special needs. Gain over A 1.38-9.0x.

## Notes

- See the path `sum-of-complex-products-with-parts-apart` if real and imaginary parts stand in lists of their own.
- See the path `complex-array-multiply` if the products are stored and not added up.
- See the path `product-of-complex-matrices` if whole matrices are multiplied.
- In the build without AVX2 the form with one pair of vectors (F) was the fastest from 128 numbers on, in the build with AVX-512 that with four pairs (G). A build with AVX2 alone was not timed.
- D and E need fused multiply-add and were timed only in the build that has it.
- The time to double the parts beforehand is not in the numbers.
- Not exactly the same result: within rounding: the products are added in another order.

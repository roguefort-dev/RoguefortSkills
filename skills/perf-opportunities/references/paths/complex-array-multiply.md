# Complex array multiply

Problem: Multiply two arrays of complex numbers (real, imaginary, real, imaginary ...) and store the products.

Search words: complex multiply, interleaved, fma

## Versions

- **A**: four products, one subtraction and one addition for each pair of numbers
- **B**: two products in registers of 256 bits, then an instruction that subtracts and adds in turn. Needs AVX2.
- **C** `volk-023`: one product, and the second product fused with that step (subtract and add in turn). Needs AVX2.

## Go straight to

- size: arrays that fit the caches (up to about 32,000 numbers) (fewest ns): **C** (`volk-023`). Gain over A 1.07-1.88x, B 1.00-1.10x.
  - On a processor without AVX2: **A**.
- size: arrays far larger than the caches (fewest ns): **C** (`volk-023`). Gain over A 0.99-1.13x, B 1.00-1.02x. The memory sets the time.
  - On a processor without AVX2: **A**.

## Notes

- See the path `complex-multiply-with-parts-in-two-arrays` if real and imaginary parts stand in arrays of their own.
- See the path `product-of-complex-matrices` if whole matrices are multiplied.
- See the path `sum-of-complex-products` if the products are added up.
- See the path `product-of-complex-numbers` if the compiler or the library adds a test for "not a number" to each product.
- See the path `sum-of-complex-products-with-parts-apart` if only the sum of the products is wanted, and the parts stand in lists of their own.
- C also needs the fused operations (FMA), which nearly all processors with AVX2 have.
- The loops of B and C take four numbers at a time: the last one to three need the plain form.
- If the products are only added up, B and C take the same time: the chain of additions sets it.
- Not exactly the same result: within rounding: C rounds once less than A and B, so the last digit can differ, and more digits where the two products nearly cancel.

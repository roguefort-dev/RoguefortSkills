# Sum of complex products with parts apart

Problem: Add up the products of two lists of complex numbers whose real and imaginary parts stand in lists of their own (32-bit floats).

Search words: complex multiply, dot product, soa, fma

## Versions

- **A**: one by one: each product is formed and added to the sum
- **B** `volk-023`: one by one; both parts of a product are added to the sum one after the other, so that both steps can be fused
- **C**: a vector at a time, each product formed first; one running vector for each sum
- **D** `volk-023`: a vector at a time, folded as in B; one running vector
- **E**: as C with two running vectors
- **F** `volk-023`: as D with two running vectors
- **G**: as C with four running vectors
- **H** `volk-023`: as D with four running vectors

## Go straight to

- size: about 16 numbers: **D** (`volk-023`). Gain over A 1.68-2.5x, B 2.3-3.3x, C 0.96-1.08x, E 1.04-1.10x, F 1.02-1.12x, G 2.2-3.6x, H 2.4-4.2x.
- size: 128 numbers or more: **E**. Gain over A 3.5-8.2x, B 6.5-16x, C 0.98-1.23x, D 1.14-2.6x, F 0.95-1.54x, G 0.97-1.30x, H 0.85-1.22x. Slower than H in "parts apart, 2048" (compiled with AVX-512).
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.62-8.2x.

## Notes

- See the path `sum-of-complex-products` if the numbers are stored as pairs.
- See the path `complex-multiply-with-parts-in-two-arrays` if the products are stored and not added up.
- See the path `complex-array-multiply` if each product is stored, and the two parts of a number stand side by side.
- With one running vector the folded form (D) was far behind at 2,000 numbers in the build with AVX-512.
- With fused multiply-add and lists in the caches H was the fastest, without it E.
- G and H take 32 numbers in each round and add the rest one by one, so with 16 numbers they were slower than A.
- Not exactly the same result: within rounding: the products are added in another order.

# Short filter over an array

Problem: Slide a filter with 3 to 32 weights over an array of 64-bit floats; every output is a sum of products.

Search words: fir, convolution, numpy

## Versions

- **A** `liquiddsp-058`: a tuned routine for sums of products, with several sums side by side and a choice of instructions at run time, is called for each output
- **B**: a plain loop over the weights for each output
- **C** `cmsisdsp-006`: a loop of its own for each number of weights, with all weights held in registers and all products of an output written out
- **D** `cmsisdsp-006`: the same, compiled for AVX2. Needs AVX2.
- **E**: the loops are exchanged: one weight over a piece of 512 outputs, then the next weight
- **F**: the exchanged loops, compiled for AVX2. Needs AVX2.

## Go straight to

- size: 3 to 11 weights: **D** (`cmsisdsp-006`). Gain over A 1.97-21x, B 1.42-15x, C 0.99-2.7x, E 1.24-3.6x, F 1.27-2.5x.
  - On a processor without AVX2: **C** (`cmsisdsp-006`). Gain over A 1.98-14x, B 1.42-9.6x, E 1.24-1.95x.
- size: 16 or 32 weights: **F**. Gain over A 1.25-2.4x, B 3.0-4.1x, E 1.00-1.71x.
  - On a processor without AVX2: **E**. Gain over A 0.88-1.42x, B 1.85-2.4x. Slower than A in "1000 outputs, 32 weights" (compiled for plain x86-64).
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 0.88-11x. Slower than A in "1000 outputs, 32 weights" (compiled for plain x86-64).

## Notes

- See the path `long-filter-on-whole-numbers` for whole numbers and many weights.
- Above 11 weights C and D had no loop of their own and would call the routine of A.
- B to F add the products in the order of the weights and give the same bits. Only A adds in another order.
- Not exactly the same result: within the rounding of 64-bit sums.

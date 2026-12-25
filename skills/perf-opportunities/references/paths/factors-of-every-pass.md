# Factors of every pass

Problem: Go through all passes of a fast Fourier transform; every item is multiplied by its factor.

Search words: twiddle, stockham, radix, butterfly, cooley-tukey

## Versions

- **A**: one table of factors for all passes; the place of each factor is worked out with two shifts, one item at a time
- **B**: the same table; an inner loop over each run of items with the same factor
- **C** `cmsisdsp-003`: a table for each pass, in the order in which the loop needs the factors. Takes more memory.
- **D**: one table; four items at a time, their factors loaded one by one. Needs AVX2.
- **E**: one table; four items at a time, their factors read with a gather instruction. Needs AVX2.
- **F** `cmsisdsp-003`: a table for each pass, four items at a time. Needs AVX2. Takes more memory.
- **G** `cmsisdsp-003`: the same, and the tables hold each real and each imaginary part twice, side by side, as the vector needs them. Needs AVX2. Takes more memory.
- **H** `melonds-076`: one table; the pass that reads neighbouring factors has a loop of its own, the others use a gather. Needs AVX2.
- **I** `melonds-076`: one table; a loop of its own for each distance: neighbouring factors are loaded together, pairs are doubled, and longer runs load one factor for all four items. Needs AVX2.

## Go straight to

- size: any: **I** (`melonds-076`). Gain over A 1.66-3.1x, B 1.68-3.3x, C 1.74-3.0x, D 1.02-2.4x, E 1.56-2.5x, F 1.02-1.33x, G 0.92-1.80x, H 1.51-2.4x.
  - On a processor without AVX2: **B**. Gain over A 1.11-1.28x, C 1.03-1.24x.

## Notes

- See the path `transform-whose-length-has-an-odd-factor` if the length is not a power of two.
- A table for each pass takes as many times the memory as there are passes, with every part stored twice also twice that.
- The passes here are of size 2 and have the same form each. In other transforms the distances between the factors differ, so list them first.
- The versions for four items need the fused multiply-add instructions beside AVX2, and a transform of at least 8 numbers.
- Not exactly the same result: within rounding: the versions with vector registers use a fused multiply-add.

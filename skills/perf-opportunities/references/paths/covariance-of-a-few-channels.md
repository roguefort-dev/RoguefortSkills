# Covariance of a few channels

Problem: Add up the products of all pairs of channels (after the mean is taken off) for the covariance matrix of colours with 4 channels.

Search words: symmetric, pca, statistics

## Versions

- **A**: all sixteen products are added up
- **B** `meshopt-060`: two nested loops over the upper half, mirrored at the end
- **C** `meshopt-060` + `faiss-069`: ten sums written out one by one, mirrored at the end
- **D**: a register for each row: the colour times one of its channels
- **E** `meshopt-060`: three registers: the colour times itself, times itself turned by one and by two channels
- **F** `meshopt-060`: each channel in an array of its own; ten sums over 8 colours at a time. Needs AVX2. Needs a storage order of its own.
- **G** `meshopt-060` + `volk-020`: values and products are added up in one pass, the mean is taken out of the sums at the end. Not exact.

## Go straight to

- size: about 16 colours:
  - Compiled for plain x86-64: **E** (`meshopt-060`). Gain over A 1.89x, B 1.57x, C 1.25x, D 1.13x, F 1.63x, G 1.34x.
  - Compiled with AVX-512 allowed: **C** (`meshopt-060` + `faiss-069`). Gain over A 1.13x, B 1.31x, D 1.62x, E 1.52x, F 1.56x, G 1.41x.
- size: about 144 colours or more: **F** (`meshopt-060`). Gain over A 2.2-8.5x, B 2.2-5.6x, C 2.3-5.4x, D 2.2-4.4x, E 1.62-3.2x, G 2.1-2.3x.
  - On a processor without AVX2: **E** (`meshopt-060`). Gain over A 2.4-2.8x, B 1.66-1.87x, C 1.66-1.82x, D 1.35-1.41x, G 1.30x.
- Anything else: **E** (`meshopt-060`), the best over all measured cases without special needs. Gain over A 0.74-2.8x. Slower than A in "16 colours, matrix: ns per colour" (compiled with AVX-512).

## Notes

- See the path `main-direction-of-a-few-channels` for the scaling before the main direction is computed.
- G also saves the pass that computes the mean, which is not part of the times of the others. It loses digits if the values are large and lie close together.
- F: a number of colours that is not a multiple of 8 needs a plain loop for the rest.
- Not exactly the same result: within rounding; G can lose more digits.

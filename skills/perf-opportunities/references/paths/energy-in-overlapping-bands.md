# Energy in overlapping bands

Problem: Work out the energy in 8 to 80 overlapping triangular bands of a spectrum, or spread a gain for each band back over the elements.

Search words: mel, filterbank, bark scale, band matrix, critical band

## Versions

- **A**: a full matrix of weights, bands x elements, with a zero wherever a band does not reach
- **B** `openblas-004`: each band keeps the place of its first weight that is not zero and only the weights from there to its last one
- **C** `openblas-004` + `duckstation-233`: the same rows, and each sum is kept in 8 lanes that are added at the end
- **D** `speexdsp-044`: one loop over the elements: each has the number of its lower band and two weights

## Go straight to

- size: any; use: the energy of each band: **C** (`openblas-004` + `duckstation-233`). Gain over A 7.0-265x, B 1.24-4.5x, D 4.7-13x.
- size: about 64 elements; use: gains spread back over the elements:
  - Compiled for plain x86-64: **B** (`openblas-004`). Gain over A 1.34x, D 1.87x.
  - Compiled with AVX-512 allowed: **A**. Gain over B 1.16x, D 2.1x.
- size: 160 elements or more; use: gains spread back over the elements: **B** (`openblas-004`). Gain over A 1.76-19x, D 1.66-3.7x.
- Anything else: **B** (`openblas-004`), the best over all measured cases without special needs. Gain over A 0.86-61x. Slower than A in "64 elements, 8 bands: gains spread back over the elements" (compiled with AVX-512).

## Notes

- See the path `sparse-matrix-times-vector` if the weights of a row do not lie side by side.
- C was not measured for spreading gains back, because that has no sum over a row.
- D works only if no element lies in more than two bands, and these are neighbours. B and C take bands of any shape.
- An element that is infinite or NaN spoils every band in A, but only its own bands in B and C. In D it spoils both bands that it names, even one for which its weight is zero.
- Not exactly the same result: within rounding: C adds in another order.

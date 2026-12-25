# Row filter with mirrored ends

Problem: Filter a row of numbers with a small symmetric kernel, where the neighbours beyond an end are mirrored.

Search words: convolution, separable, reflection

## Versions

- **A**: each value computes the mirrored index of all its neighbours
- **B** `dav1d-025`: vectors inside, the first and the last vector value by value. Needs AVX2.
- **C** `dav1d-025`: vectors inside, only the three values at each end one by one; the last two vectors may overlap. Needs AVX2.
- **D** `libjxl-069`: the neighbours beyond an end are made from the last vector by a permutation. Not if the length of a row is not a multiple of the vector. Needs AVX2.
- **E** `snes9x-158`: the row is copied to a buffer with the mirrored values at both ends. Not if the length of a row is not a multiple of the vector. Needs AVX2.
- **F** `snes9x-158`: only the first and the last few values are copied to such a buffer. Not if the length of a row is not a multiple of the vector. Needs AVX2.

## Go straight to

- size: rows of 8 to 64 values: **D** (`libjxl-069`). Gain over A 3.0-6.5x, B 2.1-5.7x, C 1.17-3.4x, E 1.50-3.6x, F 2.0-4.8x.
  - If the length of a row is not a multiple of the vector: **C** (`dav1d-025`). Gain over A 0.97-5.2x, B 1.16-2.9x.
    - On a processor without AVX2: **A**.
- size: rows of 256 values or more: **C** (`dav1d-025`). Gain over A 7.6-8.4x, B 1.01-1.27x, D 0.91-0.98x, E 1.02-1.17x, F 1.00-1.28x.
  - On a processor without AVX2: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `blur-both-ways` if a whole picture is filtered along rows and columns.
- See the path `differences-to-a-clamped-gradient` if each sample is compared with its left and upper neighbour.
- Seven taps and vectors of 8 floats were measured. The kernel must reach less far than one vector.
- The mirror repeats the value at the edge. If it does not in your code, the permutation and the copied values are others.
- C goes value by value if the row has fewer than 14 values.
- The sums were exact. With other weights the results are equal only if all versions add in the same order.
- A was kept from being compiled to vectors, so its gains hold for a plain loop.
- From 256 values on D is a little faster than C in nearly all runs, so it is a fair choice if the length of a row is a multiple of the vector.

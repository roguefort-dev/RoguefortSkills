# Vector with gaps read many times

Problem: The rows of a matrix are multiplied by a vector whose items lie far apart in memory.

Search words: gemv, pack, blas

## Versions

- **A**: for each row the vector is read with its gaps
- **B** `faiss-040`: the same with four sums side by side
- **C** `fftw-027`: the vector is copied once into a buffer without gaps, then used for all rows
- **D** `fftw-027`: 512 items at a time are copied and used for all rows
- **E** `cmsisdsp-022`: eight items at a time are fetched by a gather instruction. Needs AVX2.

## Go straight to

- size: one row: **B** (`faiss-040`). Gain over A 1.06-3.9x, C 1.14-4.5x, D 1.07-3.9x, E 1.04-1.76x.
- size: 4 rows of 16 items: **B** (`faiss-040`). Gain over A 1.47-1.70x, C 2.3-2.4x, D 2.0-2.2x, E 1.67-1.70x.
- size: 4 rows of 256 items or more: **D** (`fftw-027`). Gain over A 3.6-6.3x, B 1.21-2.9x, C 0.98-1.53x, E 2.5-3.0x.
- size: 64 rows: **C** (`fftw-027`). Gain over A 2.2-14x, B 1.24-9.1x, D 0.97-1.25x, E 2.7-9.5x.
- Anything else: **D** (`fftw-027`), the best over all measured cases without special needs. Gain over A 0.30-14x. Slower than A in "1 rows of 16, step 2" (compiled with AVX-512).

## Notes

- Not exactly the same result: within rounding: the versions add in another order.

# Factors from a table or computed

Problem: A compute kernel multiplies every number of a list by a power of a root of unity, as between two passes of a Fourier transform.

Search words: twiddle, sine table, sincos, fft

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A** `vkfft-010`: each lane computes sine and cosine
- **B** `liquiddsp-028`: a table with one factor for each item, in a storage buffer
- **C** `liquiddsp-028` + `ffmpeg-253`: the same table in a uniform buffer
- **D** `liquiddsp-028` + `ffmpeg-253`: the same table, copied into shared memory by each group
- **E** `ffmpeg-253`: the table is a constant array in the text of the kernel
- **F** `liquiddsp-028`: one table with all powers of the root; the lane picks its factor by row times column
- **G** `fftw-013`: two short tables for the high and low part of the exponent; the two factors are multiplied

## Go straight to

- use: 32-bit floats, all rows use the same short row of factors: **A** (`vkfft-010`). Gain over B 1.04-1.08x, C 1.01-1.18x, D 0.92-1.05x, E 1.00x.
- use: 32-bit floats, the factor depends on row and column: **A** (`vkfft-010`). Gain over F 1.45-6.7x, G 1.00-1.44x.
- use: 64-bit floats: **G** (`fftw-013`). Gain over A 2.2-2.4x, F 1.24-3.2x.
- Anything else: **A** (`vkfft-010`), the best over all measured cases without special needs.

## Notes

- See the path `powers-of-one-factor-for-a-butterfly` if a lane needs several powers of one factor.
- See the path `rotation-factors-from-a-table` when the code runs on a processor.
- Not exactly the same result: within rounding.

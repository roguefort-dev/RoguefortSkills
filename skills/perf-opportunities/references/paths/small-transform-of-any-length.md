# Small transform of any length

Problem: Work out the real part of the Fourier transform of a short list of real numbers whose length has no useful factors: for each output the sum of all inputs times a cosine.

Search words: dft, goertzel, cosine table, prime length, clenshaw

## Versions

- **A**: a cosine is worked out for each product
- **B**: a table of n x n cosines; one output after the other. Takes more memory.
- **C**: the same table; all outputs grow together, one input after the other. Takes more memory.
- **D** `opencv-050`: one row of n cosines; for output i the index grows by i, and n is taken off when it gets too large
- **E** `opencv-050`: the same for four outputs at a time
- **F** `kfr-057`: one cosine for each output; two running terms go from the last input to the first. Not if errors of about 0.0000000002, as in a list of 1,000 numbers near 1, are too large.
- **G** `opencv-050` + `opus-056`: one row of cosines; inputs from both ends are added first, which leaves half as many products for half as many outputs
- **H** `opus-056`: the table of n x n, and inputs from both ends are added first. Takes more memory.
- **I** `kfr-057` + `opus-056`: as F, but inputs from both ends are added first, for half as many outputs. Not if errors of about 0.0000000002, as in a list of 1,000 numbers near 1, are too large.

## Go straight to

- size: about 7 numbers:
  - Compiled for plain x86-64: **G** (`opencv-050` + `opus-056`). Gain over A 12x, B 1.13x, C 1.09x, D 1.42x, E 1.30x, F 1.04x, H 0.93x, I 1.07x.
  - Compiled with AVX-512 allowed: **F** (`kfr-057`). Gain over A 16x, B 1.37x, C 1.36x, D 2.2x, E 1.89x, G 1.38x, H 1.20x, I 1.34x.
    - If errors of about 0.0000000002, as in a list of 1,000 numbers near 1, are too large: **H** (`opus-056`). Gain over A 13x, B 1.14x, C 1.14x, D 1.84x, E 1.57x, G 1.15x.
      - If memory is tight: **G** (`opencv-050` + `opus-056`). Gain over A 11x, D 1.60x, E 1.37x.
- size: 15 to 1,000 numbers:
  - Compiled for plain x86-64: **H** (`opus-056`). Gain over A 28-106x, B 1.79-3.0x, C 1.64-3.2x, D 3.3-19x, E 2.4-6.4x, F 2.5-4.9x, G 1.17-1.76x, I 0.91-1.50x.
    - If memory is tight: **I** (`kfr-057` + `opus-056`). Gain over A 31-85x, D 3.6-16x, E 2.7-5.1x, F 2.7-3.9x, G 1.18-1.33x.
      - If errors of about 0.0000000002, as in a list of 1,000 numbers near 1, are too large: **G** (`opencv-050` + `opus-056`). Gain over A 24-64x, D 2.8-12x, E 2.1-3.8x.
  - Compiled with AVX-512 allowed: **I** (`kfr-057` + `opus-056`). Gain over A 32-271x, B 1.90-4.9x, C 1.76-4.5x, D 4.2-45x, E 3.1-17x, F 1.69-3.8x, G 1.38-4.3x, H 1.14-1.86x.
    - If errors of about 0.0000000002, as in a list of 1,000 numbers near 1, are too large: **H** (`opus-056`). Gain over A 28-173x, B 1.67-3.1x, C 1.55-2.9x, D 3.7-29x, E 2.7-11x, G 1.22-2.8x.
      - If memory is tight: **G** (`opencv-050` + `opus-056`). Gain over A 23-62x, D 3.0-10x, E 2.2-4.0x.
- Anything else: **G** (`opencv-050` + `opus-056`), the best over all measured cases without special needs. Gain over A 11-64x.

## Notes

- See the path `dft-of-composite-size` if the length has small factors.
- See the path `levels-of-a-few-frequencies` if only a few outputs are wanted.
- Memory for the cosines: n numbers in D to G and in I, n x n in B, C and H. H reads only a quarter of its table, the rows up to (n - 1) / 2 and the columns up to n / 2.
- The tables were made once before the clock started. The input must be real numbers: only then are outputs i and n - i equal.
- The time of all versions grows with the square of the length.
- Not exactly the same result: within rounding; in lists of 1,000 numbers F and I lose about three digits more than the others.

# Powers of one factor for a butterfly

Problem: Each lane of a transform kernel needs the powers one to seven of a complex factor for a butterfly of radix 8.

Search words: twiddle, sincos, fft

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: sine and cosine are computed for each power
- **B** `fftw-014`: sine and cosine for the first power, the others by multiplication
- **C** `fftw-014`: sine and cosine for three powers, the others by multiplication
- **D** `liquiddsp-028`: all seven come from a table
- **E** `liquiddsp-028` + `fftw-014`: three come from a table, the others by multiplication
- **F** `liquiddsp-028` + `fftw-014`: the first comes from a table, the others by multiplication

## Go straight to

- size: any: **A**. Gain over B 1.00x, C 1.00x, D 1.04-2.3x, E 1.32x, F 0.99-1.04x.

## Notes

- See the path `factors-from-a-table-or-computed` if a lane needs a single factor.
- See the path `dft-of-composite-size` when the code runs on a processor.
- Not exactly the same result: within rounding.

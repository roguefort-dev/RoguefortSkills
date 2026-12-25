# Long filter on whole numbers

Problem: Predict each sample from the last 8 to 32 samples with whole coefficients of about 14 bits.

Search words: lpc, flac, fir, linear prediction, dot product

## Versions

- **A**: all products summed in 64 bits, one output after the other
- **B** `opus-060`: all products summed in 64 bits, shifted once at the end, for 16 outputs at once
- **C**: a fixed rule from the width of the samples and of the coefficients decides between 32-bit and 64-bit sums
- **D** `ffmpeg-129`: the sum of the magnitudes of the coefficients and the width of the samples prove that 32-bit sums are enough
- **E** `ffmpeg-129`: the same proof with the largest sample of the block, which is looked up first
- **F** `duckstation-292`: samples and coefficients packed to 16 bits, two products and a sum in one instruction, if the bound allows it

## Go straight to

- size: samples of 16 bits:
  - Compiled for plain x86-64: **F** (`duckstation-292`). Gain over A 3.9-4.0x, B 4.0-4.4x, C 3.8-4.0x, D 1.54-1.81x, E 1.78-1.99x.
  - Compiled with AVX-512 allowed: **D** (`ffmpeg-129`). Gain over A 1.50-1.72x, B 1.92-2.1x, C 1.50-1.73x, E 1.09-1.13x, F 1.67-1.99x.
- size: samples of 17 bits: **D** (`ffmpeg-129`). Gain over A 1.82-2.5x, B 2.3-2.6x, C 1.81-2.5x, E 1.12-1.15x.
- size: samples of 20 bits: **E** (`ffmpeg-129`). Gain over A 1.13-1.19x, B 1.30-1.48x, C 1.13-1.19x, D 1.13-1.19x.
- size: samples of 24 bits: **A**. Gain over B 1.06-1.48x, C 0.98-1.00x, D 0.98-1.00x, E 1.01-1.06x.
- Anything else: **D** (`ffmpeg-129`), the best over all measured cases without special needs. Gain over A 1.00-2.5x.

## Notes

- See the path `prediction-of-a-length-known-late` if the sums are in 32 bits already, and the inner loop over the coefficients is what costs.
- See the path `restoring-from-a-prediction` if samples are made from stored differences, so that each one needs the sample before.
- The bound must cover every sum on the way, not only the last one, unless the sums may wrap and the last one fits.

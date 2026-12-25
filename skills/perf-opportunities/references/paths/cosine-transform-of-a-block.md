# Cosine transform of a block

Problem: Compute the cosine transform (type II) of a list of real numbers.

Search words: dct, fft, discrete cosine, reorder

## Versions

- **A**: the sum as it is defined, with one row of cosines and a cyclic index
- **B**: the sum with a full table of cosines, one row for each output. Takes more memory.
- **C**: a complex Fourier transform of four times the length, with zeros and a mirror image
- **D**: a complex transform of twice the length, with a mirror image
- **E** `kfr-053`: the same, through a complex transform of half that length because the input is real
- **F** `liquiddsp-006`: a complex transform of the same length: even places forward, odd places backward, then one factor for each output
- **G** `liquiddsp-006` + `kfr-053`: the same, through a complex transform of half the length

## Go straight to

- size: about 16 numbers: **B**. Gain over A 3.4-3.5x, C 5.1-6.1x, D 3.5-4.1x, E 3.1-3.3x, F 2.7-2.8x, G 2.2-2.5x.
  - If memory is tight: **G** (`liquiddsp-006` + `kfr-053`). Gain over A 1.37-1.56x, C 2.3-2.4x, D 1.56-1.61x, E 1.32-1.39x, F 1.11-1.22x.
- size: about 64 numbers: **G** (`liquiddsp-006` + `kfr-053`). Gain over A 12-15x, B 1.03-1.74x, C 3.0-3.4x, D 1.67-1.97x, E 1.23-1.32x, F 1.13-1.19x.
- size: 1,000 numbers or more: **G** (`liquiddsp-006` + `kfr-053`). Gain over A 560-7800x, B 34-42x, C 5.9-7.6x, D 2.6-3.5x, E 1.60-1.92x, F 1.53-1.77x.
- Anything else: **G** (`liquiddsp-006` + `kfr-053`), the best over all measured cases without special needs. Gain over A 1.37-7800x.

## Notes

- Tables and plans were made before; make them once for each length.
- For fixed short lengths such as 8 a hand-made sequence of steps is usual; it was not measured here.
- Not exactly the same result: within rounding.

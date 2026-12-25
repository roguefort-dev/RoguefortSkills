# Block scaled changed and divided

Problem: Scale samples, transform them in blocks of 8 x 8 as floats, scale again, divide by a step for each coefficient and round.

Search words: dct, quantization, jpeg, reciprocal

## Versions

- **A**: a pass for each scale, then a division for each coefficient
- **B** `ffmpeg-273`: all scales and the reciprocal of the step in one table; one product for each coefficient
- **C** `kfr-002` + `ffmpeg-273`: the same table, applied in the last pass of the transform before it stores
- **D**: a pass for each scale and a division, compiled with AVX2. Needs AVX2.
- **E** `ffmpeg-273`: the table of factors, compiled with AVX2. Needs AVX2.
- **F** `kfr-002` + `ffmpeg-273`: the table applied in the last pass, compiled with AVX2. Needs AVX2.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **D**. Gain over A 2.1x, B 1.96-1.97x, C 1.82-1.83x, E 1.26x, F 1.01-1.02x.
    - On a processor without AVX2: **B** (`ffmpeg-273`). Gain over A 1.05-1.06x, C 0.93x.
  - Compiled with AVX-512 allowed: **B** (`ffmpeg-273`). Gain over A 1.10-1.11x, C 0.99x, D 1.19x, E 1.11x, F 1.08-1.09x.

## Notes

- See the path `whole-number-block-divided-by-steps` if the transform works in whole numbers of 16 bits.
- Not exactly the same result: within one step, in the rare case that a value lies at a half.

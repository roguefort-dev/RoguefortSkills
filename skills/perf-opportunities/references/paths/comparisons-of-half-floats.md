# Comparisons of half floats

Problem: Count the pairs of 16-bit floats of which the first is less than the second.

Search words: half float, nan

## Versions

- **A**: both widened to 32 bits by whole-number steps with cases for zero, infinity and NaN
- **B**: both widened without a branch
- **C** `eigen-125`: the bits turned into a signed whole number and compared; a test for NaN; plain loop
- **D** `eigen-125`: the same, eight pairs at a time with vectors written by hand
- **E** `ffmpeg-296`: eight pairs widened by the instruction of the processor, then compared. Not on a processor without F16C.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **D** (`eigen-125`). Gain over A 7.0-27x, B 4.4-5.5x, C 1.45-1.71x.
  - Compiled with AVX-512 allowed: **E** (`ffmpeg-296`). Gain over A 4.1-7.9x, B 3.6-5.2x, C 1.21-1.38x, D 1.23-1.91x.
    - On a processor without F16C: **C** (`eigen-125`). Gain over A 3.0-6.4x, B 2.6-4.2x, D 0.89-1.56x. Slower than D in "less than, 100" (compiled with AVX-512).

## Notes

- See the path `tests-on-half-floats` if each number is only compared with zero.
- Turn the bits into sign and size: -0 and 0 must become the same number, and a pair with NaN is never less.

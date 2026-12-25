# Tests on half floats

Problem: Count how many floats of 16 bits are not zero (both zeros count as zero, NaN does not).

Search words: half precision, population count, bit trick

## Versions

- **A**: each number widened to 32 bits by whole-number steps with cases for zero, infinity and NaN
- **B**: each number widened without a branch
- **C** `ffmpeg-296`: eight numbers widened by the instruction of the processor. Not on a processor without F16C.
- **D**: the sign bit masked off, the rest compared with zero as a whole number, in a plain loop
- **E** `eigen-123`: eight numbers added to themselves, compared with zero, the mask moved to a register and its bits counted
- **F** `eigen-123`: the same, two vectors packed into one mask
- **G** `highway-073`: the mask subtracted from 16-bit counters in the lanes, widened before they overflow

## Go straight to

- size: any:
  - Compiled for plain x86-64: **G** (`highway-073`). Gain over A 9.1-36x, B 6.7-11x, D 1.36-1.51x, E 2.2-2.8x, F 1.34-1.51x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 2.7-7.9x, B 4.4-8.2x, C 1.24-2.4x, E 1.26-2.3x, F 0.95-1.30x, G 1.28-3.0x.

## Notes

- See the path `comparisons-of-half-floats` if two numbers are compared.
- See the path `special-floats-counted` if NaN or infinities are counted.
